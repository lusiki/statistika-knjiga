"""b5.py   Knjiga i korice u jednoj datoteci formata B5 (176 x 250 mm).

    python b5.py blok.pdf korica_v5.pdf izlaz.pdf [--hrbat 26] [--naslov "..."]

  blok       izlaz iz za_tisak.py --rgb, 170 x 240 mm uz 3 mm napusta
  korica     omot iz korica_v5.tex, uzimaju se prednja i stražnja strana, hrbat izostaje

Sve se povećava jednako, za 250/240. Širina tada prelazi B5 za 1,1 mm i taj se višak skida samo uz
hrbat, pa vanjski rub s crtama ostaje cijel. Prijelom i brojevi stranica ostaju isti. Poveznice,
kazalo i sadržaj datoteke pomiču se zajedno sa stranicama."""
import argparse, pikepdf
from pikepdf import Name, Dictionary, Array
ap = argparse.ArgumentParser(); ap.add_argument('blok'); ap.add_argument('korica'); ap.add_argument('izlaz')
ap.add_argument('--hrbat', type=float, default=26); ap.add_argument('--naslov', default='statistika 101'); a = ap.parse_args()
mm = 72 / 25.4; W, H, B = 176, 250, 3; S = H / 240
MEDIJ = [0, 0, (W + 2 * B) * mm, (H + 2 * B) * mm]; OBREZ = [B * mm, B * mm, (W + B) * mm, (H + B) * mm]
def pomak(desna, lijevi_rub=3.0):
    """Pomak u točkama. Desnoj strani stoji desni rub obreza, lijevoj lijevi."""
    tx = (W + B) - S * (lijevi_rub + 170) if desna else B - S * lijevi_rub
    return tx * mm, (B - S * 3) * mm
def okviri(o): o.MediaBox = MEDIJ; o.BleedBox = MEDIJ; o.TrimBox = OBREZ; o.CropBox = OBREZ
pdf = pikepdf.open(a.blok); n = len(pdf.pages); stranica = {}
for i, p in enumerate(pdf.pages):
    w, h = [float(x) / mm for x in p.mediabox[2:]]; assert abs(w - 176) < .1 and abs(h - 246) < .1
    tx, ty = pomak(i % 2 == 0); stranica[p.obj.objgen] = (tx, ty)
    p.contents_add(('q %.6f 0 0 %.6f %.4f %.4f cm\n' % (S, S, tx, ty)).encode(), prepend=True); p.contents_add(b'\nQ')
    for z in p.obj.get('/Annots', []):
        for k in ('/Rect', '/QuadPoints'):
            if k in z: z[k] = Array([round(float(v) * S + (tx, ty)[j % 2], 3) for j, v in enumerate(z[k])])
    okviri(p.obj)
# odredišta poveznica i knjižnih oznaka
gotovo = set(); broj = [0]
def odrediste(d):
    if isinstance(d, Dictionary): d = d.get('/D')
    if not isinstance(d, Array) or len(d) < 2 or not isinstance(d[0], Dictionary): return
    if d.is_indirect:
        if d.objgen in gotovo: return
        gotovo.add(d.objgen)
    t = stranica[d[0].objgen]; v = str(d[1]); broj[0] += 1
    os = {'/XYZ': {2: 0, 3: 1}, '/FitH': {2: 1}, '/FitBH': {2: 1}, '/FitV': {2: 0}, '/FitBV': {2: 0}, '/FitR': {2: 0, 3: 1, 4: 0, 5: 1}}.get(v, {})
    for j, k in os.items():
        if j < len(d) and isinstance(d[j], (int, float)) or j < len(d) and type(d[j]).__name__ == 'Decimal': d[j] = round(float(d[j]) * S + t[k], 3)
def imena(c):
    if '/Names' in c:
        for j in range(1, len(c.Names), 2): odrediste(c.Names[j])
    for k in c.get('/Kids', []): imena(k)
def oznake(c):
    while c is not None:
        if '/Dest' in c: odrediste(c.Dest)
        if '/A' in c and '/D' in c.A: odrediste(c.A.D)
        if '/First' in c: oznake(c.First)
        c = c.get('/Next')
if '/Names' in pdf.Root and '/Dests' in pdf.Root.Names: imena(pdf.Root.Names.Dests)
if '/Outlines' in pdf.Root: oznake(pdf.Root.Outlines.get('/First'))
for p in pdf.pages:
    for z in p.obj.get('/Annots', []):
        if '/A' in z and isinstance(z.A.get('/D'), Array): odrediste(z.A.D)
        if isinstance(z.get('/Dest'), Array): odrediste(z.Dest)
# korice
kor = pikepdf.open(a.korica); kw = float(kor.pages[0].mediabox[2]) / mm; assert abs(kw - (346 + a.hrbat)) < .2, kw
omot = pdf.copy_foreign(kor.pages[0].as_form_xobject())
def list_(tok=b'', res=None):
    return pikepdf.Page(pdf.make_indirect(Dictionary(Type=Name.Page, MediaBox=MEDIJ, Resources=res or Dictionary(), Contents=pdf.make_stream(tok))))
def strana(desna, lijevi_rub):
    tx, ty = pomak(desna, lijevi_rub)
    return list_(('q %.6f 0 0 %.6f %.4f %.4f cm /Omot Do Q' % (S, S, tx, ty)).encode(), Dictionary(XObject=Dictionary(Omot=omot)))
novi = [strana(True, 3 + 170 + a.hrbat), list_(), list_(), strana(False, 3)]
for x in novi: okviri(x.obj)
pdf.pages.insert(0, novi[0]); pdf.pages.insert(1, novi[1]); pdf.pages.append(novi[2]); pdf.pages.append(novi[3])
# brojevi stranica u pregledniku
nums = pdf.Root.PageLabels.Nums; L = [0, Dictionary(P='korice')]
for j in range(0, len(nums), 2): L += [int(nums[j]) + 2, nums[j + 1]]
pdf.Root.PageLabels = Dictionary(Nums=Array(L + [n + 2, Dictionary(P='korice')]))
if '/OpenAction' in pdf.Root: del pdf.Root['/OpenAction']
pdf.Root.PageLayout = Name.TwoPageRight; pdf.Root.PageMode = Name.UseNone
with pdf.open_metadata(set_pikepdf_as_editor=False) as m: m['dc:title'] = a.naslov; m['dc:creator'] = ['Luka Šikić', 'Petra Palić']
pdf.docinfo['/Title'] = a.naslov
pdf.save(a.izlaz, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
print(a.izlaz, len(pdf.pages), 'str.,', broj[0], 'odredišta')
