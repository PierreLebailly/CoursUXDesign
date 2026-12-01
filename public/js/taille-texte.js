/* ==========================================================================
   Réglage de la taille du texte : A− / A+ par pas de 2 px
   - boutons masqués, visibles au survol du coin haut-droit
   - réglage mémorisé pour TOUTE l'application (présentations, speaker,
     pages chapitres), et appliqué en direct aux autres onglets ouverts
   ========================================================================== */
(function () {
  // Un réglage distinct par type de page : slides, speaker, vignettes (accueil / chapitres)
  var TYPE = document.body.classList.contains("speaker-view") ? "speaker"
           : document.getElementById("webslides") ? "slides" : "vignettes";
  var LIBELLE = { slides: "Slides", speaker: "Speaker", vignettes: "Vignettes" }[TYPE];
  var CLE = "cours-ux:taille-texte:" + TYPE;
  var PAS = 2, MIN = -12, MAX = 24;

  // Mémorisation : un cookie (partagé par tous les ports de localhost, donc conservé
  // même si « hugo server » démarre sur un autre port) + localStorage (synchro entre onglets).
  var COOKIE = CLE.replace(/[^\w-]/g, "_");
  function lireCookie() {
    var m = document.cookie.match(new RegExp("(?:^|; )" + COOKIE + "=(-?\\d+)"));
    return m ? parseInt(m[1], 10) : null;
  }
  function lire() {
    var c = lireCookie();
    if (c !== null) return c;
    try { var v = parseInt(localStorage.getItem(CLE), 10); return isNaN(v) ? 0 : v; } catch (e) { return 0; }
  }
  function ecrire(v) {
    try { document.cookie = COOKIE + "=" + v + "; path=/; max-age=315360000; SameSite=Lax"; } catch (e) {}
    try { localStorage.setItem(CLE, String(v)); } catch (e) { /* navigation privée */ }
  }

  var delta = lire();

  // Éléments de texte ajustés (taille d'origine + delta)
  var CIBLES = [
    "#webslides section :is(h1,h2,h3,h4,h5,p,li,blockquote,td,th,figcaption,summary,dt,dd,pre)",
    ".speaker-view :is(.ligne-titre h1,.numero,.suivante,.speaker-content p,.speaker-content li,.speaker-content blockquote,.rubrique,.entete)",
    ".intro :is(h1,p), .intro__texte :is(p,li), .carte__titre, .carte__meta, .carte__bandeau"
  ].join(",");

  function appliquer() {
    document.documentElement.style.setProperty("--taille-delta", delta + "px");
    var els = Array.prototype.filter.call(document.querySelectorAll(CIBLES), function (el) {
      return !el.closest(".panneau") && !el.closest(".objet");   // panneau : --taille-delta ; objet PowerPoint : tailles fixes
    });
    // 1) tailles d'origine, mesurées sans aucun réglage (évite de cumuler parent + enfant)
    var aMesurer = els.filter(function (el) { return !el.dataset.tailleBase; });
    if (aMesurer.length) {
      els.forEach(function (el) { el.style.fontSize = ""; el.style.lineHeight = ""; });
      aMesurer.forEach(function (el) {
        var cs = getComputedStyle(el);
        el.dataset.tailleBase = parseFloat(cs.fontSize);
        // interligne d'origine en px ("normal" -> 1.2 x la taille)
        var lh = parseFloat(cs.lineHeight);
        el.dataset.interligneBase = isNaN(lh) ? 1.2 * parseFloat(cs.fontSize) : lh;
      });
    }
    // 2) application
    // l'interligne suit la taille dans la même proportion
    els.forEach(function (el) {
      if (!delta) { el.style.fontSize = ""; el.style.lineHeight = ""; return; }
      var base = parseFloat(el.dataset.tailleBase), taille = base + delta;
      el.style.fontSize = taille + "px";
      el.style.lineHeight = (parseFloat(el.dataset.interligneBase) * taille / base) + "px";
    });
    var val = document.querySelector(".taille-texte__valeur");
    if (val) val.textContent = (delta > 0 ? "+" : "") + delta + " px";
    document.dispatchEvent(new CustomEvent("taille-texte", { detail: delta }));
  }

  function changer(v) {
    delta = Math.max(MIN, Math.min(MAX, v));
    ecrire(delta);
    appliquer();
  }

  function construire() {
    var zone = document.createElement("div");
    zone.className = "taille-texte";
    zone.innerHTML =
      '<div class="taille-texte__boutons" role="group" aria-label="Taille du texte – ' + LIBELLE + '">' +
      '<span class="taille-texte__type">' + LIBELLE + '</span>' +
      '<button type="button" data-pas="-1" title="Réduire le texte (−2 px)" aria-label="Réduire la taille du texte">A<span>−</span></button>' +
      '<span class="taille-texte__valeur" aria-live="polite"></span>' +
      '<button type="button" data-pas="1" title="Agrandir le texte (+2 px)" aria-label="Augmenter la taille du texte">A<span>+</span></button>' +
      '<button type="button" data-pas="0" class="taille-texte__raz" title="Taille d\'origine" aria-label="Revenir à la taille d\'origine">↺</button>' +
      "</div>";
    zone.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b) return;
      e.stopPropagation();
      var p = parseInt(b.dataset.pas, 10);
      changer(p === 0 ? 0 : delta + p * PAS);
      b.blur();                                      // rend les flèches à WebSlides
    });
    // ne pas déclencher la navigation WebSlides en cliquant
    zone.addEventListener("mousedown", function (e) { e.stopPropagation(); });
    // Présentation : bouton « Tableau de bord » (adresse fournie par le fil d'Ariane, ligne du sujet en cours)
    var src = document.querySelector(".fil-slide__tdb");
    if (src) {
      var groupe = zone.querySelector(".taille-texte__boutons");
      var sep = document.createElement("span"); sep.className = "taille-texte__sep";
      var a = document.createElement("a");
      a.className = "taille-texte__tdb";
      a.href = src.getAttribute("href");
      a.title = "Tableau de bord : avancement du cours";
      a.textContent = "Tableau de bord";
      a.addEventListener("click", function (e) { e.stopPropagation(); });
      groupe.appendChild(sep); groupe.appendChild(a);
    }
    document.body.appendChild(zone);
  }

  // Réglage modifié dans un autre onglet (présentation <-> speaker)
  window.addEventListener("storage", function (e) {
    if (e.key === CLE) { delta = lire(); appliquer(); }
  });

  function init() { construire(); appliquer(); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
  // les polices web peuvent modifier les tailles calculées : on recalcule une fois chargées
  window.addEventListener("load", function () { setTimeout(appliquer, 60); });
})();
