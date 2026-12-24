"""ploce.py   Tiskovne ploče iz PDF-a: C, M, Y, K i svaka dodatna tinta (MuPDF, s pretiskom).
   python ploce.py datoteka.pdf                    sažetak za sve stranice (40 dpi)
   python ploce.py datoteka.pdf 13 slika.png [dpi] ploče jedne stranice jedna do druge"""
import sys, numpy as np, pymupdf
from pymupdf import mupdf
from PIL import Image
def ploce(doc, i, dpi):
    pg = doc[i]; fp = pg.this_page if hasattr(pg, 'this_page') else pymupdf._as_fz_page(pg)
    seps = mupdf.fz_page_separations(fp); n = mupdf.fz_count_separations(seps) if seps.m_internal else 0
    imena = [mupdf.fz_separation_name(seps, k) for k in range(n)]
    for k in range(n): mupdf.fz_set_separation_behavior(seps, k, mupdf.FZ_SEPARATION_SPOT)
    z = dpi / 72; ctm = mupdf.FzMatrix(z, 0, 0, z, 0, 0)
    cs = mupdf.FzColorspace(mupdf.FzColorspace.Fixed_CMYK)
    pm = mupdf.fz_new_pixmap_from_page_with_separations(fp, ctm, cs, seps, 0)
    w, h, c, s = pm.w(), pm.h(), pm.n(), pm.stride()
    a = np.frombuffer(mupdf.fz_pixmap_samples_memoryview(pm), dtype=np.uint8).reshape(h, s)[:, :w * c].reshape(h, w, c).copy()
    return ['C', 'M', 'Y', 'K'] + imena, a
if __name__ == '__main__':
    d = pymupdf.open(sys.argv[1])
    if len(sys.argv) > 2:
        i = int(sys.argv[2]) - 1; dpi = int(sys.argv[4]) if len(sys.argv) > 4 else 60
        im, a = ploce(d, i, dpi); h, w, c = a.shape
        S = Image.new('L', (c * (w + 6), h), 128)
        for k in range(c): S.paste(Image.fromarray(255 - a[:, :, k]), (k * (w + 6), 0))
        S.save(sys.argv[3]); print(im, S.size)
    else:
        zb = {}; str_s = {}
        for i in range(len(d)):
            im, a = ploce(d, i, 40)
            for k, n in enumerate(im):
                m = int(a[:, :, k].max()); zb[n] = max(zb.get(n, 0), m)
                if m > 0: str_s[n] = str_s.get(n, 0) + 1
        print(len(d), 'stranica; najveće pokrivanje po ploči (0 do 255):', zb); print('stranica s tintom na ploči:', str_s)
