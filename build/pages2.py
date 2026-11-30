"""Blog, articles, help, emergency finder, sign in, create account, demo."""
import datetime
from core import *
from articles import ARTICLES, TAGS
from pages1 import article_card, fdate, L2
import images


def blog():
    ctx.path = "blog"
    chips = f'<button type="button" class="fchip" data-filter="all" aria-pressed="true">{_("All", "Tous")}</button>' + "".join(
        f'<button type="button" class="fchip" data-filter="{k}" aria-pressed="false">{L2(v)}</button>' for k, v in TAGS.items())
    cards = "".join(article_card(a) for a in ARTICLES)
    body = f'''
<section class="page-hero"><div class="wrap"><h1>Blog</h1>
<p class="lead">{_("News from Kazi Health: how we work, what we are building and how our tools are made.", "Les nouvelles de Kazi Health : notre façon de travailler, ce que nous construisons et comment nos outils sont conçus.")}</p></div></section>
<section class="section tight"><div class="wrap" data-filter-root>
<div class="filters" role="group" aria-label="{_("Filter by topic", "Filtrer par thème")}">{chips}</div>
<div class="field"><label for="blog-search">{_("Search articles", "Rechercher des articles")}</label><input type="search" id="blog-search" data-search autocomplete="off"></div>
<p class="meta" data-count aria-live="polite"></p>
<div class="articles">{cards}</div>
<div class="empty" data-empty hidden><p>{_("No articles match. Try another word or topic.", "Aucun article ne correspond. Essayez un autre mot ou thème.")}</p></div>
</div></section>
<section class="section alt"><div class="wrap split">
<div><h2>{_("Write for Kazi Health", "Écrire pour Kazi Health")}</h2>
<p>{_("We welcome articles from clinicians, researchers, people with lived experience and health technologists. Send us an outline or a draft.", "Nous accueillons les articles de cliniciens, de chercheurs, de personnes ayant une expérience vécue et de spécialistes des technologies de santé. Envoyez-nous un plan ou un brouillon.")}</p>
<p><a class="btn" href="mailto:{EMAIL}?subject={_("Article%20submission", "Proposition%20d%27article")}">{_("Email your idea", "Envoyer votre idée")}</a></p></div>
<div><h3>{_("Contributor standards", "Règles pour les auteurs")}</h3><ul class="plus-list">
<li>{_("Health claims must cite reliable sources, and clinical content is reviewed by a qualified clinician before it is published.", "Les affirmations de santé doivent citer des sources fiables, et les contenus cliniques sont relus par un clinicien qualifié avant publication.")}</li>
<li>{_("Never share identifying details about patients or other people.", "Ne partagez jamais de détails permettant d’identifier des patients ou d’autres personnes.")}</li>
<li>{_("Write in plain language, in English or French.", "Écrivez dans un langage clair, en français ou en anglais.")}</li>
<li>{_("Disclose any financial interest.", "Déclarez tout intérêt financier.")}</li></ul></div></div></section>'''
    render("blog", "Blog", _("News from Kazi Health: how we work, what we are building and how our tools are made.", "Les nouvelles de Kazi Health : notre façon de travailler, ce que nous construisons et comment nos outils sont conçus."), body)


def article(a):
    ctx.path = "blog/" + a["slug"]
    title = L2(a["title"])
    others = "".join(article_card(x) for x in ARTICLES if x["slug"] != a["slug"])
    body = f'''
{breadcrumbs([(_("Home", "Accueil"), href("home")), ("Blog", href("blog")), (title, None)])}
<section class="section tight"><div class="wrap"><article class="article">
<span class="tag">{L2(TAGS[a["tag"]])}</span>
<h1>{e(title)}</h1>
<p class="meta">{_("By the Kazi Health team", "Par l’équipe Kazi Health")} · <time datetime="{a["date"]}">{fdate(a["date"])}</time> · {a["minutes"]} {_("min read", "min de lecture")}</p>
<div class="cover">{images.inline(a["art"], ctx.lang, cover=True)}</div>
<div class="prose">{a["body"]()}</div>
<div class="note-box"><p>{_("If you or someone else is in immediate danger, call your local emergency number.", "Si vous ou une autre personne êtes en danger immédiat, appelez votre numéro d’urgence local.")} <a href="{href("emergency")}">{_("Find emergency numbers", "Trouver les numéros d’urgence")}</a></p></div>
<div class="tools"><button class="chip-btn" type="button" data-copy-link>{_("Copy link", "Copier le lien")}</button><span class="sr" role="status"></span></div>
</article></div></section>
<section class="section alt"><div class="wrap"><div class="section-head"><h2>{_("More from the blog", "Autres articles")}</h2></div><div class="articles">{others}</div></div></section>'''
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": title, "datePublished": a["date"],
          "inLanguage": ctx.lang, "author": {"@type": "Organization", "name": "Kazi Health"},
          "publisher": {"@type": "Organization", "name": "Kazi Health", "url": SITE}, "mainEntityOfPage": canon(ctx.path, ctx.lang)}
    render("article", title, L2(a["summary"]), body, jsonld=ld, og_type="article")


FAQ = [
    ("about", ("What is Kazi Health?", "Qu’est-ce que Kazi Health ?"),
     ("Kazi Health is a remote-first company building technology for better health. Our first product is MindCare Connect.", "Kazi Health est une entreprise 100 % à distance qui construit une technologie au service d’une meilleure santé. Notre premier produit est MindCare Connect.")),
    ("product", ("Can I use MindCare Connect today?", "Puis-je utiliser MindCare Connect dès maintenant ?"),
     ("Not yet. It is in development and early access is open. Join early access to hear when it opens.", "Pas encore. Il est en développement et l’accès anticipé est ouvert. Rejoignez l’accès anticipé pour savoir quand il ouvrira.")),
    ("safety", ("Is Kazi Health an emergency service?", "Kazi Health est-il un service d’urgence ?"),
     ("No. We cannot send help or answer emergency calls. If you or someone else is in immediate danger, call your local emergency number. Our emergency finder lists numbers by country.", "Non. Nous ne pouvons pas envoyer de secours ni répondre aux appels d’urgence. Si vous ou une autre personne êtes en danger immédiat, appelez votre numéro d’urgence local. Notre moteur de recherche liste les numéros par pays.")),
    ("safety", ("How reliable are the numbers in the emergency finder?", "Quelle est la fiabilité des numéros du moteur d’urgence ?"),
     ("Crisis lines marked Confirmed were checked against the source shown. Other numbers come from a public reference list and should be confirmed locally. If you find a mistake, email us.", "Les lignes d’écoute marquées Confirmé ont été vérifiées auprès de la source indiquée. Les autres numéros proviennent d’une liste de référence publique et doivent être confirmés sur place. Si vous trouvez une erreur, écrivez-nous.")),
    ("privacy", ("Does this site collect my health information?", "Ce site collecte-t-il mes informations de santé ?"),
     ("No. The mood check-in and emergency finder run in your browser and send nothing to us. Forms ask only for contact details and a message; please do not include medical details. Unless a form endpoint is configured, a form opens your email app and you choose whether to send the message. See our privacy policy for details.", "Non. Le point d’humeur et le moteur d’urgence fonctionnent dans votre navigateur et ne nous envoient rien. Les formulaires demandent uniquement vos coordonnées et un message ; merci de ne pas inclure de détails médicaux. Sauf si un point de réception est configuré, un formulaire ouvre votre messagerie et vous choisissez d’envoyer le message. Consultez notre politique de confidentialité pour en savoir plus.")),
    ("privacy", ("Does the site use cookies or tracking?", "Le site utilise-t-il des cookies ou du traçage ?"),
     ("No tracking and no advertising. Your theme, language and, only if you choose, your country are stored on your device.", "Aucun traçage et aucune publicité. Votre thème, votre langue et, uniquement si vous le choisissez, votre pays sont conservés sur votre appareil.")),
    ("about", ("Which languages do you support?", "Quelles langues proposez-vous ?"),
     ("English and French. Use the language link at the top of any page.", "Le français et l’anglais. Utilisez le lien de langue en haut de chaque page.")),
    ("product", ("How can my organisation work with you?", "Comment mon organisation peut-elle travailler avec vous ?"),
     ("Request a demo and tell us about your service. We will get back to you by email.", "Demandez une démo et parlez-nous de votre service. Nous vous répondrons par e-mail.")),
    ("about", ("Where are you based?", "Où êtes-vous basés ?"),
     ("We are a remote-first company and do not work from a single office. The best way to reach us is by email or the contact form.", "Nous sommes une entreprise 100 % à distance et ne travaillons pas depuis un bureau unique. Le meilleur moyen de nous joindre est l’e-mail ou le formulaire de contact.")),
]
FAQ_TOPICS = {"about": ("About", "À propos"), "product": ("Product", "Produit"), "safety": ("Safety", "Sécurité"), "privacy": ("Privacy", "Confidentialité")}


def help_page():
    ctx.path = "help"
    chips = f'<button type="button" class="fchip" data-filter="all" aria-pressed="true">{_("All", "Tous")}</button>' + "".join(
        f'<button type="button" class="fchip" data-filter="{k}" aria-pressed="false">{L2(v)}</button>' for k, v in FAQ_TOPICS.items())
    items = "".join(f'<details class="faq" name="faq" data-item data-tags="{t}"><summary>{e(L2(q))}</summary><div class="ans"><p>{e(L2(a))}</p></div></details>' for t, q, a in FAQ)
    topics = [("general", _("General question", "Question générale")), ("early", _("Early access", "Accès anticipé")),
              ("partner", _("Partnership", "Partenariat")), ("press", _("Press", "Presse")),
              ("privacy", _("Privacy request", "Demande relative aux données")), ("a11y", _("Accessibility feedback", "Retour sur l’accessibilité")),
              ("number", _("Report a wrong emergency number", "Signaler un numéro d’urgence erroné"))]
    opts = "".join(f'<option value="{v}">{e(t)}</option>' for v, t in topics)
    body = f'''
<section class="page-hero"><div class="wrap"><h1>{_("Help and contact", "Aide et contact")}</h1>
<p class="lead">{_("Answers to common questions, and a way to reach us.", "Des réponses aux questions fréquentes, et un moyen de nous joindre.")}</p>
<div class="note-box"><p><strong>{_("Need help right now?", "Besoin d’aide tout de suite ?")}</strong> {_("We cannot answer emergency calls. Find the number to call in your country.", "Nous ne pouvons pas répondre aux appels d’urgence. Trouvez le numéro à appeler dans votre pays.")} <a href="{href("emergency")}">{_("Emergency and crisis numbers", "Numéros d’urgence et d’écoute")}</a></p></div></div></section>

<section class="section tight"><div class="wrap" data-filter-root>
<h2>{_("Frequently asked questions", "Questions fréquentes")}</h2>
<div class="filters" role="group" aria-label="{_("Filter by topic", "Filtrer par thème")}">{chips}</div>
<div class="field"><label for="faq-search">{_("Search questions", "Rechercher une question")}</label><input type="search" id="faq-search" data-search autocomplete="off"></div>
<p class="meta" data-count aria-live="polite"></p>
<div>{items}</div>
<div class="empty" data-empty hidden><p>{_("No questions match. Use the form below and we will help.", "Aucune question ne correspond. Utilisez le formulaire ci-dessous et nous vous aiderons.")}</p></div>
</div></section>

<section class="section alt" id="contact"><div class="wrap split">
<div><h2>{_("Contact us", "Nous contacter")}</h2>
<p>{_("We read every message and reply by email. Please do not include health details or other sensitive personal information.", "Nous lisons chaque message et répondons par e-mail. Merci de ne pas inclure de détails de santé ni d’autres informations personnelles sensibles.")}</p>
<p>{_("Or write directly to", "Ou écrivez directement à")} <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></div>
<div><form data-form="contact" data-subject="Kazi Health website enquiry">
{field("c-name", _("Your name", "Votre nom"), required=True, ac="name", name="name")}
{field("c-email", _("Email address", "Adresse e-mail"), "email", True, ac="email", name="email")}
<div class="field"><label for="c-topic">{_("Topic", "Sujet")}</label><select id="c-topic" name="topic">{opts}</select></div>
<div class="field"><label for="c-msg">{_("Message", "Message")}<span class="muted opt"> {_("(required)", "(obligatoire)")}</span></label><textarea id="c-msg" name="message" required></textarea></div>
{honeypot()}
{consent(_("I agree that Kazi Health may use my details to reply to this message.", "J’accepte que Kazi Health utilise mes coordonnées pour répondre à ce message."))}
<button class="btn" type="submit">{_("Send message", "Envoyer le message")}</button>
</form><p class="form-done" data-done hidden role="status"></p></div></div></section>'''
    ld = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": L2(q), "acceptedAnswer": {"@type": "Answer", "text": L2(a)}} for t, q, a in FAQ]}
    render("help", _("Help and contact", "Aide et contact"),
           _("Answers to common questions about Kazi Health and MindCare Connect, urgent help, and a contact form.",
             "Réponses aux questions fréquentes sur Kazi Health et MindCare Connect, aide urgente et formulaire de contact."), body, jsonld=ld)


def emergency(n_countries, reference_read_date):
    ctx.path = "emergency"
    read = datetime.date.fromisoformat(reference_read_date)
    months_en = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
    months_fr = ("janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre")
    date_en = f"{read.day} {months_en[read.month - 1]} {read.year}"
    date_fr = f"{read.day} {months_fr[read.month - 1]} {read.year}"
    regions = [("all", _("All", "Tous")), ("africa", _("Africa", "Afrique")), ("americas", _("Americas", "Amériques")),
               ("asia", _("Asia", "Asie")), ("europe", "Europe"), ("oceania", _("Oceania", "Océanie"))]
    rb = "".join(f'<button type="button" class="fchip" data-region="{k}" aria-pressed="{"true" if k == "all" else "false"}">{v}</button>' for k, v in regions)
    body = f'''
<section class="page-hero emergency-hero"><div class="wrap"><div class="hero-split"><div class="emergency-intro"><h1>{_("Find emergency and crisis numbers", "Trouvez les numéros d’urgence et d’écoute")}</h1>
<p class="lead">{_("Choose your country to see emergency numbers and crisis support lines. Your choice stays on this device. The finder works offline after your first visit.", "Choisissez un pays pour afficher les numéros d’urgence et les lignes d’écoute disponibles. Votre choix reste sur cet appareil. L’outil fonctionne hors connexion après votre première visite.")}</p>
<div class="note-box"><p><strong>{_("In immediate danger?", "En danger immédiat ?")}</strong> {_("Contact the emergency service for your current location. If you cannot call, ask someone nearby to call. Kazi Health cannot send help.", "Contactez les services d’urgence de l’endroit où vous vous trouvez. Si vous ne pouvez pas appeler, demandez à quelqu’un à proximité de le faire. Kazi Health ne peut pas envoyer de secours.")}</p></div>
<p class="small source-note">{_(f"Emergency numbers come from a public reference list read on {date_en}; not every number has been confirmed by local authorities.", f"Les numéros d’urgence proviennent d’une liste de référence publique consultée le {date_fr} ; ils n’ont pas tous été confirmés par les autorités locales.")} <a href="https://www.itu.int/net/itu-t/inrdb/e129_important_numbers.aspx" rel="noopener noreferrer">{_("Cross-check with the ITU reference database", "Consulter la base de référence de l’UIT")}</a>.</p></div>
<div class="emergency-visual">{figure("finder")}</div></div>
<h2 class="sr">{_("What do you need?", "De quoi avez-vous besoin ?")}</h2>
<div class="triage" role="group" aria-label="{_("What do you need", "De quoi avez-vous besoin")}">
<button type="button" class="danger" data-need="danger" aria-pressed="false"><strong>{_("Someone is in immediate danger", "Quelqu’un est en danger immédiat")}</strong>{_("Show emergency numbers first", "Afficher d’abord les numéros d’urgence")}</button>
<button type="button" data-need="crisis" aria-pressed="false"><strong>{_("I am thinking about suicide or feel unsafe", "Je pense au suicide ou je ne me sens pas en sécurité")}</strong>{_("Show crisis lines first", "Afficher d’abord les lignes de crise")}</button>
<button type="button" data-need="talk" aria-pressed="false"><strong>{_("I need to talk to someone", "J’ai besoin de parler à quelqu’un")}</strong>{_("Show support lines first", "Afficher d’abord les lignes d’écoute")}</button>
</div></div></section>

<section class="section tight"><div class="wrap finder">
<div>
<label for="country-search">{_("Search for a country", "Rechercher un pays")}</label>
<input type="search" id="country-search" autocomplete="off">
<div class="regionbar" role="group" aria-label="{_("Region", "Région")}">{rb}</div>
<p class="meta" id="country-count" aria-live="polite"></p>
<ul class="country-list" id="country-list" aria-label="{_("Countries and territories", "Pays et territoires")}"></ul>
<div class="field check mt"><input type="checkbox" id="remember"><label for="remember" class="plain">{_("Remember my country on this device", "Mémoriser mon pays sur cet appareil")}</label></div>
<p class="hint-text">{_("Stored only on your device, and only if you tick this box.", "Conservé uniquement sur votre appareil, et seulement si vous cochez cette case.")}</p>
</div>
<div id="result" class="result" aria-live="polite" aria-label="{_("Numbers for the selected country", "Numéros du pays sélectionné")}"></div>
<noscript><p class="note-box">{_("The finder needs JavaScript. Use these directories instead:", "Le moteur nécessite JavaScript. Utilisez plutôt ces annuaires :")} <a href="https://findahelpline.com/">Find a Helpline</a> · <a href="https://www.befrienders.org/">Befrienders Worldwide</a> · <a href="https://www.iasp.info/crisis-centres-helplines/">IASP</a></p></noscript>
</div></section>

<section class="section alt"><div class="wrap split">
<div><h2>{_("How this tool works", "Comment fonctionne cet outil")}</h2>
<p>{_(f"It covers {n_countries} countries and territories, in English and French.", f"Il couvre {n_countries} pays et territoires, en français et en anglais.")}</p>
<p><a href="{href("blog/how-the-emergency-finder-works")}">{_("Read how it works and what it cannot do", "Lire comment il fonctionne et ses limites")}</a></p></div>
<ul class="plus-list">
<li>{_(f"Numbers come from a public reference list read on {date_en}. Confirm them with local emergency services.", f"Les numéros proviennent d’une liste de référence publique consultée le {date_fr}. Confirmez-les auprès des services d’urgence locaux.")}</li>
<li>{_("Crisis lines marked Confirmed were checked against the source shown.", "Les lignes d’écoute marquées Confirmé ont été vérifiées auprès de la source indiquée.")}</li>
<li>{_("Nothing you choose here is sent to us.", "Rien de ce que vous choisissez ici ne nous est envoyé.")}</li>
<li>{_("After your first visit it opens without a connection.", "Après votre première visite, il s’ouvre sans connexion.")}</li>
<li>{_("Found a mistake? Tell us at", "Une erreur ? Dites-le-nous à")} <a href="mailto:{EMAIL}">{EMAIL}</a>.</li></ul></div></section>'''
    render("emergency", _("Find emergency and crisis numbers", "Trouvez les numéros d’urgence et d’écoute"),
           _(f"Find emergency numbers and crisis support lines for {n_countries} countries and territories. Your choice stays on this device, and the finder works offline after your first visit.",
             f"Numéros d’urgence et lignes d’écoute pour {n_countries} pays et territoires. Votre choix reste sur cet appareil. L’outil fonctionne hors connexion après votre première visite."),
           body, scripts=("assets/js/emergency-data.js", "assets/js/emergency.js"))


def radio(name, val, title, desc, checked=False):
    c = " checked" if checked else ""
    return f'<label class="radio"><input type="radio" name="{name}" value="{val}"{c}><span><strong>{title}</strong>{desc}</span></label>'


def roles(name="role"):
    return f'''<fieldset class="radios"><legend>{_("I am", "Je suis")}</legend>
{radio(name, "patient", _("Seeking support", "À la recherche de soutien"), _("Looking for help for myself or someone close to me", "À la recherche d’aide pour moi ou un proche"), True)}
{radio(name, "clinician", _("A clinician", "Un(e) clinicien(ne)"), _("Providing care or counselling", "Je dispense des soins ou un accompagnement"))}
{radio(name, "organisation", _("An organisation", "Une organisation"), _("A clinic, NGO, employer or health service", "Une clinique, ONG, employeur ou service de santé"))}</fieldset>'''


def signin():
    ctx.path = "sign-in"
    body = f'''
<section class="page-hero"><div class="wrap"><h1>{_("Sign in", "Se connecter")}</h1>
<p class="lead">{_("Choose how you use MindCare Connect and continue to sign in.", "Choisissez comment vous utilisez MindCare Connect et continuez pour vous connecter.")}</p></div></section>
<section class="section tight"><div class="wrap split">
<div><div class="note-box" id="signin-notice" role="status"><p><strong>{_("MindCare Connect is in early access.", "MindCare Connect est en accès anticipé.")}</strong> {_("Sign in will open here when it launches.", "La connexion s’ouvrira ici au lancement.")} <a href="{href("create")}">{_("Join early access", "Rejoindre l’accès anticipé")}</a></p></div>
<form data-signin>{roles()}<button class="btn" type="submit">{_("Continue", "Continuer")}</button></form></div>
<div><h2>{_("Need help right now?", "Besoin d’aide tout de suite ?")}</h2>
<p>{_("You do not need an account to find emergency or crisis numbers.", "Vous n’avez pas besoin de compte pour trouver des numéros d’urgence ou d’écoute.")}</p>
<p><a class="btn warn" href="{href("emergency")}">{_("Get help now", "Obtenir de l’aide")}</a></p></div></div></section>'''
    render("signin", _("Sign in", "Se connecter"), _("Sign in to MindCare Connect. Early access is open.", "Connectez-vous à MindCare Connect. L’accès anticipé est ouvert."), body)


def create():
    ctx.path = "create-account"
    body = f'''
<section class="page-hero"><div class="wrap"><h1>{_("Get early access", "Obtenir l’accès anticipé")}</h1>
<p class="lead">{_("MindCare Connect is in development. Tell us how you would use it and we will email you when early access opens.", "MindCare Connect est en développement. Dites-nous comment vous l’utiliseriez et nous vous écrirons à l’ouverture de l’accès anticipé.")}</p></div></section>
<section class="section tight"><div class="wrap split">
<div><form data-form="waitlist" data-subject="MindCare Connect early access">
{roles()}
{field("w-name", _("Your name", "Votre nom"), required=True, ac="name", name="name")}
{field("w-email", _("Email address", "Adresse e-mail"), "email", True, ac="email", name="email")}
{field("w-org", _("Organisation", "Organisation"), ac="organization", name="organisation")}
{honeypot()}
{consent(_("I agree that Kazi Health may email me about MindCare Connect early access.", "J’accepte que Kazi Health m’écrive au sujet de l’accès anticipé à MindCare Connect."))}
<button class="btn" type="submit">{_("Join early access", "Rejoindre l’accès anticipé")}</button>
</form><p class="form-done" data-done hidden role="status"></p></div>
<div><h2>{_("What happens next", "La suite")}</h2><ul class="plus-list">
<li>{_("We keep your details only to contact you about early access.", "Nous gardons vos coordonnées uniquement pour vous contacter au sujet de l’accès anticipé.")}</li>
<li>{_("Please do not share health information in this form.", "Merci de ne pas partager d’informations de santé dans ce formulaire.")}</li>
<li>{_("Read our", "Lisez notre")} <a href="{href("privacy")}">{_("privacy policy", "politique de confidentialité")}</a>.</li></ul></div></div></section>'''
    render("create", _("Get early access", "Obtenir l’accès anticipé"), _("Join the early access list for MindCare Connect.", "Rejoignez la liste d’accès anticipé à MindCare Connect."), body)


def demo():
    ctx.path = "demo"
    body = f'''
<section class="page-hero"><div class="wrap"><h1>{_("Request a demo", "Demander une démo")}</h1>
<p class="lead">{_("For clinics, NGOs, employers and health services. Tell us about your service and what you hope to achieve.", "Pour les cliniques, ONG, employeurs et services de santé. Parlez-nous de votre service et de ce que vous espérez accomplir.")}</p></div></section>
<section class="section tight"><div class="wrap split">
<div><form data-form="demo" data-subject="MindCare Connect demo request">
{field("d-name", _("Your name", "Votre nom"), required=True, ac="name", name="name")}
{field("d-email", _("Work email", "E-mail professionnel"), "email", True, ac="email", name="email")}
{field("d-org", _("Organisation", "Organisation"), required=True, ac="organization", name="organisation")}
{field("d-role", _("Your role", "Votre fonction"), ac="organization-title", name="role")}
{field("d-region", _("Country or region", "Pays ou région"), name="region", hint=_("Helps us plan a time and language for the call.", "Nous aide à choisir un horaire et une langue pour l’échange."))}
<div class="field"><label for="d-msg">{_("What would you like to see?", "Que souhaitez-vous voir ?")}<span class="muted opt"> {_("(optional)", "(facultatif)")}</span></label><textarea id="d-msg" name="message"></textarea></div>
{honeypot()}
{consent(_("I agree that Kazi Health may use my details to arrange this demo.", "J’accepte que Kazi Health utilise mes coordonnées pour organiser cette démo."))}
<button class="btn" type="submit">{_("Request a demo", "Demander une démo")}</button>
</form><p class="form-done" data-done hidden role="status"></p></div>
<div><h2>{_("What to expect", "À quoi s’attendre")}</h2><ul class="plus-list">
<li>{_("A reply by email to arrange a time that suits you.", "Une réponse par e-mail pour fixer un horaire qui vous convient.")}</li>
<li>{_("A walk-through of what MindCare Connect is designed to do and where it is in development.", "Une présentation de ce que MindCare Connect est conçu pour faire et de son état d’avancement.")}</li>
<li>{_("No obligation.", "Sans engagement.")}</li></ul>
<p>{_("Prefer email? Write to", "Vous préférez l’e-mail ? Écrivez à")} <a href="mailto:{EMAIL}">{EMAIL}</a>.</p></div></div></section>'''
    render("demo", _("Request a demo", "Demander une démo"), _("Request a demo of MindCare Connect for your organisation.", "Demandez une démo de MindCare Connect pour votre organisation."), body)
