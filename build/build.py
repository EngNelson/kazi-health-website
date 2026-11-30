"""Builds the Kazi Health static website into ../dist.

Usage:  python3 build/build.py
Env:    KAZI_ENV       production (default) | staging | dev   (non-production adds noindex and a blocking robots.txt)
        SITE_URL       canonical origin, e.g. https://dev.kazihealthtechnologies.com
        FORM_ENDPOINT  URL that receives form posts as JSON (empty = open the visitor's email app)
        AUTH_URL       sign-in URL for MindCare Connect (empty = show the early-access notice)
        CMS_API_ENDPOINT  HTTPS base URL for the private blog editor API (empty = editor disabled)
        BUILD_VERSION  stamp for cache busting and version.json (Jenkins passes the build number and git SHA)
        GIT_SHA        optional commit id written to version.json
Only the Python standard library is needed.
"""
import os, sys, json, shutil, datetime, hashlib
from urllib.parse import urlsplit
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import core
from core import ctx, OUT, S, B, SITE, ENV, EMAIL, ALT_DOMAIN, VERSION, PAGES, PRIMARY
import emergency_data, pages1, pages2, pages3
from articles import ARTICLES

UPDATED = emergency_data.CHECKED
ALL_PATHS = [p for p in PAGES.values()]


def w(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    form_endpoint = os.environ.get("FORM_ENDPOINT", "").strip()
    form_processor = os.environ.get("FORM_PROCESSOR_NAME", "").strip()
    form_location = os.environ.get("FORM_PROCESSING_LOCATION", "").strip()
    form_retention = os.environ.get("FORM_RETENTION_PERIOD", "").strip()
    cms_endpoint = os.environ.get("CMS_API_ENDPOINT", "").strip().rstrip("/")
    if form_endpoint and not all((form_processor, form_location, form_retention)):
        raise SystemExit("FORM_ENDPOINT requires FORM_PROCESSOR_NAME, FORM_PROCESSING_LOCATION, and FORM_RETENTION_PERIOD so the privacy notice can disclose the service")
    form_origin = ""
    if form_endpoint:
        parsed_endpoint = urlsplit(form_endpoint)
        local_dev_http = (ENV == "dev" and parsed_endpoint.scheme == "http"
                          and parsed_endpoint.hostname in ("127.0.0.1", "localhost", "::1"))
        if (parsed_endpoint.scheme != "https" and not local_dev_http) or not parsed_endpoint.hostname or parsed_endpoint.username or parsed_endpoint.password:
            raise SystemExit("FORM_ENDPOINT must use HTTPS; HTTP is allowed only for localhost in KAZI_ENV=dev")
        try:
            port = ":" + str(parsed_endpoint.port) if parsed_endpoint.port else ""
        except ValueError:
            raise SystemExit("FORM_ENDPOINT contains an invalid port")
        form_origin = parsed_endpoint.scheme + "://" + parsed_endpoint.hostname + port
    cms_origin = ""
    if cms_endpoint:
        parsed_cms = urlsplit(cms_endpoint)
        if parsed_cms.scheme != "https" or not parsed_cms.hostname or parsed_cms.username or parsed_cms.password or parsed_cms.query or parsed_cms.fragment or parsed_cms.path != "/cms":
            raise SystemExit("CMS_API_ENDPOINT must be an HTTPS URL ending in /cms")
        cms_origin = "https://" + parsed_cms.hostname + ((":" + str(parsed_cms.port)) if parsed_cms.port else "")
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT, exist_ok=True)
    data = emergency_data.build()
    n = len(data)

    # ---- assets
    shutil.copytree(os.path.join(B, "src", "fonts"), os.path.join(OUT, "assets", "fonts"))
    shutil.copytree(os.path.join(B, "src", "img"), os.path.join(OUT, "assets", "img"))
    shutil.copytree(os.path.join(B, "src", "admin"), os.path.join(OUT, "admin"))
    for src, dst in (("site.css", "css/site.css"), ("site.js", "js/site.js"), ("emergency.js", "js/emergency.js")):
        os.makedirs(os.path.dirname(os.path.join(OUT, "assets", dst)), exist_ok=True)
        shutil.copy(os.path.join(B, "src", src), os.path.join(OUT, "assets", dst))
    w("assets/js/theme-init.js", '(function(){try{var t=localStorage.getItem("kazi-theme");document.documentElement.setAttribute("data-theme",t==="light"?"light":"dark");}catch(e){document.documentElement.setAttribute("data-theme","dark");}})();\n')
    w("assets/js/config.js", "window.KAZI_CONFIG=" + json.dumps({
        "contactEmail": EMAIL, "formEndpoint": form_endpoint, "cmsEndpoint": cms_endpoint,
        "authUrl": os.environ.get("AUTH_URL", ""), "env": ENV}) + ";\n")
    w("assets/js/emergency-data.js", "window.KAZI_EMERGENCY=" + json.dumps({
        "updated": UPDATED,
        "reference": {"title": emergency_data.REFERENCE_TITLE, "url": emergency_data.REFERENCE_URL},
        "ituReference": {"title": emergency_data.ITU_REFERENCE_TITLE, "url": emergency_data.ITU_REFERENCE_URL},
        "countries": data
    }, ensure_ascii=False, separators=(",", ":")) + ";\n")
    w("assets/js/lang-redirect.js", '(function(){var l=(navigator.language||"en").slice(0,2).toLowerCase()==="fr"?"fr":"en";try{var s=localStorage.getItem("kazi-lang");if(s==="en"||s==="fr")l=s;}catch(e){}location.replace("./"+l+"/");})();\n')
    shutil.copy(os.path.join(S, "logo", "favicon.svg"), os.path.join(OUT, "favicon.svg"))
    # logo kit for press and partners
    kit = os.path.join(OUT, "assets", "brand")
    os.makedirs(kit, exist_ok=True)
    for f in sorted(os.listdir(os.path.join(S, "logo"))):
        if f.endswith(".svg") and f.startswith("kazi-health-"):
            shutil.copy(os.path.join(S, "logo", f), os.path.join(kit, f))

    # ---- pages
    for lang in ("en", "fr"):
        ctx.lang = lang
        pages1.home(n); pages1.about(); pages1.careers(); pages1.mindcare()
        pages2.blog()
        for a in ARTICLES:
            pages2.article(a)
        pages2.help_page(); pages2.emergency(n, emergency_data.CHECKED); pages2.signin(); pages2.create(); pages2.demo()
        pages3.privacy(); pages3.terms(); pages3.cookies(); pages3.accessibility()

    # ---- root files
    noindex = '<meta name="robots" content="noindex,nofollow">' if ENV != "production" else ""
    w("index.html", f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Kazi Health | Technology for Better Health</title><link rel="canonical" href="{SITE}/en/">
<link rel="alternate" hreflang="en" href="{SITE}/en/"><link rel="alternate" hreflang="fr" href="{SITE}/fr/"><link rel="alternate" hreflang="x-default" href="{SITE}/en/">
{noindex}<script src="assets/js/lang-redirect.js"></script><noscript><meta http-equiv="refresh" content="0;url=en/"></noscript></head>
<body style="font-family:system-ui,sans-serif;background:#0B1620;color:#E6EEF2;padding:2rem"><p><a style="color:#5EEAD4" href="en/">English</a> · <a style="color:#5EEAD4" href="fr/">Français</a></p></body></html>
''')
    w("404.html", f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>Page not found | Page introuvable | Kazi Health</title><script src="/assets/js/theme-init.js"></script><link rel="stylesheet" href="/assets/css/site.css"></head>
<body><main id="main"><section class="page-hero"><div class="wrap">
<h1>Page not found</h1><p class="lead">We could not find that page. It may have moved.</p>
<p><a class="btn" href="/en/">Go to the home page</a> <a class="btn warn" href="/en/emergency/">Emergency numbers</a></p>
<h2>Page introuvable</h2><p class="lead">Nous n’avons pas trouvé cette page. Elle a peut-être été déplacée.</p>
<p><a class="btn" href="/fr/">Aller à l’accueil</a> <a class="btn warn" href="/fr/emergency/">Numéros d’urgence</a></p>
</div></section></main></body></html>
''')
    w("site.webmanifest", json.dumps({
        "name": "Kazi Health", "short_name": "Kazi Health", "description": "Technology for Better Health",
        "start_url": "/en/", "scope": "/", "display": "browser", "background_color": "#0B1620", "theme_color": "#0B1620",
        "icons": [{"src": "/assets/img/icon-192x192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/assets/img/icon-512x512.png", "sizes": "512x512", "type": "image/png"},
                  {"src": "/assets/img/icon-maskable-512x512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"}]}, indent=2) + "\n")
    if ENV == "production":
        w("robots.txt", f"User-agent: *\nAllow: /\nDisallow: /admin/\n\nSitemap: {SITE}/sitemap.xml\n")
        urls = []
        for p in ALL_PATHS + ["blog/" + a["slug"] for a in ARTICLES]:
            loc = lambda l: f"{SITE}/{l}/" + (p + "/" if p else "")
            for l in ("en", "fr"):
                urls.append(f'<url><loc>{loc(l)}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod>'
                            f'<xhtml:link rel="alternate" hreflang="en" href="{loc("en")}"/><xhtml:link rel="alternate" hreflang="fr" href="{loc("fr")}"/>'
                            f'<xhtml:link rel="alternate" hreflang="x-default" href="{loc("en")}"/></url>')
        w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(urls) + "\n</urlset>\n")
    else:
        w("robots.txt", "User-agent: *\nDisallow: /\n")
    exp = (datetime.date.today() + datetime.timedelta(days=365)).isoformat()
    w(".well-known/security.txt", f"Contact: mailto:{EMAIL}\nExpires: {exp}T00:00:00.000Z\nPreferred-Languages: en, fr\nCanonical: {SITE}/.well-known/security.txt\n")
    w("version.json", json.dumps({"name": "kazi-health-website", "env": ENV, "version": VERSION, "commit": os.environ.get("GIT_SHA", ""),
                                  "built": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "site": SITE}, indent=2) + "\n")

    form_connect = " " + form_origin if form_origin else ""
    cms_connect = " " + cms_origin if cms_origin and cms_origin != form_origin else ""
    csp = ("default-src 'self'; script-src 'self'; style-src 'self'; style-src-attr 'unsafe-inline'; img-src 'self' data:; font-src 'self'; "
           "connect-src 'self' https://api.kazihealthtechnologies.com" + form_connect + cms_connect + "; manifest-src 'self'; worker-src 'self'; base-uri 'self'; form-action 'self'; "
           "frame-ancestors 'none'; object-src 'none'")
    robots_hdr = "  X-Robots-Tag: noindex, nofollow\n" if ENV != "production" else ""
    w("_headers", f"""/*
  Content-Security-Policy: {csp}
  Strict-Transport-Security: max-age=31536000; includeSubDomains
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
  Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), interest-cohort=()
  Cross-Origin-Opener-Policy: same-origin
{robots_hdr}/assets/*
  Cache-Control: public, max-age=31536000, immutable
/sw.js
  Cache-Control: no-cache
/version.json
  Cache-Control: no-store
/en/*
  Cache-Control: public, max-age=0, must-revalidate
/fr/*
  Cache-Control: public, max-age=0, must-revalidate
""")
    w("_redirects", "/en /en/ 301\n/fr /fr/ 301\n/emergency /en/emergency/ 302\n/urgence /fr/emergency/ 302\n/contact /en/help/#contact 302\n/index.html / 301\n")

    # ---- service worker: precache the emergency finder in both languages plus its assets
    core_list = ["/en/emergency/", "/fr/emergency/", "/en/", "/fr/", "/assets/css/site.css", "/assets/js/site.js", "/assets/js/config.js",
                 "/assets/js/theme-init.js", "/assets/js/emergency.js", "/assets/js/emergency-data.js", "/assets/fonts/inter-400.woff",
                 "/assets/fonts/inter-500.woff", "/assets/fonts/inter-600.woff", "/assets/fonts/poppins-500.woff", "/assets/fonts/poppins-700.woff", "/favicon.svg"]
    h = hashlib.sha1(open(os.path.join(OUT, "assets/js/emergency-data.js"), "rb").read() + VERSION.encode()).hexdigest()[:8]
    w("sw.js", f'''var CACHE="kazi-{h}";
var CORE={json.dumps(core_list)};
self.addEventListener("install",function(e){{e.waitUntil(caches.open(CACHE).then(function(c){{return c.addAll(CORE);}}).then(function(){{return self.skipWaiting();}}));}});
self.addEventListener("activate",function(e){{e.waitUntil(caches.keys().then(function(k){{return Promise.all(k.filter(function(x){{return x!==CACHE;}}).map(function(x){{return caches.delete(x);}}));}}).then(function(){{return self.clients.claim();}}));}});
self.addEventListener("fetch",function(e){{
  var r=e.request; if(r.method!=="GET"||new URL(r.url).origin!==self.location.origin)return;
  e.respondWith(fetch(r).then(function(res){{if(res&&res.ok){{var cp=res.clone();caches.open(CACHE).then(function(c){{c.put(r,cp);}});}}return res;}}).catch(function(){{
    return caches.match(r).then(function(m){{return m||caches.match("/en/emergency/");}});
  }}));
}});
''')
    total = sum(len(fs) for _, _, fs in os.walk(OUT))
    print(f"built {total} files, {n} countries, env={ENV}, site={SITE}, version={VERSION}")


if __name__ == "__main__":
    main()
