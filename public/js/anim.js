/* Animations « état de départ → état d'arrivée » (shortcode anim) — pilotées comme un lecteur.
   Arrivée sur la slide : en attente.
   →  1er clic : lecture normale · 2e clic : saut à la fin · 3e clic : étape ou slide suivante.
   ←  1er clic : lecture inversée (même vitesse) · 2e clic : saut au début de l'animation · 3e clic : slide précédente.
   Espace : pause / reprise (animations et vidéos). En pause, ← rejoue à l'envers, → reprend vers la fin.
   La vue speaker passe par la même logique (window.animEtape, window.animPause). */
(function () {
  if (window.__animPret) return; window.__animPret = true;

  var ALIAS = { opacite: "o", "opacité": "o", opacity: "o", echelle: "s", "échelle": "s", scale: "s", rotation: "r",
                gauche: "left", haut: "top", largeur: "width", hauteur: "height", droite: "right", bas: "bottom" };
  function lire(txt) {
    var o = {};
    (txt || "").trim().split(/[\s,;]+/).forEach(function (t) {
      var m = t.match(/^([a-zéè]+)\s*[=:]\s*(-?[\d.]+)([a-z%]*)$/i);
      if (!m) return;
      var k = m[1].toLowerCase(); k = ALIAS[k] || k;
      o[k] = { v: parseFloat(m[2]), u: m[3] };
    });
    return o;
  }
  function val(st, k, def, unite) { return st[k] ? st[k].v + (st[k].u || unite) : def; }
  function transfo(st) {
    return "translate(" + val(st, "x", "0px", "px") + "," + val(st, "y", "0px", "px") + ") scale(" +
      (st.s ? st.s.v : 1) + ") rotate(" + val(st, "r", "0deg", "deg") + ")";
  }

  // Applique un état ; animé avec l'API Web Animations (pause / reprise possibles).
  // Renvoie une promesse résolue à la fin du mouvement.
  function appliquer(el, st, duree, delai) {
    var cible = { transform: transfo(st), opacity: String(st.o ? st.o.v : 1) };
    var cs = getComputedStyle(el), depart = { transform: cs.transform === "none" ? "none" : cs.transform, opacity: cs.opacity };
    if (el._a) { el._a.cancel(); el._a = null; }
    el.style.transition = "none";
    el.style.transform = cible.transform; el.style.opacity = cible.opacity;
    if (!duree || !el.animate) return Promise.resolve();
    el._a = el.animate([depart, cible], { duration: duree * 1000, delay: (delai || 0) * 1000, easing: "ease-in-out", fill: "backwards" });
    return el._a.finished.catch(function () {});
  }

  var sections = [];
  function preparer() {
    document.querySelectorAll("#webslides > section").forEach(function (sec) {
      if (sec._anim) return;
      var els = [].slice.call(sec.querySelectorAll(".anim"));
      if (!els.length) return;
      els.forEach(function (el) {
        el._debut = lire(el.dataset.debut); el._fin = lire(el.dataset.fin);
        el._etape = parseFloat(el.dataset.etape) || 1;
        el._duree = parseFloat(el.dataset.duree) || 1; el._delai = parseFloat(el.dataset.delai) || 0;
        el._cles = [{ etape: el._etape, st: el._fin, duree: el._duree, delai: el._delai }];
        if (el.dataset.puis) el._cles.push({ etape: parseFloat(el.dataset.etapePuis) || el._etape + 1, st: lire(el.dataset.puis),
                                            duree: parseFloat(el.dataset.dureePuis) || el._duree, delai: 0 });
        if (el.dataset.place === "image") {           // calé sur l'image de la slide
          sec.appendChild(el); el.classList.add("anim--place", "anim--image"); sec._caler = true;
        } else if (el.dataset.place) {                // positionné sur la slide elle-même
          sec.appendChild(el); el.classList.add("anim--place");
          var p = lire(el.dataset.place);
          ["left", "top", "width", "height", "right", "bottom"].forEach(function (k) { if (p[k]) el.style[k] = p[k].v + (p[k].u || "%"); });
        }
      });
      var etapes = [].concat.apply([], els.map(function (e) { return e._cles.map(function (c) { return c.etape; }); }))
        .filter(function (v, i, a) { return a.indexOf(v) === i; }).sort(function (a, b) { return a - b; });
      sec._anim = { els: els, etapes: etapes, k: 0, pause: false, phase: "debut" };
      sections.push(sec);
      etat(sec, 0, false);
    });
  }

  function etat(sec, k, anime) {
    var a = sec._anim; a.k = k; a.retour = false; reprendreVisuel(sec, false);
    if (sec._caler) caler(sec);
    a.els.forEach(function (el) {
      var jeton = el._jeton = (el._jeton || 0) + 1;      // annule un enchaînement précédent
      var atteintes = el._cles.filter(function (c) { return a.etapes.indexOf(c.etape) < k; });
      var video = el.querySelector("video");
      if (video) { if (atteintes.length) { if (anime) { video.currentTime = 0; video.play().catch(function () {}); } } else { video.pause(); video.currentTime = 0; } }
      if (!atteintes.length) { appliquer(el, el._debut, anime ? el._cles[0].duree : 0, 0); return; }
      var der = atteintes[atteintes.length - 1].etape;
      // plusieurs images-clés sur la même étape : jouées l'une après l'autre
      var chaine = anime ? atteintes.filter(function (c) { return c.etape === der; }) : [atteintes[atteintes.length - 1]];
      (function suite(i) {
        if (i >= chaine.length || el._jeton !== jeton) return;
        var c = chaine[i];
        appliquer(el, c.st, anime ? c.duree : 0, anime && i === 0 ? c.delai : 0).then(function () { suite(i + 1); });
      })(0);
    });
  }

  // ---------- Pause / reprise (Espace)
  function enCours(sec) {
    var r = { anims: [], videos: [] };
    sec._anim.els.forEach(function (el) {
      if (el._a && (el._a.playState === "running" || el._a.playState === "paused")) r.anims.push(el._a);
      var v = el.querySelector("video"); if (v && v.currentTime > 0 && !v.ended && !(v.duration && v.currentTime >= v.duration - 0.05)) r.videos.push(v);
    });
    return r;
  }
  var badge;
  function reprendreVisuel(sec, enPause) {
    sec._anim.pause = enPause;
    if (!badge) { badge = document.createElement("div"); badge.className = "anim-pause"; badge.textContent = "⏸  Pause — Espace pour reprendre"; document.body.appendChild(badge); }
    badge.classList.toggle("visible", enPause);
  }
  window.animPause = function () {
    var sec = courante(); if (!sec) return false;
    var r = enCours(sec);
    if (!r.anims.length && !r.videos.length) return false;
    if (!sec._anim.pause) {
      r.anims.forEach(function (x) { x.pause(); }); r.videos.forEach(function (v) { v.pause(); });
      reprendreVisuel(sec, true);
    } else {
      r.anims.forEach(function (x) { x.play(); }); r.videos.forEach(function (v) { v.play().catch(function () {}); });
      reprendreVisuel(sec, false);
    }
    return true;
  };

  // place="image" : les calques sont regroupés dans un cadre posé exactement sur l'image
  // de la slide ; ce qui sort de l'image est masqué (objets qui entrent par le bord).
  function caler(sec) {
    var img = sec.querySelector(".capture__img img, .split-image__media img, .scene > .scene__fond");
    var bg = sec.querySelector(":scope > .background");
    var rs = sec.getBoundingClientRect(), r = img ? img.getBoundingClientRect() : (bg ? bg.getBoundingClientRect() : rs);
    if (!r.width) return;
    var cadre = sec.querySelector(":scope > .anim-cadre");
    if (!cadre) {
      cadre = document.createElement("div"); cadre.className = "anim-cadre"; sec.appendChild(cadre);
      sec.querySelectorAll(":scope > .anim--image").forEach(function (el) {
        cadre.appendChild(el);
        var z = lire(el.dataset.zone);              // zone="gauche=22% haut=0% largeur=56% hauteur=100%" (en % de l'image)
        el.style.left = z.left ? z.left.v + "%" : "0"; el.style.top = z.top ? z.top.v + "%" : "0";
        el.style.width = z.width ? z.width.v + "%" : "100%"; el.style.height = z.height ? z.height.v + "%" : "100%";
      });
    }
    cadre.style.left = (r.left - rs.left) + "px"; cadre.style.top = (r.top - rs.top) + "px";
    cadre.style.width = r.width + "px"; cadre.style.height = r.height + "px";
  }
  window.addEventListener("resize", function () { sections.forEach(function (s) { if (s._caler) caler(s); }); });
  window.addEventListener("load", function () { sections.forEach(function (s) { if (s._caler) caler(s); }); });

  function courante() {
    if (!window.ws) return null;
    // WebSlides réordonne les slides dans la page (bouclage) : on passe par sa slide courante
    var s = window.ws.currentSlide_ && window.ws.currentSlide_.el;
    return s && s._anim ? s : null;
  }
  // dir = +1 (avancer) ou -1 (revenir). Renvoie true si une animation a consommé la touche.
  // Rejoue la dernière étape à l'envers, à la même vitesse, jusqu'à l'état qui la précède
  function retour(sec) {
    var a = sec._anim, k = a.k, jeu = sec._jeu = (sec._jeu || 0) + 1, proms = [];
    a.retour = true;
    a.els.forEach(function (el) {
      el._jeton = (el._jeton || 0) + 1;
      var cles = el._cles.filter(function (c) { return a.etapes.indexOf(c.etape) === k - 1; });
      if (!cles.length) return;
      var avant = el._cles.filter(function (c) { return a.etapes.indexOf(c.etape) < k - 1; });
      var cible = avant.length ? avant[avant.length - 1].st : el._debut;
      var d = cles.reduce(function (s, c) { return s + c.duree; }, 0);
      var v = el.querySelector("video"); if (v && !avant.length) { v.pause(); v.currentTime = 0; }
      proms.push(appliquer(el, cible, d, 0));
    });
    Promise.all(proms).then(function () { if (sec._jeu === jeu && a.k === k) etat(sec, k - 1, false); });
  }
  // Chaque slide animée suit un cycle de lecture, comme un lecteur :
  //   arrivée : en attente (phase "debut")
  //   →  : lecture normale ("avant")      → encore : saut à la fin ("fin")      → encore : étape / slide suivante
  //   ←  : lecture inversée ("arriere")   ← encore : saut au début ("debut")    ← encore : slide précédente
  window.animEtape = function (dir) {
    var sec = courante(); if (!sec) return false;
    var a = sec._anim, r = enCours(sec);
    if (a.pause && a.k > 0 && (r.anims.length || r.videos.length)) {
      // en pause : ← rejoue vers le début de l'étape, → reprend vers la fin (même vitesse)
      var debut = a.retour ? a.cible : a.k - 1;
      reprendreVisuel(sec, false);
      r.videos.forEach(function (v) { if (dir > 0) v.play().catch(function () {}); else v.currentTime = 0; });
      a.phase = dir > 0 ? "avant" : "arriere"; a.cible = a.k - 1;
      if (!r.anims.length) { if (dir < 0) { etat(sec, debut, false); a.phase = "debut"; } return true; }
      var jeu = sec._jeu = (sec._jeu || 0) + 1, versFin = dir > 0, k = a.k;
      // pendant un retour (a.retour), les animations vont de la fin vers le début : on inverse le sens
      r.anims.forEach(function (x) { x.playbackRate = (versFin !== !!a.retour) ? 1 : -1; x.play(); });
      if (!versFin || a.retour) {
        a.els.forEach(function (el) { el._jeton = (el._jeton || 0) + 1; });   // pas d'enchaînement automatique
        Promise.all(r.anims.map(function (x) { return x.finished.catch(function () {}); })).then(function () {
          if (sec._jeu === jeu && a.k === k) etat(sec, versFin ? k : k - 1, false);
        });
      }
      return true;
    }
    if (dir > 0) {
      if (a.k > 0 && (a.phase === "avant" || a.phase === "arriere")) {   // 2e clic : saut à la fin
        sec._jeu = (sec._jeu || 0) + 1; etat(sec, a.k, false); a.phase = "fin";
        a.els.forEach(function (el) { var v = el.querySelector("video"); if (v && v.duration) { v.pause(); v.currentTime = v.duration; } });
        return true;
      }
      if (a.k < a.etapes.length) { etat(sec, a.k + 1, true); a.phase = "avant"; return true; }
      return false;                                                     // 3e clic : slide suivante
    }
    if (a.phase === "arriere") {                                        // 2e clic : saut au début de l'animation
      sec._jeu = (sec._jeu || 0) + 1; etat(sec, a.cible, false); a.phase = "debut"; return true;
    }
    if (a.k > 0) { a.cible = a.k - 1; retour(sec); a.phase = "arriere"; return true; }   // 1er clic : lecture inversée
    return false;                                                       // 3e clic : slide précédente
  };

  window.addEventListener("keydown", function (e) {
    var t = e.target.tagName; if (t === "INPUT" || t === "TEXTAREA" || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.key === " " || e.code === "Space") {
      if (window.animPause()) { e.preventDefault(); e.stopImmediatePropagation(); return; }
      if (window.animEtape(1)) { e.preventDefault(); e.stopImmediatePropagation(); }
      return;                                          // sinon : comportement normal de WebSlides
    }
    var avance = ["ArrowRight", "Enter", "PageDown"].indexOf(e.key) >= 0, recule = ["ArrowLeft", "PageUp"].indexOf(e.key) >= 0;
    if (!avance && !recule) return;
    if (window.animEtape(avance ? 1 : -1)) { e.preventDefault(); e.stopImmediatePropagation(); return; }
    if (e.key === "Enter" && window.ws) { e.preventDefault(); window.ws.goNext(); }
  }, true);

  document.addEventListener("DOMContentLoaded", preparer);
  if (document.readyState !== "loading") preparer();
  var w = document.getElementById("webslides");
  if (w) w.addEventListener("ws:slide-change", function () {
    sections.forEach(function (s) { s._jeu = (s._jeu || 0) + 1; etat(s, 0, false); s._anim.phase = "debut"; });
  });
})();
