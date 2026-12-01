// Ajuste la taille du texte des panneaux pour qu'il remplisse sans déborder
(function () {
  function fit(p) {
    var s = 1, i = 0;
    p.style.setProperty('--fit', s);
    while (p.scrollHeight > p.clientHeight + 2 && s > 0.4 && i++ < 60) {
      s -= 0.04; p.style.setProperty('--fit', s);
    }
  }
  function fitVisible() {
    document.querySelectorAll('#webslides section .panneau').forEach(function (p) {
      if (p.offsetParent !== null) fit(p);
    });
  }
  window.addEventListener('load', function () { setTimeout(fitVisible, 50); });
  window.addEventListener('resize', fitVisible);
  var ws = document.getElementById('webslides');
  if (ws) ws.addEventListener('ws:slide-change', function () { setTimeout(fitVisible, 20); });
  document.fonts && document.fonts.ready.then(fitVisible);
  document.addEventListener('taille-texte', function () { setTimeout(fitVisible, 10); });
})();
