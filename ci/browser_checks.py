#!/usr/bin/env python3
"""Browser checks for the built site. Needs Python Playwright with Chromium (the Jenkins agent image has both).

Loads every page at desktop and phone width, in Night and Day, and fails on console errors, failed requests, horizontal
scrolling or a missing h1. Then exercises the emergency finder, tabs, theme toggle, language link, mood check-in, breathing guide,
blog filter, FAQ and form validation.

Usage: python3 ci/browser_checks.py [dist-dir]      Env SHOT_DIR=<dir> also saves screenshots.
"""
import os, sys, threading, functools, http.server, socketserver, json, re
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "dist")
SHOTS = os.environ.get("SHOT_DIR")
PAGES = ["", "about", "careers", "mindcare-connect", "blog", "help", "emergency", "sign-in", "create-account", "demo", "privacy", "terms", "cookies", "accessibility",
         "blog/why-remote-first", "blog/introducing-mindcare-connect", "blog/how-the-emergency-finder-works"]
errors = []


def err(m): errors.append(m); print("ERROR", m)


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()


def serve():
    socketserver.TCPServer.allow_reuse_address = True
    h = functools.partial(Quiet, directory=DIST)
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, srv.server_address[1]


def watch(page, tag):
    page.on("console", lambda m: err(f"{tag}: console {m.type}: {m.text}") if m.type in ("error",) else None)
    page.on("pageerror", lambda e: err(f"{tag}: page error: {e}"))
    page.on("requestfailed", lambda r: err(f"{tag}: request failed {r.url}") if "favicon" not in r.url else None)
    page.on("response", lambda r: err(f"{tag}: HTTP {r.status} {r.url}") if r.status >= 400 and "favicon" not in r.url else None)


def main():
    srv, port = serve()
    base = f"http://127.0.0.1:{port}"
    if SHOTS: os.makedirs(SHOTS, exist_ok=True)
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        # ---- every page, both widths, both themes, both languages
        for lang in ("en", "fr"):
            for p in PAGES:
                for (w, h, label) in ((1280, 900, "desktop"), (360, 780, "phone")):
                    for theme in ("dark", "light"):
                        if theme == "light" and label == "phone" and p not in ("", "emergency"): continue
                        ctx = b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
                        ctx.add_init_script(f"try{{localStorage.setItem('kazi-theme','{theme}')}}catch(e){{}}")
                        pg = ctx.new_page(); tag = f"{lang}/{p} {label} {theme}"
                        watch(pg, tag)
                        pg.goto(f"{base}/{lang}/{p}/" if p else f"{base}/{lang}/", wait_until="load")
                        pg.wait_for_timeout(150)
                        if pg.locator("h1").count() != 1: err(f"{tag}: h1 count {pg.locator('h1').count()}")
                        if pg.evaluate("document.documentElement.getAttribute('data-theme')") != theme: err(f"{tag}: theme not applied")
                        over = pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
                        if over > 1: err(f"{tag}: horizontal overflow {over}px")
                        small = pg.evaluate("""() => [...document.querySelectorAll('a,button,input:not([type=hidden]),select,textarea,summary')]
                            .filter(e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
                              return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && e.closest('[hidden]') === null && !e.closest('.sr') && !e.classList.contains('skip')
                                && (r.height < 24 || r.width < 24) && !(e.tagName === 'A' && e.closest('p,li,.meta,.crumbs,td,span.small'))}).map(e => e.outerHTML.slice(0, 80))""")
                        if small: err(f"{tag}: targets under 24px {small[:3]}")
                        if SHOTS and (theme == "dark" or p in ("", "emergency")):
                            pg.screenshot(path=os.path.join(SHOTS, f"{lang}-{(p or 'home').replace('/', '_')}-{label}-{theme}.png"), full_page=(label == "desktop" and p in ("", "emergency")))
                        ctx.close()
        # ---- behaviour
        ctx = b.new_context(viewport={"width": 1280, "height": 900}, reduced_motion="reduce")
        pg = ctx.new_page(); watch(pg, "behaviour")
        pg.goto(f"{base}/en/", wait_until="load")
        # theme toggle
        pg.click("#theme-toggle");
        if pg.evaluate("document.documentElement.dataset.theme") != "light": err("theme toggle did not switch to Day")
        pg.reload();
        if pg.evaluate("document.documentElement.dataset.theme") != "light": err("theme choice was not remembered")
        pg.click("#theme-toggle")
        # language link keeps the page
        pg.goto(f"{base}/en/about/"); pg.click("a[data-lang=fr]"); pg.wait_for_load_state()
        if "/fr/about/" not in pg.url: err(f"language link went to {pg.url}")
        # tabs: arrow key moves and selects
        pg.goto(f"{base}/en/"); t0 = pg.locator('[role=tab]').first; t0.focus(); pg.keyboard.press("ArrowRight")
        if pg.locator('[role=tab][aria-selected=true]').first.inner_text().strip() == t0.inner_text().strip(): err("tabs: arrow key did not move selection")
        # mood check-in
        pg.locator('label.mood', has_text="Low").first.click()
        txt = pg.locator("#checkin-reply").inner_text()
        if "find someone" not in txt.lower() and "talk" not in txt.lower(): err(f"mood reply missing: {txt[:60]!r}")
        pg.locator('label.mood', has_text="Overwhelmed").first.click()
        if "emergency" not in pg.locator("#checkin-reply a").get_attribute("href"): err("overwhelmed reply does not link to emergency finder")
        # breathing guide starts paused
        if pg.locator("[data-breath]").get_attribute("data-phase") != "idle": err("breathing guide not idle on load")
        pg.locator("[data-breath] button").click(); pg.wait_for_timeout(300)
        if pg.locator("[data-breath]").get_attribute("data-phase") != "in": err("breathing guide did not start")
        pg.locator("[data-breath] button").click()
        # blog filter
        pg.goto(f"{base}/en/blog/"); pg.click('[data-filter=safety]'); pg.wait_for_timeout(100)
        vis = pg.locator("article.article-card:visible").count()
        if vis != 1: err(f"blog filter showed {vis} articles for Safety")
        pg.fill("#blog-search", "zzzzzz");
        if not pg.locator("[data-empty]").is_visible(): err("blog empty state not shown")
        # FAQ
        pg.goto(f"{base}/en/help/"); pg.locator("details.faq summary").first.click()
        if pg.locator("details.faq[open]").count() != 1: err("faq did not open")
        # form validation
        pg.fill("#c-email", "nope"); pg.click("form[data-form=contact] button[type=submit]")
        if pg.locator(".err").count() < 2: err("contact form did not show errors")
        # ---- emergency finder
        pg.goto(f"{base}/en/emergency/#BR"); pg.wait_for_timeout(200)
        r = pg.locator("#result").inner_text()
        if "190" not in r or "192" not in r or "193" not in r: err("finder: Brazil numbers missing")
        pg.goto(f"{base}/en/emergency/"); pg.fill("#country-search", "france"); pg.locator("#country-list button").first.click()
        r = pg.locator("#result").inner_text()
        if "3114" not in r or "Confirmed" not in r: err("finder: France crisis line missing or not marked Confirmed")
        pg.fill("#country-search", ""); pg.fill("#country-search", "zzzz")
        if pg.locator("#country-list button").count() != 0: err("finder: search should have no matches")
        pg.fill("#country-search", ""); pg.click('[data-region=oceania]')
        n = pg.locator("#country-list button").count()
        if not (15 < n < 40): err(f"finder: Oceania list has {n} entries")
        pg.goto(f"{base}/en/emergency/?need=crisis#US"); pg.wait_for_timeout(200)
        if pg.locator("#result h3").first.inner_text().lower().find("crisis") < 0: err("finder: need=crisis did not put crisis lines first")
        pg.goto(f"{base}/fr/emergency/#CM"); pg.wait_for_timeout(200)
        if "Cameroun" not in pg.locator("#result h2").inner_text(): err("finder: French country name missing")
        n_total = pg.evaluate("Object.keys(window.KAZI_EMERGENCY.countries).length")
        if n_total < 230: err(f"finder: only {n_total} countries")
        # remember is opt-in
        pg.goto(f"{base}/en/emergency/#IN")
        if pg.evaluate("localStorage.getItem('kazi-country')") is not None: err("finder stored a country without consent")
        pg.check("#remember")
        if pg.evaluate("localStorage.getItem('kazi-country')") != "IN": err("finder did not store the country after opt-in")
        # offline: service worker caches the finder
        pg.goto(f"{base}/en/emergency/"); pg.wait_for_timeout(1500)
        ctx.set_offline(True)
        try:
            pg.goto(f"{base}/en/emergency/#FR", wait_until="load"); pg.wait_for_timeout(300)
            if "112" not in pg.locator("#result").inner_text(): err("offline: finder did not load from cache")
        except Exception as ex:
            err(f"offline: {ex}")
        ctx.set_offline(False)
        ctx.close(); b.close()
    srv.shutdown()
    print(f"{len(errors)} errors")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
