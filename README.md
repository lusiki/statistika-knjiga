# Osnove statistike za društvene znanosti

Quarto knjiga — udžbenik statistike za studente društvenih znanosti koji moraju
razumjeti istraživanje, a ne postati analitičari.

### 📖 &nbsp;Radna mrežna inačica → **<https://lusiki.github.io/statistika-knjiga/>**

## Inačice knjige

| Inačica | PDF | Opis |
|---------|-----|------|
| **Prva inačica — sačuvani tekst** | [Otvori prvi PDF](https://github.com/lusiki/statistika-knjiga/blob/e240baee664772257895ccd388672d65e25c3911/pdf/Statistika.pdf) | Poveznica je vezana uz nepromjenjivu Git snimku. |
| **Druga inačica — 19. studenoga 2026.** | [Otvori drugi PDF](pdf/Statistika-v2.pdf) | Povezaniji odlomci i rečenice; opisna oznaka korpusa digitalnih medija. Podaci, računi i brojčani sadržaj tablica ostaju isti. |
| **V3 — 30. studenoga 2026.** | [Otvori PDF V3](pdf/Statistika-v3.pdf) | Uređena čitateljska inačica s dovršenim kolofonom i očišćenim popratnim tekstovima. |
| **V4 — ilustrirana inačica** | [Otvori PDF V4](pdf/Statistika-v4.pdf) | Format 17 × 24 cm, korice u boji i crno-bijeli knjižni blok. Ilustrirani uvodi u svih 18 poglavlja, bilješke uz grafove, QR kodovi za 17 pokusa i radni listovi. |
| **V5, inačica za tisak, 24. prosinca 2026.** | [Otvori PDF V5](pdf/Statistika-v5.pdf) | Knjiga i korice u jednoj datoteci formata B5. Novi slog u crnoj i oker boji s tekstom iz V3 i ispravcima iz V4. Za tiskaru su odvojeni [knjiga](pdf/Statistika-v5-tisak-knjiga.pdf) i [korice](pdf/Statistika-v5-tisak-korice.pdf) u formatu 17 × 24 cm. Lektura, ISBN i CIP još nedostaju. |

Druga i treća inačica imaju zasebne izvore i zapise provjera
([V2](editions/v2/README.md), [V3](editions/v3/README.md)), a izvor za V5 je u
mapi [editions/v5](editions/v5/README.md). Za V3 dostupno je i
[15 nasumično odabranih usporedbi prije i poslije](editions/v3/examples.md).
Prvi i drugi PDF te njihovi izvori nisu prepisani. Mrežna knjiga
na gornjoj poveznici zadržava prethodnu inačicu. V3, V4 i V5 preuzimaju se zasebno.

[![Render and deploy](https://github.com/lusiki/statistika-knjiga/actions/workflows/publish.yml/badge.svg)](https://github.com/lusiki/statistika-knjiga/actions/workflows/publish.yml)

Workflow je podešen da pri svakom pushu na `main` ponovno izgradi radnu
stranicu; poveznica na razvojni PDF je
[`/pdf/Statistika.pdf`](https://lusiki.github.io/statistika-knjiga/pdf/Statistika.pdf).

**Stanje: sadržajni nacrt u sveobuhvatnoj reviziji.** Poglavlje 6 ostaje u
nacrtu, a ostalih 18 jedinica čeka suautorski pregled; nijedna jedinica još
nema završni status. Mrežna inačica, PDF i DOCX razvojni su artefakti, a ne
objavljeno izdanje. Opseg i plan knjige opisani su u
[notes/struktura-knjige.md](notes/struktura-knjige.md).

## Putovi u radnom nacrtu

Kritičko-čitalački i analitički put prolaze Poglavlja 1–18 kanonskim
redoslijedom, ali ističu različite dionice. Sažete javne provjere za 90 zadataka
generiraju se u `rjesenja.qmd` iz jednoga spremišta zapisa. Puni kriteriji,
alternative i bilješke nastavniku vidljivi su samo u kolegijskom profilu, a
stranica rješenja ne ulazi u javne AI izvoze.

Samostalna R-ruta je provjerena. Put bez koda obećava samo 19 podržanih mjerila
iz Dodatka B; sedam ograđenih mjerila nije podržano, a provjera na čistoj
instalaciji ostaje nepotvrđena.

## Licenca

Izvorni autorski tekst, programski kod i pridružena dokumentacija u ovom
repozitoriju dostupni su pod MIT licencom iz datoteke [LICENSE](LICENSE).
Skupovi podataka i drugi materijali trećih strana zadržavaju zasebno označene
uvjete; tehnički pristup ne znači dopuštenje za preraspodjelu.
Generirani nastavni skupovi `anketa_mreze` i `populacija_medija` te njihove
buduće datotečne snimke dostupni su pod [CC BY 4.0](data/LICENCA-generirani-podaci.md).
Ta licenca podataka ne mijenja MIT licencu koda koji ih stvara.

## Lokalni pregled

R i pregledničke ovisnosti zaključane su u `renv.lock` i `package-lock.json`.
Uz instalirane inačice R-a, Nodea i npm-a koje navode te datoteke, jedina javna
naredba za obnovu obaju okruženja jest:

```bash
python scripts/restore-dependencies.py
```

Skript nema nezaključanu pričuvnu instalaciju: prekida rad ako nedostaje lockfile,
inačica alata ne odgovara ili obnovljeni paket odnosno preglednik nije točan.
Nakon uspješne obnove i uz instaliran Quarto pregled se pokreće ovako:

```bash
quarto preview
```

## Naredbe

| Naredba | Što radi |
|---------|----------|
| `quarto preview` | lokalni pregled knjige |
| `quarto render` | razvojni HTML build u `docs/` |
| `quarto render --profile kolegij` | nastavni profil u `docs-kolegij/`, sa svim kodom otvorenim |
| `powershell -File scripts/render-book-pdf.ps1` | razvojni PDF u `pdf/Statistika.pdf` i njegova kopija u `docs/pdf/` |
| `powershell -File scripts/render-book-docx.ps1` | razvojni rukopis u `word/Statistika.docx` |
| `python bookwright_plugin/bookwright/scripts/run_rscript.py scripts/check-tokens.R` | jesu li slojevi dizajna usklađeni |
| `python bookwright_plugin/bookwright/scripts/run_rscript.py R/build-ai-exports.R` | tekstualni izvoz knjige za AI asistente |
| `python bookwright_plugin/bookwright/scripts/run_rscript.py R/build-concept-graph.R` | mreža pojmova za pojmovnik |
| `python scripts/build-solution-routes.py --check` | podudara li se javna i kolegijska projekcija rješenja s kanonskim zapisima |
| `python scripts/check-pathways.py` | čitateljski putovi, preduvjeti i granice izlaza |

PDF i DOCX **ne** pokreću se golim `quarto render --profile …`. PDF omotač
prije pokušaja uklanja obje stare kopije, provjerava kanonski popis literature
i dodataka A–G, pokreće PDF profil te tek nakon provjere potpisa i jednakog
SHA-256 sažetka kopira novi rezultat u `docs/pdf/`. Svaki neuspjeh ostavlja obje
kopije uklonjenima. DOCX omotač tijekom rendera privremeno isključuje pre-render
hook i zamjenjuje vrata statičkih slika; `finally` blok vraća konfiguraciju i
izvore i ako render ne uspije.

## Gdje što stoji

| Želim… | Idem u… |
|--------|---------|
| uređivati nacrt poglavlja | `chapters/` — pravila su u `STYLE.md` |
| promijeniti izgled | `DESIGN.md`, pa `design-tokens.yml` |
| dodati interaktivni graf | `widgets/README.md` i `data/widgets.json` |
| provjeriti pravila za podatke | `data/README.md`, `R/fetch-podaci.R` i `dodaci/c-katalog-podataka.qmd` |
| provjeriti kanonski redoslijed | `_quarto.yml` i `notes/struktura-knjige.md` |
| napraviti prezentaciju | `predavanja/README.md` |
| razumjeti cjelinu | `AGENTS.md` |

## Dizajn

Identitet knjige zove se **prozračni uredništveni**: topao papir, jedan oker
akcent koji uvijek znači „ovo se može dodirnuti", knjižni serif i crno-bijeli
tiskani blok u formatu B5.

Pet načela — zrak je građa · oker znači dodir · crno-bijelo prvo · brojke su
monospace · mjera prije širine. Puna specifikacija, repertoar elemenata i
postupak zamjene su u [DESIGN.md](DESIGN.md); izvorni paket iz kojeg je
preslikan stoji u `knjiga-stil/`.

Dizajn živi u točno četiri datoteke, a `design-tokens.yml` je izvor istine.
Sinkronizaciju slojeva provjerava
`python bookwright_plugin/bookwright/scripts/run_rscript.py scripts/check-tokens.R`.

## Pisanje

- [AGENTS.md](AGENTS.md) — zajednički operativni priručnik za Codex i Claude Code
- [CLAUDE.md](CLAUDE.md) — Claude Code ulaz koji učitava `AGENTS.md`
- [STYLE.md](STYLE.md) — uređivački stil, tvrda pravila H1–H10, meka S1–S9
- [ENRICHMENT.md](ENRICHMENT.md) — kako se poglavlje produbljuje
- [notes/struktura-knjige.md](notes/struktura-knjige.md) — plan knjige

Sva proza je na hrvatskom (hr-HR).

## Uređivački alati

`bookwright_plugin/` je mali uređivački tim za Codex i Claude Code koji živi uz repozitorij: voditelj
koji prati stanje poglavlja, provjera stila s R linterom, produbljivanje,
provjera uvoda uz slike, panel kritičara po poglavlju i provjera dosljednosti
kroz cijelu knjigu. Nije build ovisnost. Upute su u
`bookwright_plugin/README.md`.

Codex instalacija iz korijena repozitorija:

```powershell
codex plugin marketplace add .
codex plugin add bookwright@statistika-local
```

Nakon instalacije ili nadogradnje otvorite novu dretvu kako bi Codex učitao
vještine. Claude Code koristi lokalni marketplace u `bookwright_plugin/`;
točne naredbe za oba domaćina i razvojni postupak nadogradnje nalaze se u
`bookwright_plugin/README.md`.

## Razvojna objava

Radna mrežna inačica podešena je za
<https://lusiki.github.io/statistika-knjiga/>. Ta adresa i razvojni artefakti
nisu dokaz objavljenog izdanja.

Push na `main` pokreće [`.github/workflows/publish.yml`](.github/workflows/publish.yml),
koji prije HTML-a gradi PDF isključivo preko odobrenog omotača. Omotač zahtijeva
čisto stanje trenutačnog commita, uklanja obje prethodne kopije i prihvaća samo
novi PDF s provjerenim potpisom i jednakim izvornim i poslužnim sažetkom. Svaki
neuspjeh PDF-a zaustavlja posao prije predaje Pages artefakta, pa urezani stari
PDF nije pričuvni put. Izvor za Pages je **GitHub Actions**, ne grana; `docs/` u
repozitoriju jest urezani razvojni build, ali nije sam po sebi dokaz onoga što
se poslužuje.

Ručno pokretanje bez pusha ide preko kartice Actions („Run workflow") ili:

```bash
gh workflow run publish.yml
gh run watch
```

Adresa je upisana na tri mjesta i mijenja se zajedno: `site-url` i `repo-url` u
`_quarto.yml`, `link` u `design-tokens.yml`, `SITE_URL` u `R/build-ai-exports.R`.

## Podrijetlo

Pogon je prenesen iz knjige *Javne politike u Hrvatskoj* i prilagođen ovoj
temi. Preneseni su build, izvozi za AI, mreža pojmova, PDF i DOCX lanac, CI i
uređivački alati; sadašnji prozračni uredništveni identitet zasebno je preslikan
i dokumentiran u `DESIGN.md`.
