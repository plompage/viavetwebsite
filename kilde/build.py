#!/usr/bin/env python3
"""Bygger viavet.no som rene, statiske filer i ./site (for GitHub Pages)."""
import json, shutil, glob, os
from pathlib import Path
from PIL import Image

ROT = Path(__file__).parent
UT = ROT / "site"
BASE = "https://viavet.no/"
EPOST = "post@viavet.no"
APP = "https://plompage.github.io/vet-oppdrag/"
DATO = "2026-12-16"
DATO_TEKST = "16. desember 2026"
DOMENE_PEKER_HIT = False   # settes til True samme dag som DNS for viavet.no endres
PRIS = "890"      # ordinær pris per måned uten binding
LANS = "445"      # lanseringspris: 50 % i to år
MAIL = f"mailto:{EPOST}?subject=Pr%C3%B8vetilgang%20til%20ViaVet&body=Hei%2C%0A%0AJeg%20vil%20pr%C3%B8ve%20ViaVet.%0A%0ANavn%3A%0APraksis%3A%0ATelefon%3A%0ARegnskapsprogram%3A%0A"

LOGO = '<svg width="34" height="34" viewBox="0 0 32 32" aria-hidden="true"><path d="M8 6h16a4 4 0 0 1 4 4v14a6 6 0 0 1-6 6H10a6 6 0 0 1-6-6V10a4 4 0 0 1 4-4z" fill="#E8B93A"/><circle cx="16" cy="10.5" r="2.2" fill="#1E4230"/><path d="M10.5 15.5 16 25l5.5-9.5" fill="none" stroke="#0E0F0E" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/></svg>'

ORG = {"@type": "Organization", "@id": BASE + "#org", "name": "ViaVet", "url": BASE,
       "logo": BASE + "bilder/ikon-512.png", "email": EPOST,
       "parentOrganization": {"@type": "Organization", "name": "Daltek AS"},
       "address": {"@type": "PostalAddress", "addressLocality": "Follebu", "addressRegion": "Innlandet", "addressCountry": "NO"}}


def side(sti, tittel, besk, kropp, ld=None, aktiv="", smuler=None, skript=""):
    dyp = sti.count("/")
    p = "../" * dyp if dyp else "./"
    kanon = BASE + sti
    data = [ORG] + (ld or [])
    if smuler:
        data.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": BASE + u} for i, (n, u) in enumerate([("ViaVet", "")] + smuler)]})
    graf = json.dumps({"@context": "https://schema.org", "@graph": data}, ensure_ascii=False)

    def nav(navn, href, nokkel):
        a = ' aria-current="page"' if aktiv == nokkel else ""
        return f'<a href="{href}"{a}>{navn}</a>'
    html = f"""<!doctype html>
<html lang="nb">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{tittel}</title>
<meta name="description" content="{besk}">
<link rel="canonical" href="{kanon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ViaVet">
<meta property="og:locale" content="nb_NO">
<meta property="og:title" content="{tittel}">
<meta property="og:description" content="{besk}">
<meta property="og:url" content="{kanon}">
<meta property="og:image" content="{BASE}bilder/deling.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0E0F0E">
<link rel="icon" href="{p}favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{p}bilder/ikon-180.png">
<link rel="preload" href="{p}fonts/archivo.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{p}css/site.css">
<script type="application/ld+json">{graf}</script>
</head>
<body>
<a class="hopp" href="#hoved">Hopp til innholdet</a>
<header class="topp"><div class="innhold">
<a class="logo" href="{p}">{LOGO}ViaVet</a>
<nav aria-label="Hovedmeny">
{nav("Arbeidsdagen", p + "#dagen", "dagen")}
{nav("Pris", p + "#pris", "pris")}
{nav("Sikkerhet", p + "sikkerhet/", "sikkerhet")}
{nav("Verktøy", p + "verktoy/", "verktoy")}
</nav>
<div class="toppvalg">
<a class="knapp liten omriss" href="{APP}">Logg inn</a>
<a class="knapp liten" href="{p}bli-kunde/"{' aria-current="page"' if aktiv == "kunde" else ""}>Bli kunde</a>
</div>
</div></header>
<main id="hoved">
{kropp.replace("{{P}}", p).replace("{{MAIL}}", MAIL).replace("{{EPOST}}", EPOST).replace("{{PRIS}}", PRIS).replace("{{LANS}}", LANS).replace("{{DATO}}", DATO_TEKST)}
</main>
<footer class="bunn"><div class="innhold">
<div><a class="logo" href="{p}">{LOGO}ViaVet</a>
<p>Journalsystem for produksjonsdyrveterinærer. Utviklet og levert av Daltek AS (under stiftelse), Follebu i Gausdal.</p></div>
<nav aria-label="Om ViaVet"><strong>ViaVet</strong>
<a href="{p}#dagen">Arbeidsdagen</a><a href="{p}#pris">Pris og prøveperiode</a><a href="{p}sikkerhet/">Sikkerhet og dine data</a></nav>
<nav aria-label="Veiledning"><strong>Veiledning</strong>
<a href="{p}journalsystem-produksjonsdyr/">Velge journalsystem</a><a href="{p}viavet-eller-dyrejournal/">ViaVet eller Dyrejournal</a><a href="{p}verktoy/#medisinpriser">Priskalkulator for medisiner</a><a href="{p}verktoy/">Fristkalkulator</a></nav>
<nav aria-label="Kontakt"><strong>Kontakt</strong>
<a href="{p}kontakt/">Kontakt oss</a><a href="{APP}">Logg inn i appen</a><span>Ingen informasjonskapsler og ingen sporing</span></nav>
</div></footer>
{skript.replace("{{P}}", p)}
</body>
</html>
"""
    # Interne lenker peker på index.html, så de virker både på GitHub Pages og når filen åpnes fra disken
    def fiks(m):
        u = m.group(2)
        if u.startswith(("http", "mailto", "#", "/")) or "." in u.split("#")[0].split("/")[-1]:
            return m.group(0)
        sti_, _, anker = u.partition("#")
        sti_ = sti_ + ("" if sti_.endswith("/") else "/") if sti_ else ""
        ny = "index.html" if sti_ in ("", "./") else sti_ + "index.html"
        return f'{m.group(1)}="{ny}{"#" + anker if anker else ""}"'
    import re as _re
    html = _re.sub(r'(href)="([^"]*)"', fiks, html)
    mal = UT / sti / "index.html" if sti else UT / "index.html"
    mal.parent.mkdir(parents=True, exist_ok=True)
    mal.write_text(html, encoding="utf-8")


# ---------- Forsiden ----------
FAQ = [
    ("Hva er ViaVet?", "ViaVet er et journalsystem for veterinærer som jobber med produksjonsdyr ute hos bonden. Du registrerer dyr, diagnose, legemidler og tjenester på telefonen under besøket. Når besøket er fullført, er journalen skrevet, rapporten til Dyrehelseportalen klar til å kopieres inn, og fakturagrunnlaget ligger klart for regnskapet."),
    ("Hva koster ViaVet?", f"Ordinær pris er {PRIS} kr per veterinær per måned, eks. mva. Nå er det lanseringspris: {LANS} kr per måned i to år. Betaler du for 12 måneder om gangen, er lanseringsprisen 4 134 kr per år (ordinært 8 268 kr). Etter to år betaler du ordinær pris slik den er da. Alle funksjoner er med, og regnskapsføreren får egen bruker uten kostnad. De første 30 dagene er gratis, og du trenger ikke oppgi betalingskort."),
    ("Virker det uten dekning?", "Ja. Uten nett lagres alt på telefonen og sendes når dekningen er tilbake. Du kan starte besøk, skrive journal og fullføre oppdrag i et fjøs uten mobilsignal."),
    ("Må jeg installere noe?", "Nei. ViaVet åpnes i nettleseren på iPhone, Android, nettbrett, Mac og PC. På telefonen legger du det på hjemskjermen, så starter det som en vanlig app."),
    ("Er ViaVet koblet direkte til Dyrehelseportalen?", "Ikke ennå. ViaVet lager rapporten med én rad per legemiddel per dyr, og du kopierer den inn i Dyrehelseportalen med ett trykk. Vi arbeider for å få til en direkte kobling."),
    ("Hvilke regnskapsprogram virker ViaVet med?", "Ordrefilen lages i dag for Duett, og kundelisten importeres fra Duett slik at kundenumrene er like begge steder. Journal, rapport og fakturagrunnlag virker uansett hvilket program du bruker. Si fra hva du bruker, så ser vi på det."),
    ("Hvem kan lese journalene?", "Bare du. Verken regnskapsføreren eller vi i Daltek kan lese journalene. Hver endring lagres med tidspunkt og hvem som gjorde den."),
    ("Hva skjer etter 30 dager?", "Du får beskjed før prøveperioden er over. Vil du fortsette, velger du hvordan du vil betale. Vil du ikke, trekkes ingenting, og du kan logge inn og hente ut det du har lagt inn i 90 dager."),
    ("Får jeg med meg journalene hvis jeg slutter?", "Ja. Du kan laste ned alle journalene og alt annet du har lagt inn, når du vil, uten ekstra kostnad. Du får både en full kopi og et lesbart journalutdrag per kunde. Journalene skal oppbevares i ti år, også om du bytter system eller legger ned praksisen."),
]
faq_html = "\n".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in FAQ)
faq_ld = {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}
app_ld = {"@type": "SoftwareApplication", "@id": BASE + "#app", "name": "ViaVet", "applicationCategory": "BusinessApplication",
          "applicationSubCategory": "Journalsystem for veterinærer", "operatingSystem": "Web, iOS, Android, macOS, Windows",
          "inLanguage": "nb", "url": BASE, "image": BASE + "bilder/deling.png",
          "description": "Journalsystem for produksjonsdyrveterinærer. Du registrerer på telefonen under besøket, og ViaVet lager journal, rapport til Dyrehelseportalen og fakturagrunnlag.",
          "audience": {"@type": "Audience", "audienceType": "Veterinærer i produksjonsdyrpraksis"},
          "featureList": ["Journal per dyr med øremerke", "Rapport til Dyrehelseportalen", "Fakturagrunnlag og ordrefil til Duett", "Virker uten dekning", "DVP-besøk og avtaler", "Semin for Geno", "Vakt og vaktlag", "Egen bruker for regnskapsfører"],
          "offers": {"@type": "Offer", "price": LANS, "priceCurrency": "NOK", "description": f"Lanseringspris per veterinær per måned i to år, eks. mva. Ordinær pris er {PRIS} kr. 30 dager gratis."},
          "publisher": {"@id": BASE + "#org"}}

forside = """
<section class="apning"><div class="innhold">
<div>
<p class="hvem">Journalsystem for produksjonsdyrveterinærer</p>
<h1>Journal, rapport og fakturagrunnlag fra samme registrering</h1>
<p class="ingress">Du registrerer dyr, behandling og tjenester på telefonen under besøket. ViaVet bruker opplysningene i journalen, i rapporten til Dyrehelseportalen og i fakturagrunnlaget.</p>
<div class="valg"><a class="knapp" href="{{P}}bli-kunde/">Prøv gratis i 30 dager</a><a class="lenke-lys" href="#dagen">Se en arbeidsdag</a></div>
<p class="under">Alle funksjoner er med i prøveperioden. Du trenger ikke oppgi betalingskort.</p>
</div>
<div class="besok" data-besok aria-label="Eksempel: ett besøk blir til journal, rapport og fakturagrunnlag">
<div class="skjerm">
<p class="gard">Nordre Haugen gård</p>
<p class="sted" data-status>Kl. 09:41: besøket er fullført</p>
<ol class="steg">
<li>Start besøk<small>Grunnhonorar og kjøring legges på</small></li>
<li><span class="merke">NO 12345 0417</span><small>Subklinisk ketose. Becoplex 20 ml</small></li>
<li><span class="merke">NO 12345 0522</span><small>Klinisk mastitt, høyre fram. Borgal 2 ml</small></li>
<li class="slutt">Fullfør besøket</li>
</ol>
</div>
<div class="papirer">
<div class="papir"><h3>Journal <span>per dyr</span></h3>
<p data-steg="2"><span>0417 Subklinisk ketose</span><span>Becoplex</span></p>
<p data-steg="3"><span>0522 Klinisk mastitt</span><span>Borgal</span></p></div>
<div class="papir"><h3>Dyrehelseportalen <span>rapport</span></h3>
<p data-steg="2"><span>0522 0001 / 0417</span><span>Becoplex 20 ml</span></p>
<p data-steg="3"><span>0522 0001 / 0522</span><span>Borgal 2 ml</span></p></div>
<div class="papir"><h3>Fakturagrunnlag <span>eks. mva</span></h3>
<p data-steg="1"><span>Grunnhonorar</span><span>925,00</span></p>
<p data-steg="1"><span>Kjøring</span><span>393,00</span></p>
<p data-steg="4"><span>Legemidler</span><span>334,00</span></p>
<p class="sum" data-steg="4"><span>Sum</span><span>1 652,00</span></p></div>
</div>
<div class="besok-fot"><span>Eksempel på et besøk, med oppdiktede data.</span><button type="button" data-spill>Vis på nytt</button></div>
</div>
</div></section>

<section class="dagen" id="dagen"><div class="innhold">
<h2>En arbeidsdag med ViaVet</h2>
<p class="forklaring">Du registrerer opplysningene én gang, på gården. De brukes i journalen, i rapporten og i fakturagrunnlaget.</p>
<ol class="logg">
<li>
<div><p class="kl"><span class="merke">07:52</span></p><h3>Telefonen ringer</h3>
<p>Du legger inn kunden, når på dagen det passer, om det haster og om bonden vil at du ringer før du kommer. Dagens besøk står i den rekkefølgen du kjører dem.</p>
<ul><li>Ring kunden eller start navigasjonen fra oppdraget</li><li>Åpne dagens gårder som en rute i kartet</li></ul></div>
<div class="tlf"><img src="{{P}}bilder/arbeidsdagen.webp" width="600" height="1212" loading="lazy" alt="Arbeidsdagen i ViaVet: neste besøk merket Haster, med knappene Ring, Naviger og Start besøk. Oppdiktede data."></div>
</li>
<li>
<div><p class="kl"><span class="merke">09:14</span></p><h3>I fjøset</h3>
<p>Øremerke, diagnose, legemiddel og mengde føres per dyr på telefonen. Maler fyller inn det vanligste. Får mange dyr samme behandling, registrerer du dem samlet, med eller uten øremerker.</p>
<ul><li>Virker uten dekning. Opplysningene sendes når du er på nett igjen</li><li>Store knapper som kan brukes med én hånd</li><li>Tidligere behandlinger av dyret står rett under</li></ul></div>
<div class="tlf"><img src="{{P}}bilder/behandling.webp" width="600" height="1212" loading="lazy" alt="Behandling i ViaVet: to storfe med øremerker, diagnosene subklinisk ketose og klinisk mastitt, og legemidler med mengde. Oppdiktede data."></div>
</li>
<li>
<div><p class="kl"><span class="merke">09:41</span></p><h3>Fullfør</h3>
<p>Tjenestene foreslås fra journalen, og sjekklisten viser om noe mangler. Når du trykker Fullfør, er besøket avsluttet og journalen skrevet.</p>
<ul><li>Grunnhonorar og kjøring legges på når du starter besøket</li></ul></div>
<div class="tlf"><img src="{{P}}bilder/fullfor.webp" width="600" height="1212" loading="lazy" alt="Fullfør i ViaVet: grunnhonorar og kjøring er lagt på, og tjenester foreslås fra journalen. Oppdiktede data."></div>
</li>
<li>
<div><p class="kl"><span class="merke">15:30</span></p><h3>Rapport til Dyrehelseportalen</h3>
<p>Legemidlene du har registrert, står i rapporten til Dyrehelseportalen med én rad per legemiddel per dyr. Du kopierer den inn med ett trykk. Fristen står som gjøremål til rapporten er levert.</p>
<ul><li>Dyr, produsentnummer, legemiddel og mengde er med</li><li>Du ser hva som ikke er rapportert ennå</li></ul></div>
<div class="tlf"><img src="{{P}}bilder/rapport.webp" width="600" height="1212" loading="lazy" alt="Rapport til Dyrehelseportalen i ViaVet: to rader med legemiddel, mengde, øremerke og produsentnummer, og knappen Kopier rapport. Oppdiktede data."></div>
</li>
<li class="bred">
<div><p class="kl"><span class="merke">15:40</span></p><h3>Fakturagrunnlag</h3>
<p>Alle fullførte besøk er samlet per kunde, med tjenester, legemidler og mengder spesifisert. Du laster ned ordrefilen og importerer den i regnskapsprogrammet. I dag lages filen for Duett.</p>
<ul><li>Én faktura per kunde for perioden</li><li>Varsel om det som bør sjekkes før du sender</li></ul></div>
<div class="brett"><img src="{{P}}bilder/fakturering.webp" width="1040" height="610" loading="lazy" alt="Fakturering i ViaVet på PC: sum for perioden, knappen Last ned ordrefil og én rad per kunde. Oppdiktede data."></div>
</li>
</ol>
</div></section>

<section class="flate hvit"><div class="innhold to">
<div><h2>Også med i prisen</h2><p>Du betaler ikke ekstra for noen av funksjonene.</p></div>
<ul class="liste">
<li><strong>DVP-besøk og avtaler</strong><span>Forberedelse, notater og avvik med frist. Oversikt over hvem som skal ha neste besøk.</span></li>
<li><strong>Vakt og vaktlag</strong><span>Vaktene i kalenderen, og kollegene med navn og Ring-knapp.</span></li>
<li><strong>Semin for Geno</strong><span>Tell inseminasjoner, bomturer og drektighetskontroller.</span></li>
<li><strong>Telefon, nettbrett og PC</strong><span>Det du registrerer på telefonen, ser du også på nettbrettet og PC-en.</span></li>
<li><strong>Lønnsberegning</strong><span>Fakturert, Geno og vakt samlet, og hva du bør sette av til mva og skatt.</span></li>
<li><strong>Meldinger til oss</strong><span>Send spørsmål, feil og ønsker fra appen, så svarer vi.</span></li>
</ul>
</div></section>

<section class="flate mork"><div class="innhold to">
<div><h2>Bare du kan lese journalene dine</h2>
<p>Bare du kan lese journalene dine. Verken regnskapsføreren eller vi i Daltek kan det. Regnskapsføreren får egen bruker uten kostnad og ser kunder, oppdrag og fakturagrunnlag.</p>
<p>Hver endring i journalen lagres med tidspunkt og hvem som gjorde den, og du kan hente ut journalen per kunde i tidsrekkefølge. Du inngår en databehandleravtale med oss før du legger inn data.</p>
<div class="fremhev"><h3>Journalene er dine</h3><p>Du kan laste ned alle journalene og alt annet du har lagt inn, når du vil, uten ekstra kostnad. Det gjelder også om du bytter system eller legger ned praksisen. Journalene skal oppbevares i ti år, og med ViaVet har du dem alltid selv.</p></div>
<p><a href="{{P}}sikkerhet/">Les om sikkerhet og dine data</a></p></div>
<div class="rull"><table>
<thead><tr><th scope="col">Hvem ser hva</th><th scope="col">Du</th><th scope="col">Regnskapsfører</th><th scope="col">Daltek</th></tr></thead>
<tbody>
<tr><th scope="row">Kunder og oppdrag</th><td class="ja">Ja</td><td class="ja">Ja</td><td>Ved support</td></tr>
<tr><th scope="row">Fakturagrunnlag</th><td class="ja">Ja</td><td class="ja">Ja</td><td>Ved support</td></tr>
<tr><th scope="row">Journal, dyr og behandling</th><td class="ja">Ja</td><td class="nei">Nei</td><td class="nei">Nei</td></tr>
<tr><th scope="row">DVP-notater og avvik</th><td class="ja">Ja</td><td class="nei">Nei</td><td class="nei">Nei</td></tr>
</tbody></table></div>
</div></section>

<section class="flate"><div class="innhold to">
<div class="bilde"><img src="{{P}}bilder/ku.webp" width="800" height="1000" loading="lazy" alt="Rødbrun ku med bjelle på skogsbeite."></div>
<div><h2>Utviklet sammen med en veterinær</h2>
<p>ViaVet er utviklet i Gausdal, sammen med en produksjonsdyrveterinær i Gudbrandsdalen. Appen har vært i daglig bruk i praksisen siden november 2026, og de fleste endringene bygger på erfaringene hennes fra gårdsbesøk.</p>
<p>Har du et spørsmål, finner en feil eller savner noe, kan du sende oss en melding fra appen.</p></div>
</div></section>

<section class="flate pris" id="pris"><div class="innhold to">
<div><h2>Pris og prøveperiode</h2>
<p class="merke">Lanseringspris: halv pris i to år</p>
<p class="tall"><span class="na">{{LANS}} kr</span> <del><span class="lese">Ordinær pris </span>{{PRIS}} kr</del><small>per veterinær per måned, eks. mva</small></p>
<p style="margin-top:24px">De første 30 dagene er gratis, med alle funksjoner. Du trenger ikke oppgi betalingskort, og ingenting trekkes automatisk. Hvis du fortsetter, beholder du det du har lagt inn.</p>
<a class="knapp" href="{{P}}bli-kunde/">Prøv gratis i 30 dager</a>
<p style="font-size:15px;margin-top:14px">Du fyller ut et kort skjema og får en invitasjon på e-post. Vi kan hjelpe deg med å legge inn kundelisten.</p></div>
<div><div class="rull"><table class="pristabell">
<thead><tr><th scope="col">Betal for</th><th scope="col">Per måned</th><th scope="col">Du betaler</th></tr></thead>
<tbody>
<tr><th scope="row">1 måned</th><td><del><span class="lese">Ordinær pris </span>890 kr</del> <b>445 kr</b></td><td><del><span class="lese">Ordinær pris </span>890 kr</del> <b>445 kr</b></td></tr>
<tr><th scope="row">3 måneder</th><td><del><span class="lese">Ordinær pris </span>850 kr</del> <b>425 kr</b></td><td><del><span class="lese">Ordinær pris </span>2 550 kr</del> <b>1 275 kr</b></td></tr>
<tr><th scope="row">6 måneder</th><td><del><span class="lese">Ordinær pris </span>798 kr</del> <b>399 kr</b></td><td><del><span class="lese">Ordinær pris </span>4 788 kr</del> <b>2 394 kr</b></td></tr>
<tr><th scope="row">12 måneder</th><td><del><span class="lese">Ordinær pris </span>689 kr</del> <b>344,50 kr</b></td><td><del><span class="lese">Ordinær pris </span>8 268 kr</del> <b>4 134 kr</b></td></tr>
<tr><th scope="row">Regnskapsfører</th><td><b>0 kr</b></td><td><b>0 kr</b></td></tr>
</tbody></table></div>
<p class="vilkar">Alle priser er eks. mva. Den overstrøkne prisen er ordinær pris. Lanseringsprisen gjelder i to år fra du starter og reguleres en gang i året med konsumprisindeksen. Etter to år betaler du ordinær pris slik den er da.</p></div>
</div></section>

<section class="flate hvit"><div class="innhold smal">
<h2 style="margin-bottom:28px">Spørsmål og svar</h2>
FAQ_HER
</div></section>

<section class="slutt"><div class="innhold">
<h2>Prøv ViaVet i 30 dager</h2>
<a class="knapp" href="{{P}}bli-kunde/">Prøv gratis i 30 dager</a>
<p>Det er gratis, og du trenger ikke oppgi betalingskort. Du kan laste ned alt du har lagt inn, også om du ikke fortsetter.</p>
</div></section>
""".replace("FAQ_HER", faq_html)

# ---------- Sikkerhet ----------
sikkerhet = """
<section class="hode"><div class="innhold">
<p class="smuler"><a href="{{P}}">ViaVet</a> / Sikkerhet og dine data</p>
<h1>Sikkerhet og dine data</h1>
<p class="ingress">Her står hvem som kan lese journalene, hvordan de er beskyttet, og hvordan du henter ut det du har lagt inn.</p>
</div></section>
<article class="artikkel"><div class="innhold smal">
<div class="svar"><p>Journalene er kryptert, og bare du kan lese dem. Du kan laste ned alt du har lagt inn, når du vil, uten ekstra kostnad.</p></div>

<h2>Journalene er dine</h2>
<p>Du kan laste ned alle journalene og alt annet du har lagt inn, når du vil, uten ekstra kostnad. Det gjelder også om du bytter system eller legger ned praksisen. Filene kan leses uten ViaVet.</p>
<p>Journalene skal oppbevares i ti år etter <a href="https://lovdata.no/dokument/SF/forskrift/2006-02-20-229">forskrift om journal for dyrehelsepersonell</a>. Med ViaVet har du dem alltid selv.</p>
<h3>Dette kan du laste ned</h3>
<ul>
<li><strong>Full kopi av alt:</strong> én fil med kunder, oppdrag, journaler, medisinliste, prisliste og vakter. Du åpner journalene i kopien med journalpassordet ditt.</li>
<li><strong>Journalutdrag per kunde:</strong> lesbar tekst med alle besøk, dyr, diagnoser, behandlinger og legemidler.</li>
<li><strong>Fakturagrunnlag og rapporter:</strong> ordrefil til regnskapsprogrammet, varefil, og rapporten til Dyrehelseportalen som tabell.</li>
</ul>
<p>Velger du å ikke fortsette etter prøveperioden, blir kontoen stående i 90 dager slik at du kan hente ut det du har lagt inn. Slutter du som kunde senere, får du en full eksport, og deretter slettes dataene, også fra sikkerhetskopiene innen 90 dager.</p>

<h2>Bare du kan lese journalene dine</h2>
<p>Journalene er kryptert, og bare du kan lese dem. Verken regnskapsføreren eller vi i Daltek har tilgang til dem.</p>

<h2>Tilgang og personvern</h2>
<div class="rull"><table>
<tbody>
<tr><th scope="row">Hvem ser hva</th><td>Du ser alt. Regnskapsføreren ser det som trengs til regnskapet, men ikke journalene.</td></tr>
<tr><th scope="row">Innlogging</th><td>Innloggingen har to trinn, slik du kjenner fra nettbanken. Ingen kommer inn med bare passordet ditt.</td></tr>
<tr><th scope="row">Avtale</th><td>Før du starter, godtar du en avtale i appen. Den sier at vi bare bruker opplysningene dine til å levere ViaVet til deg.</td></tr>
<tr><th scope="row">Lagring</th><td>Dataene lagres i Sverige.</td></tr>
<tr><th scope="row">Sikkerhetskopi</th><td>Vi tar sikkerhetskopi av alt minst én gang i måneden.</td></tr>
<tr><th scope="row">Reklame</th><td>Ingen sporing eller reklame, verken i appen eller på nettsiden.</td></tr>
</tbody></table></div>

<h2>Spørsmål om personvern eller avtalen?</h2>
<p><a href="{{P}}kontakt/?tema=personvern">Send oss en melding</a>, så svarer vi.</p>
<p class="oppdatert">Sist oppdatert {{DATO}}.</p>
</div></article>
"""

# ---------- Veiledning ----------
veiledning = """
<section class="hode"><div class="innhold">
<p class="smuler"><a href="{{P}}">ViaVet</a> / Velge journalsystem</p>
<h1>Journalsystem for produksjonsdyrveterinærer: hva bør du se etter?</h1>
<p class="ingress">En kort veiledning for veterinærer som jobber ute hos bonden, alene eller i vaktlag, og vurderer å gå fra papir til digital journal eller å bytte system.</p>
</div></section>
<article class="artikkel"><div class="innhold smal">
<div class="svar"><p>Et journalsystem for produksjonsdyrpraksis bør virke på telefonen uten dekning, føre journal per dyr med øremerke, gi deg legemiddelrapporten uten dobbeltføring, og lage fakturagrunnlaget fra det du allerede har registrert. Klinikkfunksjoner som timebestilling og lager er sjelden det som avgjør.</p></div>

<h2>Hva regelverket krever</h2>
<p>Dyrehelsepersonell skal føre journal når de gir dyrehelsehjelp. Mattilsynet beskriver kravene slik:</p>
<ul>
<li>Nedtegnelsene skal i de fleste tilfeller gjøres på stedet ved besøk på gårdsbruk. Den fullstendige rapporten kan skrives senere, men må bygge på det som ble notert under besøket.</li>
<li>Opplysningene skal kunne fremstilles kronologisk.</li>
<li>Et elektronisk journalsystem må kunne oppsummere undersøkelser, behandlinger, kommunikasjon med dyreholder og forskrivning av resepter.</li>
<li>Endringer i journalen må kunne spores.</li>
<li>Journalopplysninger skal oppbevares i ti år. Det gjelder også om du bytter journalsystem eller legger ned praksisen.</li>
<li>Bruk av legemidler på matproduserende dyr skal rapporteres til Veterinært legemiddelregister (VetReg) innen 7 dager.</li>
</ul>
<p class="kilde">Kilder: <a href="https://mattilsynet.no/dyr/dyrehelsepersonell/kravene-ved-journalforing-for-dyrehelsepersonell">Mattilsynet, kravene ved journalføring for dyrehelsepersonell</a> , <a href="https://mattilsynet.no/dyr/dyrehelsepersonell/rapportering-til-vetreg-og-koder-til-resepter">Mattilsynet, rapportering til VetReg</a> og <a href="https://lovdata.no/dokument/SF/forskrift/2006-02-20-229">forskrift om journal for dyrehelsepersonell</a>, § 6.</p>

<h2>Sju spørsmål å stille leverandøren</h2>
<h3>1. Virker det i et fjøs uten dekning?</h3>
<p>Kravet om å notere på stedet er vanskelig å oppfylle hvis systemet trenger nett. Spør om du kan starte et besøk, skrive journal og fullføre uten signal, og hva som skjer når nettet kommer tilbake.</p>
<h3>2. Hvor mange ganger må du skrive det samme?</h3>
<p>Dyr, diagnose, legemiddel og mengde trengs i journalen, i legemiddelrapporten og på fakturaen. Et godt system lar deg registrere én gang. Be om å få se hele veien fra et besøk til rapport og faktura.</p>
<h3>3. Hvordan kommer rapporten til Dyrehelseportalen og VetReg?</h3>
<p>Noen systemer sender direkte, andre lager rapporten slik at du kopierer den inn. Direkte sending sparer et steg. Spør også hva leverandøren planlegger for den nasjonale e-reseptløsningen for dyr.</p>
<h3>4. Kan du registrere mange dyr på én gang?</h3>
<p>Drektighetsundersøkelser og vaksinering av en flokk gir mange like oppføringer. Spør om du kan registrere en gruppe med resultat per dyr, og om det går uten øremerker.</p>
<h3>5. Passer det regnskapsprogrammet ditt?</h3>
<p>Spør hvilke regnskapsprogram systemet kan levere til, om koblingen koster ekstra, og om regnskapsføreren kan få tilgang uten å se journalene.</p>
<h3>6. Hva koster det for akkurat din praksis?</h3>
<p>Regn ut prisen for din situasjon. I et vaktsamarbeid der hver veterinær har eget organisasjonsnummer, kan hver enkelt regnes som egen kunde. Spør også hva import av data og integrasjoner koster.</p>
<h3>7. Får du dataene med deg ut?</h3>
<p>Journalene skal oppbevares i ti år, også etter at du har sluttet å bruke systemet. Spør om du kan laste ned en full kopi selv, om det koster noe, om formatet kan leses uten leverandøren, og hvor lenge du har tilgang hvis du sier opp.</p>

<h2>Slik svarer ViaVet på de sju spørsmålene</h2>
<div class="rull"><table>
<thead><tr><th scope="col">Spørsmål</th><th scope="col">ViaVet</th></tr></thead>
<tbody>
<tr><th scope="row">Uten dekning</th><td>Ja. Du registrerer som vanlig, og alt sendes når du får dekning igjen.</td></tr>
<tr><th scope="row">Dobbeltføring</th><td>Nei. Én registrering gir journal, rapport og fakturagrunnlag.</td></tr>
<tr><th scope="row">Dyrehelseportalen</th><td>Rapporten kopieres inn med ett trykk. Direkte sending finnes ikke ennå.</td></tr>
<tr><th scope="row">Mange dyr</th><td>Ja, med resultat per dyr, med eller uten øremerker.</td></tr>
<tr><th scope="row">Regnskap</th><td>Ordrefil for Duett. Regnskapsfører har egen bruker uten journaltilgang, uten kostnad.</td></tr>
<tr><th scope="row">Pris</th><td>Lanseringspris {{LANS}} kr per veterinær per måned i to år, eks. mva. Ordinær pris er {{PRIS}} kr. Alle funksjoner er inkludert.</td></tr>
<tr><th scope="row">Data ut</th><td>Full kopi og lesbart journalutdrag per kunde. Du laster ned selv, når som helst, uten kostnad.</td></tr>
</tbody></table></div>
<p>Trenger du timebestilling på nett, lagerstyring, SMS-innkalling eller forsikringsoppgjør for smådyr, er ViaVet ikke riktig valg. Da bør du se på et klinikksystem. Se også <a href="{{P}}viavet-eller-dyrejournal/">ViaVet eller Dyrejournal</a>.</p>
<p><a class="knapp gronn" href="{{P}}bli-kunde/">Prøv gratis i 30 dager</a></p>
<p class="oppdatert">Sist oppdatert {{DATO}}. Regelverket kan endre seg. Kontroller alltid mot Mattilsynets egne sider.</p>
</div></article>
"""

# ---------- Sammenligning ----------
sammenlign = """
<section class="hode"><div class="innhold">
<p class="smuler"><a href="{{P}}">ViaVet</a> / ViaVet eller Dyrejournal</p>
<h1>ViaVet eller Dyrejournal?</h1>
<p class="ingress">En sammenligning for veterinærer i produksjonsdyrpraksis. Vi lager ViaVet, så les den med det i tankene. Opplysningene om Dyrejournal er hentet fra deres egne nettsider.</p>
</div></section>
<article class="artikkel"><div class="innhold smal">
<div class="svar"><p>Dyrejournal er et bredt journalsystem for smådyr, produksjonsdyr og hest, med flere integrasjoner. ViaVet er laget bare for arbeidsdagen ute hos bonden, og koster omtrent halvparten for en veterinær som jobber alene. Trenger du klinikkfunksjoner eller direkte sending til Dyrehelseportalen i dag, passer Dyrejournal best.</p></div>

<h2>Side om side</h2>
<div class="rull"><table>
<thead><tr><th scope="col"></th><th scope="col">ViaVet</th><th scope="col">Dyrejournal</th></tr></thead>
<tbody>
<tr><th scope="row">Laget for</th><td>Produksjonsdyrpraksis ute hos bonden</td><td>Smådyr, produksjonsdyr og hest, klinikker og enkeltveterinærer</td></tr>
<tr><th scope="row">Pris for én veterinær</th><td>{{PRIS}} kr per måned. Lanseringspris {{LANS}} kr i to år</td><td>1 099 kr per måned</td></tr>
<tr><th scope="row">Flere veterinærer</th><td>{{PRIS}} kr per veterinær</td><td>549 kr per påfølgende veterinær i samme foretak. Veterinærer med hvert sitt organisasjonsnummer regnes hver for seg</td></tr>
<tr><th scope="row">Regnskapsfører eller assistent</th><td>0 kr</td><td>219 kr per måned</td></tr>
<tr><th scope="row">Regnskapsprogram</th><td>Ordrefil for Duett, inkludert</td><td>Tripletex, Fiken, PowerOffice GO eller Duett for 219 kr per måned</td></tr>
<tr><th scope="row">Dyrehelseportalen</th><td>Rapporten kopieres inn</td><td>Integrasjon er inkludert</td></tr>
<tr><th scope="row">Timebestilling, SMS og lager</th><td>Nei</td><td>Ja</td></tr>
<tr><th scope="row">KI-hjelp til journal</th><td>Ikke ennå</td><td>Ja. Tilkobling til KI-assistent koster 219 kr per måned</td></tr>
<tr><th scope="row">Uten dekning</th><td>Ja</td><td>Ikke omtalt på nettsidene deres</td></tr>
<tr><th scope="row">DVP-besøk, semin for Geno og vaktlag</th><td>Ja</td><td>Ikke omtalt på nettsidene deres</td></tr>
<tr><th scope="row">Import av data ved oppstart</th><td>Hjelp med kundeliste, prisliste og medisinliste er inkludert</td><td>5 500 kr for import fra tidligere journalsystem</td></tr>
<tr><th scope="row">Uttak av data når du slutter</th><td>Du laster ned alt selv, når som helst, på mobil, nettbrett og PC. Uten kostnad</td><td>Bestilles fra Dyrejournal og leveres som CSV. 5 500 kr per 14.12.2026</td></tr>
<tr><th scope="row">Binding</th><td>Ingen</td><td>Ingen</td></tr>
</tbody></table></div>
<p class="kilde">Alle priser er eks. mva. Dyrejournals priser og funksjoner er lest {{DATO}} fra <a href="https://www.dyrejournal.no/v2/siste-nytt/priser/20">prislisten</a> , <a href="https://www.dyrejournal.no/v2/om-dyrejournal/om-dyrejournal/5">produktbeskrivelsen</a> og <a href="https://dyrejournal.no/v2/Siste%20nytt/">nyhetssaken om oppbevaring av journaler</a> deres. De kan ha rabatter og funksjoner som ikke står der. Ser du en feil, skriv til <a href="mailto:{{EPOST}}">{{EPOST}}</a>, så retter vi den.</p>

<h2>Journalene skal oppbevares i ti år</h2>
<p>Etter <a href="https://lovdata.no/dokument/SF/forskrift/2006-02-20-229">forskrift om journal for dyrehelsepersonell</a> skal journalopplysninger oppbevares i ti år. Bytter du journalsystem eller legger ned praksisen, må du selv sørge for at journalene tas vare på. Derfor betyr det noe hvordan du får dem ut.</p>
<p>I ViaVet laster du ned en full kopi og et lesbart journalutdrag per kunde selv, når du vil. Hos Dyrejournal bestilles uttaket, og det koster 5 500 kr eks. mva per 14.12.2026.</p>

<h2>Velg Dyrejournal hvis</h2>
<ul>
<li>du driver klinikk eller kombinert praksis med smådyr</li>
<li>du trenger timebestilling på nett, lagerstyring eller SMS-innkalling</li>
<li>du vil ha direkte integrasjon med Dyrehelseportalen og DyreID i dag</li>
<li>du vil ha direkte kobling til regnskapsprogrammet, for eksempel Tripletex, Fiken eller PowerOffice GO</li>
</ul>
<h2>Velg ViaVet hvis</h2>
<ul>
<li>du jobber med produksjonsdyr ute på gårdene, alene eller i vaktlag</li>
<li>du vil at journal, rapport og fakturagrunnlag skal være ferdig når du forlater gården</li>
<li>du ofte står i fjøs uten dekning</li>
<li>du bruker Duett, eller vil gi regnskapsføreren tilgang uten at hun ser journalene</li>
<li>du vil ha DVP-besøk, semin for Geno og vaktlaget i samme app</li>
<li>du vil kunne hente ut journalene dine selv, uten ekstra kostnad</li>
</ul>
<p>Er du usikker, prøv ViaVet i 30 dager på egne oppdrag. Det koster ingenting, og du kan laste ned alt du har lagt inn.</p>
<p><a class="knapp gronn" href="{{P}}bli-kunde/">Prøv gratis i 30 dager</a></p>
<p class="oppdatert">Sist oppdatert {{DATO}}.</p>
</div></article>
"""

# ---------- Verktøy ----------
verktoy = """
<section class="hode"><div class="innhold">
<p class="smuler"><a href="{{P}}">ViaVet</a> / Verktøy</p>
<h1>Verktøy for produksjonsdyrveterinærer</h1>
<p class="ingress">Regn ut salgsprisen på medisiner, fristen for rapportering til VetReg, neste DVP-besøk og når tilbakeholdelsestiden er over. Verktøyene er gratis og krever ikke innlogging. Det du skriver inn, blir ikke lagret eller sendt.</p>\n<p class="hopplenker"><a href="#medisinpriser">Medisinpriser</a> <a href="#vr-dato">VetReg-frist</a> <a href="#dvp-art">DVP-frist</a> <a href="#tb-dato">Tilbakeholdelsestid</a></p>
</div></section>
<article class="artikkel"><div class="innhold smal">

<div class="boks" id="medisinpriser"><h2>Priskalkulator for medisiner</h2>
<p>Legg inn pakningen slik du kjøper den, for eksempel en flaske på 300 ml. Kalkulatoren legger på påslaget ditt og regner ut salgsprisen per pakning og per ml eller stk. Alle priser er uten mva.</p>
<label for="med-paslag">Påslag i prosent</label><input type="text" id="med-paslag" value="10" inputmode="decimal" autocomplete="off" style="width:8em">
<div id="med-rader" class="medrader"></div>
<datalist id="pakninger"><option value="flaske"><option value="eske"><option value="pose"><option value="tube"><option value="boks"><option value="kanne"><option value="pakke"></datalist>
<datalist id="innholdsenheter"><option value="ml"><option value="stk"><option value="dose"><option value="g"><option value="tablett"><option value="tube"></datalist>
<div class="medknapper"><button type="button" class="knapp gronn liten" id="med-ny">Legg til medisin</button><button type="button" class="knapp liten lys" id="med-kopier">Kopier som tabell</button><button type="button" class="knapp liten lys" id="med-last">Last ned som fil</button></div>
<p id="med-status" class="kilde" role="status" aria-live="polite" style="margin:12px 0 0"></p>
<p class="kilde" style="margin:10px 0 0">Tabellen har to linjer per medisin, én per ml eller stk og én per pakning, slik de legges inn som enheter i medisinlisten i ViaVet. Ingenting du skriver inn, lagres eller sendes noe sted.</p></div>

<div class="boks"><h2>Frist for rapportering til VetReg</h2>
<p>Bruk av legemidler på matproduserende dyr skal rapporteres innen 7 dager.</p>
<label for="vr-dato">Dato for behandlingen</label><input type="date" id="vr-dato">
<output id="vr-svar" for="vr-dato" aria-live="polite"><small>Velg en dato.</small></output>
<p class="kilde" style="margin:14px 0 0">Kilde: <a href="https://mattilsynet.no/dyr/dyrehelsepersonell/rapportering-til-vetreg-og-koder-til-resepter">Mattilsynet, rapportering til VetReg</a>.</p></div>

<div class="boks"><h2>Frist for neste DVP-besøk</h2>
<p>Dyrevelferdsprogrammene krever besøk minst hver 16. måned for storfe og hver 18. måned for sau.</p>
<div class="felt"><div><label for="dvp-art">Dyreslag</label><select id="dvp-art"><option value="16">Storfe (16 måneder)</option><option value="18">Sau (18 måneder)</option></select></div>
<div><label for="dvp-dato">Dato for forrige DVP-besøk</label><input type="date" id="dvp-dato"></div></div>
<output id="dvp-svar" for="dvp-art dvp-dato" aria-live="polite"><small>Velg en dato.</small></output>
<p class="kilde" style="margin:14px 0 0">Kilde: <a href="https://www.animalia.no/contentassets/9eb8ae75873d4835b659b4e55accc59a/tabell-dvp-pdf.pdf">Animalia, oversikt over dyrevelferdsprogrammene</a>. Fristen som gjelder for besetningen, står i Velferdsportalen.</p></div>

<div class="boks"><h2>Når er tilbakeholdelsestiden over?</h2>
<p>Skriv inn antall døgn fra preparatomtalen for legemidlet, dyrearten og produktet (melk eller slakt). Kalkulatoren legger bare til døgnene. Den kjenner ikke legemidlene.</p>
<div class="felt"><div><label for="tb-dato">Dato for siste behandling</label><input type="date" id="tb-dato"></div>
<div><label for="tb-dager">Antall døgn</label><input type="number" id="tb-dager" min="0" max="400" inputmode="numeric" style="width:8em"></div></div>
<output id="tb-svar" for="tb-dato tb-dager" aria-live="polite"><small>Velg dato for siste behandling og antall døgn fra preparatomtalen.</small></output>
<p class="kilde" style="margin:14px 0 0">Kontroller alltid mot preparatomtalen. Ved økologisk produksjon gjelder lengre tilbakeholdelsestid.</p></div>

<h2>Frister i ViaVet</h2>
<p>Når du fører journal i ViaVet, står rapporten til Dyrehelseportalen som gjøremål til den er levert, og kunder med DVP-frist innen 60 dager vises på arbeidsdagen din.</p>
<p><a class="knapp gronn" href="{{P}}bli-kunde/">Prøv gratis i 30 dager</a></p>
<p class="oppdatert">Sist oppdatert {{DATO}}. Kalkulatoren er et hjelpemiddel. Du har selv ansvaret for fristene.</p>
</div></article>
"""


# ---------- Kontakt ----------
kontakt = """
<section class="hode"><div class="innhold">
<p class="smuler"><a href="{{P}}">ViaVet</a> / Kontakt oss</p>
<h1>Kontakt oss</h1>
<p class="ingress">Velg hva det gjelder og skriv meldingen din, så svarer vi på e-post.</p>
</div></section>
<article class="artikkel"><div class="innhold smal">
<noscript><div class="svar"><p>Skjemaet trenger JavaScript. Du kan også sende en e-post til <a href="mailto:{{EPOST}}">{{EPOST}}</a>.</p></div></noscript>
<form id="kontakt-skjema" novalidate data-epost="{{EPOST}}">
<fieldset class="sporsmal" style="margin-top:0"><legend>Hva gjelder det?</legend>
<div class="valgrad"><label><input type="radio" name="tema" value="Spørsmål om ViaVet" data-kode="viavet"><span>Spørsmål om ViaVet</span></label><label><input type="radio" name="tema" value="Pris og avtale" data-kode="pris"><span>Pris og avtale</span></label><label><input type="radio" name="tema" value="Personvern og data" data-kode="personvern"><span>Personvern og data</span></label><label><input type="radio" name="tema" value="Hjelp med appen" data-kode="hjelp"><span>Hjelp med appen</span></label><label><input type="radio" name="tema" value="Samarbeid" data-kode="samarbeid"><span>Samarbeid</span></label><label><input type="radio" name="tema" value="Annet" data-kode="annet"><span>Annet</span></label></div>
<p class="feil" id="kt-tema-feil" role="alert"></p></fieldset>
<div class="tekstfelt"><label for="kt-navn">Navn</label>
<input id="kt-navn" name="navn" type="text" autocomplete="name" autocapitalize="words" aria-describedby="kt-navn-feil">
<p class="feil" id="kt-navn-feil" role="alert"></p></div>
<div class="tekstfelt"><label for="kt-epost">E-post</label>
<input id="kt-epost" name="epost" type="email" autocomplete="email" inputmode="email" autocapitalize="none" spellcheck="false" aria-describedby="kt-epost-feil">
<p class="feil" id="kt-epost-feil" role="alert"></p></div>
<div class="tekstfelt"><label for="kt-telefon">Telefon <small>(valgfritt)</small></label>
<input id="kt-telefon" name="telefon" type="tel" autocomplete="tel" inputmode="tel"></div>
<div class="tekstfelt"><label for="kt-praksis">Praksis eller foretak <small>(valgfritt)</small></label>
<input id="kt-praksis" name="praksis" type="text" autocomplete="organization"></div>
<div class="tekstfelt"><label for="kt-melding">Melding</label>
<textarea id="kt-melding" name="melding" rows="7" maxlength="4000" aria-describedby="kt-melding-feil"></textarea>
<p class="feil" id="kt-melding-feil" role="alert"></p></div>
<div class="lese" aria-hidden="true"><label for="kt-kontroll">La dette feltet stå tomt</label><input id="kt-kontroll" name="kontrollfelt" type="text" tabindex="-1" autocomplete="off"></div>
<div class="videre"><button class="knapp" type="submit" id="kt-send">Send meldingen</button></div>
<p class="trygg">Meldingen lagres i Sverige. Vi bruker opplysningene bare til å svare deg.</p>
</form>

<div id="kt-ferdig" class="ferdig" hidden>
<div id="kt-direkte">
<p class="merke">Mottatt</p>
<h2 tabindex="-1">Takk for meldingen</h2>
<p>Vi svarer til <strong id="kt-adresse"></strong>.</p>
</div>
<div id="kt-reserve" hidden>
<p class="merke">Ett trykk igjen</p>
<h2 tabindex="-1">Send e-posten som åpnet seg</h2>
<p>Vi fikk ikke sendt meldingen direkte. E-postprogrammet ditt skal i stedet ha åpnet en ferdig utfylt e-post til {{EPOST}}. Trykk send der.</p>
<div class="boks"><h3>Åpnet det seg ingen e-post?</h3>
<p>Kopier meldingen og send den til <a href="mailto:{{EPOST}}">{{EPOST}}</a>.</p>
<pre id="kt-tekst" tabindex="0"></pre>
<div class="medknapper"><button type="button" class="knapp gronn liten" id="kt-kopier">Kopier meldingen</button></div>
<p id="kt-status" class="kilde" role="status" style="margin:12px 0 0"></p></div>
</div>
</div>
</div></article>
"""

blikunde = """
<section class="hode"><div class="innhold">
<p class="smuler"><a href="{{P}}">ViaVet</a> / Bli kunde</p>
<h1>Prøv ViaVet gratis i 30 dager</h1>
<p class="ingress">Fyll ut skjemaet, så setter vi opp ViaVet for praksisen din. Det tar omtrent ett minutt. Du betaler ingenting nå og trenger ikke oppgi betalingskort.</p>
</div></section>

<section class="kunde"><div class="innhold">
<div>
<noscript><div class="svar"><p>Skjemaet trenger JavaScript. Du kan også sende en e-post til <a href="{{MAIL}}">{{EPOST}}</a>, så svarer vi med en invitasjon.</p></div></noscript>
<div class="gang" id="kunde-gang"><p class="merke" id="kunde-gang-tekst" role="status">Steg 1 av 3</p><ol aria-hidden="true"><li></li><li></li><li></li></ol></div>

<form id="kunde-skjema" novalidate data-epost="{{EPOST}}">

<div class="trinn">
<h2 tabindex="-1">Fortell om praksisen</h2>
<fieldset class="sporsmal"><legend>Hvilke dyr jobber du mest med?</legend>
<span class="hjelp">Velg alle som passer.</span>
<div class="valgrad"><label><input type="checkbox" name="dyr" value="Storfe"><span>Storfe</span></label><label><input type="checkbox" name="dyr" value="Sau"><span>Sau</span></label><label><input type="checkbox" name="dyr" value="Geit"><span>Geit</span></label><label><input type="checkbox" name="dyr" value="Gris"><span>Gris</span></label></div></fieldset>
<fieldset class="sporsmal"><legend>Er du med i et vaktlag?</legend>
<div class="valgrad"><label><input type="radio" name="vaktlag" value="Nei"><span>Nei</span></label><label><input type="radio" name="vaktlag" value="Ja, 2–4"><span>Ja, 2–4 veterinærer</span></label><label><input type="radio" name="vaktlag" value="Ja, 5+"><span>Ja, 5 eller flere</span></label></div></fieldset>
<div class="videre"><button class="knapp" type="submit">Neste</button></div>
</div>

<div class="trinn" hidden>
<h2 tabindex="-1">Slik jobber du i dag</h2>
<p>Svarene gjør at vi kan ha det riktige klart til deg. Du kan hoppe over det du ikke vet.</p>
<fieldset class="sporsmal"><legend>Hvilket regnskapsprogram bruker du eller regnskapsføreren?</legend>
<div class="valgrad"><label><input type="radio" name="regnskap" value="Duett"><span>Duett</span></label><label><input type="radio" name="regnskap" value="Fiken"><span>Fiken</span></label><label><input type="radio" name="regnskap" value="Tripletex"><span>Tripletex</span></label><label><input type="radio" name="regnskap" value="PowerOffice Go"><span>PowerOffice Go</span></label><label><input type="radio" name="regnskap" value="Annet"><span>Annet</span></label><label><input type="radio" name="regnskap" value="Vet ikke"><span>Vet ikke</span></label></div></fieldset>
<fieldset class="sporsmal"><legend>Vil du ha med kundene dine fra start?</legend>
<div class="valgrad"><label><input type="radio" name="kundeliste" value="Ja, jeg har en liste"><span>Ja, jeg har en liste</span></label><label><input type="radio" name="kundeliste" value="Ja, men trenger hjelp"><span>Ja, men trenger hjelp</span></label><label><input type="radio" name="kundeliste" value="Nei, jeg starter tomt"><span>Nei, jeg starter tomt</span></label></div></fieldset>
<div class="videre"><button class="knapp" type="submit">Neste</button><button class="tilbake" type="button">Tilbake</button></div>
</div>

<div class="trinn" hidden>
<h2 tabindex="-1">Hvor skal invitasjonen sendes?</h2>
<div class="tekstfelt"><label for="k-navn">Navn</label>
<input id="k-navn" name="navn" type="text" autocomplete="name" autocapitalize="words" enterkeyhint="next" aria-describedby="k-navn-feil">
<p class="feil" id="k-navn-feil" role="alert"></p></div>
<div class="tekstfelt"><label for="k-epost">E-post</label>
<input id="k-epost" name="epost" type="email" autocomplete="email" inputmode="email" autocapitalize="none" spellcheck="false" enterkeyhint="next" aria-describedby="k-epost-feil">
<p class="feil" id="k-epost-feil" role="alert"></p></div>
<div class="tekstfelt"><label for="k-mobil">Mobil <small>(valgfritt)</small></label>
<input id="k-mobil" name="mobil" type="tel" autocomplete="tel" inputmode="tel" enterkeyhint="next"></div>
<div class="tekstfelt"><label for="k-praksis">Praksis eller foretak <small>(valgfritt)</small></label>
<input id="k-praksis" name="praksis" type="text" autocomplete="organization" enterkeyhint="send"></div>
<div class="lese" aria-hidden="true"><label for="k-kontroll">La dette feltet stå tomt</label><input id="k-kontroll" name="kontrollfelt" type="text" tabindex="-1" autocomplete="off"></div>
<div class="videre"><button class="knapp" type="submit" id="kunde-send">Send og få invitasjon</button><button class="tilbake" type="button">Tilbake</button></div>
<p class="trygg">Du betaler ingenting nå, og ingenting trekkes automatisk. Svarene sendes til ViaVet og lagres i Sverige. Vi bruker dem til å sette opp tilgangen din og svare deg, ikke til noe annet.</p>
</div>
</form>

<div id="kunde-ferdig" class="ferdig" hidden>
<div id="ferdig-epost">
<p class="merke">Ett trykk igjen</p>
<h2 tabindex="-1">Send e-posten som åpnet seg</h2>
<p>Vi fikk ikke sendt bestillingen direkte. E-postprogrammet ditt skal i stedet ha åpnet en ferdig utfylt e-post til {{EPOST}}. Trykk send der, så svarer vi med en invitasjon.</p>
<div class="boks"><h3>Åpnet det seg ingen e-post?</h3>
<p>Kopier meldingen og send den til <a href="mailto:{{EPOST}}">{{EPOST}}</a> fra e-posten du vanligvis bruker.</p>
<pre id="kunde-melding" tabindex="0"></pre>
<div class="medknapper"><button type="button" class="knapp gronn liten" id="kunde-kopier">Kopier meldingen</button><a class="knapp liten lys" id="kunde-apne" href="mailto:{{EPOST}}">Åpne e-posten på nytt</a></div>
<p id="kunde-status" class="kilde" role="status" style="margin:12px 0 0"></p></div>
</div>
<div id="ferdig-direkte" hidden>
<p class="merke">Mottatt</p>
<h2 tabindex="-1">Takk, bestillingen er mottatt</h2>
<p>Vi setter opp tilgangen din og sender en invitasjon på e-post.</p>
</div>
<p>Invitasjonen sendes til <strong id="ferdig-adresse"></strong>. <button class="tilbake" type="button" id="kunde-endre">Endre svarene</button></p>
</div>
</div>

<aside class="lapp" aria-label="Oppstarten din">
<div class="papir">
<h3>Oppstarten din <span>ViaVet</span></h3>
<p><span>Dyr</span><span data-rad="dyr" class="tom">ikke valgt</span></p>
<p><span>Vaktlag</span><span data-rad="vaktlag" class="tom">ikke valgt</span></p>
<p><span>Regnskap</span><span data-rad="regnskap" class="tom">ikke valgt</span></p>
<p><span>Kundeliste</span><span data-rad="kundeliste" class="tom">ikke valgt</span></p>
<p class="sum"><span>Prøveperiode</span><span>30 dager</span></p>
<p><span>Å betale nå</span><span>0 kr</span></p>
<p><span>Deretter</span><span>{{LANS}} kr/mnd</span></p>
</div>
<p class="note" id="kunde-note" role="status"></p>
<p class="note">Lanseringspris i to år, eks. mva. Ordinær pris er {{PRIS}} kr. <a href="{{P}}#pris">Se alle prisene</a></p>
</aside>
</div></section>

<section class="flate hvit"><div class="innhold">
<h2 style="margin-bottom:36px">Dette skjer etter at du har sendt</h2>
<ol class="liste rekke">
<li><strong>Du får en invitasjon</strong><span>Vi svarer på e-post med en lenke til ViaVet.</span></li>
<li><strong>Du legger ViaVet på hjemskjermen</strong><span>Det åpnes i nettleseren på telefon, nettbrett og PC. Du installerer ingenting.</span></li>
<li><strong>Kundene kommer inn</strong><span>Har du en kundeliste, hjelper vi deg å få den inn før første besøk.</span></li>
<li><strong>Du tar første besøk</strong><span>Når du trykker Fullfør, er journalen, rapporten til Dyrehelseportalen og fakturagrunnlaget klare.</span></li>
</ol>
</div></section>

<section class="flate"><div class="innhold smal">
<h2 style="margin-bottom:28px">Før du sender</h2>
<details><summary>Binder jeg meg til noe?</summary><p>Nei. De første 30 dagene er gratis. Du trenger ikke oppgi betalingskort, og ingenting trekkes automatisk. Du velger selv om du vil fortsette.</p></details>
<details><summary>Hva koster det etter prøveperioden?</summary><p>Lanseringsprisen er {{LANS}} kr per veterinær per måned i to år, eks. mva. Betaler du for 12 måneder om gangen, blir det 344,50 kr per måned. Ordinær pris er {{PRIS}} kr. Regnskapsføreren har gratis bruker. <a href="{{P}}#pris">Se alle prisene</a></p></details>
<details><summary>Må jeg slutte med systemet jeg har i dag?</summary><p>Nei. Du kan ta noen besøk i ViaVet ved siden av det du bruker nå, og bestemme deg etterpå.</p></details>
<details><summary>Hva om jeg ikke fortsetter?</summary><p>Det du har lagt inn, er ditt. Du laster ned full kopi og lesbart journalutdrag per kunde selv, uten kostnad. <a href="{{P}}sikkerhet/">Les om sikkerhet og dine data</a></p></details>
</div></section>
"""

feil = """
<section class="hode"><div class="innhold">
<h1>Siden finnes ikke</h1>
<p class="ingress">Adressen kan være skrevet feil, eller siden er flyttet.</p>
<p style="margin-top:28px"><a class="knapp" href="/">Til forsiden</a></p>
</div></section>
"""


def artikkel_ld(tittel, sti, besk):
    return {"@type": "Article", "headline": tittel, "description": besk, "inLanguage": "nb", "datePublished": DATO, "dateModified": DATO,
            "mainEntityOfPage": BASE + sti, "author": {"@id": BASE + "#org"}, "publisher": {"@id": BASE + "#org"}}


def bilder():
    b = UT / "bilder"; b.mkdir(parents=True, exist_ok=True)
    raw = sorted(glob.glob(str(ROT / "raw" / "*.webp")))
    navn = {"xsc5de": "arbeidsdagen", "xzajil": "behandling", "h7hsie": "fullfor", "27cfpn": "rapport", "jog2ao": "fakturering"}
    for f in raw:
        n = next(v for k, v in navn.items() if k in f)
        im = Image.open(f).convert("RGB")
        if n == "fakturering":
            im = im.crop((0, 62, im.width, im.height)).resize((1040, round(1040 * (im.height - 62) / im.width)), Image.LANCZOS)
        else:
            im = im.crop((0, 112, im.width, im.height)).resize((600, 1212), Image.LANCZOS)
        im.save(b / f"{n}.webp", "WEBP", quality=82, method=6)
    ku = Image.open(glob.glob(str(ROT / "raw" / "*.jpg"))[0]).convert("RGB")
    w, h = ku.size; nh = int(w * 1.25); top = (h - nh) // 3
    ku.crop((0, top, w, top + nh)).resize((800, 1000), Image.LANCZOS).save(b / "ku.webp", "WEBP", quality=78, method=6)


def main():
    if UT.exists(): shutil.rmtree(UT)
    (UT / "css").mkdir(parents=True); (UT / "js").mkdir(); (UT / "fonts").mkdir()
    shutil.copy(ROT / "src/site.css", UT / "css/site.css")
    shutil.copy(ROT / "src/site.js", UT / "js/site.js")
    shutil.copy(ROT / "src/verktoy.js", UT / "js/verktoy.js")
    shutil.copy(ROT / "src/bli-kunde.js", UT / "js/bli-kunde.js")
    shutil.copy(ROT / "src/kontakt.js", UT / "js/kontakt.js")
    shutil.copy(ROT / "node_modules/@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2", UT / "fonts/archivo.woff2")
    shutil.copy(ROT / "node_modules/@fontsource/ibm-plex-mono/files/ibm-plex-mono-latin-500-normal.woff2", UT / "fonts/plex-mono-500.woff2")
    bilder()
    for f in ("deling.png", "ikon-180.png", "ikon-512.png"):
        shutil.copy(ROT / "src/bilder" / f, UT / "bilder" / f)

    side("", "ViaVet – journalsystem for produksjonsdyrveterinærer",
         "Journalsystem for produksjonsdyrveterinærer. Du registrerer på telefonen under besøket, og ViaVet lager journal, rapport til Dyrehelseportalen og fakturagrunnlag. 30 dager gratis.",
         forside, ld=[{"@type": "WebSite", "@id": BASE + "#nettsted", "url": BASE, "name": "ViaVet", "inLanguage": "nb", "publisher": {"@id": BASE + "#org"}}, app_ld, faq_ld],
         skript='<script src="{{P}}js/site.js" defer></script>')
    t = "Sikkerhet og dine data – ViaVet"; d = "Journalene i ViaVet er kryptert, og bare du kan lese dem. Du eier dataene og kan laste ned alt, også etter prøveperioden. Her står hvem som kan se hva."
    side("sikkerhet/", t, d, sikkerhet, aktiv="sikkerhet", smuler=[("Sikkerhet og dine data", "sikkerhet/")])
    t = "Journalsystem for produksjonsdyrveterinærer: hva bør du se etter? – ViaVet"; d = "Hva regelverket krever av en elektronisk journal, og sju spørsmål du bør stille før du velger journalsystem for produksjonsdyrpraksis."
    side("journalsystem-produksjonsdyr/", t, d, veiledning, ld=[artikkel_ld("Journalsystem for produksjonsdyrveterinærer: hva bør du se etter?", "journalsystem-produksjonsdyr/", d)], smuler=[("Velge journalsystem", "journalsystem-produksjonsdyr/")])
    t = "ViaVet eller Dyrejournal? Sammenligning for produksjonsdyrpraksis"; d = "Pris og funksjoner i ViaVet og Dyrejournal side om side, og hvem hvert system passer best for."
    side("viavet-eller-dyrejournal/", t, d, sammenlign, ld=[artikkel_ld("ViaVet eller Dyrejournal?", "viavet-eller-dyrejournal/", d)], smuler=[("ViaVet eller Dyrejournal", "viavet-eller-dyrejournal/")])
    t = "Verktøy for veterinærer: medisinpriser, VetReg-frist, DVP-frist og tilbakeholdelsestid – ViaVet"; d = "Gratis verktøy for produksjonsdyrveterinærer: salgspris på medisiner per ml med påslag, frist for rapportering til VetReg, neste DVP-besøk og når tilbakeholdelsestiden er over."
    side("verktoy/", t, d, verktoy, aktiv="verktoy", smuler=[("Verktøy", "verktoy/")], skript='<script src="{{P}}js/verktoy.js" defer></script>',
         ld=[{"@type": "WebApplication", "name": "Verktøy for produksjonsdyrveterinærer", "url": BASE + "verktoy/", "applicationCategory": "UtilitiesApplication", "operatingSystem": "Web", "inLanguage": "nb", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "NOK"}}])
    t = "Kontakt oss – ViaVet"; d = "Send en melding til ViaVet om pris, avtale, personvern eller hjelp med appen. Vi svarer på e-post."
    side("kontakt/", t, d, kontakt, smuler=[("Kontakt oss", "kontakt/")], skript='<script src="{{P}}js/kontakt.js" defer></script>')
    t = "Bli kunde: prøv ViaVet gratis i 30 dager"; d = "Prøv ViaVet gratis i 30 dager med alle funksjoner. Du trenger ikke oppgi betalingskort. Vi svarer med en invitasjon og hjelper deg med kundelisten."
    side("bli-kunde/", t, d, blikunde, aktiv="kunde", smuler=[("Bli kunde", "bli-kunde/")], skript='<script src="{{P}}js/bli-kunde.js" defer></script>')
    # 404 med absolutte stier (GitHub Pages viser den fra alle adresser)
    side("x404/", "Siden finnes ikke – ViaVet", "Siden finnes ikke.", feil)
    h = (UT / "x404/index.html").read_text(encoding="utf-8").replace('"../', '"/').replace('<link rel="canonical" href="https://viavet.no/x404/">', '<meta name="robots" content="noindex">')
    (UT / "404.html").write_text(h, encoding="utf-8"); shutil.rmtree(UT / "x404")

    stier = ["", "sikkerhet/", "journalsystem-produksjonsdyr/", "viavet-eller-dyrejournal/", "verktoy/", "kontakt/", "bli-kunde/"]
    (UT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{BASE}{s}</loc><lastmod>{DATO}</lastmod></url>\n" for s in stier) + "</urlset>\n", encoding="utf-8")
    roboter = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User", "PerplexityBot", "Google-Extended", "Bingbot", "Googlebot"]
    (UT / "robots.txt").write_text("# viavet.no er åpen for søkemotorer og KI-søk.\nUser-agent: *\nAllow: /\n\n" + "".join(f"User-agent: {r}\nAllow: /\n\n" for r in roboter) + f"Sitemap: {BASE}sitemap.xml\n", encoding="utf-8")
    (UT / "llms.txt").write_text(f"""# ViaVet

> ViaVet er et norsk journalsystem for veterinærer i produksjonsdyrpraksis. Veterinæren registrerer dyr, diagnose, legemidler og tjenester på telefonen under gårdsbesøket. Når besøket er fullført, er journalen skrevet, rapporten til Dyrehelseportalen klar til å kopieres inn, og fakturagrunnlaget klart for regnskapet.

Fakta (oppdatert {DATO_TEKST}):

- Målgruppe: veterinærer som jobber med storfe, sau, geit og gris ute hos bonden, alene eller i vaktlag.
- Pris: ordinært {PRIS} kr per veterinær per måned eks. mva (8 268 kr for 12 måneder). Lanseringspris: {LANS} kr per måned i to år (4 134 kr for 12 måneder), deretter ordinær pris. Regnskapsfører har gratis bruker. 30 dager gratis prøveperiode uten kort.
- Virker uten dekning. Åpnes i nettleseren på iPhone, Android, nettbrett, Mac og PC.
- Journalene er kryptert, og bare veterinæren kan lese dem. Regnskapsføreren ser fakturagrunnlaget, ikke journalene.
- Regnskap: ordrefil for Duett.
- Dyrehelseportalen: rapporten kopieres inn. Direkte kobling finnes ikke ennå.
- Også med: DVP-besøk og avtaler, semin for Geno, vakt og vaktlag, lønnsberegning.
- Uttak av data: veterinæren laster ned full kopi og lesbart journalutdrag per kunde selv, når som helst, uten kostnad. Journaler skal etter forskrift om journal for dyrehelsepersonell oppbevares i ti år.
- Har ikke: timebestilling på nett, lagerstyring, SMS-innkalling eller forsikringsoppgjør.
- Leverandør: Daltek AS, Follebu i Gausdal. Kontakt: {EPOST}

## Sider

- [Forside og priser]({BASE}): hva ViaVet gjør gjennom en arbeidsdag, pris og spørsmål og svar
- [Sikkerhet og dine data]({BASE}sikkerhet/): hvem som kan se hva, nedlasting og sletting
- [Velge journalsystem]({BASE}journalsystem-produksjonsdyr/): krav fra Mattilsynet og sju spørsmål til leverandøren
- [ViaVet eller Dyrejournal]({BASE}viavet-eller-dyrejournal/): pris og funksjoner side om side
- [Verktøy]({BASE}verktoy/): VetReg-frist, DVP-frist, tilbakeholdelsestid og priskalkulator for medisiner (salgspris per ml eller stk med påslag)
- [Bli kunde]({BASE}bli-kunde/): be om 30 dager gratis prøvetilgang på tre korte steg
""", encoding="utf-8")
    # CNAME lages bare når viavet.no faktisk peker hit. Med filen sender GitHub alle besøk videre til domenet.
    if DOMENE_PEKER_HIT:
        (UT / "CNAME").write_text("viavet.no\n")
    (UT / ".nojekyll").write_text("")
    (UT / "favicon.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="6" fill="#1E4230"/><path d="M9 7h14a3.5 3.5 0 0 1 3.5 3.5v12.2A5.3 5.3 0 0 1 21.2 28H10.8a5.3 5.3 0 0 1-5.3-5.3V10.5A3.5 3.5 0 0 1 9 7z" fill="#E8B93A"/><circle cx="16" cy="11" r="1.9" fill="#1E4230"/><path d="M11.2 15.4 16 23.6l4.8-8.2" fill="none" stroke="#0E0F0E" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/></svg>\n')


if __name__ == "__main__":
    main()
    print("ok", sum(1 for _ in UT.rglob("*") if _.is_file()), "filer")
