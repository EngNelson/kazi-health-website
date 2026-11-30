"""Legal pages: launch drafts. A lawyer should review them before the site goes live."""
from core import *


def legal(key, path, title_en, title_fr, desc_en, desc_fr, body_en, body_fr):
    ctx.path = path
    title = _(title_en, title_fr)
    body = f'''
{breadcrumbs([(_("Home", "Accueil"), href("home")), (title, None)])}
<section class="section tight"><div class="wrap"><article class="article">
<h1>{e(title)}</h1>
<p class="meta">{_("Draft v0.1 · Content dated 22 October 2026 · Pending legal review", "Brouillon v0.1 · Contenu daté du 22 octobre 2026 · En attente d’une révision juridique")}</p>
<div class="prose legal">{body_en if ctx.lang == "en" else body_fr}</div>
</article></div></section>'''
    render(key, title, _(desc_en, desc_fr), body)


def privacy():
    ctx.path = "privacy"
    has_form_endpoint = bool(os.environ.get("FORM_ENDPOINT", "").strip())
    form_processor = e(os.environ.get("FORM_PROCESSOR_NAME", ""))
    form_location = e(os.environ.get("FORM_PROCESSING_LOCATION", ""))
    form_retention = e(os.environ.get("FORM_RETENTION_PERIOD", ""))
    forms_en = (f"Website enquiries are sent to {form_processor}, which processes them in {form_location}. Kazi Health keeps enquiry emails for {form_retention}. Newsletter email addresses are sent to {form_processor} for double opt-in confirmation and subscription management; you can unsubscribe from newsletter emails at any time. Contact us at {EMAIL} to ask for access or deletion."
                if has_form_endpoint else "No hosted form endpoint is configured in this build. Submitting a website form opens your email app; nothing is sent until you review and send the message there.")
    forms_fr = (f"Les demandes envoyées via le site sont transmises à {form_processor}, qui les traite en {form_location}. Kazi Health conserve les e-mails de demande pendant {form_retention}. Les adresses e-mail de la lettre d’information sont transmises à {form_processor} pour la confirmation en double opt-in et la gestion des abonnements ; vous pouvez vous désabonner à tout moment. Écrivez à {EMAIL} pour demander l’accès ou la suppression de vos données."
                if has_form_endpoint else "Aucun point de réception hébergé n’est configuré dans cette version. L’envoi d’un formulaire ouvre votre messagerie ; rien n’est transmis avant que vous vérifiiez puis envoyiez le message.")
    en = f"""<p>This policy explains what {COMPANY} (“Kazi Health”, “we”) collects through this website and why. Our website does not ask for health information.</p>
<h2>What we collect</h2>
<p>{forms_en}</p>
<ul><li><strong>Messages you send us.</strong> When you send a form message or email {EMAIL}, we receive the details you choose to include, such as your name, email address, organisation and message.</li>
<li><strong>Early access and newsletter sign-ups.</strong> Your email address, and your name and role if you give them.</li>
<li><strong>Settings on your device.</strong> Your theme, language and, only if you choose, your country in the emergency finder. These stay on your device and are not sent to us.</li></ul>
<h2>What we do not collect</h2>
<p>We do not use advertising or analytics trackers on this site. The mood check-in, the breathing guide and the emergency finder run in your browser and send nothing to us.</p>
<h2>Why we use your information</h2>
<p>To reply to you, to arrange demos, to send early access or newsletter emails you asked for, and to keep the site secure. We do not sell personal information.</p>
<h2>How long we keep it</h2>
<p>We keep messages only as long as needed to deal with them, and early access and newsletter details until you ask us to delete them or withdraw your consent by writing to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<h2>Who may process it</h2>
<p>We use email and hosting providers to run the site and receive messages. They process data on our instructions. We will list them here once they are confirmed.</p>
<h2>Your rights</h2>
<p>Depending on where you live, you may have the right to access, correct, delete or export your personal information, to object to its use, and to complain to a data protection authority. Write to <a href="mailto:{EMAIL}">{EMAIL}</a> and we will respond.</p>
<h2>Health information</h2>
<p>Please do not send health or other sensitive information through this website. If you are in immediate danger, call your local emergency number. See our <a href="{href("emergency")}">emergency finder</a>.</p>
<h2>Changes</h2>
<p>We will update this page when our practices change and change the date above.</p>"""
    fr = f"""<p>Cette politique explique ce que {COMPANY} (« Kazi Health », « nous ») collecte via ce site et pourquoi. Notre site ne demande aucune information de santé.</p>
<h2>Ce que nous collectons</h2>
<p>{forms_fr}</p>
<ul><li><strong>Les messages que vous nous envoyez.</strong> Lorsque vous envoyez un formulaire ou écrivez à {EMAIL}, nous recevons les informations que vous choisissez d’inclure, comme votre nom, votre adresse e-mail, votre organisation et votre message.</li>
<li><strong>Les inscriptions à l’accès anticipé et à la lettre d’information.</strong> Votre adresse e-mail, ainsi que votre nom et votre rôle si vous les indiquez.</li>
<li><strong>Les réglages sur votre appareil.</strong> Votre thème, votre langue et, seulement si vous le choisissez, votre pays dans le moteur d’urgence. Ils restent sur votre appareil et ne nous sont pas envoyés.</li></ul>
<h2>Ce que nous ne collectons pas</h2>
<p>Nous n’utilisons ni traceurs publicitaires ni outils d’analyse sur ce site. Le point d’humeur, le guide de respiration et le moteur d’urgence fonctionnent dans votre navigateur et ne nous envoient rien.</p>
<h2>Pourquoi nous utilisons vos informations</h2>
<p>Pour vous répondre, organiser des démonstrations, envoyer les e-mails d’accès anticipé ou de lettre d’information que vous avez demandés, et sécuriser le site. Nous ne vendons pas de données personnelles.</p>
<h2>Combien de temps nous les conservons</h2>
<p>Nous conservons les messages le temps nécessaire pour les traiter, et les coordonnées d’accès anticipé et de lettre d’information jusqu’à ce que vous demandiez leur suppression ou retiriez votre consentement en écrivant à <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
<h2>Qui peut les traiter</h2>
<p>Nous faisons appel à des prestataires de messagerie et d’hébergement pour faire fonctionner le site et recevoir les messages. Ils traitent les données selon nos instructions. Nous les listerons ici une fois confirmés.</p>
<h2>Vos droits</h2>
<p>Selon votre lieu de résidence, vous pouvez avoir le droit d’accéder à vos informations personnelles, de les corriger, de les supprimer ou de les exporter, de vous opposer à leur utilisation et de saisir une autorité de protection des données. Écrivez à <a href="mailto:{EMAIL}">{EMAIL}</a> et nous vous répondrons.</p>
<h2>Informations de santé</h2>
<p>Merci de ne pas envoyer d’informations de santé ou d’autres informations sensibles via ce site. En cas de danger immédiat, appelez votre numéro d’urgence local. Voir notre <a href="{href("emergency")}">moteur de numéros d’urgence</a>.</p>
<h2>Modifications</h2>
<p>Nous mettrons cette page à jour lorsque nos pratiques changeront, ainsi que la date ci-dessus.</p>"""
    legal("privacy", "privacy", "Privacy policy", "Politique de confidentialité",
          "How Kazi Health handles personal information on this website.", "Comment Kazi Health traite les informations personnelles sur ce site.", en, fr)


def terms():
    ctx.path = "terms"
    en = f"""<p>These terms cover your use of this website, run by {COMPANY} (“Kazi Health”). By using the site you agree to them.</p>
<h2>Not medical advice and not an emergency service</h2>
<p>Information on this site is general and is not medical advice, diagnosis or treatment. Kazi Health is not an emergency service and cannot send help. If you or someone else is in immediate danger, call your local emergency number.</p>
<h2>Emergency and crisis numbers</h2>
<p>Numbers come from a public reference list and from sources named on the page. They can be wrong or out of date. Always confirm locally. We are not responsible for numbers that are incorrect or unavailable.</p>
<h2>Using the site</h2>
<ul><li>Use the site lawfully and do not try to disrupt or gain unauthorised access to it.</li><li>Do not send us health or other sensitive personal information through the site.</li><li>Do not copy our content or logo in a way that suggests it is yours or is endorsed by us.</li></ul>
<h2>Our content</h2>
<p>The site, text, design, illustrations and logo belong to Kazi Health or its licensors. You may share links to our pages and quote short extracts with credit.</p>
<h2>Links to other sites</h2>
<p>We link to directories and sources run by others. We do not control them and are not responsible for their content.</p>
<h2>Limits of liability</h2>
<p>The site is provided “as is”. To the extent the law allows, Kazi Health is not liable for losses arising from your use of the site. Nothing here limits rights that cannot be limited by law.</p>
<h2>Changes and contact</h2>
<p>We may update these terms and will change the date above. Questions: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""
    fr = f"""<p>Ces conditions encadrent votre utilisation de ce site, exploité par {COMPANY} (« Kazi Health »). En utilisant le site, vous les acceptez.</p>
<h2>Ni conseil médical ni service d’urgence</h2>
<p>Les informations de ce site sont générales et ne constituent ni un avis médical, ni un diagnostic, ni un traitement. Kazi Health n’est pas un service d’urgence et ne peut pas envoyer de secours. Si vous ou une autre personne êtes en danger immédiat, appelez votre numéro d’urgence local.</p>
<h2>Numéros d’urgence et d’écoute</h2>
<p>Les numéros proviennent d’une liste de référence publique et des sources citées sur la page. Ils peuvent être erronés ou périmés. Confirmez-les toujours sur place. Nous ne sommes pas responsables des numéros incorrects ou indisponibles.</p>
<h2>Utilisation du site</h2>
<ul><li>Utilisez le site de façon légale et n’essayez ni de le perturber ni d’y accéder sans autorisation.</li><li>Ne nous envoyez pas d’informations de santé ou d’autres informations personnelles sensibles via le site.</li><li>Ne copiez pas notre contenu ou notre logo de manière à laisser croire qu’ils sont les vôtres ou qu’ils sont approuvés par nous.</li></ul>
<h2>Notre contenu</h2>
<p>Le site, les textes, le design, les illustrations et le logo appartiennent à Kazi Health ou à ses concédants. Vous pouvez partager des liens vers nos pages et citer de courts extraits en mentionnant la source.</p>
<h2>Liens vers d’autres sites</h2>
<p>Nous renvoyons vers des annuaires et sources gérés par des tiers. Nous ne les contrôlons pas et ne sommes pas responsables de leur contenu.</p>
<h2>Limites de responsabilité</h2>
<p>Le site est fourni « tel quel ». Dans la mesure permise par la loi, Kazi Health n’est pas responsable des pertes résultant de votre utilisation du site. Rien ici ne limite les droits qui ne peuvent pas l’être par la loi.</p>
<h2>Modifications et contact</h2>
<p>Nous pouvons mettre à jour ces conditions et modifierons la date ci-dessus. Questions : <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""
    legal("terms", "terms", "Terms of use", "Conditions d’utilisation", "The terms for using the Kazi Health website.", "Les conditions d’utilisation du site de Kazi Health.", en, fr)


def cookies():
    ctx.path = "cookies"
    en = """<p>This site does not set cookies and does not use advertising or analytics trackers.</p>
<h2>What is stored on your device</h2>
<p>To remember your choices, the site can save a few small items in your browser’s local storage. They never leave your device.</p>
<table class="plain-table"><thead><tr><th>Item</th><th>What it does</th><th>When it is saved</th></tr></thead><tbody>
<tr><td>kazi-theme</td><td>Remembers Night or Day</td><td>When you use the theme button</td></tr>
<tr><td>kazi-lang</td><td>Remembers English or French</td><td>When you use the language link</td></tr>
<tr><td>kazi-country</td><td>Remembers your country in the emergency finder</td><td>Only if you tick “Remember my country”</td></tr></tbody></table>
<h2>Offline copy</h2>
<p>To let the emergency finder work without a connection, your browser keeps a copy of some site files. You can clear it in your browser settings.</p>
<h2>Control</h2>
<p>You can clear stored items at any time in your browser settings. If we add analytics or other optional tools later, we will ask for your consent first and update this page.</p>"""
    fr = """<p>Ce site ne dépose aucun cookie et n’utilise ni traceurs publicitaires ni outils d’analyse.</p>
<h2>Ce qui est enregistré sur votre appareil</h2>
<p>Pour mémoriser vos choix, le site peut enregistrer quelques petits éléments dans le stockage local de votre navigateur. Ils ne quittent jamais votre appareil.</p>
<table class="plain-table"><thead><tr><th>Élément</th><th>Rôle</th><th>Quand il est enregistré</th></tr></thead><tbody>
<tr><td>kazi-theme</td><td>Mémorise Nuit ou Jour</td><td>Lorsque vous utilisez le bouton de thème</td></tr>
<tr><td>kazi-lang</td><td>Mémorise le français ou l’anglais</td><td>Lorsque vous utilisez le lien de langue</td></tr>
<tr><td>kazi-country</td><td>Mémorise votre pays dans le moteur d’urgence</td><td>Seulement si vous cochez « Mémoriser mon pays »</td></tr></tbody></table>
<h2>Copie hors connexion</h2>
<p>Pour que le moteur d’urgence fonctionne sans connexion, votre navigateur conserve une copie de certains fichiers du site. Vous pouvez la supprimer dans les réglages de votre navigateur.</p>
<h2>Contrôle</h2>
<p>Vous pouvez effacer les éléments enregistrés à tout moment dans les réglages de votre navigateur. Si nous ajoutons plus tard des outils d’analyse ou d’autres outils facultatifs, nous demanderons d’abord votre consentement et mettrons cette page à jour.</p>"""
    legal("cookies", "cookies", "Cookies and local storage", "Cookies et stockage local", "What this website stores on your device. No cookies and no trackers.", "Ce que ce site enregistre sur votre appareil. Aucun cookie et aucun traceur.", en, fr)


def accessibility():
    ctx.path = "accessibility"
    en = f"""<p>We want everyone to be able to use this site, including people who use screen readers, keyboards, magnification or voice control, and people on slow connections.</p>
<h2>Our target</h2>
<p>We aim to meet the Web Content Accessibility Guidelines (WCAG) 2.2 at level AA. We have not yet had an independent audit, so we do not claim conformance.</p>
<h2>What we have done</h2>
<ul><li>Text and controls are designed with contrast in mind in both the Night and Day themes.</li><li>Pages include a skip link and visible keyboard focus; interactive elements are being reviewed for complete keyboard operation.</li><li>Motion is disabled for people who request reduced motion.</li><li>Pages are available in English and French, and declare their language for screen readers.</li><li>Pictures have text descriptions, and decorative pictures are hidden from screen readers.</li><li>Buttons, menus, form controls and FAQ summaries have larger touch targets; inline links retain normal text sizing.</li></ul>
<h2>Known limits</h2>
<ul><li>We have not completed an independent accessibility audit or broad assistive-technology review, so we do not claim WCAG conformance.</li><li>French text has not yet been reviewed by a native speaker.</li><li>Some emergency data comes from external sources and links to pages we do not control.</li></ul>
<h2>Tell us about a barrier</h2>
<p>If something on this site is hard to use, write to <a href="mailto:{EMAIL}">{EMAIL}</a> and tell us the page and what happened. We will reply and work on a fix.</p>"""
    fr = f"""<p>Nous voulons que chacun puisse utiliser ce site, y compris les personnes qui utilisent un lecteur d’écran, un clavier, un agrandissement ou la commande vocale, et celles qui ont une connexion lente.</p>
<h2>Notre objectif</h2>
<p>Nous visons le respect des Règles pour l’accessibilité des contenus Web (WCAG) 2.2 au niveau AA. Nous n’avons pas encore fait réaliser d’audit indépendant et ne prétendons donc pas à la conformité.</p>
<h2>Ce que nous avons fait</h2>
<ul><li>Nous tenons compte du contraste des textes et des commandes dans les thèmes Nuit et Jour.</li><li>Les pages comportent un lien d’évitement et un focus clavier visible ; nous vérifions le fonctionnement complet au clavier des éléments interactifs.</li><li>Les animations sont désactivées lorsque la réduction des animations est demandée.</li><li>Les pages sont disponibles en français et en anglais, et déclarent leur langue aux lecteurs d’écran.</li><li>Les images ont des descriptions textuelles, et les images décoratives sont masquées aux lecteurs d’écran.</li><li>Les boutons, menus, champs et résumés de FAQ ont de grandes zones tactiles ; les liens intégrés au texte conservent une taille habituelle.</li></ul>
<h2>Limites connues</h2>
<ul><li>Nous n’avons pas réalisé d’audit d’accessibilité indépendant ni d’examen approfondi avec les technologies d’assistance ; nous ne revendiquons donc pas la conformité WCAG.</li><li>Le texte français n’a pas encore été relu par un locuteur natif.</li><li>Certaines données d’urgence proviennent de sources externes et renvoient vers des pages que nous ne contrôlons pas.</li></ul>
<h2>Signaler un obstacle</h2>
<p>Si quelque chose est difficile à utiliser sur ce site, écrivez à <a href="mailto:{EMAIL}">{EMAIL}</a> en précisant la page et ce qui s’est passé. Nous répondrons et travaillerons à une solution.</p>"""
    legal("access", "accessibility", "Accessibility statement", "Déclaration d’accessibilité", "Our commitment to an accessible Kazi Health website, what we have done and known limits.", "Notre engagement pour un site Kazi Health accessible, ce que nous avons fait et les limites connues.", en, fr)
