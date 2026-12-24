"""krajevi.py   Zadnja stranica svakoga poglavlja i koliko je puna."""
import sys, re, pymupdf as fitz
f = sys.argv[1]; d = fitz.open(f); mm = 72 / 25.4
aux = open(f[:-3] + 'aux', encoding='utf-8', errors='replace').read()
pre = int(sys.argv[2]) if len(sys.argv) > 2 else 8
c = {int(m[1]): int(m[2]) + pre for m in re.finditer(r'newlabel\{audit-ch(\d+)\}\{\{[^}]*\}\{(\d+)\}', aux)}
def puno(p):
    y = 0; n = 0
    for b in p.get_text('dict')['blocks']:
        if b['type']: continue
        for l in b['lines']:
            t = ''.join(s['text'] for s in l['spans']).strip(); x0, y0, x1, y1 = l['bbox']
            if t and 30 * mm < y1 < 222 * mm and not re.fullmatch(r'\d+', t): y = max(y, y1); n += 1
    return y / mm, n
for k in range(1, 19):
    kraj = (c[k + 1] if k < 18 else c[18] + 40) - 1
    i = kraj - 1
    while i > c[k] and (len(d[i].get_text().split()) < 12 or 'Skicirajte' in d[i].get_text() or d[i].get_pixmap(dpi=20, colorspace=fitz.csGRAY).samples.count(b'\x00') > 5000): i -= 1
    if k == 18:
        i = c[18]
        while 'putokaz' not in d[i + 1].get_text().lower()[:400] and i < len(d) - 2: i += 1
        while len(d[i].get_text().split()) < 12: i -= 1
    y, n = puno(d[i]); print('pogl. %2d  zadnja str. fiz. %3d (tisk. %3d)  redaka %2d  do %5.1f mm od %s' % (k, i + 1, i + 1 - pre, n, y, 218.5))
