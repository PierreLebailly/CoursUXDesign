/* « Retourner à la dernière lecture »
   - Sur une présentation : mémorise la page et la slide affichée.
   - Dans la vue speaker : mémorise aussi la position de défilement des notes.
   - Sur la page d'accueil : affiche le lien qui rouvre cette lecture.
   Stockage dans un cookie (partagé entre tous les ports de localhost, conservé un an),
   donc il survit à l'arrêt ou au redémarrage du serveur Hugo. */
(function () {
  if (window.self !== window.top) return;               // miniature « slide suivante » : ne rien mémoriser
  var NOM = "derniere-lecture";

  function lire() {
    var m = document.cookie.match(/(?:^|;\s*)derniere-lecture=([^;]*)/);
    if (!m) return null;
    try { return JSON.parse(decodeURIComponent(m[1])); } catch (e) { return null; }
  }
  function ecrire(o) {
    document.cookie = NOM + "=" + encodeURIComponent(JSON.stringify(o)) + "; path=/; max-age=31536000; SameSite=Lax";
  }
  function libelle() {                                   // « 13 · L'UX-IA / 05 · Anthropomorphisme »
    var f = document.querySelector(".fil-slide, .entete__deck");
    if (f) { f = f.cloneNode(true); var b = f.querySelector(".fil-slide__tdb"); if (b) b.remove(); }
    if (f) return f.textContent.replace(/^\s*UX Design\s*\/\s*/, "").replace(/\s+/g, " ").trim();
    return document.title.replace(/^Speaker — /, "").replace(/\s+—.*$/, "");
  }

  var b = document.body;
  var estSpeaker = b.classList.contains("speaker-view") && !b.classList.contains("speaker-chapitre");
  var estDeck = !!document.getElementById("webslides");

  // ---------- Mémoriser
  var derniere = "";
  function memoriser(n, y, titreSlide) {
    if (!n) return;
    var o = { page: location.pathname, slide: n, speaker: estSpeaker, y: Math.round(y || 0),
              sujet: libelle(), titre: titreSlide || "", quand: Date.now() };
    var cle = o.page + "|" + o.slide + "|" + o.y;
    if (cle === derniere) return;
    derniere = cle; ecrire(o);
    suivi(n);
  }

  // ---------- Tableau de bord : reporte la slide la plus avancée atteinte dans ce sujet
  //            (cookie « suivi-cours », clé = numéros du chemin : /13-ux-ia/05-x/ → « 13.05 »)
  function suivi(n) {
    try {
      var id = location.pathname.split("/").map(function (s) { var m = s.match(/^(\d+)-/); return m ? m[1] : ""; })
                 .filter(Boolean).join(".");
      if (!id) return;
      var m = document.cookie.match(/(?:^|;\s*)suivi-cours=([^;]*)/);
      var su = m ? JSON.parse(decodeURIComponent(m[1])) : {};
      if (su.a === 0) return;                            // suivi automatique désactivé dans le tableau de bord
      su.d = su.d || {};
      var e = su.d[id] || {};
      if (e.f || (e.s || 0) >= n) return;                // chapitre fait, ou déjà plus loin
      e.s = n; e.m = Date.now(); su.d[id] = e;
      document.cookie = "suivi-cours=" + encodeURIComponent(JSON.stringify(su)) + "; path=/; max-age=31536000; SameSite=Lax";
    } catch (err) {}
  }
  if (estDeck) {
    var depuisDeck = function () {
      if (!window.ws || typeof window.ws.currentSlideI_ !== "number") return;
      var sec = window.ws.currentSlide_ && window.ws.currentSlide_.el;
      var h = sec && sec.querySelector("h1, h2");
      memoriser(window.ws.currentSlideI_ + 1, 0, h ? h.textContent.trim() : "");
    };
    var w = document.getElementById("webslides");
    w.addEventListener("ws:slide-change", depuisDeck);
    window.addEventListener("load", function () { setTimeout(depuisDeck, 400); });
  }
  if (estSpeaker) {
    var depuisSpeaker = function () {
      var m = location.hash.match(/slide=(\d+)/);
      var n = m ? parseInt(m[1], 10) : 1;
      var h = document.querySelector('.speaker-note[data-slide="' + n + '"] .ligne-titre h1');
      memoriser(n, window.scrollY, h ? h.textContent.trim() : "");
    };
    // rouvrir au même endroit : #slide=7&y=1200 (lu tout de suite, avant que le speaker ne réécrive l'adresse)
    var m = location.hash.match(/[&?]y=(\d+)/);
    window.addEventListener("load", function () {
      setTimeout(function () {
        if (m) window.scrollTo(0, parseInt(m[1], 10));
        setInterval(depuisSpeaker, 1000);                // slide et défilement, une fois par seconde
      }, 600);
    });
  }

  // ---------- Page d'accueil : le lien
  var lien = document.querySelector(".entete__reprise");
  if (lien) {
    var o = lire();
    if (o && o.page && o.slide) {
      lien.href = o.page + "#slide=" + o.slide + (o.speaker && o.y ? "&y=" + o.y : "");
      var detail = lien.querySelector(".entete__reprise-detail");
      if (detail) detail.textContent = (o.sujet ? o.sujet + " · " : "") + "slide " + o.slide + (o.speaker ? " (speaker)" : "");
      lien.title = o.titre ? "« " + o.titre + " »" : "";
      lien.hidden = false;
    }
  }
})();
