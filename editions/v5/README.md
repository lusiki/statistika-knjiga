# Statistika 101, V5

[Otvori PDF V5](../../pdf/Statistika-v5.pdf) ·
[Knjiga za tiskaru](../../pdf/Statistika-v5-tisak-knjiga.pdf) ·
[Korice za tiskaru](../../pdf/Statistika-v5-tisak-korice.pdf)

V5 od 24. prosinca 2026. donosi novi slog u crnoj i oker boji. Tekst je preuzet iz V3 zajedno s ispravcima koji su prije postojali samo u PDF-u V4. Radni listovi i crteži iz V4 nisu uključeni jer za njih nema izvora.

## Datoteke

| Datoteka | Format | Namjena |
|---|---|---|
| `pdf/Statistika-v5.pdf` | B5, 176 × 250 mm | knjiga i korice zajedno, za čitanje i digitalni ispis |
| `pdf/Statistika-v5-tisak-knjiga.pdf` | 170 × 240 mm uz 3 mm napusta | 432 stranice na dvije ploče, crna i oker |
| `pdf/Statistika-v5-tisak-korice.pdf` | omot s hrptom od 26 mm | korice u CMYK bojama |

B5 je jednako povećana inačica istog sloga. Prijelom i brojevi stranica podudaraju se u obje.

## Prije tiska

* Lektura još nije napravljena.
* Stranica iv čeka podatke o nakladniku, recenzentima, ISBN i CIP zapis.
* Na stražnjim koricama ostavljeno je mjesto za crtični kod.
* Širina hrpta je procjena, točan broj daje tiskara.
* Opisi crteža uz početke dijelova i poglavlja, bilješke u kolofonu i pitanje uz 18. poglavlje novi su i čekaju odobrenje obaju autora. Nalaze se u datotekama `podaci-v5.tex` i `naslovnica_v5.tex`.

## Ponovna izgradnja

Izgradnja polazi od iste Git snimke kao V3 i od izvora iz mape `editions/v3`, a zatim primjenjuje dvije zakrpe iz mape `zakrpe`. Prva nosi ispravke teksta, a druga male promjene u kodu slika. Radna mapa neka bude izvan repozitorija. Naredbe se pokreću iz korijena repozitorija.

```bash
python editions/v5/gradi.py priprema --repo . --mapa ../radna_oker --tinta oker
python editions/v5/gradi.py render   --mapa ../radna_oker --tinta oker
python editions/v5/gradi.py slog     --mapa ../radna_oker --ime knjiga --glas 1 --oker 1
python editions/v5/gradi.py tisak    --mapa ../radna_oker --ime knjiga --oker 1
python editions/v5/gradi.py korica   --mapa ../radna_oker --hrbat 26
python editions/v5/gradi.py b5       --mapa ../radna_oker --ime knjiga --hrbat 26
```

Potrebni su git, R s paketima iz `renv.lock`, Quarto, TeX s programom LuaLaTeX te Python s paketima pillow, pikepdf i pymupdf. Izgradnja je provjerena na Linuxu, a na Windowsu još nije isprobana.

## Pisma

Literata, Jost i JetBrains Mono dolaze pod licencom SIL OFL, a TeX Gyre Schola Math pod licencom GUST. Tekstovi licenci nalaze se u mapi `fonts`.
