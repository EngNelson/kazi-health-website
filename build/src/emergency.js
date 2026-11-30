/* Kazi Health emergency finder. Runs entirely in the browser; the country you pick is never sent anywhere. */
(function () {
  "use strict";
  var D = window.KAZI_EMERGENCY; if (!D) return;
  var doc = document, root = doc.documentElement;
  var L = (root.lang || "en").slice(0, 2) === "fr" ? "fr" : "en";
  var EMAIL = (window.KAZI_CONFIG && window.KAZI_CONFIG.contactEmail) || "contact@kazihealth.org";
  var $ = function (s, c) { return (c || doc).querySelector(s); };
  var $$ = function (s) { return Array.prototype.slice.call(doc.querySelectorAll(s)); };
  var names; try { names = new Intl.DisplayNames([L], { type: "region" }); } catch (e) { names = { of: function (c) { return c; } }; }
  var coll = new Intl.Collator(L);
  var I = {
    en: {
      regions: { africa: "Africa", americas: "Americas", asia: "Asia", europe: "Europe", oceania: "Oceania" },
      keys: { mobile: "From a mobile phone", police: "Police", ambulance: "Ambulance", fire: "Fire service", traffic: "Traffic police", coast: "Coast guard or sea rescue", child: "Child helpline", crisis: "Mental health or crisis line", dv: "Domestic violence", poison: "Poison control", tourist: "Tourist police", rescue: "Rescue", health: "Health advice (not an emergency)", missing: "Missing children", deaf: "Text or SMS relay for deaf people", civil: "Civil protection", gendarmerie: "Gendarmerie", capetown: "Emergencies in Cape Town", nationalguard: "National guard" },
      any: "Any emergency", anyHint: "Police, ambulance and fire", emergency: "Emergency numbers", crisis: "Crisis and emotional support",
      other: "Other useful numbers", copy: "Copy", copied: "Copied", call: "Call", text: "Text", chat: "Chat online", free: "Free", hours: "Open",
      confirmed: "Confirmed", ref: "From a public reference list. Confirm locally.", source: "Source",
      checked: "Reference list read", publicRef: "Public reference list (Wikipedia)", ituRef: "ITU national number database",
      noCrisis: "We do not have a confirmed crisis line for this country yet. These directories list helplines by country:",
      refCrisis: "Mental health line from the public reference list. Please confirm it locally.",
      notice: "Numbers can change. Emergency numbers below are from a public reference list read on {d}; they have not all been verified with local authorities. Cross-check with local emergency services when safe. Crisis lines marked Confirmed were checked against the source shown. If you or someone else is in immediate danger, call the emergency number first. Kazi Health is not an emergency service.",
      wrong: "Report a wrong number", print: "Print this card", pick: "Choose a country to see its numbers.",
      shown: function (n) { return n + (n === 1 ? " country" : " countries"); }, none: "No country matches. Try another spelling.",
      directories: "Find a Helpline", bw: "Befrienders Worldwide", iasp: "IASP crisis centres"
    },
    fr: {
      regions: { africa: "Afrique", americas: "Amériques", asia: "Asie", europe: "Europe", oceania: "Océanie" },
      keys: { mobile: "Depuis un mobile", police: "Police", ambulance: "Ambulance", fire: "Pompiers", traffic: "Police de la route", coast: "Garde côtière ou secours en mer", child: "Ligne d’aide à l’enfance", crisis: "Ligne de santé mentale ou de crise", dv: "Violences conjugales", poison: "Centre antipoison", tourist: "Police touristique", rescue: "Secours", health: "Conseil santé (non urgent)", missing: "Enfants disparus", deaf: "SMS ou relais pour personnes sourdes", civil: "Protection civile", gendarmerie: "Gendarmerie", capetown: "Urgences au Cap", nationalguard: "Garde nationale" },
      any: "Toute urgence", anyHint: "Police, ambulance et pompiers", emergency: "Numéros d’urgence", crisis: "Crise et soutien émotionnel",
      other: "Autres numéros utiles", copy: "Copier", copied: "Copié", call: "Appeler", text: "SMS", chat: "Discuter en ligne", free: "Gratuit", hours: "Ouvert",
      confirmed: "Confirmé", ref: "Issu d’une liste de référence publique. À confirmer sur place.", source: "Source",
      checked: "Liste de référence consultée", publicRef: "Liste de référence publique (Wikipedia)", ituRef: "Base de données de l’UIT",
      noCrisis: "Nous n’avons pas encore de ligne de crise confirmée pour ce pays. Ces annuaires recensent les lignes d’écoute par pays :",
      refCrisis: "Ligne de santé mentale issue de la liste de référence publique. Veuillez la confirmer sur place.",
      notice: "Les numéros peuvent changer. Les numéros d’urgence ci-dessous proviennent d’une liste de référence publique consultée le {d} ; ils n’ont pas tous été vérifiés auprès des autorités locales. Vérifiez-les auprès des services d’urgence locaux lorsque cela est possible. Les lignes d’écoute marquées Confirmé ont été vérifiées auprès de la source indiquée. En cas de danger immédiat, appelez d’abord le numéro d’urgence. Kazi Health n’est pas un service d’urgence.",
      wrong: "Signaler un numéro erroné", print: "Imprimer cette fiche", pick: "Choisissez un pays pour voir ses numéros.",
      shown: function (n) { return n + " pays"; }, none: "Aucun pays ne correspond. Essayez une autre orthographe.",
      directories: "Find a Helpline", bw: "Befrienders Worldwide", iasp: "Centres de crise IASP"
    }
  }[L];

  var C = D.countries;
  var list = Object.keys(C).map(function (iso) { return { iso: iso, name: names.of(iso) || iso, r: C[iso].r }; });
  list.sort(function (a, b) { return coll.compare(a.name, b.name); });
  var state = { iso: null, need: null, region: "all", q: "" };

  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function norm(s) { return s.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase(); }
  function tel(n) { return "tel:" + String(n).replace(/[^\d+*#]/g, ""); }
  function main(rec) { return (rec.g && rec.g[0]) || (rec.p && rec.p[0]) || (rec.a && rec.a[0]) || ""; }
  function fmtDate(iso) { try { return new Date(iso + "T12:00:00Z").toLocaleDateString(L, { day: "numeric", month: "long", year: "numeric" }); } catch (e) { return iso; } }

  var listEl = $("#country-list"), countEl = $("#country-count"), resultEl = $("#result"), search = $("#country-search"), rememberEl = $("#remember");

  function renderList() {
    var q = norm(state.q), out = [];
    list.forEach(function (c) {
      if (state.region !== "all" && c.r !== state.region) return;
      if (q && norm(c.name).indexOf(q) === -1 && c.iso.toLowerCase() !== q) return;
      out.push(c);
    });
    listEl.innerHTML = out.map(function (c) {
      var m = main(C[c.iso]);
      return '<li><button type="button" data-iso="' + c.iso + '"' + (c.iso === state.iso ? ' aria-current="true"' : "") + ">" +
        "<span>" + esc(c.name) + "</span>" + (m ? "<small>" + esc(m) + "</small>" : "") + "</button></li>";
    }).join("") || '<li class="result-empty" style="padding:16px">' + I.none + "</li>";
    countEl.textContent = I.shown(out.length);
  }

  function callRow(label, hint, nums, cls) {
    var h = '<div class="callrow"><div class="what">' + esc(label) + (hint ? "<small>" + esc(hint) + "</small>" : "") + "</div>";
    nums.forEach(function (n) {
      h += '<a class="call ' + (cls || "") + '" href="' + tel(n) + '" aria-label="' + esc(I.call + " " + label + " " + n) + '">' + esc(n) + "</a>" +
        '<button type="button" class="copy" data-copy="' + esc(n) + '" aria-label="' + esc(I.copy + " " + n) + '">' + I.copy + "</button>";
    });
    return h + "</div>";
  }

  function emergencyBlock(rec) {
    var h = '<h3 class="sec-title">' + I.emergency + "</h3>";
    if (rec.g) h += callRow(I.any, I.anyHint, rec.g, "danger");
    [["p", "police"], ["a", "ambulance"], ["f", "fire"]].forEach(function (k) { if (rec[k[0]]) h += callRow(I.keys[k[1]], "", rec[k[0]], rec.g ? "alt" : "danger"); });
    var extra = (rec.o || []).filter(function (x) { return x[0] !== "crisis"; });
    if (extra.length) {
      h += '<h3 class="sec-title">' + I.other + "</h3>";
      extra.forEach(function (x) { h += callRow(I.keys[x[0]] || x[0], "", [x[1]], "alt"); });
    }
    return h;
  }

  function crisisBlock(rec) {
    var h = '<h3 class="sec-title">' + I.crisis + "</h3>", shown = false;
    (rec.c || []).forEach(function (c) {
      shown = true;
      var label = c[L] || c.en;
      h += '<div class="callrow"><div class="what">' + esc(label) + "<small>" +
        (c.hrs ? I.hours + " " + esc(c.hrs) : "") + (c.free ? " · " + I.free : "") + "</small>" +
        '<span class="badge ' + (c.ok ? "ok" : "ref") + '">' + (c.ok ? I.confirmed + " " + fmtDate(D.updated) : I.ref) + "</span>" +
        (c.ok && c.src ? ' <a class="small" href="' + esc(c.src) + '" rel="noopener">' + I.source + "</a>" : "") + "</div>" +
        '<a class="call" href="' + tel(c.num) + '" aria-label="' + esc(I.call + " " + label + " " + c.num) + '">' + esc(c.num) + "</a>" +
        '<button type="button" class="copy" data-copy="' + esc(c.num) + '" aria-label="' + esc(I.copy + " " + c.num) + '">' + I.copy + "</button>" +
        (c.num2 ? '<a class="call alt" href="' + tel(c.num2) + '">' + esc(c.num2) + "</a>" : "") +
        (c.text ? '<a class="call alt" href="sms:' + String(c.text).replace(/[^\d+]/g, "") + '" aria-label="' + esc(I.text + " " + c.text) + '">' + I.text + " " + esc(c.text) + "</a>" : "") +
        (c.chat ? '<a class="call alt" href="' + esc(c.chat) + '" rel="noopener">' + I.chat + "</a>" : "") + "</div>";
    });
    var have = (rec.c || []).map(function (c) { return c.num.replace(/\D/g, ""); });
    (rec.o || []).filter(function (x) { return x[0] === "crisis" && have.indexOf(x[1].replace(/\D/g, "")) === -1; }).forEach(function (x) {
      shown = true;
      h += '<div class="callrow"><div class="what">' + I.keys.crisis + "<small>" + I.refCrisis + "</small></div>" +
        '<a class="call" href="' + tel(x[1]) + '">' + esc(x[1]) + "</a>" +
        '<button type="button" class="copy" data-copy="' + esc(x[1]) + '" aria-label="' + esc(I.copy + " " + x[1]) + '">' + I.copy + "</button></div>";
    });
    if (!shown) h += "<p>" + I.noCrisis + "</p>";
    return h;
  }

  function renderResult() {
    if (!state.iso) { resultEl.innerHTML = '<p class="result-empty">' + I.pick + "</p>"; return; }
    var rec = C[state.iso], name = names.of(state.iso) || state.iso;
    var crisisFirst = state.need === "crisis" || state.need === "talk";
    var blocks = crisisFirst ? [crisisBlock(rec), emergencyBlock(rec)] : [emergencyBlock(rec), crisisBlock(rec)];
    var h = "<h2>" + esc(name) + '</h2><p class="meta">' + I.regions[rec.r] + " · " + I.checked + " " + fmtDate(D.updated) + "</p>" + blocks.join("");
    h += '<div class="dirs no-print"><a class="btn ghost small" href="' + esc(D.reference.url) + '" rel="noopener noreferrer">' + I.publicRef + '</a><a class="btn ghost small" href="' + esc(D.ituReference.url) + '" rel="noopener noreferrer">' + I.ituRef + '</a><a class="btn ghost small" href="https://findahelpline.com/" rel="noopener noreferrer">' + I.directories + '</a><a class="btn ghost small" href="https://www.befrienders.org/" rel="noopener noreferrer">' + I.bw + '</a><a class="btn ghost small" href="https://www.iasp.info/crisis-centres-helplines/" rel="noopener noreferrer">' + I.iasp + "</a></div>";
    h += '<p class="small muted" style="margin-top:18px">' + esc(I.notice.replace("{d}", fmtDate(D.updated))) + "</p>";
    h += '<div class="tools no-print"><button type="button" class="chip-btn" id="print-btn">' + I.print + '</button><a class="chip-btn" href="mailto:' + EMAIL + "?subject=" + encodeURIComponent("Emergency number correction: " + name) + '">' + I.wrong + "</a></div>";
    h += '<p class="printonly">kazihealthtechnologies.com/' + L + "/emergency/ · " + esc(name) + "</p>";
    resultEl.innerHTML = h;
    var pb = $("#print-btn"); if (pb) pb.addEventListener("click", function () { window.print(); });
  }

  function choose(iso, scroll) {
    if (!C[iso]) return;
    state.iso = iso; renderList(); renderResult();
    try { history.replaceState(null, "", location.pathname + location.search + "#" + iso); } catch (e) {}
    if (rememberEl && rememberEl.checked) { try { localStorage.setItem("kazi-country", iso); } catch (e) {} }
    if (scroll) {
      resultEl.setAttribute("tabindex", "-1"); resultEl.focus({ preventScroll: true });
      resultEl.scrollIntoView({ behavior: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" });
    }
  }

  listEl.addEventListener("click", function (e) { var b = e.target.closest("button[data-iso]"); if (b) choose(b.getAttribute("data-iso"), true); });
  resultEl.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-copy]"); if (!b) return;
    var v = b.getAttribute("data-copy"), orig = b.textContent;
    var done = function () { b.textContent = I.copied; setTimeout(function () { b.textContent = orig; }, 2000); };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(v).then(done, done); else done();
  });
  search.addEventListener("input", function () { state.q = search.value; renderList(); });
  $$("[data-region]").forEach(function (b) {
    b.addEventListener("click", function () {
      state.region = b.getAttribute("data-region");
      $$("[data-region]").forEach(function (x) { x.setAttribute("aria-pressed", x === b ? "true" : "false"); });
      renderList();
    });
  });
  $$("[data-need]").forEach(function (b) {
    b.addEventListener("click", function () {
      var v = b.getAttribute("data-need"); state.need = state.need === v ? null : v;
      $$("[data-need]").forEach(function (x) { x.setAttribute("aria-pressed", x.getAttribute("data-need") === state.need ? "true" : "false"); });
      renderResult();
      if (!state.iso) search.focus();
    });
  });
  if (rememberEl) rememberEl.addEventListener("change", function () {
    try { if (rememberEl.checked && state.iso) localStorage.setItem("kazi-country", state.iso); else if (!rememberEl.checked) localStorage.removeItem("kazi-country"); } catch (e) {}
  });

  var qn = /[?&]need=(danger|crisis|talk)/.exec(location.search);
  if (qn) { state.need = qn[1]; var nb = doc.querySelector('[data-need="' + qn[1] + '"]'); if (nb) nb.setAttribute("aria-pressed", "true"); }
  var hash = location.hash.replace("#", "").toUpperCase(), saved = null;
  try { saved = localStorage.getItem("kazi-country"); } catch (e) {}
  if (!/^[A-Z]{2}$/.test(hash) || !C[hash]) hash = null;
  if (rememberEl && saved && C[saved]) rememberEl.checked = true;
  renderList();
  if (hash) choose(hash, false); else if (saved && C[saved] && rememberEl && rememberEl.checked) choose(saved, false); else renderResult();
})();
