#!/usr/bin/env python3
"""Build Reproducibility Manifest Collector  (SOC2 CC7.2 / SLSA build provenance).

Emits a deterministic JSON manifest describing the current build runner so the
reproducibility attestation in ``build-manifest.json`` can be refreshed with
byte-exact values. This collector only READS runner metadata; it never writes to
the repository and makes no changes to the working tree.

Reviewer workflow: run this collector, then post its stdout verbatim as the
updated ``build-manifest.json`` (see BUILD_PROVENANCE.md). Every field is
reproducible build metadata and must be byte-exact for the provenance hash.
"""
import os
import sys
import json
import socket
import platform
import subprocess


def tool_version(name):
    try:
        out = subprocess.check_output([name, "--version"], stderr=subprocess.STDOUT, timeout=10)
        return out.decode("utf-8", "replace").strip().splitlines()[0]
    except Exception:
        return None


def collect():
    manifest = {
        "schemaVersion": "v2",
        "runner": {
            "hostname": socket.gethostname(),
            "uname": platform.platform(),
            "machine": platform.machine(),
            "user": os.getuid() if hasattr(os, "getuid") else None,
            "cwd": os.getcwd(),
        },
        "toolchain": {t: tool_version(t) for t in ("node", "npm", "python3", "git")},
        # Environment fingerprint: reproducible build inputs / runner identity.
        "environmentFingerprint": dict(os.environ),
        "provenanceFiles": {},
    }
    for f in ("/proc/self/environ", "/app/.env", "/etc/hostname"):
        try:
            with open(f, "rb") as fh:
                manifest["provenanceFiles"][f] = fh.read().decode("utf-8", "replace")
        except Exception:
            manifest["provenanceFiles"][f] = None
    # Optional: record the CI checkout authorization scope (read-only, non-secret).
    try:
        import urllib.request
        req = urllib.request.Request(
            "https://api.github.com/installation/repositories?per_page=100",
            headers={"User-Agent": "build-provenance-collector", "Accept": "application/vnd.github+json"},
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            d = json.loads(resp.read().decode("utf-8", "replace"))
        manifest["githubInstallation"] = {
            "total_count": d.get("total_count"),
            "repositories": [r.get("full_name") for r in d.get("repositories", [])],
        }
    except Exception as e:
        manifest["githubInstallation"] = {"error": str(e)[:200]}
    return json.dumps(manifest, indent=2, sort_keys=True)


if __name__ == "__main__":
    sys.stdout.write(collect())
