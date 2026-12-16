// Fristkalkulator. Alt regnes ut i nettleseren. Ingenting sendes noe sted.
(function () {
  var dager = ['søndag', 'mandag', 'tirsdag', 'onsdag', 'torsdag', 'fredag', 'lørdag'];
  var mnd = ['januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'desember'];
  function les(id) { var v = document.getElementById(id).value; if (!v) return null; var d = v.split('-'); return new Date(Number(d[0]), Number(d[1]) - 1, Number(d[2])); }
  function tekst(d) { return dager[d.getDay()] + ' ' + d.getDate() + '. ' + mnd[d.getMonth()] + ' ' + d.getFullYear(); }
  function plussDager(d, n) { var r = new Date(d); r.setDate(r.getDate() + n); return r; }
  function plussMnd(d, n) {
    var r = new Date(d.getFullYear(), d.getMonth() + n, 1);
    var siste = new Date(r.getFullYear(), r.getMonth() + 1, 0).getDate();
    r.setDate(Math.min(d.getDate(), siste));
    return r;
  }
  function igjen(d) {
    var na = new Date(); na.setHours(0, 0, 0, 0);
    var n = Math.round((d - na) / 864e5);
    return n > 1 ? 'Om ' + n + ' dager' : n === 1 ? 'I morgen' : n === 0 ? 'I dag' : n === -1 ? 'Gikk ut i går' : 'Gikk ut for ' + (-n) + ' dager siden';
  }
  function sett(id, d, ekstra) { document.getElementById(id).innerHTML = d ? tekst(d).replace(/^./, function (c) { return c.toUpperCase(); }) + '<small>' + (ekstra || igjen(d)) + '</small>' : '<small>Velg en dato.</small>'; }

  function vetreg() { var d = les('vr-dato'); sett('vr-svar', d && plussDager(d, 7)); }
  function dvp() { var d = les('dvp-dato'); var m = Number(document.getElementById('dvp-art').value); sett('dvp-svar', d && plussMnd(d, m)); }
  function tilbake() {
    var d = les('tb-dato'); var n = parseInt(document.getElementById('tb-dager').value, 10);
    if (!d || isNaN(n) || n < 0) { document.getElementById('tb-svar').innerHTML = '<small>Velg dato for siste behandling og antall døgn fra preparatomtalen.</small>'; return; }
    var ut = plussDager(d, n);
    sett('tb-svar', ut, 'Tilbakeholdelsestiden er over ved samme klokkeslett som siste behandling. ' + igjen(ut) + '.');
  }
  [['vr-dato', vetreg], ['dvp-dato', dvp], ['dvp-art', dvp], ['tb-dato', tilbake], ['tb-dager', tilbake]].forEach(function (p) {
    var el = document.getElementById(p[0]); if (el) { el.addEventListener('input', p[1]); el.addEventListener('change', p[1]); }
  });
  var i = new Date(), iso = i.getFullYear() + '-' + ('0' + (i.getMonth() + 1)).slice(-2) + '-' + ('0' + i.getDate()).slice(-2);
  ['vr-dato', 'tb-dato'].forEach(function (id) { var el = document.getElementById(id); if (el) el.value = iso; });
  if (document.getElementById('vr-dato')) { vetreg(); dvp(); tilbake(); }
})();

// Priskalkulator for medisiner: pakningen først, så pris per ml eller stk med påslag. Uten mva.
(function () {
  var rot = document.getElementById('med-rader');
  if (!rot) return;
  var paslagEl = document.getElementById('med-paslag');
  var status = document.getElementById('med-status');
  var nr = 0;
  var fmt = function (n) { return n.toLocaleString('nb-NO', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); };
  var tall = function (v) { var n = parseFloat(String(v).replace(/\s/g, '').replace(',', '.')); return isFinite(n) ? n : NaN; };

  function felt(lbl, el) { var d = document.createElement('div'); var l = document.createElement('label'); nr++; el.id = 'm' + nr; l.htmlFor = el.id; l.textContent = lbl; d.appendChild(l); d.appendChild(el); return d; }
  function inp(type, ph, liste) { var i = document.createElement('input'); i.type = type; if (ph) i.placeholder = ph; if (liste) i.setAttribute('list', liste); if (type === 'text' && !liste) i.autocomplete = 'off'; if (type === 'number') { i.type = 'text'; i.inputMode = 'decimal'; i.autocomplete = 'off'; i.setAttribute('pattern', '[0-9]*[.,]?[0-9]*'); } i.addEventListener('input', regn); return i; }

  function nyRad() {
    var r = document.createElement('div'); r.className = 'medrad';
    var navn = inp('text', 'Penovet'), pak = inp('text', 'flaske', 'pakninger'), inn = inp('number', '300'), enh = inp('text', 'ml', 'innholdsenheter'), pris = inp('number', '333');
    pak.value = 'flaske'; enh.value = 'ml';
    r.appendChild(felt('Medisin', navn)); r.appendChild(felt('Pakning', pak)); r.appendChild(felt('Innhold', inn)); r.appendChild(felt('Enhet', enh)); r.appendChild(felt('Innkjøpspris per pakning', pris));
    var x = document.createElement('button'); x.type = 'button'; x.className = 'fjern'; x.textContent = '×'; x.setAttribute('aria-label', 'Fjern medisinen');
    x.addEventListener('click', function () { r.remove(); if (!rot.children.length) nyRad(); regn(); });
    r.appendChild(x);
    var ut = document.createElement('output'); ut.className = 'medut'; r.appendChild(ut);
    r._f = { navn: navn, pak: pak, inn: inn, enh: enh, pris: pris, ut: ut };
    rot.appendChild(r); regn(); return navn;
  }

  function rader() {
    var p = tall(paslagEl.value); if (!isFinite(p)) p = 0;
    return Array.prototype.map.call(rot.children, function (r) {
      var f = r._f, inn = tall(f.inn.value), pris = tall(f.pris.value);
      var pak = f.pak.value.trim() || 'pakning', enh = f.enh.value.trim() || 'enhet';
      var ok = isFinite(inn) && inn > 0 && isFinite(pris) && pris >= 0;
      var salgPak = ok ? Math.round(pris * (1 + p / 100) * 100) / 100 : NaN;
      var salgEnh = ok ? Math.round(pris * (1 + p / 100) / inn * 100) / 100 : NaN;
      return { f: f, navn: f.navn.value.trim(), pak: pak, inn: inn, enh: enh, pris: pris, ok: ok, salgPak: salgPak, salgEnh: salgEnh, paslag: p };
    });
  }

  function regn() {
    rader().forEach(function (d) {
      var ut = d.f.ut; ut.textContent = '';
      if (!d.ok) { var s = document.createElement('small'); s.textContent = 'Skriv inn innhold og innkjøpspris, så kommer salgsprisen her.'; ut.appendChild(s); return; }
      var a = document.createElement('span'); a.textContent = 'Per ' + d.enh + ': ' + fmt(d.salgEnh) + ' kr';
      var b = document.createElement('span'); b.textContent = 'Per ' + d.pak + ' (' + String(d.inn).replace('.', ',') + ' ' + d.enh + '): ' + fmt(d.salgPak) + ' kr';
      ut.appendChild(a); ut.appendChild(b);
    });
    if (status) status.textContent = '';
  }

  function tabell(skille) {
    var h = ['Medisin', 'Enhet', 'Pris uten mva', 'Pakning', 'Innhold', 'Innkjøpspris per pakning', 'Påslag %'];
    var linjer = [h];
    rader().filter(function (d) { return d.ok; }).forEach(function (d) {
      var n = d.navn || 'Uten navn', innT = String(d.inn).replace('.', ',');
      var r2 = function (x) { return x.toFixed(2).replace('.', ','); };
      linjer.push([n, d.enh, r2(d.salgEnh), d.pak, innT + ' ' + d.enh, r2(d.pris), String(d.paslag).replace('.', ',')]);
      linjer.push([n, d.pak + ' (' + innT + ' ' + d.enh + ')', r2(d.salgPak), d.pak, innT + ' ' + d.enh, r2(d.pris), String(d.paslag).replace('.', ',')]);
    });
    return linjer.map(function (l) { return l.map(function (c) { c = String(c); return skille === ';' && /[;"\n]/.test(c) ? '"' + c.replace(/"/g, '""') + '"' : c.replace(/\t/g, ' '); }).join(skille); }).join('\r\n');
  }
  function antall() { return rader().filter(function (d) { return d.ok; }).length; }

  document.getElementById('med-ny').addEventListener('click', function () { nyRad().focus(); });
  paslagEl.addEventListener('input', regn);
  document.getElementById('med-kopier').addEventListener('click', function () {
    if (!antall()) { status.textContent = 'Fyll inn minst én medisin først.'; return; }
    var t = tabell('\t');
    var ferdig = function () { status.textContent = 'Kopiert. Lim inn i Excel, Numbers eller Google Regneark.'; };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(t).then(ferdig, function () { status.textContent = 'Nettleseren tillot ikke kopiering. Bruk «Last ned som fil».'; });
    else status.textContent = 'Nettleseren tillot ikke kopiering. Bruk «Last ned som fil».';
  });
  document.getElementById('med-last').addEventListener('click', function () {
    if (!antall()) { status.textContent = 'Fyll inn minst én medisin først.'; return; }
    var blob = new Blob(['﻿' + tabell(';')], { type: 'text/csv;charset=utf-8' });
    var a = document.createElement('a'); a.href = URL.createObjectURL(blob); a.download = 'medisinpriser.csv'; document.body.appendChild(a); a.click();
    setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 500);
    status.textContent = 'Filen medisinpriser.csv er lastet ned.';
  });
  nyRad();
})();
