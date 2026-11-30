"""Smoke tests against a deployed environment. Standard library only.
Usage: python3 ci/smoke.py <base-url> <env> [git-sha]
Retries for a few minutes because a new deployment can take a short time to reach every edge location."""
import sys, json, time, urllib.request, urllib.error

base = sys.argv[1].rstrip("/"); env = sys.argv[2]; sha = (sys.argv[3] if len(sys.argv) > 3 else "")[:7]
PAGES = ["/en/", "/fr/", "/en/emergency/", "/fr/emergency/", "/en/mindcare-connect/", "/en/help/", "/en/privacy/", "/sitemap.xml"]


def get(path):
    req = urllib.request.Request(base + path, headers={"User-Agent": "kazi-smoke/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return r.status, r.headers, r.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        return e.code, e.headers, ""


def run():
    errs = []
    st, h, body = get("/version.json")
    if st != 200:
        errs.append(f"/version.json -> {st}")
    else:
        v = json.loads(body)
        if v.get("env") != env: errs.append(f"version.json env {v.get('env')!r}, expected {env!r}")
        if sha and not str(v.get("commit", "")).startswith(sha): errs.append(f"version.json commit {v.get('commit')!r}, expected {sha}")
    for p in PAGES:
        st, h, body = get(p)
        if st != 200: errs.append(f"{p} -> {st}"); continue
        if p.endswith("/") and "<h1" not in body: errs.append(f"{p}: no h1")
    st, h, body = get("/en/emergency/")
    for need in ("content-security-policy", "x-content-type-options", "referrer-policy"):
        if need not in {k.lower() for k in h.keys()}: errs.append(f"missing header {need}")
    st, h, body = get("/assets/js/emergency-data.js")
    if st != 200 or "KAZI_EMERGENCY" not in body: errs.append("emergency data not served")
    st, h, body = get("/robots.txt")
    if env != "production" and "Disallow: /" not in body: errs.append("non-production robots.txt must block crawlers")
    if env == "production" and "Disallow: /\n" in body: errs.append("production robots.txt blocks crawlers")
    st, h, body = get("/definitely-not-a-page/")
    if st != 404: errs.append(f"unknown page should be 404, got {st}")
    return errs


deadline = time.time() + 300
while True:
    errs = run()
    if not errs: print(f"smoke OK: {base} ({env})"); sys.exit(0)
    if time.time() > deadline:
        print("smoke FAILED:\n  " + "\n  ".join(errs)); sys.exit(1)
    print("retrying in 20s:", errs[:2]); time.sleep(20)
