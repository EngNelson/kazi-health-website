"""Shared helpers: language context, links, logo, page shell."""
import os, re, json, html, hashlib
from urllib.parse import urlsplit

B = os.path.dirname(os.path.abspath(__file__))
S = os.path.dirname(B)
OUT = os.path.join(S, "dist")
SITE = os.environ.get("SITE_URL", "https://kazihealthtechnologies.com").rstrip("/")
ENV = os.environ.get("KAZI_ENV", "production")        # production | staging | dev
PRIMARY = "kazihealthtechnologies.com"
ALT_DOMAIN = "kazihealth.org"
EMAIL = os.environ.get("CONTACT_EMAIL", "contact@kazihealth.org").strip()
if not re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}", EMAIL):
    raise SystemExit("CONTACT_EMAIL must be a valid email address")
VERSION = os.environ.get("BUILD_VERSION", "2026-10-24")
COMPANY = "Kazi Health Technologies, Inc."
import images  # noqa: E402


class Ctx:
    lang = "en"
    path = ""


ctx = Ctx()


def _(en, fr):
    return en if ctx.lang == "en" else fr


PAGES = {
    "home": "", "about": "about", "mc": "mindcare-connect", "blog": "blog", "help": "help",
    "emergency": "emergency", "signin": "sign-in", "create": "create-account", "demo": "demo",
    "privacy": "privacy", "terms": "terms", "cookies": "cookies", "access": "accessibility", "careers": "careers",
}


def depth():
    return 1 + len([s for s in ctx.path.split("/") if s])


def rootp():
    return "../" * depth()


def href(key, lang=None, frag=""):
    lang = lang or ctx.lang
    p = PAGES.get(key, key)
    return rootp() + (f"{lang}/" if p == "" else f"{lang}/{p}/") + frag


def canon(path, lang):
    return f"{SITE}/{lang}/" + (path + "/" if path else "")


def e(s):
    return html.escape(s, quote=True)


# ---------- logo ----------
def _logo_parts():
    svg = open(os.path.join(S, "logo", "kazi-health-horizontal-light.svg"), encoding="utf-8").read()
    plus = re.search(r'id="Plus" d="([^"]+)"', svg).group(1)
    k = re.search(r'id="K" d="([^"]+)"', svg).group(1)
    word = re.search(r'id="Wordmark" d="([^"]+)"', svg).group(1)
    vb = re.search(r'viewBox="0 0 (\d+) (\d+)"', svg)
    return plus, k, word, int(vb.group(1)), int(vb.group(2))


PLUS, K, WORD, VW, VH = _logo_parts()
LOGO_SVG = (f'<svg viewBox="32 32 {VW - 64} {VH - 64}" role="img" aria-label="Kazi Health">'
            f'<g transform="translate(32 32)"><path class="lp" d="{PLUS}"/><path class="lk" d="{K}"/></g>'
            f'<path class="lw" d="{WORD}"/></svg>')
ORB_SVG = f'<svg viewBox="0 0 132 96" aria-hidden="true"><path class="lp" d="{PLUS}"/><path class="lk" d="{K}"/></svg>'


# ---------- components ----------
def figure(name, caption=None, cover=False):
    cap = f"<figcaption>{e(caption)}</figcaption>" if caption else ""
    return f'<figure class="il-frame">{images.inline(name, ctx.lang, cover=cover)}{cap}</figure>'


def field(id, label, type="text", required=False, hint="", ac="", name=None):
    req = " required" if required else ""
    mark = _(" (required)", " (obligatoire)") if required else _(" (optional)", " (facultatif)")
    acx = f' autocomplete="{ac}"' if ac else ""
    h = f'<div class="field"><label for="{id}">{e(label)}<span class="muted opt">{mark}</span></label>'
    h += f'<input type="{type}" id="{id}" name="{name or id}"{req}{acx}>'
    if hint:
        h += f'<p class="hint-text">{e(hint)}</p>'
    return h + "</div>"


def honeypot():
    return '<div class="sr" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>'


def consent(text):
    # Python salts hash() per process. Use a stable id so separate builds produce
    # identical markup and the label always points at its checkbox.
    consent_id = hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]
    return (f'<div class="field check"><input type="checkbox" id="consent-{consent_id}" name="consent" required>'
            f'<label for="consent-{consent_id}" class="plain">{text}</label></div>')


# Keep these as inline SVGs: no icon font, remote asset, or third-party script.
SOCIALS = {
    "facebook": ('Facebook', '<path d="M13.5 21v-8h2.7l.4-3.1h-3.1v-2c0-.9.3-1.5 1.6-1.5h1.7V3.6c-.3 0-1.3-.1-2.5-.1-2.5 0-4.2 1.5-4.2 4.3v2.1H7.3V13h2.8v8h3.4Z"/>', ("facebook.com",)),
    "x": ('X', '<path d="M18.9 3H22l-6.8 7.8L23.2 21h-6.3L12 14.8 6.5 21H3.4l7.3-8.4L2.8 3h6.5l4.5 5.9L18.9 3Zm-1.1 16h1.7L8.3 4.9H6.5L17.8 19Z"/>', ("x.com", "twitter.com")),
    "linkedin": ('LinkedIn', '<path d="M5.2 7.3A2.1 2.1 0 1 0 5.2 3a2.1 2.1 0 0 0 0 4.3ZM3.4 9h3.6v12H3.4V9Zm5.8 0h3.5v1.6h.1A3.8 3.8 0 0 1 16.2 8c3.7 0 4.4 2.4 4.4 5.5V21H17v-6.7c0-1.6 0-3.6-2.2-3.6s-2.5 1.7-2.5 3.5V21H9.2V9Z"/>', ("linkedin.com",)),
    "instagram": ('Instagram', '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle class="social-dot" cx="17.5" cy="6.5" r=".8"/>', ("instagram.com",)),
    "youtube": ('YouTube', '<path d="M23 7.1a3 3 0 0 0-2.1-2.1C19 4.5 12 4.5 12 4.5s-7 0-8.9.5A3 3 0 0 0 1 7.1 31 31 0 0 0 .5 12 31 31 0 0 0 1 16.9a3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.9 31 31 0 0 0-.5-4.9ZM9.8 15.3V8.7l5.8 3.3-5.8 3.3Z"/>', ("youtube.com", "youtu.be")),
    "tiktok": ('TikTok', '<path d="M19.6 7.3a6.2 6.2 0 0 1-3.8-1.3v8.2a6.1 6.1 0 1 1-5.3-6.1v3.2a2.9 2.9 0 1 0 2.1 2.8V3h3.2c.2 2 1.7 3.6 3.8 3.9v.4Z"/>', ("tiktok.com",)),
}


def social_links():
    links = []
    for key, (label, icon, hosts) in SOCIALS.items():
        url = os.environ.get("SOCIAL_" + key.upper() + "_URL", "").strip()
        try:
            parsed = urlsplit(url)
            host = (parsed.hostname or "").lower()
            valid = (parsed.scheme == "https" and any(host == h or host.endswith("." + h) for h in hosts)
                     and not parsed.username and not parsed.password and parsed.port is None
                     and parsed.path not in ("", "/"))
        except ValueError:
            valid = False
        svg = f'<svg class="social-icon social-{key}" viewBox="0 0 24 24" aria-hidden="true" focusable="false">{icon}</svg>'
        if valid:
            links.append(f'<a class="social-link" href="{e(url)}" rel="noopener noreferrer" aria-label="{e(label)}" title="{e(label)}">{svg}</a>')
    if not links:
        return ""
    return f'<nav class="social-block" aria-label="{_("Follow Kazi Health", "Suivez Kazi Health")}"><h2>{_("Follow us", "Suivez-nous")}</h2><ul class="social-links">{"".join(f"<li>{link}</li>" for link in links)}</ul></nav>'
def newsletter(idp="nl"):
    return f'''<form class="newsletter-form" data-form="newsletter" data-subject="Newsletter signup">
  <div class="inline-form"><div class="field newsletter-field"><label for="{idp}-email">{_("Email address", "Adresse e-mail")}<span class="muted opt">{_(" (required)", " (obligatoire)")}</span></label>
  <input type="email" id="{idp}-email" name="email" required autocomplete="email">
  </div>
  <button class="btn" type="submit">{_("Subscribe", "S’abonner")}</button></div>
  {honeypot()}
  {consent(_("I agree to occasional Kazi Health emails. I can unsubscribe anytime.", "J’accepte de recevoir les e-mails occasionnels de Kazi Health. Je peux me désabonner à tout moment."))}
</form>
<p class="form-done" data-done hidden role="status"></p>'''


def breadcrumbs(items):
    lis = "".join(f'<li><a href="{u}">{e(t)}</a></li>' if u else f'<li aria-current="page">{e(t)}</li>' for t, u in items)
    return f'<nav class="crumbs wrap" aria-label="{_("Breadcrumb", "Fil d’Ariane")}"><ol>{lis}</ol></nav>'


# ---------- page shell ----------
def render(key, title, desc, body, scripts=(), jsonld=None, og_type="website", path=None):
    path = ctx.path if path is None else path
    lang = ctx.lang
    other = "fr" if lang == "en" else "en"
    r = rootp()
    full_title = title if title.startswith("Kazi Health") else f"{title} | Kazi Health"
    url = canon(path, lang)

    def nav_item(k, label):
        cur = ' aria-current="page"' if PAGES[k] == path else ""
        return f'<a href="{href(k)}"{cur}>{label}</a>'

    nav = (nav_item("about", _("About", "À propos")) + nav_item("mc", "MindCare Connect") + nav_item("blog", "Blog") +
           nav_item("help", _("Help", "Aide")) + nav_item("emergency", _("Emergency numbers", "Urgences")) +
           f'<a class="only-sm" href="{href("signin")}">{_("Sign in", "Se connecter")}</a>'
           f'<a class="only-sm" href="{href("demo")}">{_("Request a demo", "Demander une démo")}</a>')
    alt_href = rootp() + f"{other}/" + (path + "/" if path else "")
    alt_label = "Français" if other == "fr" else "English"
    noindex = '<meta name="robots" content="noindex,nofollow">\n' if ENV != "production" else ""
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    og_img = f"{SITE}/assets/img/og-kazi-health-1200x630.png"
    page = f'''<!doctype html>
<html lang="{lang}" data-theme="dark">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
{noindex}<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{canon(path, "en")}">
<link rel="alternate" hreflang="fr" href="{canon(path, "fr")}">
<link rel="alternate" hreflang="x-default" href="{canon(path, "en")}">
<meta property="og:site_name" content="Kazi Health">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{e(full_title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Kazi Health logo: a teal plus sign joined to a green K, with the words Technology for Better Health">
<meta property="og:locale" content="{'en_US' if lang == 'en' else 'fr_FR'}">
<meta name="twitter:card" content="summary_large_image">
<meta name="color-scheme" content="dark light">
<meta name="theme-color" content="#0B1620">
<link rel="icon" href="{r}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{r}assets/img/apple-touch-icon-180x180.png">
<link rel="manifest" href="{r}site.webmanifest">
<script src="{r}assets/js/theme-init.js"></script>
<link rel="preload" href="{r}assets/fonts/inter-400.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="{r}assets/css/site.css?v={VERSION}">
{ld}
</head>
<body data-root="{r}">
<a class="skip" href="#main">{_("Skip to content", "Aller au contenu")}</a>
<div class="crisis-bar"><div class="wrap"><span>{_("In danger or in crisis? Find emergency and crisis numbers for your country.", "En danger ou en crise ? Trouvez les numéros d’urgence et d’écoute de votre pays.")}</span>
<a href="{href("emergency")}">{_("Get help now", "Obtenir de l’aide")}</a></div></div>
<header class="site-header"><div class="wrap">
<a class="logo" href="{href("home")}" aria-label="Kazi Health, {_("home", "accueil")}">{LOGO_SVG}</a>
<nav class="nav" id="nav" aria-label="{_("Main", "Principale")}">{nav}</nav>
<div class="actions">
<a class="chip-btn" href="{alt_href}" hreflang="{other}" lang="{other}" data-lang="{other}" aria-label="{alt_label}"><span class="lg-full">{alt_label}</span><span class="lg-abbr" aria-hidden="true">{other.upper()}</span></a>
<button class="chip-btn" id="theme-toggle" type="button" aria-pressed="false" aria-label="{_("Switch to Day theme", "Passer au thème Jour")}"><span class="ic" aria-hidden="true">☀</span></button>
<a class="chip-btn hide-sm" href="{href("signin")}">{_("Sign in", "Connexion")}</a>
<a class="btn small hide-sm" href="{href("demo")}">{_("Request a demo", "Demander une démo")}</a>
<button class="chip-btn menu-btn" id="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
</div></div></header>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="wrap">
<div class="foot-grid">
<div><a class="logo" href="{href("home")}" aria-label="Kazi Health">{LOGO_SVG}</a>
<p style="margin-top:14px;max-width:34ch">{_("Technology for Better Health", "La technologie au service d’une meilleure santé")}</p>
<p><a href="mailto:{EMAIL}">{EMAIL}</a></p>{social_links()}</div>
<div><h2>{_("Company", "Entreprise")}</h2><ul><li><a href="{href("about")}">{_("About", "À propos")}</a></li><li><a href="{href("careers")}">{_("Careers", "Carrières")}</a></li><li><a href="{href("blog")}">Blog</a></li><li><a href="{href("help")}">Contact</a></li></ul></div>
<div><h2>{_("Product", "Produit")}</h2><ul><li><a href="{href("mc")}">MindCare Connect</a></li><li><a href="{href("create")}">{_("Early access", "Accès anticipé")}</a></li><li><a href="{href("demo")}">{_("Request a demo", "Demander une démo")}</a></li></ul></div>
<div><h2>{_("Get help", "Obtenir de l’aide")}</h2><ul><li><a href="{href("emergency")}">{_("Emergency numbers", "Numéros d’urgence")}</a></li><li><a href="{href("help")}">{_("Help and FAQ", "Aide et FAQ")}</a></li></ul></div>
<div><h2>{_("Legal", "Mentions légales")}</h2><ul><li><a href="{href("privacy")}">{_("Privacy", "Confidentialité")}</a></li><li><a href="{href("terms")}">{_("Terms", "Conditions")}</a></li><li><a href="{href("cookies")}">Cookies</a></li><li><a href="{href("access")}">{_("Accessibility", "Accessibilité")}</a></li></ul></div>
</div>
<div class="foot-note"><span class="legal-line">© 2026 {COMPANY} {_("All rights reserved.", "Tous droits réservés.")}</span>
<span class="company-line">{_("Remote-first company", "Entreprise 100 % à distance")} · <a href="https://{PRIMARY}">{PRIMARY}</a> · <a href="https://{ALT_DOMAIN}">{ALT_DOMAIN}</a></span>
<span class="safety-line">{_("Kazi Health is not an emergency service. In immediate danger, call your local emergency number.", "Kazi Health n’est pas un service d’urgence. En cas de danger immédiat, appelez votre numéro d’urgence local.")}</span></div>
</div></footer>
<script src="{r}assets/js/config.js"></script>
{''.join(f'<script src="{r}{s}"></script>' for s in scripts)}
<script src="{r}assets/js/site.js?v={VERSION}"></script>
</body>
</html>
'''
    out = os.path.join(OUT, lang, *(path.split("/") if path else []))
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)


__all__ = [n for n in dir() if not n.startswith("__")]
