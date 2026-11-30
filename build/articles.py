"""Launch articles and published editorial content."""
import json
import math
import os
import re
from urllib.parse import urlsplit
from core import _, href, e, EMAIL, S


def _editorial_html(text):
    """Render the editor's deliberately small, HTML-free writing format."""
    def inline(value):
        pieces = []
        cursor = 0
        for match in re.finditer(r"\[([^\]]{1,160})\]\((https://[^\s)]+)\)", value):
            url = match.group(2)
            try:
                parsed = urlsplit(url)
            except ValueError:
                continue
            if parsed.scheme != "https" or not parsed.hostname:
                continue
            pieces.append(e(value[cursor:match.start()]))
            pieces.append('<a href="' + e(url) + '" rel="noopener noreferrer">' + e(match.group(1)) + "</a>")
            cursor = match.end()
        pieces.append(e(value[cursor:]))
        return "".join(pieces)

    blocks = []
    for block in re.split(r"\n\s*\n", (text or "").strip()):
        lines = block.splitlines()
        if not lines:
            continue
        if len(lines) == 1 and lines[0].startswith("## "):
            blocks.append("<h2>" + inline(lines[0][3:].strip()) + "</h2>")
        elif all(line.startswith("- ") for line in lines):
            blocks.append("<ul>" + "".join("<li>" + inline(line[2:].strip()) + "</li>" for line in lines) + "</ul>")
        else:
            blocks.append("<p>" + "<br>".join(inline(line.strip()) for line in lines) + "</p>")
    return "\n".join(blocks)


def _editorial_article(data):
    title = (data["titleEn"], data["titleFr"])
    summary = (data["summaryEn"], data["summaryFr"])
    body = (data["bodyEn"], data["bodyFr"])
    words = max(len(body[0].split()), len(body[1].split()))
    return dict(slug=data["slug"], tag=data["tag"], date=data["date"],
                minutes=max(1, math.ceil(words / 200)), art=data.get("art", "remote"),
                title=title, summary=summary,
                body=lambda: _(_editorial_html(body[0]), _editorial_html(body[1])))


def _load_published_articles():
    directory = os.path.join(S, "content", "blog")
    posts = []
    if not os.path.isdir(directory):
        return posts
    for filename in sorted(os.listdir(directory)):
        if not filename.endswith(".json"):
            continue
        with open(os.path.join(directory, filename), encoding="utf-8") as post_file:
            data = json.load(post_file)
        if data.get("slug") != filename[:-5]:
            raise ValueError("Blog post slug must match its filename: " + filename)
        posts.append(_editorial_article(data))
    return posts


def body_remote():
    return _(f"""<p>Kazi Health is a remote-first company. Our team works across many places and time zones, and we prefer it that way for one practical reason: the people we want to serve are not in one place either.</p>
<h2>What remote-first means for the product</h2>
<p>We design for people who may have a basic phone, a patchy connection or only a few private minutes. Building remotely makes us test those conditions every day instead of once a year.</p>
<h2>What it means for how we work</h2>
<ul><li>We write things down, so a decision can be read in any time zone.</li><li>We answer by email and form, and we say how long a reply usually takes.</li><li>We keep our planning in UTC so nobody has to translate time zones.</li></ul>
<h2>What it does not mean</h2>
<p>Remote does not mean out of reach. You can write to us at <a href="mailto:{EMAIL}">{EMAIL}</a>, and the <a href="{href("emergency")}">emergency finder</a> works without an account.</p>""",
f"""<p>Kazi Health est une entreprise 100 % à distance. Notre équipe travaille depuis de nombreux endroits et fuseaux horaires, et nous le préférons ainsi pour une raison pratique : les personnes que nous voulons servir ne sont pas réunies au même endroit non plus.</p>
<h2>Ce que cela change pour le produit</h2>
<p>Nous concevons pour des personnes qui n’ont parfois qu’un téléphone basique, une connexion irrégulière ou quelques minutes d’intimité. Travailler à distance nous oblige à tester ces conditions chaque jour, pas une fois par an.</p>
<h2>Ce que cela change pour notre façon de travailler</h2>
<ul><li>Nous écrivons les choses, pour qu’une décision se lise dans n’importe quel fuseau horaire.</li><li>Nous répondons par e-mail et par formulaire, et nous indiquons le délai habituel de réponse.</li><li>Nous planifions en UTC pour que personne n’ait à convertir les heures.</li></ul>
<h2>Ce que cela ne signifie pas</h2>
<p>À distance ne veut pas dire inaccessible. Vous pouvez nous écrire à <a href="mailto:{EMAIL}">{EMAIL}</a>, et le <a href="{href("emergency")}">moteur de recherche des numéros d’urgence</a> fonctionne sans compte.</p>""")


def body_mc():
    return _(f"""<p>MindCare Connect is a mental health platform we are building to link three groups: people looking for support, clinicians who provide it, and organisations that run services. It is in development, and early access is open.</p>
<h2>Who it is for</h2>
<ul><li><strong>People seeking support</strong>, who want a simple, private way to reach help.</li><li><strong>Clinicians</strong>, who want to reach people without more admin.</li><li><strong>Organisations</strong>, such as clinics, NGOs and employers, that want to extend support through technology.</li></ul>
<h2>Designed to reach people</h2>
<p>We are designing it so people with basic phones or limited data can still take part, using SMS and USSD where networks and partners allow.</p>
<h2>What is not decided yet</h2>
<p>Pricing, the first partners and the launch timeline. We will publish them here once they are confirmed, rather than guess.</p>
<h2>Get involved</h2>
<p>You can <a href="{href("create")}">join early access</a> or <a href="{href("demo")}">request a demo</a> for your organisation.</p>""",
f"""<p>MindCare Connect est une plateforme de santé mentale que nous développons pour relier trois groupes : les personnes qui cherchent du soutien, les cliniciens qui l’apportent et les organisations qui gèrent des services. Elle est en cours de développement, et l’accès anticipé est ouvert.</p>
<h2>À qui elle s’adresse</h2>
<ul><li><strong>Les personnes qui cherchent du soutien</strong>, qui veulent un moyen simple et privé d’atteindre de l’aide.</li><li><strong>Les cliniciens</strong>, qui veulent joindre les personnes sans charge administrative en plus.</li><li><strong>Les organisations</strong>, comme les cliniques, les ONG et les employeurs, qui veulent étendre le soutien grâce à la technologie.</li></ul>
<h2>Conçue pour atteindre les gens</h2>
<p>Nous la concevons pour que les personnes disposant d’un téléphone basique ou de peu de données puissent y participer, par SMS et USSD lorsque les réseaux et les partenaires le permettent.</p>
<h2>Ce qui n’est pas encore décidé</h2>
<p>Les tarifs, les premiers partenaires et le calendrier de lancement. Nous les publierons ici une fois confirmés, plutôt que de deviner.</p>
<h2>Participer</h2>
<p>Vous pouvez <a href="{href("create")}">rejoindre l’accès anticipé</a> ou <a href="{href("demo")}">demander une démo</a> pour votre organisation.</p>""")


def body_finder():
    return _(f"""<p>Our <a href="{href("emergency")}">emergency finder</a> lists emergency and crisis numbers for more than 240 countries and territories. Here is how it works, and where it stops.</p>
<h2>What it does</h2>
<p>You pick a country and it shows who to call: a general emergency number where one exists, and the police, ambulance and fire numbers where they are separate. If you tell it what you need, it shows crisis lines or emergency numbers first.</p>
<h2>Where the numbers come from</h2>
<p>Emergency numbers come from a public reference list that we read on 22 October 2026. Because anyone can edit that list, we treat every number as something to confirm locally and say so on the page. Crisis lines marked <em>Confirmed</em> were checked against the official or institutional page shown next to them.</p>
<div class="pull">Numbers change. When it matters, confirm locally.</div>
<h2>Privacy</h2>
<p>The finder runs in your browser. The country you pick is not sent to us. If you tick “Remember my country”, it is stored on your device only, and you can untick it at any time.</p>
<h2>Offline</h2>
<p>After your first visit the finder is saved on your device, so it still opens without a connection.</p>
<h2>What it cannot do</h2>
<p>Kazi Health is not an emergency service and cannot send help. If you or someone else is in immediate danger, call your local emergency number first. If you spot a wrong number, please tell us at <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>""",
f"""<p>Notre <a href="{href("emergency")}">moteur de recherche des numéros d’urgence</a> recense les numéros d’urgence et d’écoute de plus de 240 pays et territoires. Voici comment il fonctionne, et où il s’arrête.</p>
<h2>Ce qu’il fait</h2>
<p>Vous choisissez un pays et il indique qui appeler : un numéro d’urgence général lorsqu’il existe, et les numéros de la police, des ambulances et des pompiers lorsqu’ils sont distincts. Si vous précisez votre besoin, il affiche d’abord les lignes d’écoute ou les numéros d’urgence.</p>
<h2>D’où viennent les numéros</h2>
<p>Les numéros d’urgence proviennent d’une liste de référence publique consultée le 22 octobre 2026. Comme n’importe qui peut modifier cette liste, nous considérons chaque numéro comme à confirmer sur place, et nous l’indiquons sur la page. Les lignes d’écoute marquées <em>Confirmé</em> ont été vérifiées auprès de la page officielle ou institutionnelle affichée à côté.</p>
<div class="pull">Les numéros changent. Quand c’est important, confirmez sur place.</div>
<h2>Confidentialité</h2>
<p>Le moteur fonctionne dans votre navigateur. Le pays que vous choisissez ne nous est pas envoyé. Si vous cochez « Mémoriser mon pays », il n’est conservé que sur votre appareil, et vous pouvez décocher à tout moment.</p>
<h2>Hors connexion</h2>
<p>Après votre première visite, le moteur est enregistré sur votre appareil et s’ouvre donc même sans connexion.</p>
<h2>Ce qu’il ne peut pas faire</h2>
<p>Kazi Health n’est pas un service d’urgence et ne peut pas envoyer de secours. Si vous ou une autre personne êtes en danger immédiat, appelez d’abord votre numéro d’urgence local. Si vous repérez un numéro erroné, signalez-le-nous à <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>""")


ARTICLES = [
    dict(slug="why-remote-first", tag="company", date="2026-10-22", minutes=2, art="remote",
         title=("Why Kazi Health is remote-first", "Pourquoi Kazi Health travaille 100 % à distance"),
         summary=("Health support should not depend on a building or an office hour. Here is how working remotely shapes what we build.",
                  "Le soutien en santé ne devrait pas dépendre d’un bâtiment ni d’horaires de bureau. Voici comment le travail à distance façonne ce que nous construisons."),
         body=body_remote),
    dict(slug="introducing-mindcare-connect", tag="product", date="2026-10-22", minutes=3, art="devices",
         title=("Introducing MindCare Connect", "Présentation de MindCare Connect"),
         summary=("What we are building, who it is for, and what stage it is at.", "Ce que nous construisons, pour qui, et où nous en sommes."),
         body=body_mc),
    dict(slug="how-the-emergency-finder-works", tag="safety", date="2026-10-22", minutes=3, art="finder",
         title=("How our emergency finder works, and what it cannot do", "Comment fonctionne le moteur de numéros d’urgence"),
         summary=("Where the numbers come from, what is confirmed, how your privacy is protected, and where the tool stops.",
                  "D’où viennent les numéros, ce qui est confirmé, comment votre vie privée est protégée, et où l’outil s’arrête."),
         body=body_finder),
]

ARTICLES.extend(_load_published_articles())
ARTICLES.sort(key=lambda item: item["date"], reverse=True)

TAGS = {"company": ("Company", "Entreprise"), "product": ("Product", "Produit"), "safety": ("Safety", "Sécurité")}
