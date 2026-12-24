"""za_tisak.py   Od složenog PDF-a radi datoteku za probni otisak.

    python za_tisak.py ulaz.pdf izlaz.pdf [--stranice 13-40,77] [--oker | --rgb] [--naslov "..."]

  sve boje prelaze u jednu ploču crne (DeviceGray), a oker u zasebnu
      ploču (Separation Oker) ako je zadano --oker
  uz --oker puna crna pretiskuje oker (overprint), da pomak ploča ne ostavi bijeli rub,
      a slike gube RGB grupu prozirnosti kako bi siva ostala samo na crnoj ploči
  uz --rgb oker ostaje RGB boja, za ekran i digitalni ispis
  TrimBox 170 x 240, BleedBox s 3 mm napusta, CropBox na obrezanom formatu
"""
import argparse, collections, re, pikepdf
from pikepdf import Name, Dictionary, Array, Operator
ap = argparse.ArgumentParser(); ap.add_argument('ulaz'); ap.add_argument('izlaz')
ap.add_argument('--stranice'); ap.add_argument('--oker', action='store_true'); ap.add_argument('--rgb', action='store_true'); ap.add_argument('--naslov')
a = ap.parse_args(); mm = 72 / 25.4
OK = (0.9098, 0.7020, 0.2627)
pdf = pikepdf.open(a.ulaz); st = collections.Counter()
if a.stranice:
    zelim = []
    for t in a.stranice.split(','):
        x = t.split('-'); zelim += range(int(x[0]), int(x[-1]) + 1)
    novi = pikepdf.new()
    for i in zelim: novi.pages.append(pdf.pages[i - 1])
    pdf_izvor, pdf = pdf, novi
fn = pdf.make_indirect(Dictionary(FunctionType=2, Domain=[0, 1], C0=[0, 0, 0, 0], C1=[0.08, 0.31, 0.85, 0], N=1))
sep = pdf.make_indirect(Array([Name.Separation, Name.Oker, Name.DeviceCMYK, fn]))
rgbprostor = lambda cs: cs is not None and (cs == Name.DeviceRGB or (isinstance(cs, Array) and (cs[0] == Name.CalRGB or (cs[0] == Name.ICCBased and int(cs[1].N) == 3))))
def boja(v, crta):
    r, g, b = [float(x) for x in v]
    if max(r, g, b) - min(r, g, b) < .012: st['siva'] += 1; return [([round((r + g + b) / 3, 3)], Operator('G' if crta else 'g'))]
    if max(abs(x - y) for x, y in zip((r, g, b), OK)) < .02:
        st['oker'] += 1
        if a.oker: return [([Name.CSoker], Operator('CS' if crta else 'cs')), ([1], Operator('SCN' if crta else 'scn'))]
        if a.rgb: return [([r, g, b], Operator('RG' if crta else 'rg'))]
        return [([0.28], Operator('G' if crta else 'g'))]
    st['druga %.2f %.2f %.2f' % (r, g, b)] += 1
    return [([round(.299 * r + .587 * g + .114 * b, 3)], Operator('G' if crta else 'g'))]
gotovo = set()
# Pretisak. Četiri stanja grafike: puna crna pretiskuje (ne briše oker ispod sebe), sve ostalo izbija.
# Stanje uvijek prati boju, pa ga q i Q vraćaju zajedno s njom.
PT = {(0, True): Name.BkP1, (0, False): Name.BkP0, (1, True): Name.BkC1, (1, False): Name.BkC0}
gs = {Name.BkP1: pdf.make_indirect(Dictionary(Type=Name.ExtGState, op=True)), Name.BkP0: pdf.make_indirect(Dictionary(Type=Name.ExtGState, op=False)),
      Name.BkC1: pdf.make_indirect(Dictionary(Type=Name.ExtGState, OP=True)), Name.BkC0: pdf.make_indirect(Dictionary(Type=Name.ExtGState, OP=False))}
def prozirno(res):
    eg = res.get('/ExtGState') if res is not None else None
    return eg is not None and any(float(eg[k].get(x, 1)) < 1 or eg[k].get('/SMask', Name.None_) != Name.None_ for k in eg.keys() for x in ('/CA', '/ca'))
def crna(zam):
    """Je li boja koju upravo postavljamo puna crna (siva 0)."""
    ops, op = zam[-1]; return str(op) in ('g', 'G') and float(ops[0]) < .0005
def obradi(obj, res, stranica=False):
    csd = res.get('/ColorSpace', Dictionary()) if res is not None else Dictionary()
    out, akt, prom = [], {0: None, 1: None}, False
    pret = a.oker and not prozirno(res); stog = [[None, None]]
    try: dijelovi = pikepdf.parse_content_stream(obj)
    except Exception as e: st['greška ' + str(e)[:40]] += 1; return
    def stanje(crta, c):
        if pret and stog[-1][crta] != c: out.append(([PT[crta, c]], Operator('gs'))); stog[-1][crta] = c; st['pretisak ' + ('da' if c else 'ne')] += 1
    if a.oker:
        prom = True
        if not pret: out += [([Name.BkP0], Operator('gs')), ([Name.BkC0], Operator('gs'))]   # prozirna slika, bez pretiska
        elif stranica: stanje(0, True); stanje(1, True)                                           # početna boja stranice je crna
    for ops, op in dijelovi:
        o = str(op)
        if o == 'q': stog.append(list(stog[-1]))
        elif o == 'Q' and len(stog) > 1: stog.pop()
        if o in ('rg', 'RG'): zam = boja(ops, o == 'RG'); out += zam; stanje(o == 'RG', crna(zam)); prom = True; continue
        if o in ('g', 'G'): out.append((ops, op)); stanje(o == 'G', float(ops[0]) < .0005); continue
        if o in ('k', 'K'): st['CMYK boja ostaje'] += 1; out.append((ops, op)); stanje(o == 'K', False); continue
        if o in ('cs', 'CS'):
            n = ops[0]; cs = n if n in (Name.DeviceRGB, Name.DeviceGray) else csd.get(str(n))
            akt[o == 'CS'] = rgbprostor(cs)
            if akt[o == 'CS']: prom = True; continue
            out.append((ops, op)); stanje(o == 'CS', cs == Name.DeviceGray); continue
        if o in ('scn', 'SCN', 'sc', 'SC'):
            if akt[o.isupper()] and len(ops) == 3: zam = boja(ops, o.isupper()); out += zam; stanje(o.isupper(), crna(zam)); prom = True; continue
            out.append((ops, op)); stanje(o.isupper(), False); continue
        out.append((ops, op))
    if prom:
        data = pikepdf.unparse_content_stream(out)
        if isinstance(obj, pikepdf.Page): obj.Contents = pdf.make_stream(data)
        else: obj.write(data)
        if a.oker:
            if '/ColorSpace' not in res: res.ColorSpace = Dictionary()
            res.ColorSpace[Name.CSoker] = sep
            if '/ExtGState' not in res: res.ExtGState = Dictionary()
            for k, v in gs.items(): res.ExtGState[k] = v
def forme(res):
    if res is None: return
    xo = res.get('/XObject')
    if xo is None: return
    for k in list(xo.keys()):
        x = xo[k]; kl = x.objgen if x.is_indirect else id(x)
        if kl in gotovo: continue
        gotovo.add(kl)
        if x.get('/Subtype') == Name.Form:
            g = x.get('/Group')
            if g is not None and '/CS' in g and not (a.oker or a.rgb): g.CS = Name.DeviceGray
            if g is not None and a.oker:
                # Izolirana grupa s običnim miješanjem daje isti izgled i bez grupe, a bez nje se siva
                # ne prevodi preko RGB-a u četiri boje. Sve drugo ostaje netaknuto i prijavljuje se.
                if g.get('/K', False) or x.get('/SMask') is not None: st['grupa zadržana'] += 1
                else: del x['/Group']; st['grupa uklonjena'] += 1
            if '/Resources' not in x: x.Resources = Dictionary()
            r = x.Resources; obradi(x, r); forme(r)
        elif x.get('/Subtype') == Name.Image: st['rasterska slika'] += 1
for p in pdf.pages:
    if p.obj.objgen in gotovo: continue
    gotovo.add(p.obj.objgen)
    if '/Resources' not in p.obj: p.obj.Resources = Dictionary()
    r = p.obj.Resources
    obradi(p, r, True); forme(r)
    W, H = [float(x) for x in p.mediabox[2:]]
    t = [3 * mm, 3 * mm, W - 3 * mm, H - 3 * mm]
    p.obj.BleedBox = [0, 0, W, H]; p.obj.TrimBox = t; p.obj.CropBox = t
    if '/Group' in p.obj and '/CS' in p.obj.Group and not (a.oker or a.rgb): p.obj.Group.CS = Name.DeviceGray
    if '/Group' in p.obj and a.oker: del p.obj['/Group']; st['grupa stranice uklonjena'] += 1
if a.naslov:
    with pdf.open_metadata(set_pikepdf_as_editor=False) as m: m['dc:title'] = a.naslov; m['dc:creator'] = ['Luka Šikić', 'Petra Palić']
    pdf.docinfo['/Title'] = a.naslov
if '/OpenAction' in pdf.Root: del pdf.Root['/OpenAction']
pdf.Root.PageLayout = Name.TwoPageRight          # otvara se kao knjiga, u dvostranicama
pdf.save(a.izlaz, compress_streams=True, object_stream_mode=pikepdf.ObjectStreamMode.generate, recompress_flate=True)
print(a.izlaz, len(pdf.pages), 'str.', dict(st))
