/* Kontakt oss: meldingen sendes til ViaVet og vises på adminsiden under Henvendelser.
   Når ikke sendingen fram, lages en ferdig utfylt e-post i stedet. Ingenting lagres i nettleseren. */
(function () {
  var skjema = document.getElementById('kontakt-skjema');
  if (!skjema) return;
  document.documentElement.classList.add('js');

  var EPOST = skjema.dataset.epost;
  // Mottaket er funksjonen ny_henvendelse i databasen. Nøkkelen er den åpne nøkkelen som også står i appen:
  // den kan bare legge inn en henvendelse, ikke lese eller endre noe.
  // Bare de ekte adressene sender til den ekte databasen. Alle andre adresser, og ?test=1, sender til testdatabasen.
  var EKTE_ADRESSER = ['viavet.no', 'www.viavet.no', 'plompage.github.io'];
  var ER_TEST = EKTE_ADRESSER.indexOf(location.hostname) < 0 || /[?&]test=1(&|$)/.test(location.search);
  var MOTTAK = ER_TEST
    ? { adresse: 'https://mmfgmayxrgaqtzkhtovu.supabase.co', nokkel: 'sb_publishable_x97kpHLbWo1lC4bgtcs8Ag_5ciIZ3ie' }
    : { adresse: 'https://tqevdxcoiotqxascdbxj.supabase.co', nokkel: 'sb_publishable_j1oPE5y9maDECOlNxyPxyg_RNAm9fJ_' };

  function felt(id) { return document.getElementById(id).value.trim(); }
  function tema() { var v = skjema.querySelector('input[name="tema"]:checked'); return v ? v.value : ''; }
  function svar() {
    return { tema: tema(), navn: felt('kt-navn'), epost: felt('kt-epost'), telefon: felt('kt-telefon'),
      praksis: felt('kt-praksis'), melding: document.getElementById('kt-melding').value.trim() };
  }

  // Lenker kan velge tema på forhånd, for eksempel kontakt/?tema=personvern
  var valgt = (location.search.match(/[?&]tema=([a-z]+)/) || [])[1];
  if (valgt) { var r = skjema.querySelector('input[data-kode="' + valgt + '"]'); if (r) r.checked = true; }

  function settFeil(id, tekst) {
    document.getElementById(id + '-feil').textContent = tekst;
    var inn = document.getElementById(id);
    if (inn) { if (tekst) inn.setAttribute('aria-invalid', 'true'); else inn.removeAttribute('aria-invalid'); }
    return !tekst;
  }
  var sjekk = {
    'kt-tema': function () { return settFeil('kt-tema', tema() ? '' : 'Velg hva det gjelder.'); },
    'kt-navn': function () { return settFeil('kt-navn', felt('kt-navn') ? '' : 'Skriv navnet ditt.'); },
    'kt-epost': function () {
      var e = felt('kt-epost');
      return settFeil('kt-epost', !e ? 'Skriv e-postadressen din, så vi kan svare deg.' :
        /^[^@\s]+@[^@\s]+\.[^@\s]{2,}$/.test(e) ? '' : 'E-postadressen ser ikke riktig ut. Sjekk at den har @ og et punktum.');
    },
    'kt-melding': function () { return settFeil('kt-melding', document.getElementById('kt-melding').value.trim() ? '' : 'Skriv meldingen din.'); }
  };
  function gyldig() {
    var forste = null;
    Object.keys(sjekk).forEach(function (id) { if (!sjekk[id]() && !forste) forste = id; });
    if (forste) {
      var el = forste === 'kt-tema' ? skjema.querySelector('input[name="tema"]') : document.getElementById(forste);
      el.focus();
    }
    return !forste;
  }

  function tekst(s) {
    return ['Tema: ' + s.tema, 'Navn: ' + s.navn, 'E-post: ' + s.epost,
      s.telefon ? 'Telefon: ' + s.telefon : '', s.praksis ? 'Praksis: ' + s.praksis : '', '', s.melding, '',
      'Sendt fra viavet.no/kontakt'].filter(function (l, i, a) { return l !== '' || a[i - 1] !== ''; }).join('\n');
  }
  function visFerdig(direkte) {
    var s = svar();
    skjema.hidden = true;
    var ferdig = document.getElementById('kt-ferdig');
    ferdig.hidden = false;
    document.getElementById('kt-direkte').hidden = !direkte;
    document.getElementById('kt-reserve').hidden = direkte;
    document.getElementById('kt-adresse').textContent = s.epost;
    document.getElementById('kt-tekst').textContent = tekst(s);
    var h = ferdig.querySelector(direkte ? '#kt-direkte h2' : '#kt-reserve h2');
    h.focus({ preventScroll: true });
    ferdig.scrollIntoView({ block: 'start' });
  }

  var sender = false;
  skjema.addEventListener('submit', function (e) {
    e.preventDefault();
    if (sender || !gyldig()) return;
    var s = svar();
    function reserve() {
      window.location.href = 'mailto:' + EPOST + '?subject=' + encodeURIComponent('ViaVet: ' + s.tema) + '&body=' + encodeURIComponent(tekst(s));
      visFerdig(false);
    }
    if (!window.fetch) return reserve();
    var knapp = document.getElementById('kt-send'), kt = knapp.textContent;
    sender = true; knapp.disabled = true; knapp.textContent = 'Sender …';
    var data = { tema: s.tema, navn: s.navn, epost: s.epost, telefon: s.telefon, praksis: s.praksis, melding: s.melding,
      kilde: 'viavet.no/kontakt', nettsted: felt('kt-kontroll') };
    var avbryt = window.AbortController ? new AbortController() : null;
    var klokke = setTimeout(function () { if (avbryt) avbryt.abort(); }, 8000);
    fetch(MOTTAK.adresse + '/rest/v1/rpc/ny_henvendelse', {
      method: 'POST', headers: { 'Content-Type': 'application/json', 'apikey': MOTTAK.nokkel },
      body: JSON.stringify({ d: data }), signal: avbryt ? avbryt.signal : undefined
    }).then(function (r) { if (!r.ok) throw new Error('avvist'); visFerdig(true); })
      .catch(reserve)
      .then(function () { clearTimeout(klokke); sender = false; knapp.disabled = false; knapp.textContent = kt; });
  });

  // Feil vises først når feltet forlates, og forsvinner så snart det er rettet
  ['kt-navn', 'kt-epost', 'kt-melding'].forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener('blur', function () { if (el.value.trim()) sjekk[id](); });
    el.addEventListener('input', function () { if (el.getAttribute('aria-invalid')) sjekk[id](); });
  });
  skjema.addEventListener('change', function (e) { if (e.target.name === 'tema') settFeil('kt-tema', ''); });

  document.getElementById('kt-kopier').addEventListener('click', function () {
    var t = document.getElementById('kt-tekst').textContent, st = document.getElementById('kt-status');
    function ok() { st.textContent = 'Meldingen er kopiert. Lim den inn i en e-post til ' + EPOST + '.'; }
    function nei() { st.textContent = 'Kunne ikke kopiere. Marker teksten over og kopier den selv.'; }
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ok, nei); else nei();
  });
})();
