/* Slides PowerPoint reconstruites ({{< objet >}}), animations d'apparition, texte au clic suivant, touche M.

   - Chaque {{< objet >}} est posé dans la scène 16:9 de sa slide (mode scene=…), en % de la slide.
   - Animations reprises du PowerPoint : un objet avec apparait="2" n'apparaît qu'au 2e clic,
     un objet avec disparait="3" s'efface au 3e. → / Entrée / Espace / clic souris / flèche → à l'écran :
     étape suivante, puis slide suivante. ← (clavier ou écran) : étape précédente, puis slide précédente.
     En revenant d'une slide suivante, la slide s'affiche dans son état final (comme dans PowerPoint).
   - texte-clic (dans la ligne de mise en page) : on voit d'abord l'image, le texte arrive au clic suivant.
   - M (ou m) : masque / réaffiche le texte de toutes les slides, pour regarder l'image seule.
     Marche aussi depuis la vue speaker. */
(function () {
  if (window.__objetsPret) return; window.__objetsPret = true;
  var apercu = document.documentElement.classList.contains("apercu");
  var HORS_TEXTE = ".background, .scene, .capture__img, .split-image__media, .anim-cadre, .anim, .objet, .scene__texte, .capture__texte, script, style";

  // ---------- Préparation : objets dans leur scène, couche texte, étapes
  function preparer() {
    document.querySelectorAll("#webslides > section").forEach(function (sec) {
      if (sec._objetsPrets) return; sec._objetsPrets = true;
      var scene = sec.querySelector(":scope > .scene");
      sec.querySelectorAll(".objet").forEach(function (el) {
        if (!el.closest(".scene")) (scene || sec).appendChild(el);
      });
      [].forEach.call(sec.children, function (c) {
        if (c.matches(HORS_TEXTE) || c.tagName === "SPAN" || c.tagName === "FIGURE") return;
        c.classList.add("couche-texte");
      });
      sec.querySelectorAll(".objet--texte").forEach(function (el) { el.classList.add("couche-texte"); });
      var els = [].slice.call(sec.querySelectorAll("[data-apparait], [data-disparait], [data-accent], [data-chemin]"));
      if (els.length) {
        var n = 0;
        els.forEach(function (el) {
          el._acc = (el.dataset.accent || "").split(/\s+/).filter(Boolean).map(Number);
          el._ch = (el.dataset.chemin || "").split(";").filter(Boolean).map(function (t) { var p = t.split(":"); return [+p[0], +p[1], +p[2]]; });
          n = Math.max.apply(null, [n, +(el.dataset.apparait || 0), +(el.dataset.disparait || 0)].concat(el._acc, el._ch.map(function (c) { return c[0]; })));
        });
        sec._etapes = { els: els, max: n, k: 0 };
        montrer(sec, 0);
      }
    });
  }
  function montrer(sec, k, avance) {
    var e = sec._etapes; if (!e) return;
    e.k = k;
    var sc = sec.querySelector(".scene"), r = sc ? sc.getBoundingClientRect() : null;
    e.els.forEach(function (el) {
      var a = el.dataset.apparait != null ? +el.dataset.apparait : null;
      var d = el.dataset.disparait != null ? +el.dataset.disparait : null;
      el.classList.toggle("etape-cachee", !((a === null || k >= a) && (d === null || k < d)));
      if (el._ch.length) {                                  // trajectoire : déplacement cumulé jusqu'au clic k
        var dx = 0, dy = 0;
        el._ch.forEach(function (c) { if (c[0] <= k) { dx = c[1]; dy = c[2]; } });
        el.style.transform = (dx || dy) && r && r.width ? "translate(" + (dx * r.width) + "px, " + (dy * r.height) + "px)" : "";
      }
      if (avance && el._acc.indexOf(k) >= 0) {             // accent (pulsation) au clic k
        el.classList.remove("etape-accent"); void el.offsetWidth; el.classList.add("etape-accent");
      }
    });
  }

  // ---------- 1 % de la largeur de la slide, en px (tailles de texte), même sans unités cqw
  function mesurer() {
    document.querySelectorAll("#webslides .scene").forEach(function (sc) {
      var w = sc.getBoundingClientRect().width;
      if (w) sc.style.setProperty("--su", (w / 100) + "px");
    });
  }

  // ---------- Texte qui déborde de sa zone : réduit, comme l'ajustement automatique de PowerPoint
  function ajuster(sec) {
    if (!sec) return;
    sec.querySelectorAll(".objet[data-ajuster]").forEach(function (el) {
      var mini = parseFloat(el.dataset.ajuster) || 0.85, k = 1;
      el.style.setProperty("--ajuste", 1);
      if (!el.clientHeight) return;
      while (k > mini && (el.scrollHeight > el.clientHeight + 2 || el.scrollWidth > el.clientWidth + 2)) {
        k = Math.max(mini, k - 0.02); el.style.setProperty("--ajuste", k);
      }
    });
  }
  function rafraichir() { setTimeout(function () { mesurer(); ajuster(courante()); }, 30); }

  function courante() { return window.ws && window.ws.currentSlide_ && window.ws.currentSlide_.el; }

  // ---------- Arrivée sur une slide : état de départ (ou final si on revient en arrière)
  var precedente = null;
  function arrivee() {
    var i = window.ws && typeof window.ws.currentSlideI_ === "number" ? window.ws.currentSlideI_ : 0;
    var n = window.ws && window.ws.maxSlide_ ? window.ws.maxSlide_ : 0;
    var arriere = precedente !== null && i < precedente && !(precedente === n - 1 && i === 0);
    precedente = i;
    var cur = courante();
    document.querySelectorAll("#webslides > section").forEach(function (s) {
      var ici = s === cur;
      if (s.classList.contains("texte-clic")) s.classList.toggle("textes-caches", !(arriere && ici));
      if (s._etapes) montrer(s, arriere && ici ? s._etapes.max : 0);
    });
    rafraichir();
  }

  // ---------- Étape suivante / précédente (clavier, souris, flèches à l'écran, vue speaker)
  var etapeAnim = window.animEtape;
  window.animEtape = function (dir) {
    var s = courante();
    if (s && !apercu) {
      var a = s._anim, animDebut = !a || (a.k === 0 && a.phase !== "arriere");
      var e = s._etapes;
      if (dir > 0) {
        if (s.classList.contains("texte-clic") && s.classList.contains("textes-caches")) { s.classList.remove("textes-caches"); return true; }
        if (e && e.k < e.max) { montrer(s, e.k + 1, true); return true; }
      } else if (animDebut) {
        if (e && e.k > 0) { montrer(s, e.k - 1); return true; }
        if (s.classList.contains("texte-clic") && !s.classList.contains("textes-caches")) { s.classList.add("textes-caches"); return true; }
      }
    }
    return etapeAnim ? etapeAnim(dir) : false;
  };

  // clic souris sur la slide = étape suivante, puis slide suivante
  var ACTIFS = "a, button, input, textarea, select, label, video, audio, details, summary, iframe, .nav-chapitre, #navigation, .entete, .fil-ariane";
  document.addEventListener("click", function (e) {
    if (apercu || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (!e.target.closest || !e.target.closest("#webslides") || e.target.closest(ACTIFS)) return;
    var sel = window.getSelection && String(window.getSelection());
    if (sel) return;                                     // sélection de texte : pas de navigation
    if (!window.animEtape(1) && window.ws) window.ws.goNext();
  });
  // flèches ← → affichées à l'écran : elles passent par les étapes avant de changer de slide
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest("#next, #previous");
    if (!b || apercu) return;
    if (window.animEtape(b.id === "next" ? 1 : -1)) { e.preventDefault(); e.stopImmediatePropagation(); }
  }, true);

  // ---------- Touche M : masquer / réafficher le texte
  var badge, minuterie;
  window.basculerTextes = function () {
    var masque = document.body.classList.toggle("textes-masques");
    if (!badge) { badge = document.createElement("div"); badge.className = "textes-badge"; document.body.appendChild(badge); }
    badge.textContent = masque ? "Texte masqué — M pour le réafficher" : "Texte affiché";
    badge.classList.add("visible");
    clearTimeout(minuterie);
    minuterie = setTimeout(function () { if (!document.body.classList.contains("textes-masques")) badge.classList.remove("visible"); }, masque ? 1e9 : 1200);
    return masque;
  };
  window.addEventListener("keydown", function (e) {
    var t = e.target.tagName;
    if (t === "INPUT" || t === "TEXTAREA" || e.target.isContentEditable || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === "m" || e.key === "M") { e.preventDefault(); window.basculerTextes(); }
  }, true);

  preparer(); mesurer();
  document.addEventListener("DOMContentLoaded", function () { preparer(); mesurer(); });
  window.addEventListener("resize", rafraichir);
  window.addEventListener("load", rafraichir);
  if (document.fonts) document.fonts.ready.then(rafraichir);
  document.addEventListener("taille-texte", rafraichir);
  var w = document.getElementById("webslides");
  if (w) w.addEventListener("ws:slide-change", arrivee);
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", arrivee); else arrivee();
})();
