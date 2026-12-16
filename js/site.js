// Åpningen: ett besøk blir til journal, rapport og fakturagrunnlag.
// Uten JavaScript, eller med redusert bevegelse, vises alt ferdig utfylt.
(function () {
  var rot = document.querySelector('[data-besok]');
  if (!rot) return;
  var knapp = rot.querySelector('[data-spill]');
  var status = rot.querySelector('[data-status]');
  var steg = rot.querySelectorAll('.steg li');
  var linjer = rot.querySelectorAll('.papir [data-steg]');
  var rolig = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var tider = ['09:14', '09:22', '09:31', '09:41'];
  var tid = null;

  function vis(n) {
    for (var i = 0; i < steg.length; i++) {
      steg[i].classList.toggle('venter', i + 1 > n);
      steg[i].classList.toggle('na', i + 1 === n);
    }
    for (var j = 0; j < linjer.length; j++) {
      linjer[j].classList.toggle('skjult', Number(linjer[j].getAttribute('data-steg')) > n);
    }
    if (status) status.textContent = n === 0 ? 'Besøket er ikke startet' : n < 4 ? 'Kl. ' + tider[n - 1] + ' på gården' : 'Kl. 09:41: alt er ferdig';
  }
  function spill() {
    clearTimeout(tid);
    rot.classList.add('spiller');
    var n = 0;
    vis(0);
    (function neste() {
      tid = setTimeout(function () {
        n += 1; vis(n);
        if (n < 4) neste(); else if (knapp) knapp.textContent = 'Vis besøket en gang til';
      }, n === 0 ? 700 : 1300);
    })();
  }
  if (knapp) knapp.addEventListener('click', spill);
  if (!rolig) spill();
})();
