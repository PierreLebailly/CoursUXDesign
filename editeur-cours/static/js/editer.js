/* ==========================================================================
   Bouton crayon ✎ dans la boîte à outils (coin haut-droit)
   Ouvre le fichier Markdown de la page dans l'éditeur local (editeur.py),
   positionné sur la slide affichée. Présent uniquement avec « hugo server ».
   ========================================================================== */
(function () {
  var source = document.body.dataset.source;
  if (!source || window.self !== window.top) return;     // pas de fichier, ou miniature dans un iframe

  var PORT = parseInt(location.port || "80", 10) + 2;    // éditeur = port de Hugo + 2
  var BASE = location.protocol + "//" + location.hostname + ":" + PORT;
  var estSlides = !!document.getElementById("webslides");

  function slideCourante() {
    var note = document.querySelector(".speaker-note:not([hidden])");   // vue speaker
    if (note) return parseInt(note.dataset.slide, 10) || 1;
    var m = location.hash.match(/slide=(\d+)/);                         // présentation WebSlides
    return m ? parseInt(m[1], 10) : 1;
  }

  function message(texte) {
    var el = document.querySelector(".editer-message");
    if (!el) { el = document.createElement("div"); el.className = "editer-message"; document.body.appendChild(el); }
    el.innerHTML = texte;
    el.classList.add("visible");
    clearTimeout(el._t);
    el._t = setTimeout(function () { el.classList.remove("visible"); }, 5000);
  }

  function ouvrir() {
    var retour = location.origin + location.pathname + (estSlides ? "" : location.search + location.hash);
    var url = BASE + "/editer?fichier=" + encodeURIComponent(source) +
              "&slide=" + slideCourante() +
              "&retour=" + encodeURIComponent(retour) + (estSlides ? "&ancre=1" : "");
    fetch(BASE + "/ping", { cache: "no-store" })
      .then(function (r) { if (!r.ok) throw new Error(); location.href = url; })
      .catch(function () {
        message("L'éditeur n'est pas lancé.<br>Dans un terminal, à la racine du site :<br><code>python3 editeur.py</code>");
      });
  }

  var zone = document.querySelector(".taille-texte__boutons");
  if (!zone) return;
  var sep = document.createElement("span");
  sep.className = "taille-texte__sep";
  var b = document.createElement("button");
  b.type = "button";
  b.className = "taille-texte__editer";
  b.title = "Modifier le Markdown de cette slide";
  b.setAttribute("aria-label", "Modifier le fichier Markdown");
  b.innerHTML = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zm17.71-10.21a1 1 0 0 0 0-1.41l-2.34-2.34a1 1 0 0 0-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z"/></svg>';
  // le gestionnaire de taille-texte ignore ce bouton (pas de data-pas) : on gère le clic ici
  b.addEventListener("click", function (e) { e.stopPropagation(); b.blur(); ouvrir(); });
  zone.appendChild(sep);
  zone.appendChild(b);
})();
