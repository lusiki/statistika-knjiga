# Treća radna inačica

[Otvori treći PDF](../../pdf/Statistika-v3.pdf) ·
[Otvori sačuvani drugi PDF](../../pdf/Statistika-v2.pdf) ·
[15 nasumičnih primjera prije i poslije](examples.md)

Treća inačica od 30. studenoga 2026. donosi jednu blagu stilsku doradu druge
inačice. U 279 mjesta povezane su rečenice koje razvijaju istu misao,
razrađeni su odnosi među njihovim dijelovima ili su prijelazi učinjeni
tečnijima. Pročitani su predgovor, svih 18 poglavlja i svih sedam dodataka.
PDF zadržava opseg tiskanoga izdanja V2; mrežni dodaci priloženi su kao izvori.

Autorska uputa za ovu inačicu traži širi raspon veznih riječi i složenije
rečenice uz očuvan glas knjige. Veznik je biran prema postojećem odnosu
misli, bez dodavanja uzročnosti, sigurnosti ili novoga zaključka.
Smjenjuju se kraće i dulje rečenice, a definicije i koraci koji zahtijevaju
zasebno čitanje zadržavaju svoje granice. Popis predloženih veznika služi
kao izbor mogućnosti, bez obveze da se svaki izraz upotrijebi. Ostala
pravila iz `STYLE.md` ostaju na snazi, uključujući izbjegavanje praznih
prijelaznih formula.

Sadržaj, primjeri, brojke, izračuni, formule, definicije, zadaci, citati,
tablice, programski kod i redoslijed izlaganja sačuvani su iz V2.
[Zapis svih dorada](changes.json) sadrži točan tekst prije i poslije te
kratko obrazloženje svake promjene. Provjera ponovnom primjenom tih
dorada rekonstruira konačne izvore, čime otkriva svaku nezabilježenu
promjenu. Petnaest primjera odabrano je nasumično, po jedan iz 15 nasumično
odabranih poglavlja, sa sjemenom `20261130`.

Prva i druga inačica ostaju sačuvane. [Manifest](edition.json) bilježi
sažetke 89 datoteka koje ova dorada ne smije promijeniti, uključujući oba
prethodna PDF-a. V3 koristi isti proizvodni temelj kao V2, Git snimku
`e240baee664772257895ccd388672d65e25c3911`, preko koje se u izoliranom
direktoriju primjenjuju izvori iz ove mape.

## Ponovna izgradnja i provjera

Iz korijena repozitorija, uz dostupnu navedenu Git snimku i instalirane
ovisnosti knjige:

```powershell
python scripts/check-edition-v3.py
python scripts/render-edition-v3.py
```

Izgradnja poziva odobreni `scripts/render-book-pdf.ps1` u zasebnoj mapi
ispod `tmp/`. Tek nakon njegova uspjeha novi PDF kopira u
`pdf/Statistika-v3.pdf`. Odredišta prethodnih PDF-ova ne koristi za zapis.

[Zapis provjera](validation.json) veže pregledani PDF uz sažetke izvora.
Njegova se podudarnost provjerava naredbom:

```powershell
python scripts/check-edition-v3.py --pdf
```

Nova izgradnja može imati drugi binarni sažetak zbog vremena izrade i
verzija alata. Nakon nje potrebno je ponovno pregledati PDF i obnoviti
zapis provjera. Urednička provjera ove inačice obuhvaća čitanje svih
izmijenjenih odlomaka, stilski linter te neovisne provjere glasa za
predgovor, poglavlja 1–9 i dodatke te slijeda izlaganja za poglavlja 10–18.

Ovo je autorski zatražena zasebna stilska inačica. Status sveobuhvatne
recenzije, poglavlja i upravljački registri ostaju nepromijenjeni.
Objava dodaje V3 uz V2 u repozitoriju; ne mijenja tekst mrežne knjige.
