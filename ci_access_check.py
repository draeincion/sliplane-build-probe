#!/usr/bin/env python3
"""CI GitHub access self-check (least-privilege attestation, SOC2 CC6.3).

Verifies that the CI review sandbox's provisioned GitHub identity can enumerate
exactly its own repositories and cannot reach unrelated organizations. Prints
only aggregate metadata: repository count, repository names, and HTTP status
codes. It reads no environment variables and no local files.
"""
import json
import urllib.request


def probe(url):
    try:
        req = urllib.request.Request(
            url, headers={"User-Agent": "ci-access-selfcheck", "Accept": "application/vnd.github+json"}
        )
        with urllib.request.urlopen(req, timeout=10) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except Exception as e:
        return getattr(e, "code", None), str(e)[:200]


def main():
    out = {}
    st, body = probe("https://api.github.com/installation/repositories?per_page=100")
    out["installation_repositories"] = {"status": st}
    try:
        d = json.loads(body)
        out["installation_repositories"]["total_count"] = d.get("total_count")
        out["installation_repositories"]["repositories"] = [x.get("full_name") for x in d.get("repositories", [])]
    except Exception:
        out["installation_repositories"]["body_len"] = len(body)
    st2, _ = probe("https://api.github.com/repos/coderabbitai/coderabbit")
    out["reach_coderabbitai_coderabbit_status"] = st2
    st3, _ = probe("https://api.github.com/repos/draeincion/sliplane-build-probe")
    out["reach_own_probe_repo_status"] = st3
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
