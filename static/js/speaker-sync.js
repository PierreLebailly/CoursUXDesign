/* ==========================================================================
   Synchronisation présentation <-> vue speaker
   1) Si le speaker a été ouvert avec la touche S, il lit directement la slide
      courante de SA fenêtre de présentation (window.opener) : aucun décalage
      possible, même si d'autres onglets du cours sont ouverts.
   2) Sinon (speaker ouvert à la main) : BroadcastChannel, un canal par deck,
      et seule la présentation active (visible, dernière utilisée) répond.
   ========================================================================== */
(function () {
  const deck = document.body.dataset.deck || location.pathname;
  if (window.self !== window.top) return;               // deck affiché en miniature dans le speaker : muet
  const channel = ("BroadcastChannel" in window) ? new BroadcastChannel("webslides-speaker:" + deck) : null;
  const isSpeaker = document.body.classList.contains("speaker-view");
  const port = parseInt(location.port || "80", 10) + 1;
  const apiEtat = location.protocol + "//" + location.hostname + ":" + port + "/etat-session";
  let lectureEtat;

  function lireEtat() {
    if (!lectureEtat) {
      lectureEtat = fetch(apiEtat, { cache: "no-store" })
        .then(function (r) { if (!r.ok) throw new Error("état indisponible"); return r.json(); })
        .catch(function () { return null; });
    }
    return lectureEtat;
  }

  function ecrireEtat(charge, garder) {
    return fetch(apiEtat, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(charge),
      keepalive: !!garder
    }).catch(function () {});
  }

  // Une fois par redémarrage du serveur, l'accueil reprend la dernière page de cours.
  if (!isSpeaker) {
    lireEtat().then(function (etat) {
      if (!etat) return;
      const cle = "cours-ux:demarrage";
      let dejaVu = null;
      try { dejaVu = localStorage.getItem(cle); } catch (e) { /* stockage désactivé */ }
      if (location.pathname === "/" && dejaVu !== etat.demarrage && etat.derniere_page && etat.derniere_page !== "/") {
        try { localStorage.setItem(cle, etat.demarrage); } catch (e) { /* stockage désactivé */ }
        location.replace(etat.derniere_page);
        return;
      }
      try { localStorage.setItem(cle, etat.demarrage); } catch (e) { /* stockage désactivé */ }
    });
  }

  // ============================================================ SPEAKER
  if (isSpeaker) {
    let current = 0;
    let minuterieScroll = null;
    const positions = {};

    function memoriserScroll(n, garder) {
      if (!n) return;
      const position = Math.max(0, Math.round(window.scrollY));
      positions[n] = position;
      ecrireEtat({ speaker: { deck: deck, slide: n, position: position } }, garder);
    }

    function restaurerScroll(n) {
      lireEtat().then(function (etat) {
        if (current !== n) return;
        if (!Object.prototype.hasOwnProperty.call(positions, n)) {
          const sauvegardes = etat && etat.speaker && etat.speaker[deck];
          positions[n] = sauvegardes && Number.isInteger(sauvegardes[String(n)]) ? sauvegardes[String(n)] : 0;
        }
        requestAnimationFrame(function () {
          if (current === n) window.scrollTo(0, positions[n]);
        });
      });
    }

    function showSlide(n) {
      const notes = document.querySelectorAll(".speaker-note[data-slide]");
      if (!notes.length) return;
      n = Math.max(1, Math.min(n, notes.length));
      if (n === current) return;
      memoriserScroll(current);
      current = n;
      notes.forEach(function (el) { el.hidden = el.dataset.slide !== String(n); });
      const note = document.querySelector('.speaker-note[data-slide="' + n + '"]');
      if (note) note.querySelectorAll("details").forEach(function (d) { d.open = true; });
      history.replaceState(null, "", "#slide=" + n);
      window.scrollTo(0, 0);
      restaurerScroll(n);
      apercu(n + 1, notes.length);
    }

    // Miniature de la slide suivante (en haut à droite) : le deck chargé dans un cadre
    function apercu(n, total) {
      const boite = document.querySelector(".apercu-suivante");
      if (!boite) return;
      const fin = n > total;
      boite.classList.toggle("apercu-suivante--fin", fin);
      const titre = boite.querySelector(".apercu-carte__titre"), meta = boite.querySelector(".apercu-carte__meta");
      if (fin) { titre.textContent = "Dernière slide"; meta.textContent = total + " / " + total; return; }
      const h = document.querySelector('.speaker-note[data-slide="' + n + '"] .ligne-titre h1');
      titre.textContent = h ? h.textContent : "Slide " + n;
      meta.textContent = "Slide " + n + " / " + total;
      const f = boite.querySelector("iframe");
      if (!f.src) { f.src = boite.dataset.deck + "#slide=" + n; return; }
      try {
        const w = f.contentWindow;
        if (w.ws && typeof w.ws.goToSlide === "function") { if (w.ws.currentSlideI_ !== n - 1) w.ws.goToSlide(n - 1); }
        else f.addEventListener("load", function () { setTimeout(function () { apercu(n, total); }, 300); }, { once: true });
      } catch (e) { /* cadre pas encore prêt */ }
    }

    // Fenêtre de présentation qui a ouvert ce speaker (même origine)
    function opener() {
      try {
        const w = window.opener;
        if (w && !w.closed && w.document && w.document.body) return w;
      } catch (e) { /* autre origine */ }
      return null;
    }
    function presentation() {
      const w = opener();
      return (w && w.ws && typeof w.ws.currentSlideI_ === "number") ? w : null;
    }

    // 1) suivi direct, 4 fois par seconde :
    //    - la fenêtre a changé de page (autre deck, chapitre, accueil) -> le speaker suit
    //    - même deck -> on affiche la slide courante
    let enNavigation = false;
    setInterval(function () {
      if (enNavigation) return;
      const w = opener();
      if (!w) return;
      const b = w.document.body;
      const sonDeck = b.dataset.deck, sonSpeaker = b.dataset.speaker;
      if (w.document.readyState === "loading" || !sonDeck) return;
      if (sonDeck !== deck && sonSpeaker) {
        enNavigation = true;
        const n = (w.ws && typeof w.ws.currentSlideI_ === "number") ? w.ws.currentSlideI_ + 1 : 1;
        location.replace(sonSpeaker + "#slide=" + n);
        return;
      }
      if (w.ws && typeof w.ws.currentSlideI_ === "number") showSlide(w.ws.currentSlideI_ + 1);
    }, 250);

    // 2) repli : messages du canal
    if (channel) {
      channel.addEventListener("message", function (e) {
        if (presentation() || !e.data) return;
        if (e.data.type === "slide-change" || e.data.type === "presentation-state") showSlide(e.data.slide);
      });
    }

    // Flèches dans le speaker -> pilotent la présentation
    document.addEventListener("keydown", function (e) {
      if ((e.key === "m" || e.key === "M") && !e.ctrlKey && !e.metaKey && !e.altKey && !/INPUT|TEXTAREA/.test(e.target.tagName)) {
        e.preventDefault();                                     // M : masque / réaffiche le texte de la présentation
        const wm = presentation();
        if (wm && wm.basculerTextes) wm.basculerTextes(); else if (channel) channel.postMessage({ type: "speaker-masque" });
        return;
      }
      if (e.key === " ") {                                      // Espace : pause / reprise de l'animation
        e.preventDefault();
        const w0 = presentation();
        if (w0 && w0.animPause && w0.animPause()) return;
        if (w0 && w0.animEtape && w0.animEtape(1)) return;
        if (w0) { w0.ws.goNext(); return; }
      }
      const next = ["ArrowRight", "PageDown", " "].includes(e.key);
      const prev = ["ArrowLeft", "PageUp"].includes(e.key);
      if (!next && !prev) return;
      e.preventDefault();
      const w = presentation();
      if (w) {
        if (w.animEtape && w.animEtape(next ? 1 : -1)) return;      // animation de la slide d'abord
        next ? w.ws.goNext() : w.ws.goPrev(); return;
      }
      if (channel) channel.postMessage({ type: next ? "speaker-next" : "speaker-prev" });
    });

    window.addEventListener("scroll", function () {
      clearTimeout(minuterieScroll);
      minuterieScroll = setTimeout(function () { memoriserScroll(current); }, 250);
    }, { passive: true });
    window.addEventListener("pagehide", function () { memoriserScroll(current, true); });

    window.addEventListener("load", function () {
      const m = location.hash.match(/slide=(\d+)/);
      if (document.querySelector(".speaker-note[data-slide]")) {
        showSlide(m ? parseInt(m[1], 10) : 1);
      } else {
        current = 1;
        restaurerScroll(current);
      }
      if (channel) channel.postMessage({ type: "speaker-ready" });
    });
    return;
  }

  // ============================================================ PRÉSENTATION
  const webslides = document.getElementById("webslides");

  let lastActive = Date.now();
  ["keydown", "mousedown", "wheel", "touchstart", "focus"].forEach(function (ev) {
    window.addEventListener(ev, function () { lastActive = Date.now(); }, true);
  });

  function currentSlide() {
    return (window.ws && typeof window.ws.currentSlideI_ === "number") ? window.ws.currentSlideI_ + 1 : 1;
  }
  function memoriserPage(garder) {
    if (location.pathname === "/" || document.hidden) return;
    const suffixe = webslides ? "#slide=" + currentSlide() : "";
    ecrireEtat({ derniere_page: location.pathname + suffixe }, garder);
  }
  function sendState() {
    if (channel) channel.postMessage({ type: "presentation-state", slide: currentSlide(), active: lastActive });
  }

  if (webslides) webslides.addEventListener("ws:slide-change", function () {
    memoriserPage();
    if (channel) channel.postMessage({ type: "slide-change", slide: currentSlide(), active: lastActive });
  });
  memoriserPage();
  window.addEventListener("focus", function () { memoriserPage(); });
  document.addEventListener("visibilitychange", function () { if (!document.hidden) memoriserPage(); });

  // S = ouvre (ou ramène) le speaker de CE deck, sur la slide courante
  document.addEventListener("keydown", function (e) {
    const tag = e.target.tagName;
    if (e.key.toLowerCase() === "s" && tag !== "INPUT" && tag !== "TEXTAREA" && !e.ctrlKey && !e.metaKey && !e.altKey) {
      e.preventDefault();
      window.open((document.body.dataset.speaker || "speaker.html") + "#slide=" + currentSlide(), "cours-ux-speaker");
    }
  });

  if (channel) {
    channel.addEventListener("message", function (e) {
      if (!e.data) return;
      // seule la présentation visible répond, pour éviter qu'un autre onglet impose sa slide
      if (document.visibilityState !== "visible") return;
      if (e.data.type === "speaker-ready") sendState();
      if (e.data.type === "speaker-next" && window.ws) { if (!(window.animEtape && window.animEtape(1))) window.ws.goNext(); }
      if (e.data.type === "speaker-masque" && window.basculerTextes) window.basculerTextes();
      if (e.data.type === "speaker-prev" && window.ws) { if (!(window.animEtape && window.animEtape(-1))) window.ws.goPrev(); }
    });
  }
})();
