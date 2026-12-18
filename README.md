# viavet.no – nettsiden

Statisk nettside for Viavet, laget 16.12.2026 for GitHub Pages. Ingen byggesteg: filene legges ut som de er.

## Slik legger du den ut

1. Lag et nytt, offentlig repository på GitHub, for eksempel `plompage/viavet-nettside`.
2. Pakk ut zip-filen og last opp alt innholdet (Add file → Upload files). Mappene `bilder`, `css`, `fonts`, `js` og undersidene skal ligge øverst i repositoryet, sammen med `index.html` og `CNAME`.
3. Gå til Settings → Pages. Velg «Deploy from a branch», branch `main` og mappe `/ (root)`.
4. Under «Custom domain» skal det stå `viavet.no` (filen `CNAME` setter det).
5. Hos Domeneshop, under DNS for viavet.no:
   - Fjern videresendingen til appen.
   - Fire A-pekere for `viavet.no`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153` og `185.199.111.153`.
   - Én CNAME for `www` som peker til `plompage.github.io`.
6. Når GitHub har godkjent domenet (kan ta noen timer), kryss av for «Enforce HTTPS».
7. Meld inn `https://viavet.no/sitemap.xml` i Google Search Console og Bing Webmaster Tools.

Appen blir liggende på https://plompage.github.io/vet-oppdrag/. «Logg inn» på nettsiden lenker dit.

## Må bekreftes før siden går ut

- [ ] **post@viavet.no finnes og leses.** Alle knappene «Be om prøvetilgang» åpner en e-post dit.
- [x] **Prisen:** bestemt 16.12.2026. Ordinært 890 kr per måned (850, 798 og 689 kr per måned ved 3, 6 og 12 måneder). Lanseringspris 50 % i to år, vist med ordinær pris overstrøket.
- [ ] **Bli kunde** (`bli-kunde/`): skjemaet sender bestillingen til Viavet, der den vises på adminsiden. Når ikke sendingen fram, lages en ferdig utfylt e-post til post@viavet.no i stedet. Adressen `bli-kunde/?test=1` sender til testdatabasen. Sjekk at teksten om hva som skjer etterpå stemmer med hvordan du faktisk tar imot nye kunder.
- [ ] **90 dager** tilgang etter prøveperioden, og sletting fra sikkerhetskopier innen 90 dager.
- [ ] **Sikkerhetskopi:** siden sier «minst én gang i måneden» og at gjenoppretting testes. Ta første test før siden går ut.
- [ ] **Sammenligningen med Dyrejournal** (`viavet-eller-dyrejournal/`). Tallene er fra nettsidene deres 03.12.2026. Les gjennom, og kontroller dem på nytt hver tredje måned. Sammenlignende reklame må være korrekt og etterprøvbar.
- [ ] **Daltek AS** står som «under stiftelse». Legg inn organisasjonsnummer og adresse i bunnteksten og på `om/` når selskapet er registrert.
- [ ] **Navnet ditt** står på `om/`. Ta det bort hvis du ikke vil ha det der.
- [ ] **Mia** er omtalt som «en produksjonsdyrveterinær i Gudbrandsdalen», uten navn. Sjekk at hun er enig i teksten.
- [ ] **Skjermbildene** er fra 2. desember. Toppen med navnet «Vet-oppdrag» er skåret bort. Ta nye når appen viser Viavet.

## Senere

- Bytt «Be om prøvetilgang» til registreringsskjemaet når selvregistrering er bygget.
- Legg inn sitater fra pilotbrukere, med navn og tillatelse.
- Én ny veiledningsside eller ett nytt verktøy i måneden. Oppdater `sitemap.xml` og `llms.txt` samtidig.

## Hva som er gjort for søk og KI

- Hver side har egen tittel, beskrivelse, kanonisk adresse og delingsbilde.
- Strukturerte data (schema.org): programvare med pris, spørsmål og svar, artikler og brødsmuler.
- `robots.txt` slipper inn søkemotorer og KI-søk (blant annet GPTBot, ClaudeBot og PerplexityBot).
- `llms.txt` gir KI-modeller en kort faktaoversikt.
- Hver underside starter med et kort, direkte svar, og har dato for siste oppdatering.
- Skriftene ligger på siden. Ingenting lastes fra andre, og det brukes ingen informasjonskapsler.

## Kildefilene

Siden lages av `kilde/build.py` fra `kilde/src` og skjermbildene i `kilde/raw`. Etter `npm install` i `kilde` kjøres `python3 build.py`, og innholdet i `kilde/site` kopieres til roten av repositoriet. `CNAME` legges bare til når viavet.no peker hit.
