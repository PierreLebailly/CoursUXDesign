/* ==========================================================================
   Bouton crayon ✎ dans la boîte à outils (coin haut-droit)
   Ouvre le fichier Markdown de la page dans l'éditeur intégré à serveurHugoUX.py,
   positionné sur la slide affichée. Présent uniquement avec « hugo server ».
   ========================================================================== */
(function () {
  var source = document.body.dataset.source;
  if (!source || window.self !== window.top) return;     // pas de fichier, ou miniature dans un iframe

  var PORT = parseInt(location.port || "80", 10) + 1;    // éditeur = serveurHugoUX.py, port de Hugo + 1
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

  // nouvelOnglet = false : l'éditeur remplace la page, « Enregistrer et revenir » y ramène
  // nouvelOnglet = true  : l'éditeur s'ouvre à côté, la présentation se met à jour à chaque enregistrement
  function ouvrir(nouvelOnglet) {
    var retour = location.origin + location.pathname + (estSlides ? "" : location.search + location.hash);
    var url = BASE + "/editer?fichier=" + encodeURIComponent(source) +
              "&slide=" + slideCourante() +
              "&retour=" + encodeURIComponent(retour) + (estSlides ? "&ancre=1" : "") +
              (nouvelOnglet ? "&onglet=1" : "");
    // l'onglet est ouvert tout de suite (sinon le navigateur bloque la fenêtre), puis rempli ;
    // c'est toujours le même onglet « editeur-cours » qui est réutilisé
    var onglet = nouvelOnglet ? window.open("", "editeur-cours") : null;
    fetch(BASE + "/ping", { cache: "no-store" })
      .then(function (r) {
        if (!r.ok) throw new Error();
        if (onglet) { onglet.location.href = url; onglet.focus(); } else { location.href = url; }
      })
      .catch(function () {
        if (onglet) onglet.close();
        message("L'éditeur n'est pas disponible.<br>Dans un terminal, à la racine du site :<br><code>python3 serveurHugoUX.py</code>");
      });
  }

  // Raccourci clavier : E (ou e) ouvre l'éditeur dans cette page, sur la slide affichée
  document.addEventListener("keydown", function (e) {
    if (e.key !== "e" && e.key !== "E") return;
    if (e.ctrlKey || e.metaKey || e.altKey || e.isComposing || e.repeat) return;
    var c = e.target;
    if (c && (c.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(c.tagName))) return;   // saisie en cours
    e.preventDefault();
    ouvrir(false);
  });

  var zone = document.querySelector(".taille-texte__boutons");
  if (!zone) return;
  var sep = document.createElement("span");
  sep.className = "taille-texte__sep";
  function bouton(classe, titre, svg, nouvelOnglet) {
    var b = document.createElement("button");
    b.type = "button";
    b.className = classe;
    b.title = titre;
    b.setAttribute("aria-label", titre);
    b.innerHTML = '<svg viewBox="0 0 24 24" width="16" height="16" aria-hidden="true"><path fill="currentColor" d="' + svg + '"/></svg>';
    // le gestionnaire de taille-texte ignore ces boutons (pas de data-pas) : on gère le clic ici
    b.addEventListener("click", function (e) { e.stopPropagation(); b.blur(); ouvrir(nouvelOnglet); });
    return b;
  }
  zone.appendChild(sep);
  zone.appendChild(bouton("taille-texte__editer", "Modifier le Markdown de cette slide, dans cette page (E)",
    "M3 17.25V21h3.75L17.81 9.94l-3.75-3.75L3 17.25zm17.71-10.21a1 1 0 0 0 0-1.41l-2.34-2.34a1 1 0 0 0-1.41 0l-1.83 1.83 3.75 3.75 1.83-1.83z", false));
  zone.appendChild(bouton("taille-texte__editer taille-texte__onglet", "Modifier dans un nouvel onglet (la présentation se met à jour)",
    "M19 19H5V5h7V3H5a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7h-2v7zM14 3v2h3.59l-9.83 9.83 1.41 1.41L19 6.41V10h2V3h-7z", true));
})();
