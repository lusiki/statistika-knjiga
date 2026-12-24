"""revizija_pdf.py   Što se u PDF-u stvarno nalazi: boje, prozirnost, grupe, slike, pisma.
   python revizija_pdf.py datoteka.pdf"""
import sys, collections, pikepdf
from pikepdf import Name, Dictionary, Array
pdf = pikepdf.open(sys.argv[1]); boje = collections.Counter(); ostalo = collections.Counter(); vidjeno = set()
gdje = collections.defaultdict(set)
def tok(obj, res, oznaka):
    csd = res.get('/ColorSpace', Dictionary()) if res is not None else Dictionary()
    akt = {0: None, 1: None}
    try: dij = pikepdf.parse_content_stream(obj)
    except Exception as e: ostalo['greška ' + str(e)[:50]] += 1; return
    for ops, op in dij:
        o = str(op)
        if o in ('g', 'G'): k = ('siva', round(float(ops[0]), 3)); boje[k] += 1; gdje[k].add(oznaka)
        elif o in ('rg', 'RG'): k = ('rgb',) + tuple(round(float(x), 3) for x in ops); boje[k] += 1; gdje[k].add(oznaka)
        elif o in ('k', 'K'): k = ('cmyk',) + tuple(round(float(x), 3) for x in ops); boje[k] += 1; gdje[k].add(oznaka)
        elif o in ('cs', 'CS'):
            n = ops[0]; cs = csd.get(str(n)) if str(n) not in ('/DeviceRGB', '/DeviceGray', '/DeviceCMYK', '/Pattern') else n
            ime = str(cs[0]) + (' ' + str(cs[1]) if isinstance(cs, Array) and str(cs[0]) == '/Separation' else '') if isinstance(cs, Array) else str(cs)
            akt[o == 'CS'] = ime; ostalo['prostor ' + ime] += 1
        elif o in ('sc', 'SC', 'scn', 'SCN'):
            k = ('u prostoru ' + str(akt[o.isupper()]),) + tuple(round(float(x), 3) if not isinstance(x, Name) else str(x) for x in ops); boje[k] += 1; gdje[k].add(oznaka)
        elif o == 'sh': ostalo['sjenčanje sh'] += 1
        elif o == 'BI': ostalo['ugrađena slika BI'] += 1
def resursi(res, oznaka):
    if res is None: return
    eg = res.get('/ExtGState')
    if eg is not None:
        for k in eg.keys():
            g = eg[k]
            for kl in ('/CA', '/ca'):
                if kl in g and float(g[kl]) < 1: ostalo['prozirnost %s %.2f' % (kl, float(g[kl]))] += 1
            if '/SMask' in g and g['/SMask'] != Name.None_: ostalo['SMask'] += 1
            if '/BM' in g and g['/BM'] not in (Name.Normal, Name.Compatible): ostalo['BM ' + str(g['/BM'])] += 1
            for kl in ('/OP', '/op', '/OPM'):
                if kl in g: ostalo['%s %s' % (kl, g[kl])] += 1
    for vrsta in ('/Pattern', '/Shading'):
        if vrsta in res: ostalo[vrsta + ' u resursima'] += len(res[vrsta].keys())
    xo = res.get('/XObject')
    if xo is None: return
    for k in list(xo.keys()):
        x = xo[k]; kl = x.objgen
        if kl in vidjeno: continue
        vidjeno.add(kl)
        if x.get('/Subtype') == Name.Form:
            g = x.get('/Group')
            if g is not None: ostalo['grupa obrasca CS=%s I=%s K=%s' % (g.get('/CS'), g.get('/I'), g.get('/K'))] += 1
            else: ostalo['obrazac bez grupe'] += 1
            r = x.get('/Resources'); tok(x, r if r is not None else Dictionary(), oznaka); resursi(r, oznaka)
        elif x.get('/Subtype') == Name.Image:
            ostalo['slika %sx%s %s' % (x.get('/Width'), x.get('/Height'), x.get('/ColorSpace') if not isinstance(x.get('/ColorSpace'), Array) else x.get('/ColorSpace')[0])] += 1
for i, p in enumerate(pdf.pages):
    r = p.obj.get('/Resources'); tok(p, r if r is not None else Dictionary(), i + 1); resursi(r, i + 1)
    g = p.obj.get('/Group')
    if g is not None: ostalo['grupa stranice CS=%s' % g.get('/CS')] += 1
    if '/Annots' in p.obj: ostalo['bilješke (poveznice)'] += len(p.obj.Annots)
print(len(pdf.pages), 'stranica')
for k, v in sorted(boje.items(), key=lambda x: str(x[0])): print('  %-52s %7d   str. %s' % (k, v, sorted(gdje[k])[:6]))
for k, v in sorted(ostalo.items()): print('  %-60s %d' % (k, v))
