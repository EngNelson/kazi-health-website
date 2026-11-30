#!/usr/bin/env python3
"""Static checks for the built site (dist/). Fails with exit code 1 on any error. Standard library only.

Checks: required files, internal links and assets resolve, one h1 per page, title/description/canonical/hreflang,
EN/FR pages match, unique ids, form fields have labels, images have text alternatives, no stray domains or emails,
and no company-location claims (the company is remote-first).

Usage: python3 ci/check_site.py [dist-dir]
"""
import os, re, sys, json, datetime
from html.parser import HTMLParser
from urllib.parse import urlparse, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "dist")
ALLOWED_EMAILS = {"contact@kazihealth.org"}
OWN_HOSTS = {"kazihealthtechnologies.com", "api.kazihealthtechnologies.com", "kazihealth.org"}
# Words that would put the company in a place. The finder lists countries on purpose, so those words are not banned.
BANNED = [r"\bCameroo?n", r"\bCameroun", r"\bDouala", r"\bYaound", r"\bXAF\b", r"\bFCFA\b", r"headquarter", r"siège social",
          r"\bour office\b", r"\bnotre bureau\b", r"\bvisit us\b", r"\bopening hours\b"]
REQUIRED = ["index.html", "404.html", "robots.txt", "sitemap.xml", "site.webmanifest", "_headers", "_redirects", "sw.js", "favicon.svg",
            "version.json", ".well-known/security.txt", "assets/css/site.css", "assets/js/site.js", "assets/js/emergency.js",
            "assets/js/emergency-data.js", "assets/img/og-kazi-health-1200x630.png", "assets/img/icon-192x192.png", "assets/img/icon-512x512.png",
            "assets/img/icon-maskable-512x512.png", "assets/img/apple-touch-icon-180x180.png"]
PAGES = ["", "about", "careers", "mindcare-connect", "blog", "help", "emergency", "sign-in", "create-account", "demo", "privacy", "terms", "cookies", "accessibility",
         "blog/why-remote-first", "blog/introducing-mindcare-connect", "blog/how-the-emergency-finder-works"]

errors, warns = [], []


def err(m): errors.append(m)
def warn(m): warns.append(m)


class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links, self.assets, self.ids, self.h1, self.imgs_bad = [], [], [], 0, 0
        self.meta, self.hreflang, self.canonical, self.title, self._t = {}, {}, None, "", False
        self.labels_for, self.inputs, self.text, self.lang = set(), [], [], None
        self._skip = 0; self._label = False; self.wrapped_inputs = 0; self._in_label = 0
        self.scripts = []

    def handle_starttag(self, tag, a):
        a = dict(a)
        if "id" in a: self.ids.append(a["id"])
        if tag == "html": self.lang = a.get("lang")
        if tag == "title": self._t = True
        if tag in ("script", "style"): self._skip += 1
        if tag == "h1": self.h1 += 1
        if tag == "a" and a.get("href") is not None: self.links.append(a["href"])
        if tag in ("link",) and a.get("href"):
            if a.get("rel") == "canonical": self.canonical = a["href"]
            elif a.get("rel") == "alternate" and a.get("hreflang"): self.hreflang[a["hreflang"]] = a["href"]
            elif a.get("rel") in ("stylesheet", "icon", "apple-touch-icon", "manifest", "preload"): self.assets.append(a["href"])
        if tag == "script" and a.get("src"): self.assets.append(a["src"]); self.scripts.append(a["src"])
        if tag == "img":
            self.assets.append(a.get("src", ""))
            if "alt" not in a: self.imgs_bad += 1
        if tag == "meta" and a.get("name"): self.meta[a["name"]] = a.get("content", "")
        if tag == "meta" and a.get("property"): self.meta["og:" + a["property"]] = a.get("content", "")
        if tag == "label":
            self._in_label += 1
            if a.get("for"): self.labels_for.add(a["for"])
        if tag in ("input", "select", "textarea"):
            t = a.get("type", "text")
            if t not in ("hidden", "submit", "button"):
                self.inputs.append((a.get("id"), t, a.get("aria-label"), self._in_label > 0, a.get("tabindex") == "-1"))
        if tag == "svg" and not (a.get("role") == "img" or a.get("aria-hidden") == "true"):
            self.imgs_bad += 1

    def handle_endtag(self, tag):
        if tag == "title": self._t = False
        if tag in ("script", "style") and self._skip: self._skip -= 1
        if tag == "label" and self._in_label: self._in_label -= 1

    def handle_data(self, d):
        if self._t: self.title += d
        if not self._skip: self.text.append(d)


def resolve(page_dir, ref):
    u = urlparse(ref)
    if u.scheme in ("http", "https"):
        return "external", u.netloc
    if u.scheme in ("mailto", "tel", "sms", "javascript", "data"):
        return "skip", None
    path = unquote(u.path)
    if path == "" and u.fragment: return "skip", None
    base = DIST if path.startswith("/") else page_dir
    full = os.path.normpath(os.path.join(base, path.lstrip("/"))) if path.startswith("/") else os.path.normpath(os.path.join(base, path))
    return "local", full


def exists(full):
    return os.path.isfile(full) or os.path.isfile(os.path.join(full, "index.html"))


def main():
    for f in REQUIRED:
        if not os.path.isfile(os.path.join(DIST, f)): err(f"missing required file: {f}")
    seen_pages = {}
    for lang in ("en", "fr"):
        for p in PAGES:
            fp = os.path.join(DIST, lang, p, "index.html")
            if not os.path.isfile(fp): err(f"missing page: {lang}/{p}"); continue
            seen_pages[(lang, p)] = fp
    for (lang, p), fp in seen_pages.items():
        html_text = open(fp, encoding="utf-8").read()
        q = P(); q.feed(html_text)
        tag = f"{lang}/{p}"
        if q.lang != lang: err(f"{tag}: html lang is {q.lang!r}")
        if q.h1 != 1: err(f"{tag}: expected one h1, found {q.h1}")
        if not q.title.strip(): err(f"{tag}: empty title")
        if len(q.title) > 70: warn(f"{tag}: title is {len(q.title)} characters")
        d = q.meta.get("description", "")
        if not d: err(f"{tag}: no meta description")
        elif len(d) > 175: warn(f"{tag}: description is {len(d)} characters")
        want = f"https://kazihealthtechnologies.com/{lang}/" + (p + "/" if p else "")
        if os.environ.get("KAZI_ENV", "production") == "production" and q.canonical != want: err(f"{tag}: canonical {q.canonical!r} != {want!r}")
        if set(q.hreflang) != {"en", "fr", "x-default"}: err(f"{tag}: hreflang set is {sorted(q.hreflang)}")
        if not q.meta.get("og:og:image") and not q.meta.get("og:image"): warn(f"{tag}: no og:image")
        dup = {i for i in q.ids if q.ids.count(i) > 1}
        if dup: err(f"{tag}: duplicate ids {sorted(dup)}")
        if q.imgs_bad: err(f"{tag}: {q.imgs_bad} image/svg without a text alternative or aria-hidden")
        for (iid, t, al, wrapped, honey) in q.inputs:
            if honey: continue
            if not (iid in q.labels_for or al or wrapped): err(f"{tag}: input {iid!r} ({t}) has no label")
        pdir = os.path.dirname(fp)
        for ref in q.links + q.assets:
            kind, val = resolve(pdir, ref)
            if kind == "local" and not exists(val): err(f"{tag}: broken link or asset {ref!r}")
            if kind == "external" and val not in OWN_HOSTS and not val.endswith(("findahelpline.com", "befrienders.org", "iasp.info", "988lifeline.org", "samhsa.gov", "sante.fr", "lifeline.org.au", "healthpoint.co.nz", "iitk.ac.in", "samaritans.org", "itu.int")):
                warn(f"{tag}: external host not in the allow list: {val}")
        for m in re.findall(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", html_text):
            if m.lower() not in ALLOWED_EMAILS and not m.startswith("name@") and not m.endswith(("@example.com", "@exemple.com")): err(f"{tag}: unexpected email {m}")
        text = " ".join(q.text)
        for pat in BANNED:
            if re.search(pat, text, re.I): err(f"{tag}: location claim matches {pat!r}")
        for lg, other in (("en", "fr"), ("fr", "en")):
            if lg == lang and (other, p) not in seen_pages: err(f"{tag}: no {other} counterpart")
        if len(html_text) > 120_000: warn(f"{tag}: html is {len(html_text)//1024} KB")
    # data and policy files
    try:
        sm = open(os.path.join(DIST, "sitemap.xml"), encoding="utf-8").read()
        expected_urls = 2 * len(PAGES)  # PAGES includes the three published articles
        if os.environ.get("KAZI_ENV", "production") == "production" and sm.count("<url>") != expected_urls: err(f"sitemap has {sm.count('<url>')} urls, expected {expected_urls}")
    except FileNotFoundError: pass
    hdr = open(os.path.join(DIST, "_headers"), encoding="utf-8").read() if os.path.isfile(os.path.join(DIST, "_headers")) else ""
    for h in ("Content-Security-Policy", "Strict-Transport-Security", "X-Content-Type-Options", "Referrer-Policy", "Permissions-Policy"):
        if h not in hdr: err(f"_headers is missing {h}")
    ed = open(os.path.join(DIST, "assets/js/emergency-data.js"), encoding="utf-8").read()
    data = json.loads(ed[ed.index("=") + 1: ed.rindex(";")])
    try:
        reviewed = datetime.date.fromisoformat(data["updated"])
        age = (datetime.date.today() - reviewed).days
        if age < 0: warn(f"emergency data review date is in the future: {reviewed.isoformat()}")
        elif age > 90: warn(f"emergency data was last reviewed {age} days ago; review primary local sources before release")
    except (KeyError, ValueError): err("emergency data has no valid review date")
    if len(data["countries"]) < 230: err(f"emergency data has only {len(data['countries'])} countries")
    for iso, rec in data["countries"].items():
        if not any(k in rec for k in "gpaf"): err(f"emergency data: {iso} has no number")
        for c in rec.get("c", []):
            if c.get("ok") and not c.get("src"): err(f"emergency data: {iso} confirmed crisis line without a source")
    for f in os.listdir(os.path.join(DIST, "assets", "img")):
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*-\d+x\d+\.(png|svg)", f): err(f"image name breaks the naming standard: {f}")
    print(f"checked {len(seen_pages)} pages, {len(data['countries'])} countries")
    for w in warns: print("WARN ", w)
    for e in errors: print("ERROR", e)
    print(f"{len(errors)} errors, {len(warns)} warnings")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
