/* 1) Les notes (« Notes ») sont sorties du contenu et placées en bas à gauche de chaque slide,
      visibles au survol seulement (la vue speaker les affiche en entier).
   2) Boutons « Chapitre précédent / suivant » : les deux sur la première slide (page d'accueil du chapitre),
      « Chapitre suivant » aussi sur la dernière. */
(function () {
  document.querySelectorAll("#webslides > section").forEach(function (sec) {
    sec.querySelectorAll("details.teacher-notes").forEach(function (d) { sec.appendChild(d); d.classList.add("notes-flottantes"); });
  });
  var prec = document.querySelector(".nav-chapitre--prec"), suiv = document.querySelector(".nav-chapitre--suiv");
  function maj() {
    if (!window.ws) return;
    var i = window.ws.currentSlideI_, max = window.ws.maxSlide_;
    if (prec) prec.hidden = i !== 0;
    if (suiv) suiv.hidden = i !== 0 && i !== max - 1;
  }
  var w = document.getElementById("webslides");
  if (w) w.addEventListener("ws:slide-change", maj);
  window.addEventListener("load", function () { setTimeout(maj, 50); });
})();
