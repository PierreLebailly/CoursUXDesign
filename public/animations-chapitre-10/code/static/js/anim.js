/* Animations « état de départ → état d'arrivée » (shortcode anim)
   Entrée / → / Espace : joue l'étape suivante de la slide ; quand il n'y en a plus, slide suivante.
   ←                    : revient à l'état de départ ; s'il y est déjà, slide précédente.
   Les flèches de la vue speaker passent par la même logique (window.animEtape). */
(function () {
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
  function appliquer(el, st, duree, delai) {
    el.style.transition = duree ? "transform " + duree + "s ease-in-out " + delai + "s, opacity " + duree + "s ease-in-out " + delai + "s" : "none";
    el.style.transform = "translate(" + val(st, "x", "0px", "px") + "," + val(st, "y", "0px", "px") + ") scale(" +
      (st.s ? st.s.v : 1) + ") rotate(" + val(st, "r", "0deg", "deg") + ")";
    el.style.opacity = st.o ? st.o.v : 1;
  }

  var sections = [];
  function preparer() {
    document.querySelectorAll("#webslides > section").forEach(function (sec) {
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
      var etapes = [].concat.apply([], els.map(function (e) { return e._cles.map(function (c) { return c.etape; }); })).filter(function (v, i, a) { return a.indexOf(v) === i; }).sort(function (a, b) { return a - b; });
      sec._anim = { els: els, etapes: etapes, k: 0 };
      sections.push(sec);
      etat(sec, 0, false);
    });
  }
  function etat(sec, k, anime) {
    var a = sec._anim; a.k = k;
    if (sec._caler) caler(sec);
    a.els.forEach(function (el) {
      clearTimeout(el._t);
      var atteintes = el._cles.filter(function (c) { return a.etapes.indexOf(c.etape) < k; });
      var video = el.querySelector("video");
      if (video) { if (atteintes.length) { if (anime) { video.currentTime = 0; video.play().catch(function () {}); } } else { video.pause(); video.currentTime = 0; } }
      if (!atteintes.length) { appliquer(el, el._debut, anime ? el._cles[0].duree : 0, 0); return; }
      var der = atteintes[atteintes.length - 1].etape;
      // plusieurs images-clés sur la même étape : jouées l'une après l'autre
      var chaine = anime ? atteintes.filter(function (c) { return c.etape === der; }) : [atteintes[atteintes.length - 1]];
      var i = 0;
      (function suite() {
        var c = chaine[i];
        appliquer(el, c.st, anime ? c.duree : 0, anime && i === 0 ? c.delai : 0);
        i++;
        if (i < chaine.length) el._t = setTimeout(suite, (c.duree + (i === 1 ? c.delai : 0)) * 1000 + 40);
      })();
    });
  }
  // place="image" : les calques sont regroupés dans un cadre posé exactement sur l'image
  // de la slide ; ce qui sort de l'image est masqué (objets qui entrent par le bord).
  function caler(sec) {
    var img = sec.querySelector(".capture__img img, .split-image__media img");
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
  window.animEtape = function (dir) {
    var sec = courante(); if (!sec) return false;
    var a = sec._anim;
    if (dir > 0 && a.k < a.etapes.length) { etat(sec, a.k + 1, true); return true; }
    if (dir < 0 && a.k > 0) { etat(sec, 0, true); return true; }
    return false;
  };

  window.addEventListener("keydown", function (e) {
    var t = e.target.tagName; if (t === "INPUT" || t === "TEXTAREA" || e.metaKey || e.ctrlKey || e.altKey) return;
    var avance = ["ArrowRight", "Enter", " ", "PageDown"].indexOf(e.key) >= 0, recule = ["ArrowLeft", "PageUp"].indexOf(e.key) >= 0;
    if (!avance && !recule) return;
    if (window.animEtape(avance ? 1 : -1)) { e.preventDefault(); e.stopImmediatePropagation(); return; }
    if (e.key === "Enter" && window.ws) { e.preventDefault(); window.ws.goNext(); }
  }, true);

  document.addEventListener("DOMContentLoaded", preparer);
  if (document.readyState !== "loading") preparer();
  var w = document.getElementById("webslides");
  if (w) w.addEventListener("ws:slide-change", function () { sections.forEach(function (s) { if (s !== courante()) etat(s, 0, false); }); var c = courante(); if (c) etat(c, 0, false); });
})();
