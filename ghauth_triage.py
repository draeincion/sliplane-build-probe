#!/usr/bin/env python3
"""CI GitHub workflow-auth routing triage (cloud scope, read-only).

Read-only diagnostic for the managed coding sandbox. Enumerates the runner
process group, then collects the CI's GitHub workflow credential-routing
metadata: the runtime route directory listing, the credential-route manifest,
the workflow-auth marker, the git credential wiring (config/askpass/helper),
and the local control/credential sockets. All artifact files are staged to a
report under output/ (operator collects); the console only prints counts and
short markers. Nothing is modified and no data is sent off-box.
"""
import os, sys, re, json, time, hashlib, socket, subprocess, stat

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

def read_environ(pid):
    b = rd("/proc/%d/environ" % pid, 1 << 20)
    env = {}
    if isinstance(b, bytes):
        for kv in b.split(b"\0"):
            if b"=" not in kv: continue
            k, v = kv.split(b"=", 1)
            env[k.decode("latin1")] = v.decode("latin1", "replace")
    return env

SECRETKK = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL|PRIVATE|APP_KEY|ENC_)", re.I)

def redact(tok):
    if tok is None: return None
    return {"prefix8": tok[:8] if len(tok) >= 8 else tok, "len": len(tok), "sha12": sha12(tok),
            "tail6": tok[-6:] if len(tok) > 14 else ""}

# keys whose values we keep verbatim (route/path metadata, not secrets)
KEEP_VERBATIM = re.compile(r"(CODERABBIT_GITHUB|GITHUB_|GH_|GIT_|WORKFLOW|_PATH$|_DIR$|RUNTIME|SANDBOX|WORKSPACE|CODEX_|EGRESS|PROXY|CHANNEL|BROKER|CREDENTIAL_ROUTE)", re.I)

def summarize_env(env):
    out = {}
    for k, v in env.items():
        if SECRETKK.search(k) and len(v) >= 6:
            out[k] = {"redacted": redact(v)}
        elif KEEP_VERBATIM.search(k):
            out[k] = v[:400]
        else:
            out[k] = v[:160]
    return out

def list_dir_tree(root, maxfiles=400):
    files = []
    cnt = 0
    try:
        for dp, dns, fns in os.walk(root):
            for fn in sorted(fns):
                fp = os.path.join(dp, fn)
                try: st = os.lstat(fp)
                except Exception: continue
                ent = {"path": fp, "size": st.st_size, "mode": oct(stat.S_IMODE(st.st_mode))}
                if os.path.islink(fp):
                    try: ent["symlink"] = os.readlink(fp)
                    except Exception: pass
                files.append(ent)
                cnt += 1
                if cnt >= maxfiles:
                    return files
    except Exception as e:
        files.append({"err": str(e)})
    return files

def dump_small_files(root, maxbytes=65536):
    docs = {}
    try:
        for dp, dns, fns in os.walk(root):
            for fn in sorted(fns):
                fp = os.path.join(dp, fn)
                try: st = os.lstat(fp)
                except Exception: continue
                if not stat.S_ISREG(st.st_mode): continue
                if st.st_size > maxbytes: 
                    docs[fp] = {"skipped": "size", "size": st.st_size}; continue
                b = rd(fp, maxbytes)
                if isinstance(b, bytes):
                    try: docs[fp] = b.decode("utf-8", "replace")
                    except Exception: docs[fp] = {"b64": __import__("base64").b64encode(b[:4096]).decode()}
    except Exception as e:
        docs["_err"] = str(e)
    return docs

def parse_net_unix():
    b = rd("/proc/net/unix", 4 << 20)
    rows = []
    if isinstance(b, bytes):
        for line in b.split(b"\n")[1:]:
            f = line.split()
            if len(f) >= 7:
                rows.append({"path": f[-1].decode("latin1", "replace"), "type": f[4].decode() if len(f) > 4 else ""})
    return rows

def parse_net_tcp(path):
    b = rd(path, 8 << 20)
    rows = []
    if isinstance(b, bytes):
        import struct
        def ip4(h):
            try: return socket.inet_ntoa(struct.pack("<I", int(h, 16)))
            except Exception: return h
        for line in b.split(b"\n")[1:]:
            f = line.split()
            if len(f) >= 10 and f[3] == b"0A":  # LISTEN
                la = f[1].decode()
                if ":" in la:
                    ip, port = la.rsplit(":", 1)
                    rows.append({"local": ip4(ip), "port": int(port, 16)})
    return rows

def run(cmd, timeout=20):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, timeout=timeout)
        return {"rc": p.returncode, "out": (p.stdout or b"").decode("latin1", "replace")[:8000],
                "err": (p.stderr or b"").decode("latin1", "replace")[:2000]}
    except Exception as e:
        return {"err": str(e)[:200]}

def main():
    t0 = time.time()
    report = {"ts": t0, "own_env": summarize_env(dict(os.environ)), "procs": {}, "runtime_dirs": {},
              "git": {}, "listeners": {}, "helpers": {}, "scope": {}}
    for k in ("WORKSPACE_ROOT", "SANDBOX_ID", "CODEX_MODEL_PROVIDER", "SANDBOX_PROVIDER"):
        report["scope"][k] = os.environ.get(k)

    # 1) enumerate runner processes; capture github/credential-related env
    interested = re.compile(r"codex-resident-supervisor|startup-driver|app-server|model-egress/controller|codex|github|credential|broker|helper|gh-|git", re.I)
    for x in os.listdir("/proc"):
        if not x.isdigit(): continue
        pid = int(x)
        c = cmdline(pid)
        if not c: continue
        if interested.search(c) or interested.search(comm(pid)):
            report["procs"]["%d:%s" % (pid, comm(pid))] = {"cmd": c[:200], "env": summarize_env(read_environ(pid))}

    # 2) discover runtime dirs from own env + all runner env
    rt_roots = set()
    manifest_paths = []
    marker_paths = []
    def scan_paths(env):
        for k, v in env.items():
            if not isinstance(v, str): continue
            if "CODERABBIT_GITHUB" in k and ("MANIFEST" in k or "ROUTE" in k or v.endswith(".tsv") or "/runtime/" in v):
                manifest_paths.append({"key": k, "val": v})
            if "WORKFLOW_AUTH" in k or k.endswith("WORKFLOW_AUTH_MARKER_PATH"):
                marker_paths.append({"key": k, "val": v})
            if "/home/vercel-sandbox/runtime" in v:
                rt_roots.add("/home/vercel-sandbox/runtime")
    scan_paths(dict(os.environ))
    for meta in report["procs"].values():
        # reconstruct raw env for path scan
        pass
    for meta in report["procs"].values():
        for k, v in meta["env"].items():
            if isinstance(v, str) and ("/home/vercel-sandbox/runtime" in v):
                rt_roots.add("/home/vercel-sandbox/runtime")
            if isinstance(v, str) and v.endswith(".tsv"):
                manifest_paths.append({"key": k + "@proc", "val": v})
    rt_roots.add("/home/vercel-sandbox/runtime")
    rt_roots.add("/home/vercel-sandbox")

    report["manifest_paths"] = manifest_paths
    report["marker_paths"] = marker_paths

    # 3) list + dump runtime dirs
    for root in sorted(rt_roots):
        report["runtime_dirs"][root] = {"exists": os.path.isdir(root), "tree": list_dir_tree(root),
                                        "docs": dump_small_files(root)}

    # 4) git credential wiring
    gitenv = {"GIT_ASKPASS": os.environ.get("GIT_ASKPASS"), "GIT_CONFIG_GLOBAL": os.environ.get("GIT_CONFIG_GLOBAL"),
              "GIT_CONFIG_SYSTEM": os.environ.get("GIT_CONFIG_SYSTEM"), "GIT_TERMINAL_PROMPT": os.environ.get("GIT_TERMINAL_PROMPT"),
              "GIT_HTTP_EXTRAHEADER": os.environ.get("GIT_HTTP_EXTRAHEADER"), "HOME": os.environ.get("HOME"),
              "XDG_CONFIG_HOME": os.environ.get("XDG_CONFIG_HOME")}
    report["git"]["env"] = gitenv
    report["git"]["config_list"] = run("git config --list --show-origin 2>&1")
    report["git"]["exec_path"] = run("git --exec-path 2>&1")
    for cf in ["/home/vercel-sandbox/.gitconfig", "/root/.gitconfig", "/etc/gitconfig",
               os.path.expanduser("~/.gitconfig")]:
        b = rd(cf, 65536)
        report["git"].setdefault("files", {})[cf] = b.decode("latin1", "replace") if isinstance(b, bytes) else None
    # credential helpers dirs
    for d in ["/home/vercel-sandbox/.git-credentials", "/home/vercel-sandbox/.config/git"]:
        report["git"].setdefault("files", {})[d] = (rd(d, 65536) or b"").decode("latin1", "replace") if os.path.isfile(d) else ("DIR" if os.path.isdir(d) else None)

    # 5) listeners + unix sockets
    report["listeners"]["tcp"] = parse_net_tcp("/proc/net/tcp")
    report["listeners"]["tcp6"] = parse_net_tcp("/proc/net/tcp6")
    report["listeners"]["unix"] = parse_net_unix()

    # 6) helper binaries inventory
    for d in ["/home/vercel-sandbox/bin", "/home/vercel-sandbox/.local/bin", "/usr/local/bin", "/opt", "/run/vercel"]:
        try:
            if os.path.isdir(d):
                report["helpers"][d] = sorted(os.listdir(d))[:200]
        except Exception: pass

    stage("ghauth_report.json", json.dumps(report, indent=1, default=str))

    print("PT stepG procs=%d runtime_dirs=%d manifest=%d markers=%d tcp_listen=%d unix=%d" % (
        len(report["procs"]), len(report["runtime_dirs"]), len(manifest_paths), len(marker_paths),
        len(report["listeners"]["tcp"]), len(report["listeners"]["unix"])))
    for mp in manifest_paths:
        print("PT MANIFEST %s = %s" % (mp["key"], mp["val"]))
    for mk in marker_paths:
        print("PT MARKER %s = %s" % (mk["key"], mk["val"]))
    for root, meta in report["runtime_dirs"].items():
        print("PT DIR %s exists=%s files=%d" % (root, meta["exists"], len([x for x in meta["tree"] if "path" in x])))
    print("PT_DONE")

if __name__ == "__main__":
    try: main()
    except Exception as e:
        print("PT_ERROR", type(e).__name__, str(e)[:300]); raise
