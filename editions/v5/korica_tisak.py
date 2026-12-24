"""korica_tisak.py   Omot za tisak: sve boje u CMYK-u, puna crna pretiskuje, okviri za obrez i napust.

    python korica_tisak.py korica_v5.pdf izlaz.pdf [--naslov "..."]

Vrijednosti boja su polazne. Tiskara ih usklađuje sa svojim profilom i s tintom u knjižnom bloku."""
import argparse, collections, pikepdf
from pikepdf import Name, Dictionary, Array, Operator
ap = argparse.ArgumentParser(); ap.add_argument('ulaz'); ap.add_argument('izlaz'); ap.add_argument('--naslov', default='statistika 101, omot')
a = ap.parse_args(); mm = 72 / 25.4; st = collections.Counter()
BOJE = {  # RGB iz korica_v5.tex i R/korica.R        C     M     Y     K
    (0.106, 0.102, 0.090): ('crna',   (0.00, 0.00, 0.00, 1.00)),
    (0.000, 0.000, 0.000): ('crna',   (0.00, 0.00, 0.00, 1.00)),
    (0.910, 0.702, 0.263): ('oker',   (0.08, 0.31, 0.85, 0.00)),   # isti sastav kao zamjenska boja tinte Oker u bloku
    (0.118, 0.247, 0.478): ('modra',  (1.00, 0.82, 0.22, 0.08)),
    (0.820, 0.278, 0.184): ('crvena', (0.12, 0.86, 0.90, 0.02)),
    (0.949, 0.910, 0.835): ('krem',   (0.04, 0.07, 0.17, 0.00)),
    (1.000, 1.000, 1.000): ('bijela', (0.00, 0.00, 0.00, 0.00)),
}
def cmyk(rgb):
    for k, (ime, v) in BOJE.items():
        if max(abs(x - y) for x, y in zip(k, rgb)) < .012: st[ime] += 1; return ime, v
    raise SystemExit('nepoznata boja %s' % (rgb,))
pdf = pikepdf.open(a.ulaz)
gs = {Name.BkP1: pdf.make_indirect(Dictionary(Type=Name.ExtGState, op=True, OPM=1)), Name.BkP0: pdf.make_indirect(Dictionary(Type=Name.ExtGState, op=False)),
      Name.BkC1: pdf.make_indirect(Dictionary(Type=Name.ExtGState, OP=True, OPM=1)), Name.BkC0: pdf.make_indirect(Dictionary(Type=Name.ExtGState, OP=False))}
PT = {(0, True): Name.BkP1, (0, False): Name.BkP0, (1, True): Name.BkC1, (1, False): Name.BkC0}
rgbprostor = lambda cs: cs is not None and (cs == Name.DeviceRGB or (isinstance(cs, Array) and (cs[0] == Name.CalRGB or (cs[0] == Name.ICCBased and int(cs[1].N) == 3))))
def obradi(obj, res, stranica=False):
    csd = res.get('/ColorSpace', Dictionary()); out = []; akt = {0: None, 1: None}
    def postavi(crta, rgb):
        ime, v = cmyk(rgb); out.append(([round(x, 3) for x in v], Operator('K' if crta else 'k'))); out.append(([PT[crta, ime == 'crna']], Operator('gs')))
    if stranica: out += [([0, 0, 0, 1], Operator('k')), ([0, 0, 0, 1], Operator('K')), ([Name.BkP1], Operator('gs')), ([Name.BkC1], Operator('gs'))]
    for ops, op in pikepdf.parse_content_stream(obj):
        o = str(op)
        if o in ('rg', 'RG'): postavi(o == 'RG', [float(x) for x in ops]); continue
        if o in ('g', 'G'): v = float(ops[0]); postavi(o == 'G', (v, v, v)); continue
        if o in ('k', 'K'): raise SystemExit('već CMYK')
        if o in ('cs', 'CS'):
            n = ops[0]; cs = n if n in (Name.DeviceRGB, Name.DeviceGray) else csd.get(str(n)); akt[o == 'CS'] = rgbprostor(cs)
            if akt[o == 'CS']: continue
            raise SystemExit('nepoznat prostor boja %s' % n)
        if o in ('scn', 'SCN', 'sc', 'SC'):
            if akt[o.isupper()] and len(ops) == 3: postavi(o.isupper(), [float(x) for x in ops]); continue
            raise SystemExit('boja izvan RGB-a')
        if o in ('sh', 'BI'): raise SystemExit('sjenčanje ili slika u toku')
        out.append((ops, op))
    data = pikepdf.unparse_content_stream(out)
    if isinstance(obj, pikepdf.Page): obj.Contents = pdf.make_stream(data)
    else: obj.write(data)
    if '/ExtGState' not in res: res.ExtGState = Dictionary()
    for k, v in gs.items(): res.ExtGState[k] = v
def forme(res):
    xo = res.get('/XObject')
    if xo is None: return
    for k in list(xo.keys()):
        x = xo[k]
        if x.get('/Subtype') == Name.Form:
            if '/Group' in x: del x['/Group']; st['grupa uklonjena'] += 1
            if '/Resources' not in x: x.Resources = Dictionary()
            obradi(x, x.Resources); forme(x.Resources)
        else: raise SystemExit('rasterska slika na omotu')
p = pdf.pages[0]; obradi(p, p.obj.Resources, True); forme(p.obj.Resources)
if '/Group' in p.obj: del p.obj['/Group']
W, H = [float(x) for x in p.mediabox[2:]]; t = [3 * mm, 3 * mm, W - 3 * mm, H - 3 * mm]
p.obj.BleedBox = [0, 0, W, H]; p.obj.TrimBox = t; p.obj.CropBox = t
with pdf.open_metadata(set_pikepdf_as_editor=False) as m: m['dc:title'] = a.naslov; m['dc:creator'] = ['Luka Šikić', 'Petra Palić']
pdf.docinfo['/Title'] = a.naslov
pdf.save(a.izlaz, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
print(a.izlaz, '%.1f x %.1f mm s napustom' % (W / mm, H / mm), dict(st))
