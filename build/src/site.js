/* Kazi Health site behaviour. No third-party scripts, no analytics, no tracking. */
(function () {
  "use strict";
  var doc = document, root = doc.documentElement;
  var L = (root.lang || "en").slice(0, 2) === "fr" ? "fr" : "en";
  var cfg = window.KAZI_CONFIG || {};
  var ROOT = (doc.body && doc.body.getAttribute("data-root")) || "";
  var $ = function (s, c) { return (c || doc).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); };

  var T = {
    en: {
      themeToDay: "Switch to Day theme", themeToNight: "Switch to Night theme",
      readingTools: "Reading tools", contents: "On this page", textSize: "Text size", smallerText: "Decrease text size", largerText: "Increase text size", readingProgress: "Reading progress",
      copied: "Link copied", required: "This field is required.",
      badEmail: "Enter an email address like name@example.com.", consent: "Please tick the box to continue.",
      sending: "Sending your message…",
      newsletterPending: "Please check your inbox and confirm your email address to finish subscribing.",
      newsletterConfirmed: "Your email is confirmed. You are subscribed to Kazi Health updates.",
      mailOpened: "Your email app should open with your message ready. Press send there to finish. If nothing opens, write to ",
      sent: "Thank you. Your submission has been received.",
      failed: "We could not send this from the page. Please email ",
      formFallback: "No online form service is connected yet. Your email app will open; the message is sent only if you press Send there.",
      start: "Start breathing guide", pause: "Pause", in: "Breathe in", hold: "Hold", out: "Breathe out",
      ready: "Ready when you are", started: "Breathing guide started", paused: "Breathing guide paused",
      filterCount: function (n) { return n + (n === 1 ? " item shown" : " items shown"); },
      moods: {
        great: ["Good to hear. Notice what is helping today and keep a little of it for tomorrow.", "Read our latest", "blog/"],
        okay: ["Okay is a fine place to be. A slow breath or a short walk can help keep things steady.", "Try the breathing guide", "#breathe"],
        low: ["Low days feel heavy. You do not have to fix everything right now. Small things count: water, rest, a message to someone you trust.", "Find someone to talk to", "emergency/?need=talk"],
        anxious: ["That sounds uncomfortable. Slowing your breath can help your body settle. Try one round with us.", "Try the breathing guide", "#breathe"],
        overwhelmed: ["Thank you for saying so. You do not have to carry this alone. If you feel unsafe or might hurt yourself, get help now.", "Get help now", "emergency/?need=crisis"]
      }
    },
    fr: {
      themeToDay: "Passer au thème Jour", themeToNight: "Passer au thème Nuit",
      readingTools: "Outils de lecture", contents: "Sur cette page", textSize: "Taille du texte", smallerText: "Réduire la taille du texte", largerText: "Augmenter la taille du texte", readingProgress: "Progression de lecture",
      copied: "Lien copié", required: "Ce champ est obligatoire.",
      badEmail: "Saisissez une adresse e-mail de type nom@exemple.com.", consent: "Cochez la case pour continuer.",
      sending: "Envoi de votre message…",
      newsletterPending: "Consultez votre boîte de réception et confirmez votre adresse e-mail pour terminer l’inscription.",
      newsletterConfirmed: "Votre adresse e-mail est confirmée. Vous êtes inscrit(e) aux actualités de Kazi Health.",
      mailOpened: "Votre application de messagerie devrait s’ouvrir avec votre message prêt. Appuyez sur envoyer pour terminer. Si rien ne s’ouvre, écrivez à ",
      sent: "Merci. Votre demande a bien été reçue.",
      failed: "Nous n’avons pas pu envoyer ce message depuis la page. Écrivez-nous à ",
      formFallback: "Aucun service d’envoi de formulaire n’est encore connecté. Votre messagerie va s’ouvrir ; le message ne sera envoyé que si vous appuyez sur Envoyer.",
      start: "Démarrer le guide de respiration", pause: "Pause", in: "Inspirez", hold: "Retenez", out: "Expirez",
      ready: "Quand vous voulez", started: "Guide de respiration démarré", paused: "Guide de respiration en pause",
      filterCount: function (n) { return n + (n === 1 ? " élément affiché" : " éléments affichés"); },
      moods: {
        great: ["Ça fait plaisir à lire. Repérez ce qui vous aide aujourd’hui et gardez-en un peu pour demain.", "Lire nos derniers articles", "blog/"],
        okay: ["Aller « à peu près bien » est un bon endroit où se trouver. Une respiration lente ou une courte marche aide à rester stable.", "Essayer le guide de respiration", "#breathe"],
        low: ["Les jours sans énergie pèsent lourd. Vous n’avez pas à tout régler maintenant. Les petites choses comptent : un verre d’eau, du repos, un message à quelqu’un de confiance.", "Trouver quelqu’un à qui parler", "emergency/?need=talk"],
        anxious: ["Cela semble inconfortable. Ralentir votre respiration peut aider votre corps à se calmer. Essayez un cycle avec nous.", "Essayer le guide de respiration", "#breathe"],
        overwhelmed: ["Merci de l’avoir dit. Vous n’avez pas à porter cela seul(e). Si vous vous sentez en danger ou pensez vous faire du mal, demandez de l’aide maintenant.", "Obtenir de l’aide maintenant", "emergency/?need=crisis"]
      }
    }
  }[L];
  var EMAIL = cfg.contactEmail || "contact@kazihealth.org";

  /* theme toggle (WEB-01) */
  var tbtn = $("#theme-toggle");
  function themeLabel() {
    var light = root.getAttribute("data-theme") === "light";
    if (!tbtn) return;
    tbtn.setAttribute("aria-label", light ? T.themeToNight : T.themeToDay);
    tbtn.setAttribute("aria-pressed", light ? "true" : "false");
    var ic = $(".ic", tbtn); if (ic) ic.textContent = light ? "☾" : "☀";
  }
  if (tbtn) {
    themeLabel();
    tbtn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "light" ? "dark" : "light";
      root.setAttribute("data-theme", next);
      try { localStorage.setItem("kazi-theme", next); } catch (e) {}
      themeLabel();
    });
  }

  /* remember language choice */
  $$("[data-lang]").forEach(function (a) {
    a.addEventListener("click", function () { try { localStorage.setItem("kazi-lang", a.getAttribute("data-lang")); } catch (e) {} });
  });

  /* mobile menu (WEB-10) */
  var mbtn = $("#menu-btn"), nav = $("#nav");
  if (mbtn && nav) {
    var closeMenu = function (ret) { nav.classList.remove("open"); mbtn.setAttribute("aria-expanded", "false"); if (ret) mbtn.focus(); };
    mbtn.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      mbtn.setAttribute("aria-expanded", open ? "true" : "false");
      if (open) { var a = $("a", nav); if (a) a.focus(); }
    });
    doc.addEventListener("keydown", function (e) { if (e.key === "Escape" && nav.classList.contains("open")) closeMenu(true); });
    window.addEventListener("resize", function () { if (window.innerWidth > 1200) closeMenu(false); });
  }

  /* tabs (WEB-05) */
  $$(".tabs").forEach(function (tr) {
    var tabs = $$('[role="tab"]', tr), panels = $$('[role="tabpanel"]', tr);
    function select(i, focus) {
      tabs.forEach(function (t, j) {
        var on = i === j;
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.tabIndex = on ? 0 : -1;
        panels[j].hidden = !on;
      });
      if (focus) tabs[i].focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener("click", function () { select(i, false); });
      t.addEventListener("keydown", function (e) {
        var n = tabs.length, k = e.key, j = null;
        if (k === "ArrowRight") j = (i + 1) % n; else if (k === "ArrowLeft") j = (i - 1 + n) % n;
        else if (k === "Home") j = 0; else if (k === "End") j = n - 1;
        if (j !== null) { e.preventDefault(); select(j, true); }
      });
    });
    select(0, false);
  });

  /* night check-in (WEB-03): nothing is stored or sent */
  var reply = $("#checkin-reply");
  if (reply) {
    $$('input[name="mood"]').forEach(function (inp) {
      inp.addEventListener("change", function () {
        var m = T.moods[inp.value]; if (!m) return;
        var href = m[2].charAt(0) === "#" ? m[2] : ROOT + L + "/" + m[2];
        reply.innerHTML = "";
        var p = doc.createElement("p"); p.textContent = m[0];
        var a = doc.createElement("a"); a.className = "btn small" + (inp.value === "overwhelmed" ? " warn" : "");
        a.href = href; a.textContent = m[1];
        reply.appendChild(p); reply.appendChild(a);
      });
    });
  }

  /* breathing guide (WEB-04): 4 in, 4 hold, 6 out. Paused on load. */
  $$("[data-breath]").forEach(function (box) {
    var btn = $("button", box), label = $(".phase", box), live = $(".sr", box), timer = null, running = false;
    var seq = [["in", 4], ["hold", 4], ["out", 6]], idx = 0;
    var reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    function setPhase(name, secs) {
      box.setAttribute("data-phase", name);
      box.style.setProperty("--dur", name === "hold" ? "0s" : secs + "s");
      label.textContent = T[name];
    }
    function step() {
      if (!running) return;
      var s = seq[idx]; setPhase(s[0], reduce ? 0 : s[1]);
      timer = setTimeout(function () { idx = (idx + 1) % seq.length; step(); }, s[1] * 1000);
    }
    function stop() { running = false; clearTimeout(timer); box.setAttribute("data-phase", "idle"); label.textContent = T.ready; btn.textContent = T.start; btn.setAttribute("aria-pressed", "false"); }
    btn.addEventListener("click", function () {
      if (running) { stop(); if (live) live.textContent = T.paused; return; }
      running = true; idx = 0; btn.textContent = T.pause; btn.setAttribute("aria-pressed", "true");
      if (live) live.textContent = T.started; step();
    });
    stop();
  });

  /* filters: blog (WEB-06) and FAQ */
  $$("[data-filter-root]").forEach(function (rootEl) {
    var chips = $$("[data-filter]", rootEl), items = $$("[data-item]", rootEl), q = $("[data-search]", rootEl);
    var count = $("[data-count]", rootEl), empty = $("[data-empty]", rootEl), cur = "all";
    function apply() {
      var term = q ? q.value.trim().toLowerCase() : "", n = 0;
      items.forEach(function (it) {
        var tags = (it.getAttribute("data-tags") || "").split(" ");
        var ok = (cur === "all" || tags.indexOf(cur) > -1) && (!term || it.textContent.toLowerCase().indexOf(term) > -1);
        it.hidden = !ok; if (ok) n++;
      });
      if (count) count.textContent = T.filterCount(n);
      if (empty) empty.hidden = n !== 0;
    }
    chips.forEach(function (c) {
      c.addEventListener("click", function () {
        cur = c.getAttribute("data-filter");
        chips.forEach(function (x) { x.setAttribute("aria-pressed", x === c ? "true" : "false"); });
        try { history.replaceState(null, "", cur === "all" ? location.pathname + location.search : "#topic=" + cur); } catch (e) {}
        apply();
      });
    });
    if (q) q.addEventListener("input", apply);
    var m = /topic=([\w-]+)/.exec(location.hash);
    if (m) { var c = chips.filter(function (x) { return x.getAttribute("data-filter") === m[1]; })[0]; if (c) c.click(); }
    apply();
  });

  /* copy link (WEB-11) */
  $$("[data-copy-link]").forEach(function (b) {
    var live = $(".sr", b.parentNode), orig = b.textContent;
    b.addEventListener("click", function () {
      var done = function () {
        b.textContent = T.copied; if (live) live.textContent = T.copied;
        setTimeout(function () { b.textContent = orig; if (live) live.textContent = ""; }, 3000);
      };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(location.href).then(done, done); else done();
    });
  });

  /* Long-form reading tools: section links, progress and a comfortable text-size option. */
  $$(".article .prose").forEach(function (prose) {
    var headings = $$("h2", prose);
    if (headings.length) {
      var nav = doc.createElement("nav"); nav.className = "reading-toc"; nav.setAttribute("aria-label", T.contents);
      var details = doc.createElement("details");
      var summary = doc.createElement("summary"); summary.textContent = T.contents; details.appendChild(summary);
      var list = doc.createElement("ol");
      headings.forEach(function (heading, i) {
        var slug = heading.textContent.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "") || "section";
        heading.id = heading.id || ("reading-" + slug + "-" + (i + 1));
        heading.tabIndex = -1;
        var li = doc.createElement("li"), link = doc.createElement("a");
        link.href = "#" + heading.id; link.textContent = heading.textContent;
        li.appendChild(link); list.appendChild(li);
      });
      details.appendChild(list);
      nav.appendChild(details);
      prose.parentNode.insertBefore(nav, prose);
    }

    var tools = doc.createElement("div"); tools.className = "reading-tools";
    tools.setAttribute("role", "group"); tools.setAttribute("aria-label", T.readingTools);
    var sizeLabel = doc.createElement("span"); sizeLabel.className = "reading-size-label"; sizeLabel.textContent = T.textSize;
    var sizeControls = doc.createElement("div"); sizeControls.className = "reading-size-controls";
    var smaller = doc.createElement("button"), larger = doc.createElement("button");
    smaller.type = larger.type = "button"; smaller.className = larger.className = "chip-btn reading-size-btn";
    smaller.textContent = "A−"; larger.textContent = "A+";
    smaller.setAttribute("aria-label", T.smallerText); larger.setAttribute("aria-label", T.largerText);
    smaller.disabled = true;
    smaller.addEventListener("click", function () { prose.removeAttribute("data-text-size"); smaller.disabled = true; larger.disabled = false; scheduleProgress(); });
    larger.addEventListener("click", function () { prose.setAttribute("data-text-size", "large"); smaller.disabled = false; larger.disabled = true; scheduleProgress(); });
    sizeControls.appendChild(smaller); sizeControls.appendChild(larger);
    var meter = doc.createElement("div"); meter.className = "reading-meter"; meter.setAttribute("role", "progressbar");
    meter.setAttribute("aria-label", T.readingProgress); meter.setAttribute("aria-valuemin", "0"); meter.setAttribute("aria-valuemax", "100"); meter.setAttribute("aria-valuenow", "0");
    var fill = doc.createElement("span"); meter.appendChild(fill);
    tools.appendChild(sizeLabel); tools.appendChild(sizeControls); tools.appendChild(meter);
    prose.parentNode.insertBefore(tools, prose);
    var frame = 0;
    function updateProgress() {
      frame = 0;
      var top = prose.getBoundingClientRect().top + window.scrollY;
      var percent = Math.round(Math.max(0, Math.min(100, (window.scrollY + window.innerHeight - top) / Math.max(1, prose.scrollHeight) * 100)));
      fill.style.width = percent + "%"; meter.setAttribute("aria-valuenow", String(percent));
    }
    function scheduleProgress() { if (!frame) frame = window.requestAnimationFrame(updateProgress); }
    window.addEventListener("scroll", scheduleProgress, { passive: true });
    window.addEventListener("resize", scheduleProgress);
    updateProgress();
  });

  /* forms (WEB-08): posts to cfg.formEndpoint when set, otherwise opens the visitor's email app */
  function clearErrors(form) {
    $$(".err", form).forEach(function (e) { e.remove(); });
    $$("[aria-invalid]", form).forEach(function (e) { e.removeAttribute("aria-invalid"); e.removeAttribute("aria-describedby"); });
  }
  function fieldError(el, msg) {
    el.setAttribute("aria-invalid", "true");
    var e = doc.createElement("p"); e.className = "err"; e.id = (el.id || el.name) + "-err"; e.textContent = msg;
    el.setAttribute("aria-describedby", e.id);
    (el.closest(".field") || el.parentNode).appendChild(e);
  }
  $$("form[data-form]").forEach(function (form) {
    if (!cfg.formEndpoint) {
      var fallbackNote = doc.createElement("p");
      fallbackNote.className = "form-fallback-note small";
      fallbackNote.textContent = T.formFallback;
      var submit = $('button[type="submit"]', form);
      if (submit) submit.parentNode.insertBefore(fallbackNote, submit);
      else form.appendChild(fallbackNote);
    }
    form.setAttribute("novalidate", "");
    form.addEventListener("submit", function (ev) {
      ev.preventDefault(); clearErrors(form);
      var first = null, data = {};
      $$("input, select, textarea", form).forEach(function (el) {
        if (!el.name || el.type === "submit") return;
        if (el.type === "radio") { if (el.checked) data[el.name] = el.value; return; }
        if (el.type === "checkbox") { data[el.name] = el.checked; if (el.required && !el.checked) { fieldError(el, T.consent); first = first || el; } return; }
        data[el.name] = el.value.trim();
        if (el.required && !el.value.trim()) { fieldError(el, T.required); first = first || el; }
        else if (el.type === "email" && el.value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(el.value.trim())) { fieldError(el, T.badEmail); first = first || el; }
      });
      if (first) { first.focus(); return; }
      var done = $("[data-done]", form.parentNode);
      var show = function (msg) { if (done) { done.textContent = msg; done.hidden = false; done.setAttribute("tabindex", "-1"); done.focus(); } };
      if (data.website) { show(T.sent); return; }
      var type = form.getAttribute("data-form"), subject = form.getAttribute("data-subject") || "Kazi Health";
      if (cfg.formEndpoint) {
        if (form.getAttribute("aria-busy") === "true") return;
        var submitButton = $('button[type="submit"]', form);
        form.setAttribute("aria-busy", "true");
        if (submitButton) submitButton.disabled = true;
        show(T.sending);
        data.type = type; data.lang = L;
        fetch(cfg.formEndpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(data) })
          .then(function (r) { if (!r.ok) throw new Error("bad"); return r.json(); })
          .then(function (result) { form.reset(); show(result && result.status === "confirmation_required" ? T.newsletterPending : T.sent); })
          .catch(function () { show(T.failed + EMAIL + "."); })
          .then(function () { form.removeAttribute("aria-busy"); if (submitButton) submitButton.disabled = false; });
        return;
      }
      var lines = [];
      Object.keys(data).forEach(function (k) { if (k !== "website" && k !== "consent" && data[k] !== "") lines.push(k + ": " + data[k]); });
      lines.push("", "(Sent from the Kazi Health website, " + L + ")");
      location.href = "mailto:" + EMAIL + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(lines.join("\n"));
      show(T.mailOpened + EMAIL + ".");
    });
  });
  if (new URLSearchParams(window.location.search).get("newsletter") === "confirmed") {
    var newsletterForm = $("form[data-form=\"newsletter\"]");
    var newsletterStatus = newsletterForm && $("[data-done]", newsletterForm.parentNode);
    if (newsletterStatus) { newsletterStatus.textContent = T.newsletterConfirmed; newsletterStatus.hidden = false; }
  }

  /* Reversible scroll reveals across all pages; reduced-motion users see content at rest. */
  var revealNodes = $$("#main > section:not(.home-hero):not(.about-hero), #main > article, #main .article-card, #main .prose > p, #main .prose > h2, #main .prose > ul, #main .prose > ol, #main .prose > table, #main .prose > .pull, #main .about-values .col-rule, #main .about-roadmap .col-rule, #main .home-copy h1, #main .home-copy .home-lead, #main .home-copy .home-actions, #main .about-copy h1, #main .about-copy .lead, #main .about-copy .about-actions");
  var motionPreference = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (revealNodes.length && !motionPreference && "IntersectionObserver" in window) {
    var motionTitles = $$(".home-title, .about-title");
    motionTitles.forEach(function (motionTitle) {
      var titleText = motionTitle.textContent.trim();
      motionTitle.setAttribute("aria-label", titleText);
      motionTitle.textContent = "";
      titleText.split(/\s+/).forEach(function (word, index) {
        if (index) motionTitle.appendChild(document.createTextNode(" "));
        var wordNode = document.createElement("span");
        wordNode.className = "motion-word";
        wordNode.setAttribute("aria-hidden", "true");
        wordNode.style.setProperty("--word-index", index);
        wordNode.textContent = word;
        motionTitle.appendChild(wordNode);
      });
    });
    revealNodes.forEach(function (node, index) {
      node.classList.add("scroll-reveal");
      if (node.closest(".prose")) {
        node.classList.add("text-reveal");
        node.style.setProperty("--text-reveal-delay", Math.min(index % 6, 5) * 35 + "ms");
      }
    });
    root.classList.add("motion-ready");
    var revealObserver = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        entry.target.classList.toggle("is-visible", entry.isIntersecting);
      });
    }, { threshold: 0.08, rootMargin: "-40px 0px -40px 0px" });
    revealNodes.forEach(function (node) { revealObserver.observe(node); });
  }

  /* sign in: opens the real login once cfg.authUrl is set */
  var si = $("form[data-signin]");
  if (si) {
    var notice = $("#signin-notice");
    if (cfg.authUrl && notice) notice.hidden = true;
    si.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var role = ($('input[name="role"]:checked', si) || {}).value || "patient";
      if (cfg.authUrl) location.href = cfg.authUrl + (cfg.authUrl.indexOf("?") > -1 ? "&" : "?") + "role=" + encodeURIComponent(role);
      else if (notice) { notice.hidden = false; notice.setAttribute("tabindex", "-1"); notice.focus(); }
    });
  }

  /* offline support: caches the site so the emergency finder still opens without a connection */
  if ("serviceWorker" in navigator && /^https?:$/.test(location.protocol)) {
    window.addEventListener("load", function () { navigator.serviceWorker.register(ROOT + "sw.js").catch(function () {}); });
  }
})();
