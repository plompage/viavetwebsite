/* Bli kunde: tre korte steg. Bestillingen sendes til ViaVet og vises på adminsiden.
   Når ikke sendingen fram, lages en ferdig utfylt e-post i stedet. Ingenting lagres i nettleseren. */
(function () {
  var skjema = document.getElementById('kunde-skjema');
  if (!skjema) return;
  document.documentElement.classList.add('js');

  var EPOST = skjema.dataset.epost;
  // Mottaket er funksjonen ny_bestilling i databasen til ViaVet. Nøkkelen er den åpne nøkkelen som også står i appen:
  // den kan bare legge inn en bestilling, ikke lese eller endre noe.
  // Bare de ekte adressene sender til den ekte databasen. Alle andre adresser, og ?test=1, sender til testdatabasen.
  var EKTE_ADRESSER = ['viavet.no', 'www.viavet.no', 'plompage.github.io'];
  var ER_TEST = EKTE_ADRESSER.indexOf(location.hostname) < 0 || /[?&]test=1(&|$)/.test(location.search);
  var MOTTAK = ER_TEST
    ? { adresse: 'https://mmfgmayxrgaqtzkhtovu.supabase.co', nokkel: 'sb_publishable_x97kpHLbWo1lC4bgtcs8Ag_5ciIZ3ie' }
    : { adresse: 'https://tqevdxcoiotqxascdbxj.supabase.co', nokkel: 'sb_publishable_j1oPE5y9maDECOlNxyPxyg_RNAm9fJ_' };
  var trinn = Array.prototype.slice.call(skjema.querySelectorAll('.trinn'));
  var ferdig = document.getElementById('kunde-ferdig');
  var gang = document.getElementById('kunde-gang');
  var gangTekst = document.getElementById('kunde-gang-tekst');
  var prikker = Array.prototype.slice.call(gang.querySelectorAll('li'));
  var na = 0;

  function valgt(navn) {
    return Array.prototype.slice.call(skjema.querySelectorAll('input[name="' + navn + '"]:checked')).map(function (i) {
      return i.parentNode.querySelector('span').textContent.trim();
    });
  }
  function felt(id) { return document.getElementById(id).value.trim(); }

  function svar() {
    return {
      vet: valgt('vet')[0] || '',
      dyr: valgt('dyr').join(', '),
      regnskap: valgt('regnskap')[0] || '',
      kundeliste: valgt('kundeliste')[0] || '',
      navn: felt('k-navn'), epost: felt('k-epost'), mobil: felt('k-mobil'), praksis: felt('k-praksis')
    };
  }

  /* Oppstartslappen fylles ut etter hvert som svarene kommer */
  function oppdaterLapp() {
    var s = svar();
    ['vet', 'dyr', 'regnskap', 'kundeliste'].forEach(function (n) {
      var el = document.querySelector('[data-rad="' + n + '"]');
      el.textContent = s[n] || 'ikke valgt';
      el.classList.toggle('tom', !s[n]);
    });
    var note = document.getElementById('kunde-note');
    if (!s.regnskap) note.textContent = '';
    else if (s.regnskap === 'Duett') note.textContent = 'ViaVet lager ordrefil som leses rett inn i Duett.';
    else if (s.regnskap === 'Vet ikke') note.textContent = 'Regnskapsføreren får egen bruker og ser fakturagrunnlaget der, uten kostnad.';
    else note.textContent = 'ViaVet lager ordrefil for Duett. Med ' + s.regnskap + ' ser regnskapsføreren fakturagrunnlaget med sin egen bruker, uten kostnad.';
  }

  function vis(i, flyttFokus) {
    na = i;
    trinn.forEach(function (t, n) { t.hidden = n !== i; });
    ferdig.hidden = true; skjema.hidden = false; gang.hidden = false;
    prikker.forEach(function (p, n) { p.classList.toggle('gjort', n <= i); });
    gangTekst.textContent = 'Steg ' + (i + 1) + ' av ' + trinn.length;
    if (flyttFokus) {
      var h = trinn[i].querySelector('h2');
      h.focus({ preventScroll: true });
      gang.scrollIntoView({ block: 'start' });
    }
  }

  function settFeil(id, tekst) {
    var f = document.getElementById(id + '-feil');
    f.textContent = tekst;
    var inn = document.getElementById(id);
    if (inn && inn.tagName === 'INPUT') {
      if (tekst) inn.setAttribute('aria-invalid', 'true'); else inn.removeAttribute('aria-invalid');
    }
    return !tekst;
  }
  function sjekkNavn() { return settFeil('k-navn', felt('k-navn') ? '' : 'Skriv navnet ditt, så vet vi hvem invitasjonen er til.'); }
  function sjekkEpost() {
    var e = felt('k-epost');
    if (!e) return settFeil('k-epost', 'Skriv e-postadressen invitasjonen skal sendes til.');
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(e)) return settFeil('k-epost', 'Adressen ser ikke hel ut. Den skal se ut som navn@eksempel.no.');
    return settFeil('k-epost', '');
  }

  function gyldig(i) {
    if (i === 0) {
      var ok = settFeil('k-vet', valgt('vet').length ? '' : 'Velg hvor mange som skal bruke ViaVet.');
      if (!ok) skjema.querySelector('input[name="vet"]').focus();
      return ok;
    }
    if (i === 2) {
      var n = sjekkNavn(), e = sjekkEpost();
      if (!n) document.getElementById('k-navn').focus(); else if (!e) document.getElementById('k-epost').focus();
      return n && e;
    }
    return true;
  }

  function melding(s) {
    function l(navn, verdi) { return navn + ': ' + (verdi || 'ikke oppgitt'); }
    return ['Hei,', '', 'Jeg vil prøve ViaVet i 30 dager.', '',
      l('Navn', s.navn), l('E-post', s.epost), l('Mobil', s.mobil), l('Praksis', s.praksis), '',
      l('Veterinærer', s.vet), l('Dyr', s.dyr), l('Regnskap', s.regnskap), l('Kundeliste', s.kundeliste), '',
      'Sendt fra viavet.no/bli-kunde'].join('\n');
  }
  function epostlenke(s) {
    return 'mailto:' + EPOST + '?subject=' + encodeURIComponent('Prøvetilgang til ViaVet – ' + s.navn) + '&body=' + encodeURIComponent(melding(s));
  }

  function visFerdig(direkte) {
    var s = svar();
    skjema.hidden = true; gang.hidden = true; ferdig.hidden = false;
    document.getElementById('ferdig-epost').hidden = direkte;
    document.getElementById('ferdig-direkte').hidden = !direkte;
    document.getElementById('kunde-melding').textContent = melding(s);
    document.getElementById('kunde-apne').href = epostlenke(s);
    document.getElementById('ferdig-adresse').textContent = s.epost;
    var h = ferdig.querySelector(direkte ? '#ferdig-direkte h2' : '#ferdig-epost h2');
    h.focus({ preventScroll: true });
    ferdig.scrollIntoView({ block: 'start' });
  }

  var sender = false;
  function send() {
    if (sender) return;
    var s = svar();
    function reserve() { window.location.href = epostlenke(s); visFerdig(false); }
    if (!window.fetch) return reserve();
    var knapp = document.getElementById('kunde-send'), tekst = knapp.textContent;
    sender = true; knapp.disabled = true; knapp.textContent = 'Sender …';
    var data = { navn: s.navn, epost: s.epost, mobil: s.mobil, praksis: s.praksis, vet: s.vet, dyr: s.dyr,
      regnskap: s.regnskap, kundeliste: s.kundeliste, kilde: 'viavet.no/bli-kunde', nettsted: felt('k-kontroll') };
    var avbryt = window.AbortController ? new AbortController() : null;
    var klokke = setTimeout(function () { if (avbryt) avbryt.abort(); }, 8000);
    fetch(MOTTAK.adresse + '/rest/v1/rpc/ny_bestilling', {
      method: 'POST', headers: { 'Content-Type': 'application/json', 'apikey': MOTTAK.nokkel },
      body: JSON.stringify({ d: data }), signal: avbryt ? avbryt.signal : undefined
    }).then(function (r) { if (!r.ok) throw new Error('avvist'); visFerdig(true); })
      .catch(reserve)
      .then(function () { clearTimeout(klokke); sender = false; knapp.disabled = false; knapp.textContent = tekst; });
  }

  skjema.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!gyldig(na)) return;
    if (na < trinn.length - 1) vis(na + 1, true); else send();
  });
  skjema.addEventListener('click', function (e) {
    if (e.target.classList.contains('tilbake')) vis(na - 1, true);
  });
  skjema.addEventListener('change', function (e) {
    oppdaterLapp();
    if (e.target.name === 'vet') settFeil('k-vet', '');
  });
  // Feil vises først når feltet forlates, og forsvinner så snart det er rettet
  document.getElementById('k-navn').addEventListener('blur', function () { if (felt('k-navn')) sjekkNavn(); });
  document.getElementById('k-epost').addEventListener('blur', function () { if (felt('k-epost')) sjekkEpost(); });
  ['k-navn', 'k-epost'].forEach(function (id) {
    document.getElementById(id).addEventListener('input', function () {
      if (this.getAttribute('aria-invalid')) (id === 'k-navn' ? sjekkNavn : sjekkEpost)();
    });
  });

  document.getElementById('kunde-endre').addEventListener('click', function () { vis(trinn.length - 1, true); });
  document.getElementById('kunde-kopier').addEventListener('click', function () {
    var tekst = document.getElementById('kunde-melding').textContent;
    var status = document.getElementById('kunde-status');
    function ok() { status.textContent = 'Meldingen er kopiert. Lim den inn i en e-post til ' + EPOST + '.'; }
    function nei() { status.textContent = 'Kunne ikke kopiere. Marker teksten over og kopier den selv.'; }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(tekst).then(ok, nei); else nei();
  });

  oppdaterLapp();
  vis(0, false);
})();
