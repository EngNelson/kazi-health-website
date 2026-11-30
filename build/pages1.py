"""Home, About, MindCare Connect."""
import datetime
import images
from core import *
from articles import ARTICLES, TAGS

MONTHS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]


def fdate(s):
    d = datetime.date.fromisoformat(s)
    if ctx.lang == "en":
        return f"{d.day} {MONTHS_EN[d.month - 1]} {d.year}"
    return f"{'1er' if d.day == 1 else d.day} {MONTHS_FR[d.month - 1]} {d.year}"


def L2(t):
    return t[0] if ctx.lang == "en" else t[1]


def article_card(a):
    return f'''<article class="article-card" data-item data-tags="{a["tag"]}">
<div class="card-img">{images.inline(a["art"], ctx.lang, cover=True, decorative=True)}</div>
<span class="tag">{L2(TAGS[a["tag"]])}</span>
<h3><a href="{href("blog/" + a["slug"])}">{e(L2(a["title"]))}</a></h3>
<p>{e(L2(a["summary"]))}</p>
<p class="meta"><time datetime="{a["date"]}">{fdate(a["date"])}</time> · {a["minutes"]} {_("min read", "min de lecture")}</p>
</article>'''


def role_tabs(idp, label):
    P = [
        ("person", _("People seeking support", "Personnes cherchant du soutien"), [
            _("Reach support on a device you already use.", "Accéder au soutien sur un appareil que vous utilisez déjà."),
            _("Choose message, call or SMS where available.", "Choisir entre message, appel ou SMS, si disponible."),
            _("Stay in control of your information.", "Garder le contrôle de vos informations.")]),
        ("clinician", _("Clinicians", "Cliniciens"), [
            _("Meet people where they are, with less admin around each conversation.", "Rencontrer les personnes là où elles sont, avec moins d’administratif autour de chaque échange."),
            _("Work securely with role-based tools.", "Travailler en sécurité avec des outils adaptés à chaque rôle."),
            _("Clear access controls and an audit trail.", "Des accès contrôlés et une piste d’audit claire.")]),
        ("org", _("Organisations", "Organisations"), [
            _("Extend your service to people who are hard to reach.", "Étendre votre service aux personnes difficiles à atteindre."),
            _("Coordinate clinicians and referrals in one place.", "Coordonner cliniciens et orientations au même endroit."),
            _("Understand demand with aggregated insights.", "Comprendre la demande grâce à des indicateurs agrégés.")]),
    ]
    tabs = "".join(f'<button role="tab" type="button" id="{idp}-t{i}" aria-controls="{idp}-p{i}">{e(p[1])}</button>' for i, p in enumerate(P))
    panels = "".join(
        f'<div role="tabpanel" id="{idp}-p{i}" aria-labelledby="{idp}-t{i}" tabindex="0"{"" if i == 0 else " hidden"}>'
        f'<div class="tabpanel-grid"><div class="role-ic">{images.icon(p[0])}</div><div>'
        f'<ul class="plus-list">{"".join(f"<li>{x}</li>" for x in p[2])}</ul>'
        f'<p><a class="btn small" href="{href("create")}">{_("Join early access", "Rejoindre l’accès anticipé")}</a></p></div></div></div>'
        for i, p in enumerate(P))
    tabs_class = "tabs home-audience" if idp == "home" else "tabs"
    return f'<div class="{tabs_class}"><div role="tablist" aria-label="{e(label)}">{tabs}</div>{panels}</div>'


def home(n_countries):
    ctx.path = ""
    latest = "".join(article_card(a) for a in ARTICLES)
    body = f'''
<section class="hero home-hero"><div class="wrap">
<div class="home-copy">
<p class="home-eyebrow"><span></span>{_("Human care. Thoughtful technology.", "Le soin, avec une technologie bien pensée.")}</p>
<h1 class="home-title">{_("Care that fits real life.", "Un accompagnement pensé pour la vraie vie.")}</h1>
<p class="lead home-lead">{_("Practical digital tools make mental health support easier to find and reach.", "Des outils numériques pratiques facilitent l’accès au soutien en santé mentale.")}</p>
<div class="row home-actions"><a class="btn" href="{href("mc")}">{_("Explore MindCare Connect", "Découvrir MindCare Connect")}</a><a class="btn ghost" href="{href("create")}">{_("Get early access", "Obtenir l’accès anticipé")}</a></div>
<p class="home-note">{_("Designed for real life: any phone, lighter connections, and privacy by design.", "Pensé pour la vraie vie : tous les téléphones, les connexions limitées et la confidentialité dès la conception.")}</p>
</div>
<div class="home-showcase" aria-label="MindCare Connect product preview">
<div class="showcase-glow"></div><div class="showcase-top"><span class="showcase-mark">{ORB_SVG}</span><span><strong>MindCare Connect</strong><small>{_("A more connected kind of care", "Un accompagnement plus connecté")}</small></span><span class="preview-tag">{_("IN DEVELOPMENT", "EN DÉVELOPPEMENT")}</span></div>
<div class="showcase-body"><div class="showcase-copy"><p class="showcase-label">{_("SUPPORT THAT MEETS YOU HERE", "UN SOUTIEN QUI VIENT À VOUS")}</p><h2>{_("Your next step, at your pace.", "Votre prochaine étape, à votre rythme.")}</h2><p>{_("A simple place to connect with care and find the right way forward.", "Un espace simple pour trouver un accompagnement et avancer à votre rythme.")}</p><div class="showcase-option"><span class="option-icon">✳</span><span><strong>{_("Talk with someone", "Parler à quelqu’un")}</strong><small>{_("Choose a way to connect", "Choisissez comment échanger")}</small></span><span class="option-arrow">↗</span></div><div class="showcase-option"><span class="option-icon green">⌁</span><span><strong>{_("Explore your options", "Découvrir vos options")}</strong><small>{_("Support, made easier to find", "Un soutien plus facile à trouver")}</small></span><span class="option-arrow">↗</span></div></div><div class="showcase-orbit"><div class="orbit-ring orbit-one"></div><div class="orbit-ring orbit-two"></div><div class="orbit-core">{ORB_SVG}</div><span class="orbit-dot"></span><span class="orbit-caption">{_("Care, connected", "Le soin, en lien")}</span></div></div>
<div class="showcase-bottom"><span><i></i>{_("Designed around people", "Conçu pour les personnes")}</span><span>{_("English & French", "Anglais et français")}</span><span>{_("Any phone", "Tous les téléphones")}</span></div>
</div>
</div></section>

<section class="home-principles" aria-label="{_("Designed for real life", "Pensé pour la vraie vie")}"><div class="wrap">
<div class="principles-intro"><p>{_("BUILT FOR REAL LIFE", "PENSÉ POUR LA VRAIE VIE")}</p><h2>{_("Support should fit your life.", "Le soutien s’adapte à votre vie.")}</h2></div>
<div class="principle-item"><span class="principle-icon" aria-hidden="true"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="2.75" width="14" height="18.5" rx="3"/><path d="M9 6h6M10 18h4"/></svg></span><span><strong>{_("Fits the phone you have", "Sur le téléphone que vous avez")}</strong><small>{_("Lightweight, even on slower connections.", "Léger, même avec une connexion lente.")}</small></span></div>
<div class="principle-item"><span class="principle-icon" aria-hidden="true"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5.5h16v11H9l-5 4v-15Z"/><path d="M8 10h8M8 13h5"/></svg></span><span><strong>{_("In English and French", "En français et en anglais")}</strong><small>{_("Clear, bilingual support from day one.", "Un accompagnement bilingue et clair.")}</small></span></div>
<div class="principle-item"><span class="principle-icon" aria-hidden="true"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.8 20 6v5.2c0 4.8-3.3 8.3-8 10-4.7-1.7-8-5.2-8-10V6l8-3.2Z"/><path d="m8.5 12 2.2 2.2 4.8-5"/></svg></span><span><strong>{_("Privacy comes first", "La vie privée avant tout")}</strong><small>{_("No tracking or advertising scripts.", "Sans traçage ni publicité sur le site.")}</small></span></div>
</div></section>

<section class="home-breath-section"><div class="wrap home-breath-wrap"><div class="home-breath-copy"><p class="home-eyebrow"><span></span>{_("A moment for you", "Un instant pour vous")}</p><h2>{_("Take a breath. Find your pace.", "Respirez. Prenez votre temps.")}</h2><p>{_("Follow the circle through a gentle breathing cycle.", "Suivez le cercle pour respirer doucement, à votre rythme.")}</p><ol class="breath-rhythm" aria-label="{_("Breathing rhythm", "Rythme respiratoire")}"><li><span>{_("Breathe in", "Inspirez")}</span><strong>{_("4 sec", "4 s")}</strong></li><li><span>{_("Hold", "Retenez")}</span><strong>{_("4 sec", "4 s")}</strong></li><li><span>{_("Breathe out", "Expirez")}</span><strong>{_("6 sec", "6 s")}</strong></li></ol><p class="home-breath-note">{_("No data is saved. Not medical care.", "Aucune donnée n’est enregistrée. Ne remplace pas un soin médical.")}</p></div>
<div class="breath home-breath" data-breath data-phase="idle" id="breathe"><div class="orb-wrap"><div class="ring"></div><div class="orb">{ORB_SVG}</div></div><p class="phase" aria-hidden="true">{_("Ready when you are", "Quand vous voulez")}</p><button class="btn ghost" type="button" aria-pressed="false">{_("Start breathing guide", "Démarrer le guide de respiration")}</button><p class="hint">{_("4 seconds in, 4 hold, 6 out. Nothing is recorded.", "4 secondes d’inspiration, 4 de pause, 6 d’expiration. Rien n’est enregistré.")}</p><p class="sr" role="status"></p></div>
</div></section>

<section class="section tight home-emergency"><div class="wrap"><div class="home-emergency-card">
<div class="home-emergency-main"><span class="home-emergency-icon" aria-hidden="true"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.3 2.4 3.4 5.4 3.4 9s-1.1 6.6-3.4 9c-2.3-2.4-3.4-5.4-3.4-9S9.7 5.4 12 3Z"/></svg></span>
<div><p class="home-emergency-kicker">{_("EMERGENCY & CRISIS FINDER", "NUMÉROS D’URGENCE ET D’ÉCOUTE")}</p><h2>{_("Find emergency numbers, wherever you are.", "Trouvez des numéros d’urgence, où que vous soyez.")}</h2>
<p class="home-emergency-description">{_(f"Browse emergency and crisis contacts in {n_countries} countries and territories. Free, private, and available offline after your first visit.", f"Consultez les numéros d’urgence et d’écoute de {n_countries} pays et territoires. Gratuit, privé et accessible hors connexion après la première visite.")}</p></div></div>
<div class="home-emergency-action"><a class="btn warn" href="{href("emergency")}">{_("Open the emergency finder", "Ouvrir le répertoire d’urgence")}</a><p><span class="emergency-warning-mark" aria-hidden="true">!</span>{_("Kazi Health is not an emergency service.", "Kazi Health n’est pas un service d’urgence.")}</p></div>
</div></div></section>

<section class="section"><div class="wrap">
<div class="section-head"><h2>{_("What we build", "Ce que nous construisons")}</h2></div>
<div class="cols">
<div class="col-rule"><h3>MindCare Connect</h3><p>{_("A mental health platform that links people with clinicians and services. In development, with early access open.", "Une plateforme de santé mentale qui relie les personnes aux cliniciens et aux services. En développement, avec un accès anticipé ouvert.")}</p><p><a href="{href("mc")}">{_("About MindCare Connect", "À propos de MindCare Connect")}</a></p></div>
<div class="col-rule green"><h3>{_("Emergency finder", "Numéros d’urgence")}</h3><p>{_("A free tool for emergency and crisis numbers, in English and French, that keeps working without a connection.", "Un outil gratuit pour les numéros d’urgence et d’écoute, en français et en anglais, qui fonctionne même sans connexion.")}</p><p><a href="{href("emergency")}">{_("Open the finder", "Ouvrir l’outil")}</a></p></div>
<div class="col-rule"><h3>{_("Partnerships", "Partenariats")}</h3><p>{_("We work with health services, NGOs and employers who want to extend support through technology.", "Nous travaillons avec des services de santé, des ONG et des employeurs qui veulent étendre le soutien grâce à la technologie.")}</p><p><a href="{href("demo")}">{_("Talk to us", "Parlons-en")}</a></p></div>
</div></div></section>

<section class="section alt home-audience-section" id="mindcare-audiences"><div class="wrap">
<div class="section-head"><h2>{_("Made for every part of care.", "Pensé pour chaque acteur du soin.")}</h2>
<p>{_("In development for people seeking support, clinicians, and care organizations.", "En développement pour les personnes en quête de soutien, les cliniciens et les organisations de santé.")}</p></div>
{role_tabs("home", _("Who is it for", "À qui s’adresse-t-il"))}
</div></section>

<section class="section"><div class="wrap checkin">
<div><h2>{_("Take a minute for yourself", "Prenez une minute pour vous")}</h2>
<p>{_("A quick check-in. It is not a test and it is not a diagnosis. Nothing you choose here is saved or sent.", "Un petit point rapide. Ce n’est ni un test ni un diagnostic. Rien de ce que vous choisissez ici n’est enregistré ni envoyé.")}</p>
<fieldset class="moods"><legend>{_("How are you feeling right now?", "Comment vous sentez-vous en ce moment ?")}</legend>
<label class="mood"><input type="radio" name="mood" value="great"><span>{_("Great", "Très bien")}</span></label>
<label class="mood"><input type="radio" name="mood" value="okay"><span>{_("Okay", "Ça va")}</span></label>
<label class="mood"><input type="radio" name="mood" value="low"><span>{_("Low", "Au plus bas")}</span></label>
<label class="mood"><input type="radio" name="mood" value="anxious"><span>{_("Anxious", "Anxieux(se)")}</span></label>
<label class="mood"><input type="radio" name="mood" value="overwhelmed"><span>{_("Overwhelmed", "Dépassé(e)")}</span></label>
</fieldset></div>
<div class="reply" id="checkin-reply" aria-live="polite"><p class="muted">{_("Choose how you feel and a short reply will appear here.", "Choisissez comment vous vous sentez et une courte réponse apparaîtra ici.")}</p></div>
</div></section>

<section class="section deep remote-section" id="remote-design"><div class="wrap split remote-layout">
<div class="remote-intro"><p class="remote-kicker">{_("HOW WE WORK", "NOTRE APPROCHE")}</p><h2>{_("Remote by design.", "À distance, par conception.")}</h2>
<p>{_("Our distributed team designs practical health tools for real devices, varied connection speeds, and local contexts.", "Notre équipe à distance conçoit des outils de santé pratiques, adaptés aux appareils, aux débits et aux réalités locales.")}</p>
<p><a href="{href("blog/why-remote-first")}">{_("Why we work this way", "Pourquoi nous travaillons ainsi")} <span aria-hidden="true">↗</span></a></p></div>
<ul class="remote-points">
<li><span class="remote-icon" aria-hidden="true"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="m4 7 8 6 8-6"/></svg></span><span><strong>{_("Easy to reach", "Facile à joindre")}</strong><small>{_("Contact us by email or form.", "Écrivez-nous par e-mail ou via le formulaire.")}</small></span></li>
<li><span class="remote-icon" aria-hidden="true"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h7v7H4zM13 12h7v7h-7zM15 5h5M17.5 2.5v5M4 16h7M7.5 13.5v5"/></svg></span><span><strong>{_("English & French", "Français et anglais")}</strong><small>{_("Bilingual information and support.", "Des informations et un soutien bilingues.")}</small></span></li>
<li><span class="remote-icon" aria-hidden="true"><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M10 5.5h4M10 18.5h4M3 7v10M21 7v10"/></svg></span><span><strong>{_("Designed for access", "Conçu pour être accessible")}</strong><small>{_("Low bandwidth and basic phones.", "Faibles débits et téléphones basiques.")}</small></span></li>
<li><span class="remote-icon" aria-hidden="true"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 20 6v5c0 4.5-3.2 8-8 10-4.8-2-8-5.5-8-10V6l8-3Z"/><path d="m9 12 2 2 4-4"/></svg></span><span><strong>{_("Privacy comes first", "La vie privée avant tout")}</strong><small>{_("No tracking or ad scripts on this site.", "Sans traçage ni publicité sur ce site.")}</small></span></li>
</ul></div></section>

<section class="section"><div class="wrap">
<div class="section-head"><h2>{_("Latest from the blog", "Dernières publications")}</h2></div>
<div class="articles">{latest}</div></div></section>

<section class="section alt"><div class="wrap split">
<div><h2>{_("Stay in the loop", "Restez informé(e)")}</h2><p>{_("Product news, about once a month. Unsubscribe whenever you like.", "Les nouvelles du produit, environ une fois par mois. Désinscription à tout moment.")}</p></div>
<div>{newsletter("home-nl")}</div></div></section>'''
    ld = {"@context": "https://schema.org", "@type": "Organization", "name": "Kazi Health", "legalName": COMPANY,
          "url": SITE, "email": EMAIL, "logo": f"{SITE}/assets/img/logo-kazi-health-512x512.png", "slogan": "Technology for Better Health"}
    render("home", "Kazi Health | Technology for Better Health",
           _("Kazi Health builds MindCare Connect, a mental health platform designed for any phone, and runs a free emergency and crisis number finder.",
             "Kazi Health développe MindCare Connect, une plateforme de santé mentale conçue pour tout téléphone, et propose un moteur gratuit de numéros d’urgence et d’écoute."),
           body, jsonld=ld)


def about():
    ctx.path = "about"
    body = f'''
<section class="page-hero about-hero"><div class="wrap hero-split"><div class="about-copy"><p class="eyebrow">{_("About Kazi Health", "À propos de Kazi Health")}</p><h1 class="about-title">{_("Health support, designed for real life.", "Un soutien en santé pensé pour la vraie vie.")}</h1>
<p class="lead">{_("We create practical digital tools that make mental health support and essential crisis information easier to reach, including on basic phones and slower connections.", "Nous créons des outils numériques pratiques qui facilitent l’accès au soutien en santé mentale et aux informations essentielles en cas de crise, y compris sur les téléphones basiques et les connexions lentes.")}</p>
<div class="about-actions"><a class="btn" href="{href("mindcare-connect")}">{_("Explore MindCare Connect", "Découvrir MindCare Connect")}</a><a class="btn ghost" href="{href("emergency")}">{_("Find emergency numbers", "Trouver les numéros d’urgence")}</a></div></div>
<div class="about-art">{figure("remote")}</div></div></section>

<section class="section about-mission"><div class="wrap split">
<div><h2>{_("Our mission", "Notre mission")}</h2>
<p>{_("Too many people cannot reach mental health support because of distance, cost, stigma or a phone that cannot run the latest app. Our mission is to make support easier to reach, and safer to use, through technology that respects people’s privacy and their circumstances.", "Trop de personnes ne peuvent pas accéder à un soutien en santé mentale à cause de la distance, du coût, de la stigmatisation ou d’un téléphone incapable de faire tourner la dernière application. Notre mission : rendre le soutien plus facile à atteindre et plus sûr à utiliser, grâce à une technologie qui respecte la vie privée et la situation de chacun.")}</p></div>
<div><h2>{_("What we do today", "Ce que nous faisons aujourd’hui")}</h2>
<ul class="plus-list"><li>{_("Build MindCare Connect, currently in development.", "Développer MindCare Connect, actuellement en cours de développement.")}</li>
<li>{_("Run a free emergency and crisis number finder.", "Proposer un moteur gratuit de numéros d’urgence et d’écoute.")}</li>
<li>{_("Talk with health services and partners who want to extend support.", "Dialoguer avec les services de santé et partenaires qui veulent étendre le soutien.")}</li></ul></div>
</div></section>

<section class="section alt about-values"><div class="wrap">
<div class="section-head"><h2>{_("Our values", "Nos valeurs")}</h2></div>
<div class="cols">
<div class="col-rule"><h3>{_("People first", "Les personnes d’abord")}</h3><p>{_("We start from what someone needs in a hard moment, not from what is easy to build.", "Nous partons de ce dont une personne a besoin dans un moment difficile, pas de ce qui est facile à construire.")}</p></div>
<div class="col-rule green"><h3>{_("Access", "Accès")}</h3><p>{_("If it only works on the newest phone, it does not work. We design for basic phones and low bandwidth.", "Si cela ne marche que sur le dernier téléphone, cela ne marche pas. Nous concevons pour les téléphones basiques et les faibles débits.")}</p></div>
<div class="col-rule"><h3>{_("Safety", "Sécurité")}</h3><p>{_("We say what we are not. We are not an emergency service, and we send people to one when it matters.", "Nous disons ce que nous ne sommes pas. Nous ne sommes pas un service d’urgence, et nous orientons vers l’un d’eux quand c’est nécessaire.")}</p></div>
<div class="col-rule green"><h3>{_("Honesty", "Honnêteté")}</h3><p>{_("We do not claim certifications we do not hold or results we have not measured.", "Nous ne revendiquons pas de certifications que nous n’avons pas ni de résultats que nous n’avons pas mesurés.")}</p></div>
<div class="col-rule"><h3>{_("Privacy", "Vie privée")}</h3><p>{_("We collect as little as we can, and we explain what we keep and why.", "Nous collectons le moins possible, et nous expliquons ce que nous gardons et pourquoi.")}</p></div>
<div class="col-rule green"><h3>{_("Craft", "Exigence")}</h3><p>{_("Accessible, fast and clear. Small details matter most when someone is struggling.", "Accessible, rapide et clair. Les petits détails comptent le plus quand quelqu’un traverse une épreuve.")}</p></div>
</div></div></section>

<section class="section"><div class="wrap split">
<div><h2>{_("How we work", "Notre façon de travailler")}</h2>
<p>{_("We are remote-first. That shapes the product as much as the team: we test on slow connections, write decisions down, and answer by email and form so nobody is shut out by a time zone.", "Nous sommes 100 % à distance. Cela façonne le produit autant que l’équipe : nous testons sur des connexions lentes, nous écrivons les décisions, et nous répondons par e-mail et formulaire pour que personne ne soit exclu par un fuseau horaire.")}</p>
<p><a href="{href("blog/why-remote-first")}">{_("Read why", "Lire pourquoi")}</a></p></div>
<div class="about-roadmap"><h2>{_("Where we are heading", "Où nous allons")}</h2>
<div class="cols">
<div class="col-rule"><h3>{_("Now", "Maintenant")}</h3><p>{_("Build and test MindCare Connect with early partners.", "Construire et tester MindCare Connect avec les premiers partenaires.")}</p></div>
<div class="col-rule green"><h3>{_("Next", "Ensuite")}</h3><p>{_("Work with health services to put it in front of the people who need it.", "Travailler avec les services de santé pour le mettre à disposition des personnes qui en ont besoin.")}</p></div>
<div class="col-rule"><h3>{_("Long term", "À long terme")}</h3><p>{_("Mental health support within reach of anyone with a phone.", "Un soutien en santé mentale à la portée de toute personne disposant d’un téléphone.")}</p></div>
</div></div></div></section>

<section class="section deep"><div class="wrap"><h2>{_("Talk to us", "Parlons-en")}</h2>
<p>{_("Partnerships, press, careers or questions: write to", "Partenariats, presse, carrières ou questions : écrivez à")} <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<p><a class="btn" href="{href("help")}#contact">{_("Contact form", "Formulaire de contact")}</a></p></div></section>'''
    render("about", _("About", "À propos"),
           _("Kazi Health is a remote-first company building technology for better health. Our mission, values and where we are heading.",
             "Kazi Health est une entreprise 100 % à distance qui construit une technologie au service d’une meilleure santé. Mission, valeurs et perspectives."), body)


def careers():
    ctx.path = "careers"
    body = f'''
<section class="page-hero careers-hero"><div class="wrap">
<p class="eyebrow">{_("Careers at Kazi Health", "Carrières chez Kazi Health")}</p>
<h1>{_("Build digital health tools that work in real life.", "Créer des outils de santé numériques utiles au quotidien.")}</h1>
<p class="lead">{_("Kazi Health is developing MindCare Connect for mental health support and a free emergency and crisis number finder. Our work focuses on clear, practical services that are easier to use across different phones, connection speeds and circumstances.", "Kazi Health développe MindCare Connect pour le soutien en santé mentale et un répertoire gratuit de numéros d’urgence et de crise. Nous créons des services clairs et pratiques, conçus pour différents téléphones, débits et contextes.")}</p>
<p><a class="btn" href="mailto:{EMAIL}?subject=Future%20opportunities">{_("Ask about future opportunities", "Écrire au sujet de futures opportunités")}</a></p>
</div></section>

<section class="section"><div class="wrap split careers-intro">
<div><h2>{_("Our approach to work", "Notre façon de travailler")}</h2>
<p>{_("We are remote-first and document decisions so people can work across time zones. We consider accessibility, lower bandwidth and privacy as part of product decisions, and explain what our services can and cannot do.", "Nous privilégions le travail à distance et documentons les décisions pour faciliter le travail entre fuseaux horaires. L’accessibilité, les connexions lentes et la vie privée font partie de nos choix produit. Nous expliquons aussi ce que nos services peuvent faire ou non.")}</p></div>
<div class="careers-note"><h2>{_("Open roles", "Postes ouverts")}</h2>
<p>{_("There are no open positions at this time. When a role is available, we will post its responsibilities, experience needed, location or time-zone expectations, and how to apply here.", "Aucun poste n’est à pourvoir pour le moment. Lorsqu’un poste sera disponible, nous publierons ici ses responsabilités, l’expérience recherchée, les modalités de lieu ou de fuseau horaire et la procédure de candidature.")}</p>
<p>{_("For future opportunities, email a short introduction and the kind of work you are interested in. A portfolio or public work sample is optional. This is an enquiry, not an application for an open role; please do not send health or other sensitive personal information.", "Pour être informé·e de futures opportunités, envoyez une courte présentation et indiquez le type de travail qui vous intéresse. Un portfolio ou un exemple de travail public est facultatif. Il s’agit d’une prise de contact, pas d’une candidature à un poste ouvert. N’envoyez aucune information de santé ni autre donnée personnelle sensible.")}</p>
<a href="mailto:{EMAIL}?subject=Future%20opportunities">{_("Email Kazi Health", "Écrire à Kazi Health")} · {EMAIL}</a></div>
</div></section>

<section class="section alt careers-principles"><div class="wrap">
<div class="section-head"><h2>{_("Experience that can support this work", "Des expériences utiles à notre mission")}</h2><p>{_("These are areas connected to our work, not current job openings.", "Ces domaines sont liés à notre travail, mais ne correspondent pas à des postes actuellement ouverts.")}</p></div>
<div class="cols">
<div class="col-rule"><h3>{_("Product and software", "Produit et développement logiciel")}</h3><p>{_("Experience shaping or building reliable, mobile-friendly digital services, from research and design to engineering and content.", "Expérience dans la conception ou le développement de services numériques fiables et adaptés aux mobiles, de la recherche à l’ingénierie, en passant par le design et le contenu.")}</p></div>
<div class="col-rule green"><h3>{_("Accessibility and service design", "Accessibilité et conception de services")}</h3><p>{_("A practical understanding of inclusive design, plain language, basic phones or services for low-bandwidth settings.", "Connaissance pratique du design inclusif, du langage clair, des téléphones basiques ou des services à faible débit.")}</p></div>
<div class="col-rule"><h3>{_("Mental health and community", "Santé mentale et communautés")}</h3><p>{_("Experience in mental health, crisis information or community services, with care for safety, dignity and privacy.", "Expérience en santé mentale, information de crise ou services communautaires, avec une attention à la sécurité, à la dignité et à la vie privée.")}</p></div>
</div></div></section>

<section class="section deep"><div class="wrap"><h2>{_("Let’s start a conversation", "Faisons connaissance")}</h2>
<p>{_("Tell us what kind of work interests you and how your experience connects to accessible digital health. We cannot promise a role or a reply, but your note can help us understand future interest.", "Dites-nous quel type de travail vous intéresse et en quoi votre expérience se rapporte à la santé numérique accessible. Nous ne pouvons garantir ni poste ni réponse, mais votre message nous aide à comprendre les intérêts pour l’avenir.")}</p>
<p><a class="btn" href="mailto:{EMAIL}?subject=Future%20opportunities">{_("Contact Kazi Health", "Contacter Kazi Health")}</a></p></div></section>'''
    render("careers", _("Careers", "Carrières"),
           _("Learn about working with Kazi Health and find any currently open roles.", "Découvrez le travail chez Kazi Health et consultez les postes actuellement ouverts."), body)


def mindcare():
    ctx.path = "mindcare-connect"
    steps = [
        (_("Create an account", "Créer un compte"), _("Choose whether you are seeking support, providing it or running a service.", "Choisissez si vous cherchez du soutien, si vous en apportez ou si vous gérez un service.")),
        (_("Say what you need", "Dire ce dont vous avez besoin"), _("Answer a few simple questions. You decide what to share.", "Répondez à quelques questions simples. Vous décidez de ce que vous partagez.")),
        (_("Connect", "Se connecter"), _("Reach a clinician or service by message, call or SMS where available.", "Joindre un clinicien ou un service par message, appel ou SMS lorsque c’est possible.")),
        (_("Keep in touch", "Garder le lien"), _("Follow up at your own pace, with reminders you control.", "Assurer le suivi à votre rythme, avec des rappels que vous contrôlez.")),
    ]
    st = "".join(f"<li><h3>{a}</h3><p>{b}</p></li>" for a, b in steps)
    body = f'''
<section class="page-hero"><div class="wrap hero-split"><div><h1>MindCare Connect</h1>
<p class="lead">{_("A mental health platform that links people, clinicians and organisations, designed to work on any phone.", "Une plateforme de santé mentale qui relie personnes, cliniciens et organisations, conçue pour fonctionner sur n’importe quel téléphone.")}</p>
<p><span class="tag">{_("Early access. In development.", "Accès anticipé. En développement.")}</span></p>
<div class="tools"><a class="btn" href="{href("create")}">{_("Join early access", "Rejoindre l’accès anticipé")}</a><a class="btn ghost" href="{href("demo")}">{_("Request a demo", "Demander une démo")}</a></div></div>
<div>{figure("devices")}</div></div></section>

<section class="section"><div class="wrap">
<div class="section-head"><h2>{_("Who it is for", "À qui il s’adresse")}</h2><p>{_("These describe what we are designing for. Features and timing may change as we test with partners.", "Ces éléments décrivent ce pour quoi nous concevons. Les fonctionnalités et le calendrier peuvent évoluer au fil des tests avec nos partenaires.")}</p></div>
{role_tabs("mc", _("Who it is for", "À qui il s’adresse"))}</div></section>

<section class="section alt"><div class="wrap">
<div class="section-head"><h2>{_("How it works", "Comment ça marche")}</h2></div>
<ol class="steps">{st}</ol></div></section>

<section class="section"><div class="wrap split">
<div><h2>{_("Built for any phone", "Pensé pour tout téléphone")}</h2>
<p>{_("Many people do not have a recent smartphone or reliable data. We are designing MindCare Connect so they can still take part.", "Beaucoup de personnes n’ont pas de smartphone récent ni de données fiables. Nous concevons MindCare Connect pour qu’elles puissent tout de même y participer.")}</p></div>
<ul class="plus-list"><li>{_("Smartphones and computers through the web.", "Smartphones et ordinateurs via le web.")}</li>
<li>{_("Basic phones through SMS and USSD, where networks and partners allow.", "Téléphones basiques par SMS et USSD, lorsque les réseaux et les partenaires le permettent.")}</li>
<li>{_("Low-bandwidth screens that load fast.", "Écrans légers qui se chargent vite.")}</li>
<li>{_("English and French from the start.", "Français et anglais dès le départ.")}</li></ul></div></section>

<section class="section deep"><div class="wrap split">
<div><h2>{_("Security and trust", "Sécurité et confiance")}</h2>
<p>{_("Health conversations are sensitive. We are designing MindCare Connect around privacy and security from the first line of the specification.", "Les échanges de santé sont sensibles. Nous concevons MindCare Connect autour de la vie privée et de la sécurité dès la première ligne du cahier des charges.")}</p>
<p class="small muted">{_("We design to align with recognised standards. We do not claim any certification we do not yet hold.", "Nous concevons en nous alignant sur des normes reconnues. Nous ne revendiquons aucune certification que nous n’avons pas encore.")}</p></div>
<ul class="plus-list"><li>{_("Encryption of data in transit and at rest.", "Chiffrement des données en transit et au repos.")}</li>
<li>{_("Role-based access with least privilege.", "Accès par rôle selon le principe du moindre privilège.")}</li>
<li>{_("Audit logs of who accessed what.", "Journaux d’audit de qui a accédé à quoi.")}</li>
<li>{_("Multi-factor sign-in for clinicians and organisation administrators.", "Connexion multi-facteurs pour les cliniciens et les administrateurs d’organisation.")}</li>
<li>{_("Data collected only for a stated purpose.", "Données collectées uniquement pour un objectif énoncé.")}</li></ul></div></section>

<section class="section"><div class="wrap split">
<div><h2>{_("Plans and pricing", "Offres et tarifs")}</h2>
<p>{_("Pricing is not public yet. Tell us about your service and we will share options when they are ready.", "Les tarifs ne sont pas encore publics. Parlez-nous de votre service et nous vous présenterons les options dès qu’elles seront prêtes.")}</p>
<p><a class="btn" href="{href("demo")}">{_("Request a demo", "Demander une démo")}</a></p></div>
<div><h2>{_("Stay informed", "Restez informé(e)")}</h2>{newsletter("mc-nl")}</div></div></section>'''
    render("mc", "MindCare Connect",
           _("MindCare Connect is a mental health platform in development that links people, clinicians and organisations, designed for any phone. Early access is open.",
             "MindCare Connect, plateforme de santé mentale en développement, relie personnes, cliniciens et organisations. Conçue pour tout téléphone. Accès anticipé ouvert."), body)
