/* Tableau de bord du cours
   - Temps prévu : budget de chaque partie réparti au prorata des slides (ou « duree » imposée).
   - Saisie : slide en cours, temps passé, fait. Stockage dans le cookie « suivi-cours »
     (partagé entre tous les ports de localhost, conservé un an, comme « derniere-lecture »).
   - derniere-lecture.js reporte automatiquement la slide affichée pendant la présentation. */
(function () {
  var D = JSON.parse(document.getElementById("tdb-donnees").textContent);
  var NOM = "suivi-cours";

  // ---------- Stockage
  function lireBrut() {
    var m = document.cookie.match(/(?:^|;\s*)suivi-cours=([^;]*)/);
    return m ? m[1] : "";
  }
  function lire() {
    try { var o = JSON.parse(decodeURIComponent(lireBrut())); return o && typeof o === "object" ? o : {}; }
    catch (e) { return {}; }
  }
  var etat = lire(); etat.d = etat.d || {};
  var brutConnu = lireBrut();
  function ecrire() {
    document.cookie = NOM + "=" + encodeURIComponent(JSON.stringify(etat)) + "; path=/; max-age=31536000; SameSite=Lax";
    brutConnu = lireBrut();
  }
  function entree(id) { return etat.d[id] || (etat.d[id] = {}); }
  function nettoyer(id) {
    var e = etat.d[id]; if (!e) return;
    if (!e.s && !e.f && !e.t) delete etat.d[id];
  }

  // ---------- Formats
  function duree(min) {                                 // 47 min · 1h05 · 2h
    min = Math.round(min);
    if (min < 60) return min + " min";
    var h = Math.floor(min / 60), m = min % 60;
    return h + "h" + (m ? (m < 10 ? "0" : "") + m : "");
  }
  function horloge(min) {                               // 1:05
    min = Math.round(min);
    var h = Math.floor(min / 60), m = min % 60;
    return h + ":" + (m < 10 ? "0" : "") + m;
  }
  function heures(debut, fin) {                         // H1 · H2–H3
    var a = Math.floor(debut / 60) + 1, b = Math.max(a, Math.ceil(fin / 60 - 1e-9));
    return a === b ? "H" + a : "H" + a + "–H" + b;
  }
  function lireTemps(txt) {                             // 45 · 1h10 · 1:10 · 1h · 1,5h
    txt = String(txt || "").trim().toLowerCase().replace(/\s+/g, "").replace(",", ".");
    if (!txt) return 0;
    var m;
    if ((m = txt.match(/^(\d+(?:\.\d+)?)h(\d+)?(?:min)?$/))) return Math.round(parseFloat(m[1]) * 60 + (m[2] ? +m[2] : 0));
    if ((m = txt.match(/^(\d+):(\d{1,2})$/))) return +m[1] * 60 + +m[2];
    if ((m = txt.match(/^(\d+)(?:mn|min|m)?$/))) return +m[1];
    return NaN;
  }
  function ecart(min) {                                 // +12 min / −5 min
    min = Math.round(min);
    if (min === 0) return "à l'heure";
    return (min > 0 ? "+" : "−") + duree(Math.abs(min));
  }
  function el(tag, cls, html) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (html != null) e.innerHTML = html;
    return e;
  }

  // ---------- Planning théorique
  //   Le cours est une suite de parties (cours 01 à 12, puis 13…), chacune avec son budget.
  //   Dans une partie : durée saisie en mode édition (cookie) > « duree » du front matter > prorata des slides.
  //   Les sujets à durée imposée sont fixes ; le reste du budget de la partie est réparti entre les autres.
  //   Les parties s'enchaînent sur une seule échelle de temps.
  var parties = (D.blocs || []).map(function (b) {
    return { cle: b.cle, titre: b.titre, heures: b.heures,
             sujets: (D.sujets || []).filter(function (s) { return s.bloc === b.cle; }) };
  }).filter(function (p) { return p.sujets.length; });
  var tous = [];
  parties.forEach(function (p) { p.sujets.forEach(function (s) { s.partie = p; tous.push(s); }); });
  var G = { sujets: tous, budget: 0 };                    // le parcours complet

  // Temps prévus modifiés : en mode édition on travaille sur un brouillon,
  // écrit dans le cookie seulement à l'enregistrement.
  var edition = false, brouillon = null;
  function reglages() { return edition && brouillon ? brouillon : { p: etat.p || {}, h: etat.h || {} }; }
  function copieReglages() { return JSON.parse(JSON.stringify({ p: etat.p || {}, h: etat.h || {} })); }
  function brouillonModifie() {
    return !!brouillon && JSON.stringify(brouillon) !== JSON.stringify(copieReglages());
  }
  function imposee(s) {
    var p = reglages().p[s.id];
    if (p > 0) return { min: p, source: "edition" };
    if (s.duree > 0) return { min: s.duree, source: "fichier" };
    return null;
  }
  function planifier() {
    var t = 0;
    parties.forEach(function (p) {
      p.cible = reglages().h[p.cle] || p.heures * 60;  // budget voulu pour la partie
      var fixe = 0, slidesLibres = 0, nbLibres = 0;
      p.sujets.forEach(function (s) {
        s.impose = imposee(s);
        if (s.impose) fixe += s.impose.min; else { slidesLibres += s.slides; nbLibres++; }
      });
      p.fixe = fixe; p.nbLibres = nbLibres;
      p.parSlide = slidesLibres ? Math.max(0, p.cible - fixe) / slidesLibres : 0;
      p.debut = t;
      p.sujets.forEach(function (s) {
        s.prevu = s.impose ? s.impose.min : s.slides * p.parSlide;
        s.debut = t; t += s.prevu; s.fin = t;
      });
      p.fin = t;
      p.budget = p.fin - p.debut;                          // total réellement planifié (= cible si cohérent)
    });
    G.budget = t;
  }
  planifier();

  // ---------- Calculs d'avancement
  function couvert(s) {
    var e = etat.d[s.id] || {};
    if (e.f) return s.prevu;
    if (e.s > 1) return s.prevu * Math.min(e.s - 1, s.slides) / s.slides;
    return 0;
  }
  function bilan() {
    var c = 0, passe = 0;
    G.sujets.forEach(function (s) { c += couvert(s); passe += (etat.d[s.id] || {}).t || 0; });
    var ou = null;                                       // où le programme dit qu'on devrait être
    if (passe > 0) {
      for (var i = 0; i < G.sujets.length; i++) {
        var s = G.sujets[i];
        if (passe < s.fin || i === G.sujets.length - 1) {
          var k = Math.min(s.slides, Math.floor((passe - s.debut) / s.prevu * s.slides) + 1);
          ou = { sujet: s, slide: Math.max(1, k), fini: passe >= G.budget };
          break;
        }
      }
    }
    return { couvert: c, passe: passe, ou: ou };
  }
  function nomCourt(s) {                                 // « 04 » · « 13.05 »
    return s.id;
  }

  // ---------- Rendu
  var racine = document.getElementById("tdb-blocs");
  var nbSlides = tous.reduce(function (a, s) { return a + s.slides; }, 0);

  var sec = el("section", "tdb-bloc");
  var h2 = el("h2", "tdb-bloc__titre", D.titre || "Le cours");
  var sousTitre = el("span"); h2.appendChild(sousTitre);
  sec.appendChild(h2);

  // Indicateurs
  var stats = el("div", "tdb-stats");
  function stat(lib) {
    var c = el("div", "tdb-stat");
    c.appendChild(el("div", "tdb-stat__lib", lib));
    var v = el("div", "tdb-stat__val"); c.appendChild(v);
    var d = el("div", "tdb-stat__det"); c.appendChild(d);
    stats.appendChild(c);
    return { v: v, d: d, c: c };
  }
  var vStat = {
    passe: stat("Temps passé"),
    couvert: stat("Programme couvert"),
    ecart: stat("Écart"),
    ou: stat("D'après le programme, tu devrais être"),
    proj: stat("À ce rythme")
  };
  sec.appendChild(stats);

  // Barre d'avancement
  //   Repères : un numéro par chapitre ; un chapitre découpé en sujets (13.01…13.10) n'a qu'un numéro,
  //   ses sujets sont marqués par des traits fins.
  var barre = el("div", "tdb-barre");
  var reperes = el("div", "tdb-barre__reperes");
  var piste = el("div", "tdb-barre__piste");
  var remplissage = el("div", "tdb-barre__couvert");
  piste.appendChild(remplissage);
  var marque = el("div", "tdb-barre__passe"); marque.appendChild(el("span", ""));
  piste.appendChild(marque);
  var echelle = el("div", "tdb-barre__echelle");
  barre.appendChild(reperes); barre.appendChild(piste); barre.appendChild(echelle);
  sec.appendChild(barre);

  var groupesBarre = [];                                 // { cle, sujets[], lab }
  tous.forEach(function (s) {
    var cle = s.chapitre ? s.id.split(".")[0] : s.id;
    var g = groupesBarre[groupesBarre.length - 1];
    if (!g || g.cle !== cle) {
      g = { cle: cle, sujets: [], titre: s.chapitre || s.titre };
      g.lab = el("a", "tdb-barre__lib", cle);
      g.lab.href = "#ligne-" + s.id;
      reperes.appendChild(g.lab);
      groupesBarre.push(g);
    }
    g.sujets.push(s);
    s.groupeBarre = g;
  });

  // Tableau
  var tab = el("table", "tdb-table");
  tab.innerHTML = "<thead><tr><th></th><th>N°</th><th>Chapitre</th><th>Temps prévu</th>" +
    "<th>Slide en cours</th><th>Temps passé</th><th>Fait</th></tr></thead>";
  var tb = el("tbody");
  var lignes = [], entetes = [];

  parties.forEach(function (p) {
    // En-tête de partie : titre, budget, réglage du budget en mode édition
    var trP = el("tr", "tdb-groupe");
    var tdP = el("td"); tdP.colSpan = 7;
    var ligneP = el("div", "tdb-groupe__ligne");
    ligneP.appendChild(el("span", "tdb-groupe__titre", p.titre));
    var infoP = el("span", "tdb-groupe__info"); ligneP.appendChild(infoP);
    tdP.appendChild(ligneP);
    var edBloc = el("div", "tdb-ed-bloc");
    var lab = el("label", "", "Budget de la partie ");
    var inBudget = el("input"); inBudget.type = "text"; inBudget.setAttribute("aria-label", "Budget, " + p.titre);
    lab.appendChild(inBudget); edBloc.appendChild(lab);
    var razBudget = el("button", "tdb-raz-mini", "↺ " + duree(p.heures * 60));
    razBudget.type = "button"; razBudget.title = "Revenir au budget défini dans tableau-de-bord.md";
    edBloc.appendChild(razBudget);
    var edMsg = el("span", "tdb-ed-msg"); edBloc.appendChild(edMsg);
    tdP.appendChild(edBloc);
    trP.appendChild(tdP);
    tb.appendChild(trP);
    inBudget.addEventListener("change", function () {
      var v = lireTemps(inBudget.value.match(/^\s*\d+([.,]\d+)?\s*$/) ? inBudget.value + "h" : inBudget.value);
      if (isNaN(v) || v <= 0) { inBudget.classList.add("erreur"); return; }
      inBudget.classList.remove("erreur");
      var h = reglages().h;
      if (v === p.heures * 60) delete h[p.cle]; else h[p.cle] = v;
      maj(true);
    });
    razBudget.addEventListener("click", function () {
      delete reglages().h[p.cle];
      maj(true);
    });
    entetes.push({ p: p, info: infoP, inBudget: inBudget, razBudget: razBudget, edMsg: edMsg,
                   nbSlides: p.sujets.reduce(function (a, s) { return a + s.slides; }, 0) });

    // Sous-titre de chapitre, seulement si la partie mélange plusieurs chapitres
    var chapitres = {};
    p.sujets.forEach(function (s) { chapitres[s.chapitre || ""] = 1; });
    var plusieurs = Object.keys(chapitres).length > 1;
    var chapPrec = "";

    p.sujets.forEach(function (s) {
      if (plusieurs && s.chapitre && s.chapitre !== chapPrec) {
        var tr0 = el("tr", "tdb-chapitre");
        tr0.appendChild(el("td", "", ""));
        tr0.appendChild(el("td", "", s.id.split(".")[0]));
        var td0 = el("td", "", s.chapitre); td0.colSpan = 5; tr0.appendChild(td0);
        tb.appendChild(tr0);
        chapPrec = s.chapitre;
      }
      var tr = el("tr", "tdb-ligne"); tr.id = "ligne-" + s.id;
      var tdV = el("td", "tdb-vign");
      var a = el("a"); a.href = s.url;
      if (s.vignette) a.style.backgroundImage = "url('" + s.vignette + "')";
      a.appendChild(el("span", "tdb-vign__num", s.id));     // numéro du chapitre sur la vignette
      tdV.appendChild(a); tr.appendChild(tdV);
      tr.appendChild(el("td", "tdb-num", s.id));
      var tdT = el("td", "tdb-titre");
      var lien = el("a", "", s.titre); lien.href = s.url;
      tdT.appendChild(lien);
      var mini = el("div", "tdb-mini"); var miniB = el("div"); mini.appendChild(miniB);
      tdT.appendChild(mini);
      var info = el("div", "tdb-info"); tdT.appendChild(info);
      tr.appendChild(tdT);
      // temps prévu (affichage + édition)
      var tdPr = el("td", "tdb-prevu");
      var prVue = el("div", "tdb-prevu__vue"); tdPr.appendChild(prVue);
      var prEd = el("div", "tdb-prevu__ed");
      var inPr = el("input"); inPr.type = "text";
      inPr.setAttribute("aria-label", "Temps prévu, " + s.titre);
      var razPr = el("button", "tdb-raz-mini", "↺"); razPr.type = "button";
      razPr.title = "Revenir au calcul automatique (au prorata des slides)";
      var prSrc = el("small", "tdb-prevu__src");
      prEd.appendChild(inPr); prEd.appendChild(razPr); prEd.appendChild(prSrc);
      tdPr.appendChild(prEd);
      tr.appendChild(tdPr);
      inPr.addEventListener("change", function () {
        var v = lireTemps(inPr.value);
        if (isNaN(v) || v <= 0) { inPr.classList.add("erreur"); return; }
        inPr.classList.remove("erreur");
        reglages().p[s.id] = v;
        maj(true);
      });
      razPr.addEventListener("click", function () {
        delete reglages().p[s.id];
        maj(true);
      });
      // slide en cours
      var tdS = el("td", "tdb-slide");
      var inS = el("input"); inS.type = "number"; inS.min = 0; inS.max = s.slides; inS.inputMode = "numeric";
      inS.setAttribute("aria-label", "Slide en cours, " + s.titre);
      tdS.appendChild(inS); tdS.appendChild(el("span", "", "/ " + s.slides));
      tr.appendChild(tdS);
      // temps passé
      var tdPa = el("td", "tdb-passe");
      var inP = el("input"); inP.type = "text"; inP.placeholder = "—";
      inP.setAttribute("aria-label", "Temps passé, " + s.titre);
      var ec = el("small", "tdb-ecart");
      tdPa.appendChild(inP); tdPa.appendChild(ec);
      tr.appendChild(tdPa);
      // fait
      var tdF = el("td", "tdb-fait");
      var inF = el("input"); inF.type = "checkbox"; inF.setAttribute("aria-label", "Fait, " + s.titre);
      tdF.appendChild(inF); tr.appendChild(tdF);
      tb.appendChild(tr);

      inS.addEventListener("change", function () {
        var v = parseInt(inS.value, 10);
        var e = entree(s.id);
        e.s = isNaN(v) || v < 1 ? 0 : Math.min(v, s.slides);
        e.m = Date.now(); nettoyer(s.id); ecrire(); maj();
      });
      inP.addEventListener("change", function () {
        var v = lireTemps(inP.value);
        if (isNaN(v)) { inP.classList.add("erreur"); return; }
        inP.classList.remove("erreur");
        var e = entree(s.id); e.t = v; e.m = Date.now();
        nettoyer(s.id); ecrire(); maj();
      });
      inF.addEventListener("change", function () {
        var e = entree(s.id); e.f = inF.checked ? 1 : 0;
        if (inF.checked && (!e.s || e.s < s.slides)) e.s = s.slides;
        e.m = Date.now(); nettoyer(s.id); ecrire(); maj();
      });
      lignes.push({ s: s, tr: tr, prVue: prVue, inPr: inPr, razPr: razPr, prSrc: prSrc,
                    inS: inS, inP: inP, inF: inF, ec: ec, miniB: miniB, info: info, lien: lien });
    });
  });
  tab.appendChild(tb);
  var cadre = el("div", "tdb-cadre"); cadre.appendChild(tab);
  sec.appendChild(cadre);
  racine.appendChild(sec);

  // ---------- Mise à jour
  function pct(min) { return (G.budget ? min / G.budget * 100 : 0) + "%"; }

  function dessinerBarre() {
    Array.prototype.slice.call(piste.querySelectorAll(".tdb-barre__heure, .tdb-barre__chap"))
      .forEach(function (n) { n.remove(); });
    for (var h = 1; h * 60 < G.budget - 1e-6; h++) {
      var g = el("div", "tdb-barre__heure"); g.style.left = pct(h * 60);
      piste.insertBefore(g, marque);
    }
    echelle.innerHTML = "";
    var reste = G.budget % 60;
    for (h = 0; h * 60 <= G.budget + 1e-6; h++) {
      if (reste && reste < 45 && (h + 1) * 60 > G.budget) break;   // évite « 22h » collé à « 22h30 »
      var lh = el("span", "", h + "h"); lh.style.left = pct(h * 60);
      echelle.appendChild(lh);
    }
    if (reste) { var lf = el("span", "tdb-barre__fin", duree(G.budget)); lf.style.left = "100%"; echelle.appendChild(lf); }
    // traits de fin : sujet (fin), chapitre, partie (épais)
    tous.forEach(function (s, i) {
      if (i === tous.length - 1) return;
      var suivant = tous[i + 1];
      var cls = "tdb-barre__chap";
      if (suivant.partie !== s.partie) cls += " tdb-barre__chap--partie";
      else if (suivant.groupeBarre === s.groupeBarre) cls += " tdb-barre__chap--sujet";
      var t = el("div", cls); t.style.left = pct(s.fin);
      t.title = s.id + " · " + s.titre + " — " + duree(s.prevu) + ", fin à " + horloge(s.fin);
      piste.insertBefore(t, marque);
    });
    groupesBarre.forEach(function (g) {
      var d = g.sujets[0].debut, f = g.sujets[g.sujets.length - 1].fin;
      g.lab.style.left = pct((d + f) / 2);
      g.lab.title = g.cle + " · " + g.titre + " — " + horloge(d) + " → " + horloge(f);
    });
  }

  function maj(forcerChamps) {
    planifier();
    document.body.classList.toggle("tdb-edition", edition);
    var modifie = edition && brouillonModifie();
    crayon.classList.toggle("modifie", modifie);
    crayon.setAttribute("data-etat", modifie ? "modifications non enregistrées" : "");
    var auto = document.getElementById("tdb-auto");
    auto.checked = etat.a !== 0;
    var r = bilan();
    dessinerBarre();

    sousTitre.textContent = duree(G.budget) + " · " + nbSlides + " slides · " +
      parties.map(function (p) { return p.titre + " : " + duree(p.budget); }).join(" · ");

    entetes.forEach(function (h) {
      var p = h.p;
      h.info.textContent = duree(p.budget) + " · " + horloge(p.debut) + " → " + horloge(p.fin) + " · " + h.nbSlides + " slides · ≈ " +
        (Math.round(p.parSlide * 10) / 10).toString().replace(".", ",") + " min / slide" + (p.fixe ? " (hors durées imposées)" : "");
      if (forcerChamps || document.activeElement !== h.inBudget) h.inBudget.value = duree(p.cible);
      h.razBudget.hidden = !reglages().h[p.cle];
      var msg = "", alerte = false;
      if (p.fixe > p.cible + 0.5) { msg = "Les durées imposées (" + duree(p.fixe) + ") dépassent le budget de " + duree(p.cible) + " : total planifié " + duree(p.budget) + "."; alerte = true; }
      else if (!p.nbLibres && Math.abs(p.fixe - p.cible) > 0.5) { msg = "Toutes les durées sont imposées : total " + duree(p.fixe) + " pour un budget de " + duree(p.cible) + "."; alerte = true; }
      else if (p.fixe) msg = "Durées imposées : " + duree(p.fixe) + " · le reste (" + duree(p.cible - p.fixe) + ") est réparti au prorata des slides sur " + p.nbLibres + " sujet" + (p.nbLibres > 1 ? "s" : "") + ".";
      else msg = "Tout est réparti au prorata des slides. Modifie un temps prévu pour l'imposer : les autres s'ajustent dans la partie.";
      h.edMsg.textContent = msg;
      h.edMsg.classList.toggle("alerte", alerte);
    });

    var pc = G.budget ? r.couvert / G.budget * 100 : 0;
    remplissage.style.width = Math.min(100, pc) + "%";
    marque.hidden = r.passe <= 0;
    marque.style.left = Math.min(100, r.passe / G.budget * 100) + "%";
    marque.firstChild.textContent = horloge(r.passe);
    var retard = r.passe - r.couvert;
    marque.classList.toggle("avance", retard < 0);

    vStat.passe.v.textContent = r.passe ? duree(r.passe) : "—";
    vStat.passe.d.textContent = r.passe ? (Math.floor(r.passe / 60) + 1) + "e heure de cours sur " + Math.ceil(G.budget / 60) : "saisis le temps passé par chapitre";
    vStat.couvert.v.textContent = duree(r.couvert);
    vStat.couvert.d.textContent = Math.round(pc) + " % du programme · reste " + duree(Math.max(0, G.budget - r.couvert));

    vStat.ecart.c.classList.remove("retard", "avance");
    if (r.passe > 0) {
      var abs = Math.abs(Math.round(retard));
      vStat.ecart.v.textContent = abs < 1 ? "À l'heure" : duree(abs) + (retard > 0 ? " de retard" : " d'avance");
      vStat.ecart.c.classList.add(retard > 0.5 ? "retard" : "avance");
      vStat.ecart.d.textContent = "temps passé − programme couvert";
    } else { vStat.ecart.v.textContent = "—"; vStat.ecart.d.textContent = ""; }

    groupesBarre.forEach(function (g) { g.lab.classList.remove("ici"); });
    if (r.ou) {
      vStat.ou.v.textContent = r.ou.fini ? "Fin du cours" : nomCourt(r.ou.sujet) + " · slide " + r.ou.slide;
      vStat.ou.d.textContent = r.ou.fini ? "les " + duree(G.budget) + " prévues sont écoulées" : r.ou.sujet.titre;
      r.ou.sujet.groupeBarre.lab.classList.add("ici");
    } else { vStat.ou.v.textContent = "—"; vStat.ou.d.textContent = "s'affiche dès qu'un temps passé est saisi"; }

    vStat.proj.c.classList.remove("retard", "avance");
    if (r.passe > 0 && r.couvert > 0) {
      var total = r.passe + (G.budget - r.couvert) * (r.passe / r.couvert);
      vStat.proj.v.textContent = "fin en " + duree(total);
      vStat.proj.d.textContent = "au lieu de " + duree(G.budget) + " (" + ecart(total - G.budget) + ")";
      if (total > G.budget + 0.5) vStat.proj.c.classList.add("retard");
      else if (total < G.budget - 0.5) vStat.proj.c.classList.add("avance");
    } else { vStat.proj.v.textContent = "—"; vStat.proj.d.textContent = ""; }

    lignes.forEach(function (l) {
      var s = l.s, e = etat.d[s.id] || {};
      var actif = document.activeElement;
      l.prVue.innerHTML = "<b>" + duree(s.prevu) + (s.impose ? ' <i title="durée imposée">✎</i>' : "") + "</b><small>" +
        horloge(s.debut) + " → " + horloge(s.fin) + " · " + heures(s.debut, s.fin) + "</small>";
      if (forcerChamps || actif !== l.inPr) { l.inPr.value = duree(s.prevu); l.inPr.classList.remove("erreur"); }
      l.inPr.classList.toggle("impose", !!s.impose);
      l.razPr.hidden = !(s.impose && s.impose.source === "edition");
      l.prSrc.textContent = !s.impose ? "auto" : (s.impose.source === "fichier" ? "fichier" : "");
      l.prSrc.title = !s.impose ? "Calculé au prorata des slides" : (s.impose.source === "fichier" ? "« duree » définie dans le front matter du sujet" : "");
      if (forcerChamps || actif !== l.inS) l.inS.value = e.s ? e.s : "";
      if (forcerChamps || actif !== l.inP) { l.inP.value = e.t ? duree(e.t) : ""; l.inP.classList.remove("erreur"); }
      l.inF.checked = !!e.f;
      var enCours = !e.f && e.s > 0;
      var ici = !!(r.ou && !r.ou.fini && r.ou.sujet === s);
      l.tr.classList.toggle("fait", !!e.f);
      l.tr.classList.toggle("en-cours", enCours);
      l.tr.classList.toggle("ici", ici);
      var frac = e.f ? 1 : (e.s > 1 ? (e.s - 1) / s.slides : 0);
      l.miniB.style.width = (frac * 100) + "%";
      l.ec.className = "tdb-ecart";
      if (e.t && (e.f || frac > 0)) {
        var d = e.t - couvert(s);
        l.ec.textContent = ecart(d);
        l.ec.classList.add(d > 0.5 ? "retard" : (d < -0.5 ? "avance" : "ok"));
      } else l.ec.textContent = "";
      var txt = [];
      if (ici) txt.push("◀ le programme est ici (slide " + r.ou.slide + ")");
      if (enCours) { l.lien.href = s.url + "#slide=" + e.s; txt.push("reprendre slide " + e.s); }
      else l.lien.href = s.url;
      l.info.textContent = txt.join(" · ");
    });
  }

  // ---------- Mode édition
  //   E : entrer en édition · Q (ou Échap, ou le bouton) : quitter.
  //   En quittant avec des modifications : « Voulez-vous enregistrer ? »
  //     Enregistrer (présélectionné, Entrée) → écrit les temps prévus et quitte
  //     Annuler                               → abandonne les modifications et quitte
  //     Échap dans la fenêtre                 → la referme, on reste en édition
  var crayon = document.getElementById("tdb-crayon");
  function afficherEdition() {
    crayon.setAttribute("aria-pressed", edition ? "true" : "false");
    crayon.querySelector("span").textContent = edition ? "Quitter l'édition" : "Modifier le temps prévu";
    crayon.title = edition ? "Quitter le mode édition (Q)" : "Passer en édition pour modifier le temps prévu (E)";
    maj(true);
  }
  function entrerEdition() {
    if (edition) return;
    brouillon = copieReglages(); edition = true; afficherEdition();
  }
  function sortirEdition(enregistrer) {
    if (enregistrer && brouillon) { etat.p = brouillon.p; etat.h = brouillon.h; ecrire(); }
    edition = false; brouillon = null; afficherEdition();
  }
  function quitterEdition() {
    if (!edition || dialogue.open) return;
    var actif = document.activeElement;
    if (actif && actif.blur) actif.blur();               // valide un champ en cours de saisie
    if (brouillonModifie()) ouvrirDialogue(); else sortirEdition(false);
  }

  var dialogue = el("dialog", "tdb-dialogue");
  dialogue.innerHTML = '<form method="dialog"><p class="tdb-dialogue__titre">Voulez-vous enregistrer ?</p>' +
    '<p class="tdb-dialogue__texte">Les temps prévus ont été modifiés.</p>' +
    '<div class="tdb-dialogue__boutons">' +
    '<button type="submit" value="annuler" class="tdb-dialogue__annuler">Annuler</button>' +
    '<button type="submit" value="enregistrer" class="tdb-dialogue__enregistrer" autofocus>Enregistrer</button>' +
    "</div></form>";
  document.body.appendChild(dialogue);
  function ouvrirDialogue() {
    dialogue.returnValue = "";
    dialogue.showModal();
    dialogue.querySelector(".tdb-dialogue__enregistrer").focus();
  }
  dialogue.addEventListener("close", function () {
    if (dialogue.returnValue === "enregistrer") sortirEdition(true);
    else if (dialogue.returnValue === "annuler") sortirEdition(false);
    // Échap : returnValue vide → on reste en édition
  });
  dialogue.addEventListener("click", function (e) {      // clic à côté de la fenêtre = comme Échap
    if (e.target === dialogue) dialogue.close("");
  });

  crayon.addEventListener("click", function () { if (edition) quitterEdition(); else entrerEdition(); });
  document.addEventListener("keydown", function (e) {
    if (e.ctrlKey || e.metaKey || e.altKey || e.isComposing || dialogue.open) return;
    var k = e.key.toLowerCase();
    var cible = e.target, saisie = cible && /^(INPUT|TEXTAREA|SELECT)$/.test(cible.tagName) && cible.type !== "checkbox";
    if (!edition && k === "e" && !saisie) { e.preventDefault(); entrerEdition(); }
    else if (edition && (k === "q" || e.key === "Escape")) {
      // en édition, les champs n'acceptent que des durées : « q » n'y a jamais sa place
      e.preventDefault(); quitterEdition();
    }
  });
  window.addEventListener("beforeunload", function (e) {
    if (edition && brouillonModifie()) { e.preventDefault(); e.returnValue = ""; }
  });

  document.getElementById("tdb-auto").addEventListener("change", function () {
    etat.a = this.checked ? 1 : 0; ecrire();
  });
  document.getElementById("tdb-raz").addEventListener("click", function () {
    if (!window.confirm("Effacer tout le suivi (slides, temps passés, chapitres faits) ?\nLes temps prévus modifiés sont conservés.")) return;
    etat = { a: etat.a, d: {}, p: etat.p, h: etat.h }; ecrire(); maj(true);
  });

  // Relit le cookie si une présentation ouverte dans un autre onglet l'a modifié
  function resynchroniser() {
    var b = lireBrut();
    if (b === brutConnu) return;
    brutConnu = b; etat = lire(); etat.d = etat.d || {}; maj();
  }
  setInterval(resynchroniser, 2000);
  document.addEventListener("visibilitychange", function () { if (!document.hidden) resynchroniser(); });

  maj(true);

  // Arrivée depuis une présentation : /tableau-de-bord/#ligne-04 → met la ligne en évidence
  function allerALigne() {
    var id = decodeURIComponent(location.hash.replace(/^#/, ""));
    if (!id) return;
    var l = document.getElementById(id);
    if (!l) return;
    Array.prototype.forEach.call(document.querySelectorAll(".tdb-ligne.cible"), function (n) { n.classList.remove("cible"); });
    l.classList.add("cible");
    l.scrollIntoView({ block: "center" });
  }
  allerALigne();
  window.addEventListener("hashchange", allerALigne);
})();
