"""slozi_v5.py   Od Quartova Statistika.tex slaže prijelom V5 (LuaLaTeX).

    python slozi_v5.py Statistika.tex v5_glasno_crna.tex --glas 1 --oker 0

Tekst se ne mijenja. Skripta dira samo ono što nosi izgled: tablice, plutanje
slika, popise pojmova, razine zadataka, razdjelnice i QR kodove uz pokuse.
"""
import argparse, re, sys

ap = argparse.ArgumentParser()
ap.add_argument('ulaz'); ap.add_argument('izlaz')
ap.add_argument('--glas', type=int, default=1); ap.add_argument('--oker', type=int, default=0)
a = ap.parse_args()
src = open(a.ulaz, encoding='utf-8').read()
glava, tijelo = src.split('\\begin{document}', 1)
tijelo = tijelo.rsplit('\\end{document}', 1)[0]
broj = {'tablice': 0, 'plutajuce': 0, 'slike': 0, 'pojmovi': 0, 'zadaci': 0, 'qr': 0}

SAJT = 'https://lusiki.github.io/statistika-knjiga/chapters/'
DAT = ['01-zasto-statistika','02-mjerenje-i-dizajn','03-kako-brojke-zavode','04-sazimanje-podataka',
 '05-vizualizacija','06-povezanost','07-vjerojatnost','08-uzorkovanje','09-procjena','10-logika-testiranja',
 '11-velicina-ucinka-i-snaga','12-kriza-i-obnova','13-kategoricki-podaci','14-dvije-grupe','15-vise-grupa',
 '16-regresija','17-doba-algoritama']

def zagrada(s, i):
    """Vrati kraj uravnotežene vitičaste skupine koja počinje na s[i]."""
    assert s[i] == '{', s[i-20:i+20]
    d = 0
    while True:
        if s[i] == '\\': i += 2; continue
        if s[i] == '{': d += 1
        elif s[i] == '}':
            d -= 1
            if d == 0: return i + 1
        i += 1

BROJKA = re.compile(r'^[±+\-−–<>≈=\s]*(?:\\text\{)?[\d][\d\s.,~:/;·×]*(?:\\,)?[\d.,]*\s*(?:~?\\%|~?%|\})?(?:\s*do\s*[−\-]?[\d][\d.,]*\s*(?:~?\\%)?)?$')
RASPON = re.compile(r'^(?:[−\-]?[\d.,]+ \([−\-]?[\d.,]+--[\d.,]+\)|\d+ \(ref\.\)|\{\[\}[−\-]?[\d.,]+; [−\-]?[\d.,]+\{\]\})$')
def celija(c):
    t = c.strip()
    if not t: return c
    goli = re.sub(r'\\text\{([^}]*)\}', r'\1', t)
    goli = ' '.join(goli.split())
    return ' \\bknum{%s} ' % goli if BROJKA.match(goli) or RASPON.match(goli) or re.fullmatch(r'\\pageref\{[^{}]*\}', goli) else ' ' + t + ' '

def redci(t):
    """Razdvoji retke po \\\\ i ćelije po & izvan vitičastih zagrada."""
    out, red, cel, d, i = [], [], '', 0, 0
    while i < len(t):
        c = t[i]
        if c == '\\' and t[i:i+2] == '\\\\' and d == 0:
            red.append(cel); out.append(red); red, cel = [], ''; i += 2
            m = re.match(r'\s*\[[^\]]*\]', t[i:]); i += m.end() if m else 0
            continue
        if c == '\\': cel += t[i:i+2]; i += 2; continue
        if c == '{': d += 1
        if c == '}': d -= 1
        if c == '&' and d == 0: red.append(cel); cel = ''; i += 1; continue
        cel += c; i += 1
    if cel.strip(): red.append(cel); out.append(red)
    return out

def cisti_glavu(c):
    c = re.sub(r'\\begin\{minipage\}\[b\]\{\\linewidth\}\\ragged(right|left)\s*', '', c)
    c = c.replace('\\end{minipage}', '').strip()
    return '\\bkth{%s}' % ' '.join(c.split()) if c else ''

def slozi_tablicu(spec, opis, oznaka, glavni, rows, pluta):
    broj['tablice'] += 1
    p = 'p{' in spec
    n = len(rows)
    tijelo_t = '\\bkred\n'.join(' & '.join(celija(c) for c in r) + ' \\\\' for r in rows)
    cap = ''
    if opis:
        cap = '\\caption{%s%s}\n' % (('\\label{%s}' % oznaka) if oznaka else '', opis)
    if p:
        poc, kraj = '\\begin{tabular}{%s}' % spec, '\\end{tabular}'
    else:
        s = spec.replace('@{}', '')
        poc, kraj = '\\begin{tabular*}{\\linewidth}{@{\\extracolsep{\\fill}}%s@{}}' % s, '\\end{tabular*}'
    glava_t = ' & '.join(cisti_glavu(c) for c in glavni)
    jezgra = '%s\\bktabslog\n%s\n\\toprule\n%s \\\\\n\\midrule\n%s\n\\bottomrule\n%s\n' % (cap, poc, glava_t, tijelo_t, kraj)
    if pluta:
        broj['plutajuce'] += 1
        return '\\begin{table}[!htbp]\n%s\\end{table}\n\n' % jezgra
    c2 = cap.replace('\\caption{', '\\captionof{table}{')
    return '\\par\\vspace{6pt}\\noindent\\begin{minipage}{\\linewidth}\\setlength{\\parskip}{0pt}\n%s\\end{minipage}\\par\\vspace{9pt}\n\n' % jezgra.replace(cap, c2)

def duga(spec, opis, oznaka, glavni, rows):
    """Tablica dulja od stranice ostaje longtable, ali u istom slogu."""
    broj['tablice'] += 1
    g = ' & '.join(cisti_glavu(c) for c in glavni)
    t = '\\bkred\n'.join(' & '.join(celija(c) for c in r) + ' \\\\' for r in rows)
    s = spec if 'p{' in spec else '@{\\extracolsep{\\fill}}%s@{}' % spec.replace('@{}', '')
    cap = '\\caption{%s%s}\\\\[2pt]\n' % (('\\label{%s}' % oznaka) if oznaka else '', opis) if opis else ''
    nast = '\\multicolumn{%d}{@{}l@{}}{\\eyebrow{NASTAVAK}}\\\\[2pt]\n' % len(glavni) if opis else ''
    return ('{\\bktabslog\\begin{longtable}{%s}\n%s\\toprule\n%s \\\\\n\\midrule\n\\endfirsthead\n%s\\toprule\n%s \\\\\n\\midrule\n\\endhead\n'
            '\\bottomrule\\endfoot\n\\bottomrule\\endlastfoot\n%s\n\\end{longtable}}\n\n') % (s, cap, g, nast, g, t)

def duljina(rows, spec):
    """Gruba procjena visine u retcima, za izbor između plutanja i loma."""
    sir = [float(x) for x in re.findall(r'\\real\{([\d.]+)\}', spec)]
    uk = 0
    for r in rows:
        h = 1
        for j, c in enumerate(r):
            znak = len(re.sub(r'\\[a-zA-Z]+|[{}~]', '', c))
            w = 66 * (sir[j] if j < len(sir) else 1)
            h = max(h, -(-znak // max(6, w * .98)))
        uk += h
    return uk

# ---- širine stupaca ------------------------------------------------------
# Tablice s jednakim stupcima (0,5 i 0,5 ili tri trećine) nisu odluka autora
# nego posljedica jednakog broja crtica u Markdownu. Za njih se traži podjela
# koja daje najmanje redaka, mjereno stvarnim širinama slova.
from functools import lru_cache
from itertools import product
from pathlib import Path
from PIL import ImageFont
_F = Path(__file__).resolve().parent / 'fonts'
_tijelo = ImageFont.truetype(str(_F / 'LiterataTekst-Regular.ttf'), 90, layout_engine=ImageFont.Layout.BASIC)
_glava = ImageFont.truetype(str(_F / 'JostKnjiga-Medium.ttf'), 84, layout_engine=ImageFont.Layout.BASIC)
@lru_cache(None)
def _w(r, g): return (_glava if g else _tijelo).getlength(r) / 10
def _goli(c):
    c = re.sub(r'\\(?:textbf|emph|texttt|text|mathrm)\{([^{}]*)\}', r'\1', c)
    c = re.sub(r'\\[()\[\]]|\\,|[{}$]', '', c).replace('~', '\u00a0').replace('\\%', '%').replace('\\_', '_')
    return re.sub(r'\\[a-zA-Z]+\*?\s*', '', c).split(' ')
def _redaka(rijeci, sirina, g=False):
    r, x, raz = 1, 0.0, _w(' ', g)
    for q in rijeci:
        q = q.strip()
        if not q: continue
        b = _w(q, g)
        if b > sirina:
            if len(q) < 22: return 99
            r += int(b // sirina) + (1 if x else 0); x = b % sirina; continue
        if x and x + raz + b > sirina: r += 1; x = b
        else: x += (raz if x else 0) + b
    return r
broj['stupci'] = 0
def prilagodi(spec, glavni, rows, uvijek=False):
    r = [float(x) for x in re.findall(r'\\real\{([\d.]+)\}', spec)]
    n = len(r)
    if not 2 <= n <= 4 or (max(r) - min(r) > .02 and not uvijek): return spec
    ukupno = 318.6 - 10 * (n - 1)
    mreza = [i / 50 for i in range(7, 44)]
    cel = [[_goli(c) for c in red] + [['']] * (n - len(red)) for red in rows]
    gl = [_goli(c) for c in glavni] + [['']] * (n - len(glavni))
    vis = {(j, w): ([_redaka(red[j], w * ukupno * .985) for red in cel], _redaka(gl[j], w * ukupno, True)) for j in range(n) for w in mreza}
    masa = [sum(len(' '.join(red[j])) for red in cel) ** .5 for j in range(n)]; m = sum(masa); cilj = [x / m for x in masa]
    naj = None
    for k in product(mreza, repeat=n - 1):
        z = round(1 - sum(k), 2)
        if z < mreza[0] or z > mreza[-1]: continue
        k = k + (z,)
        c = sum(max(vis[j, k[j]][0][i] for j in range(n)) for i in range(len(cel))) + 1.5 * max(vis[j, k[j]][1] for j in range(n))
        o = (c, sum((x - y) ** 2 for x, y in zip(k, cilj)))
        if naj is None or o < naj[0]: naj = (o, k)
    if naj is None or naj[0][0] >= 99: return spec
    broj['stupci'] += 1
    it = iter(naj[1])
    return re.sub(r'\\real\{[\d.]+\}', lambda _: '\\real{%.4f}' % next(it), spec)

# ---- longtable ----------------------------------------------------------
def obradi_longtable(t):
    out, i = [], 0
    pat = re.compile(r'(?:\\Needspace\{\d+\\baselineskip\}\s*)?\\begin\{longtable\}\[\]')
    while True:
        m = pat.search(t, i)
        if not m: out.append(t[i:]); break
        out.append(t[i:m.start()])
        j = m.end(); k = zagrada(t, j); spec = t[j+1:k-1]
        kraj = t.index('\\end{longtable}', k); blok = t[k:kraj]
        opis = oznaka = ''
        c = blok.find('\\caption{')
        if c >= 0 and c < blok.find('\\toprule'):
            e = zagrada(blok, c + 8); op = blok[c+9:e-1].strip()
            mm = re.match(r'^\{?\\label\{([^}]*)\}\}?', op)
            if mm: oznaka = mm[1]; op = op[mm.end():]
            opis = ' '.join(op.split())
        gl = blok[blok.index('\\toprule\\noalign{}') + len('\\toprule\\noalign{}'):blok.index('\\midrule\\noalign{}')]
        red = blok[blok.index('\\endlastfoot') + 12:].strip()
        glavni = redci(gl)[0]; rows = [r for r in redci(red) if any(x.strip() for x in r)]
        prije = ''.join(out[-1:])[-6000:]
        ukutiji = False
        for e in ('calloutgreska','calloutgreskazadrzi','calloutgreskaduga','calloutdivljina','calloutmodel','calloutvinjeta','quote'):
            if tijelo_do(out).count('\\begin{%s}' % e) > tijelo_do(out).count('\\end{%s}' % e): ukutiji = True
        spec = re.sub(r'\s+', ' ', spec)
        spec = prilagodi(spec, glavni, rows)
        h = duljina(rows, spec)
        if h > 27 and not ukutiji: out.append(duga(spec, opis, oznaka, glavni, rows))
        else: out.append(slozi_tablicu(spec, opis, oznaka, glavni, rows, pluta=bool(opis) and not ukutiji and h <= 27))
        i = kraj + len('\\end{longtable}')
    return ''.join(out)

_mem = {'n': 0, 's': ''}
def tijelo_do(out):
    while _mem['n'] < len(out): _mem['s'] += out[_mem['n']]; _mem['n'] += 1
    return _mem['s']

# Tisućice. Isti popis brojeva ispravljen je i u PDF-u V4, izvori ih još nemaju.
_TIS = """1024 1385 2691 1835 1198 1846 1117 1226 1533 1663 3928 13378 54432 10827 58098 3862 4855
26791 15101 10382 9879 19956 72101 19954 11945 5000 3000 1000""".split()
tijelo, broj['tisucice'] = re.subn(r'(?<![\d.,/_\-–=A-Za-z])(%s)(?![\d_/\-A-Za-z]|[.,]\d)' % '|'.join(_TIS),
    lambda m: m[1][:-3] + '~' + m[1][-3:], tijelo)
_r = tijelo.index('\\begin{longtable}', tijelo.index('Hrvatsko-engleski rječnik}'))
_k = tijelo.index('\\end{longtable}', _r) + len('\\end{longtable}')
_rjecnik = tijelo[_r:_k]; tijelo = tijelo[:_r] + '@@RJECNIK@@' + tijelo[_k:]
tijelo = obradi_longtable(tijelo)

# ---- tablice iz knitr::kable -------------------------------------------
def kable(m):
    blok = m[0]; c = blok.index('\\caption{'); e = zagrada(blok, c + 8); op = blok[c+9:e-1]
    mm = re.match(r'\{?\\label\{([^}]*)\}\}?', op); oz = mm[1]; op = ' '.join(op[mm.end():].split())
    s = blok.index('\\begin{tabular}') + 15; k = zagrada(blok, s); spec = blok[s+1:k-1]
    gl = blok[blok.index('\\toprule') + 8:blok.index('\\midrule')]
    red = re.sub(r'\\addlinespace(\[[^\]]*\])?', '', blok[blok.index('\\midrule') + 8:blok.index('\\bottomrule')])
    return slozi_tablicu(spec, op, oz, redci(gl)[0], [r for r in redci(red) if any(x.strip() for x in r)], True)
tijelo = re.sub(r'\\begin\{table\}\[H\].*?\\end\{table\}%?', kable, tijelo, flags=re.S)

# ---- tablice koje je izdanje već stavilo u minipage --------------------------
def uokvirena(m):
    blok = m[0]; c = blok.index('\\captionof{table}{'); e = zagrada(blok, c + 17); op = blok[c+18:e-1]
    mm = re.match(r'\{?\\label\{([^}]*)\}\}?', op); oz = mm[1] if mm else ''; op = ' '.join((op[mm.end():] if mm else op).split())
    s0 = blok.index('\\begin{tabular}') + 15; k = zagrada(blok, s0); spec = re.sub(r'\s+', ' ', blok[s0+1:k-1])
    gl = blok[blok.index('\\toprule\\noalign{}') + 18:blok.index('\\midrule\\noalign{}')]
    red = blok[blok.index('\\midrule\\noalign{}') + 18:blok.index('\\bottomrule')]
    glavni = redci(gl)[0]; rows = [r for r in redci(red) if any(x.strip() for x in r)]
    return slozi_tablicu(prilagodi(spec, glavni, rows, True), op, oz, glavni, rows, False)
tijelo = re.sub(r'\\par\\begin\{minipage\}\{\\linewidth\}\n\\captionof\{table\}\{\{\\label.*?\\end\{tabular\}\n\\end\{minipage\}\\par\\smallskip', uokvirena, tijelo, flags=re.S)

# ---- slike ---------------------------------------------------------------
broj['slike'] = tijelo.count('\\begin{figure}[H]')
tijelo = tijelo.replace('\\begin{figure}[H]', '\\begin{figure}[!htbp]')

# ---- naslovi poglavlja: bez veznika na kraju retka --------------------------
def naslov(m):
    t = re.sub(r'(?<= )([aiou])(?: |\n)', r'\1~', m[2]).replace('opći okvir', 'opći~okvir')
    return '\\chapter' + m[1] + '{' + t + '}'
tijelo = re.sub(r'\\chapter(\*?)\{([^{}]*)\}', naslov, tijelo)

# ---- dijelovi, naslovnica, sadržaj, kolofon -------------------------------
tijelo = re.sub(r'\\part\{([^}]*)\}', r'\\bkpartpage{\1}', tijelo)
tijelo = re.sub(r"\\renewcommand\*\\contentsname\{Sadržaj\}\s*\{\s*\\setcounter\{tocdepth\}\{1\}\s*\\tableofcontents\s*\}", r'\\bksadrzaj', tijelo)
tijelo = re.sub(r'\\setstretch\{[\d.]+\}', '', tijelo)
# kolofon dolazi na poleđinu zadnje stranice literature, a blok se dopunjava do punog arka
tijelo = tijelo[:tijelo.index('\\backmatter')] + '\\bkkolofon\n\\bkdoarka{16}\n'

# ---- duga imena datoteka i objekata smiju se prelomiti -----------------------
def lomljivo(m):
    t = m[1]
    if len(t) < 11: return m[0]
    return '\\texttt{' + re.sub(r'(/|\\_|\.|-)(?=[\w])', r'\1\\allowbreak{}', t) + '}'
tijelo = re.sub(r'\\texttt\{([^{}]*)\}', lomljivo, tijelo)

# ---- pojmovi ---------------------------------------------------------------
def pojmovi(m):
    glavni, tekst = m[1], ' '.join(m[2].split())
    par, i, buf = [], 0, ''
    while i < len(tekst):
        p = tekst.find('(\\emph{', i)
        if p < 0: buf = tekst[i:]; break
        hr = tekst[i:p].strip().lstrip(',').strip(); e = zagrada(tekst, p + 6)
        par.append((hr, tekst[p+7:e-1])); i = e + 1
    ostatak = buf.strip(' .,')
    if not par or ostatak: return m[0]
    broj['pojmovi'] += 1
    return '\\Needspace{%d\\baselineskip}\n' % (6 + min(8, (len(par) + 1) // 2)) + glavni + '\\begin{bkpojmovi}\n' + '\n'.join('\\bkpojam{%s}{%s}' % x for x in par) + '\n\\end{bkpojmovi}\n\n'
tijelo = re.sub(r'(\\section\{Pojmovi\}\\label\{[^}]*\}\s*\\label\{audit-terms\d+\}\s*)(.*?)\n\n(?=\\section|\\subsection|\\begin|\\Needspace)', pojmovi, tijelo, flags=re.S)

# ---- rječnik: dva stupca umjesto tablice od deset stranica --------------------
def rjecnik(m):
    red = m[0]; red = red[red.index('\\endlastfoot') + 12:red.rindex('\\end{longtable}')]
    out, slovo = [], ''
    for r in redci(red):
        if len(r) < 3: continue
        hr, en, gdje = [' '.join(c.split()) for c in r[:3]]
        pr = hr[0].lower()
        if pr != slovo: out.append('\\bkslovo{%s}' % pr); slovo = pr
        out.append('\\bkrijec{%s}{%s}{%s}' % (hr, en, gdje.replace('str. ', 'str.~')))
    broj['rjecnik'] = sum(x.startswith('\\bkrijec') for x in out)
    return '\\begin{bkrjecnik}\n' + '\n'.join(out) + '\n\\end{bkrjecnik}\n'

tijelo = tijelo.replace('@@RJECNIK@@', rjecnik([_rjecnik]))

# ---- objašnjenja teku jedno za drugim ------------------------------------------
_o = tijelo.index('\\section*{Objašnjenja}')
tijelo = tijelo[:_o] + tijelo[_o:].replace('\\newpage\n', '\\Needspace{9\\baselineskip}\n')
_p = tijelo.index('\\section*{Oznake u formulama}'); _c = tijelo.rindex('\\clearpage', 0, _p)
if _p - _c < 60: tijelo = tijelo[:_c] + tijelo[_c + len('\\clearpage'):]

# ---- završni dijelovi --------------------------------------------------------------
_n = tijelo.index('\\section*{Naznake}'); _l = tijelo.index('\\chapter{Literatura}')
tijelo = tijelo[:_n] + '\\begingroup\\bkzadacislog ' + tijelo[_n:_l] + '\\par\\endgroup\n' + tijelo[_l:]
tijelo = re.sub(r'(\\chapter\{Literatura\}(?:\\label\{[^}]*\})?)', r'\1\\markboth{Literatura}{Literatura}', tijelo)
tijelo = re.sub(r'\\begin\{CSLReferences\}\{1\}\{1\}', r'\\begin{CSLReferences}{1}{0.3}', tijelo)

# ---- programski kod: ne lomi se preko stranice i ne izlazi iz stupca ------------
def goli_kod(x):
    x = re.sub(r'\\text[a-z]+\{\}', '~', x); x = re.sub(r'\{([\[\]\-\'`<>|])\}', r'\1', x)
    x = re.sub(r'\\\w+Tok\{', '', x); x = re.sub(r'(?<!\\)\}', '', x)
    return re.sub(r'\\([{}_%$#&])', r'\1', x)
def kod(m):
    blok = m[0]; red = m[2].strip('\n').split('\n'); n = len(red)
    naj = max((len(goli_kod(x)) if m[1] == 'Highlighting' else len(x)) for x in red)
    vel = min(8.9, 8.9 * 68 / naj) if naj > 68 else 8.9
    if naj > 68:
        broj['kod'] = broj.get('kod', 0) + 1; print('dugi redak', naj, max(red, key=lambda x: len(goli_kod(x)))[:110])
        blok = '\\bkkodvel{%.2f}%s' % (vel, blok)
    if n < 34: return '\\par\\noindent\\begin{minipage}{\\linewidth}%s\n\\end{minipage}\\par' % blok
    return '{%s}' % blok
tijelo = re.sub(r'\\begin\{Shaded\}\n\\begin\{(Highlighting)\}\[\]\n(.*?)\\end\{Highlighting\}\n\\end\{Shaded\}', kod, tijelo, flags=re.S)
tijelo = re.sub(r'\\begin\{(verbatim)\}\n(.*?)\\end\{verbatim\}', kod, tijelo, flags=re.S)

# ---- naslov iza kojeg odmah dolazi okvir ------------------------------------
tijelo = re.sub(r'(\\section\{[^{}]*\}\\label\{[^}]*\}\s*\\begin\{callout(?:divljina|greska|model)\w*\})', r'\\Needspace{14\\baselineskip}\n\1', tijelo)

# ---- razine zadataka --------------------------------------------------------
for r, ime in enumerate(['Konceptualni', 'Računski', 'Kritički', 'Revizija modela'], 1):
    tijelo, n = re.subn(r'\\subsection\{%s\}' % ime, r'\\subsection[%s]{\\bkrazina{%d}%s}' % (ime, r, ime), tijelo)
    broj['zadaci'] += n

# ---- odlomci koji uz zadanu toleranciju ne stanu u stupac ---------------------
for _p in ('Uz stvarne prijave na studij koristit ćemo i skup podataka o medijskim',
           'Broj osobe služi povezivanju njezinih odgovora. Vrijednost u stupcu',
           'Sljedeći programski račun služi dodatnoj provjeri. Objekt',
           'Koeficijent \\(R^2\\) iz ranije tablice izračunat je kao'):
    assert tijelo.count(_p) == 1, _p
    _i = tijelo.index(_p); _j = tijelo.index('\n\n', _i)
    tijelo = tijelo[:_i] + '{\\tolerance=3000\\emergencystretch=3em ' + tijelo[_i:_j] + '\\par}' + tijelo[_j:]

PRIJELOM = {5: '\\subsection[Kritički]{\\bkrazina{3}Kritički}'}
# ---- QR uz pokus -------------------------------------------------------------
pogl = [m.start() for m in re.finditer(r'\\renewcommand\{\\bkchapterid\}', tijelo)] + [len(tijelo)]
dijelovi = [tijelo[:pogl[0]]]
for k in range(18):
    t = tijelo[pogl[k]:pogl[k+1]]
    if k < 17:
        q = '\n\\bkqr{%02d}{%s%s.html\\#interakcija-w%02d}{\\bkpitanje{%d}}' % (k+1, SAJT, DAT[k], k+1, k+1)
        f = t.index('\\label{fig-w%02d-print}' % (k+1)); p0 = '\\begin{figure}[!htbp]'
        e = t.rindex(p0, 0, f) + len(p0)
        t = t[:e] + q + t[e:]; broj['qr'] += 1
    i = t.find('\\section{Zadaci}')
    if i > 0:
        e = zagrada(t, i + len('\\section')); m = re.compile(r'\\label\{[^}]*\}').match(t, e); e = m.end() if m else e
        kr = [x for x in (t.find(y, e) for y in ('\\bkpartpage', '\\chapter', '\\bookmarksetup')) if x > 0]
        k2 = min(kr) if kr else len(t)
        t = t[:e] + '\n\\begingroup\\bkzadacislog ' + t[e:k2] + '\n\\par\\endgroup\n' + t[k2:]
        broj['vježbe'] = broj.get('vježbe', 0) + 1
    if a.glas == 1 and k + 1 in PRIJELOM:   # ručni prijelom, da zadnja stranica poglavlja ne ostane s nekoliko redaka
        assert t.count(PRIJELOM[k + 1]) == 1; t = t.replace(PRIJELOM[k + 1], '\\newpage\n' + PRIJELOM[k + 1])
    dijelovi.append(t)
tijelo = ''.join(dijelovi)
# prekidač stoji unutar grupe sa zadacima, a mora vrijediti i poslije nje
tijelo = tijelo.replace('\\bklabeledfalse', '\\global\\bklabeledfalse')
tijelo = tijelo.replace('\\protect\\phantomsection\\label{refs}', '\\protect\\phantomsection\\label{refs}\\bksitneref')

# ---- preambula -----------------------------------------------------------------
# Od Quartove preambule ostaju samo boje sintakse i postavke koje tijelo treba.
sint = re.findall(r'\\newcommand\{\\\w+Tok\}\[1\]\{.*\}', glava)
sint = [re.sub(r'\\textcolor\[rgb\]\{[^}]*\}', r'\\textcolor[gray]{0}', x) for x in sint]
csl = glava[glava.index('\\NewDocumentCommand\\citeproctext'):]
csl = csl[:csl.index('\\ifLuaTeX')]
csl = '\n'.join(x for x in re.sub(r'(?<!\\)%.*', '%', csl).split('\n') if x.strip() != '%')
pre = r'''\DocumentMetadata{}
\documentclass[10pt,croatian,twoside,open=right,headings=standardclasses,numbers=noenddot]{scrbook}
\def\bkglas{%d}\def\bkoker{%d}
\usepackage{xcolor}\usepackage{amsmath}\setcounter{secnumdepth}{-1000}
\usepackage{unicode-math}
\usepackage[protrusion=true,expansion=true,stretch=20,shrink=20,step=4]{microtype}
\usepackage{setspace}\KOMAoptions{parskip=half-}
\usepackage{color}\usepackage{fancyvrb}
\newcommand{\VerbBar}{|}\newcommand{\VERB}{\Verb[commandchars=\\\{\}]}
\DefineVerbatimEnvironment{Highlighting}{Verbatim}{commandchars=\\\{\},fontsize=\bkkodslog}
\newcommand{\bkkodpt}{8.9}\newcommand{\bkkodvel}[1]{\def\bkkodpt{#1}}
\newcommand{\bkkodslog}{\fontsize{\bkkodpt pt}{11.6pt}\selectfont}
\usepackage{framed}\newenvironment{Shaded}{\begin{snugshade}}{\end{snugshade}}
%s
\usepackage{etoolbox}\usepackage{graphicx}\newcounter{none}
\AtBeginEnvironment{verbatim}{\bkkodslog}
\usepackage[shorthands=off,main=croatian]{babel}
\usepackage{luavlna}\singlechars{croatian}{AaIiOoUuKkSs} %% jednoslovne riječi ne ostaju na kraju retka
\providecommand{\tightlist}{\setlength{\itemsep}{2pt}\setlength{\parskip}{0pt}}
%s
\usepackage{hyperref}
\hypersetup{pdftitle={Statistika 101},pdfauthor={Luka Šikić, Petra Palić},pdflang={hr-HR}}
\usepackage{xurl}\urlstyle{same}
\input{theme_v5.tex}
\input{naslovnica_v5.tex}
\directlua{bk.ucitajtoc("\jobname.toc")}
''' % (a.glas, a.oker, '\n'.join(sint), csl)
open(a.izlaz, 'w', encoding='utf-8').write(pre + '\\begin{document}' + tijelo + '\n\\end{document}\n')
print(a.izlaz, broj)
