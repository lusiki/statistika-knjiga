"""gradi.py   Izdanje V5 od repozitorija do PDF-a.

  python gradi.py priprema --repo PUT_DO_statistika-knjiga --mapa radna_crna --tinta crna
  python gradi.py render   --mapa radna_crna --tinta crna
  python gradi.py slog     --mapa radna_crna --ime v5_glasno --glas 1 --oker 0
  python gradi.py tisak    --mapa radna_crna --ime v5_glasno [--oker 1]
  python gradi.py korica   --mapa radna_crna --hrbat 26
  python gradi.py b5       --mapa radna_crna --ime v5_glasno --hrbat 26

priprema   snimka e240baee i izvori iz editions/v3, zatim dvije zakrpe iz mape zakrpe
render     Quarto izračuna poglavlja i ostavi Statistika.tex (desetak minuta)
slog       slozi_v5.py i tri prolaza kroz LuaLaTeX
tisak      jedna ili dvije ploče, crna pretiskuje oker, TrimBox i BleedBox
korica     omot s hrptom u milimetrima, širinu hrpta zadaje tiskara, boje u CMYK-u
b5         knjiga i korice u jednoj datoteci B5, nakon koraka slog i korica
Treba git, R s paketima iz renv.lock, Quarto, TeX Live ili TinyTeX s lualatexom te
Python s paketima pillow, pikepdf i pymupdf.
"""
import argparse, io, os, re, shutil, subprocess, sys, tarfile
from pathlib import Path
V = Path(__file__).resolve().parent; SNIMKA = 'e240baee664772257895ccd388672d65e25c3911'
ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
ap.add_argument('korak', choices=['priprema', 'render', 'slog', 'tisak', 'korica', 'b5']); ap.add_argument('--repo', type=Path)
ap.add_argument('--mapa', type=Path, required=True); ap.add_argument('--tinta', default='crna', choices=['crna', 'oker'])
ap.add_argument('--ime', default='v5_glasno'); ap.add_argument('--glas', default='1'); ap.add_argument('--oker', default='0')
ap.add_argument('--prolaza', type=int, default=3); ap.add_argument('--hrbat', default='26'); a = ap.parse_args()
M = a.mapa.resolve(); env = dict(os.environ, RENV_CONFIG_AUTOLOADER_ENABLED='FALSE', KNJIGA_TINTA=a.tinta)
if os.name != 'nt': env.update(LANG='C.UTF-8', LC_ALL='C.UTF-8')
def r(*x, **k): print('>', *x[0]); subprocess.run([str(y) for y in x[0]], check=True, cwd=M, env=env, **k)
def rscript(s, *arg): r([shutil.which('Rscript') or 'Rscript', '--vanilla', s, *arg])
if a.korak == 'priprema':
    if M.exists(): sys.exit('Mapa već postoji: %s' % M)
    M.mkdir(parents=True)
    tar = subprocess.run(['git', 'archive', '--format=tar', SNIMKA], cwd=a.repo, stdout=subprocess.PIPE, check=True).stdout
    izostavi = {'docs', 'docs-kolegij', 'pdf', 'word', '_freeze', 'node_modules', '.git'}
    with tarfile.open(fileobj=io.BytesIO(tar)) as t:
        for m in t:
            if m.isfile() and Path(m.name).parts[0] not in izostavi:
                c = (M / m.name).resolve(); assert c.is_relative_to(M); c.parent.mkdir(parents=True, exist_ok=True)
                c.write_bytes(t.extractfile(m).read())
    E = a.repo / 'editions/v3'
    for f in ('chapters', 'dodaci', 'scripts', 'tex', 'assessment', 'data'):
        if (E / f).is_dir(): shutil.copytree(E / f, M / f, dirs_exist_ok=True)
    shutil.copy2(E / 'references.bib', M / 'references.bib')
    for p in (E / 'web').glob('*.qmd'): shutil.copy2(p, M / p.name)
    # provjere i dodaci koji ne ulaze u tiskanu knjigu izostaju samo u radnoj mapi
    q = M / '_quarto.yml'; s = q.read_text(encoding='utf-8')
    s = re.sub(r'\n  pre-render:\n(?:    - .*\n)+', '\n', s); s = re.sub(r'\n  post-render:\n(?:    - .*\n)+', '\n', s)
    s = re.sub(r'\n  appendices:\n(?:    - .*\n)+', '\n', s).replace('freeze: auto', 'freeze: false'); q.write_text(s, encoding='utf-8')
    for x in (V / 'R').glob('*.R'): shutil.copy2(x, M / 'R' / x.name)
    shutil.copy2(V / 'slike/reveal-print.pdf', M / 'images/datasaurus/reveal-print.pdf')   # crta je R/datasaurus_tisak.R
    p = M / 'R/setup.R'; p.write_text(p.read_text(encoding='utf-8') + '\n# Izdanje V5. Za tisak vrijedi zasebna tema (R/theme_tisak.R).\nif (knitr::is_latex_output()) source("R/theme_tisak.R")\n', encoding='utf-8')
    env['GIT_CEILING_DIRECTORIES'] = str(M.parent)   # i kad je radna mapa unutar repozitorija
    for z in sorted((V / 'zakrpe').glob('*.patch')): r(['git', 'apply', '-p0', '--ignore-whitespace', z])
    r([sys.executable, 'scripts/build-solution-routes.py']); r([sys.executable, 'scripts/build-print-apparatus.py'])
elif a.korak == 'render':
    rscript('R/motivi.R', a.tinta); rscript('R/dijelovi.R', a.tinta); rscript('R/listalica.R', '290')
    r([shutil.which('quarto') or 'quarto', 'render', '--profile', 'pdf', '--to', 'pdf'])
elif a.korak in ('slog', 'korica'):
    (M / 'fonts/v5').mkdir(parents=True, exist_ok=True)
    for x in list((V / 'fonts').glob('*.ttf')) + list((V / 'fonts').glob('*.otf')): shutil.copy2(x, M / 'fonts/v5' / x.name)
    if a.korak == 'korica':
        rscript('R/korica.R', a.hrbat); shutil.copy2(V / 'korica_v5.tex', M / 'korica_v5.tex')
        for i in range(2): r(['lualatex', '-interaction=nonstopmode', r'\def\hrbat{%s}\input{korica_v5.tex}' % a.hrbat], stdout=subprocess.DEVNULL)
        r([sys.executable, V / 'korica_tisak.py', 'korica_v5.pdf', 'korica_v5_tisak.pdf'])
        sys.exit()
    for x in ('theme_v5.tex', 'podaci-v5.tex', 'naslovnica_v5.tex', 'bk.lua'): shutil.copy2(V / x, M / x)
    r([sys.executable, V / 'slozi_v5.py', 'Statistika.tex', a.ime + '.tex', '--glas', a.glas, '--oker', a.oker])
    for i in range(a.prolaza): r(['lualatex', '-interaction=nonstopmode', '-file-line-error', a.ime + '.tex'], stdout=subprocess.DEVNULL)
elif a.korak == 'b5':
    r([sys.executable, V / 'za_tisak.py', a.ime + '.pdf', a.ime + '_rgb.pdf', '--rgb', '--naslov', 'statistika 101'])
    r([sys.executable, V / 'b5.py', a.ime + '_rgb.pdf', 'korica_v5.pdf', a.ime + '_b5.pdf', '--hrbat', a.hrbat])
else:
    r([sys.executable, V / 'za_tisak.py', a.ime + '.pdf', a.ime + '_tisak.pdf', '--naslov', 'statistika 101'] + (['--oker'] if a.oker == '1' else []))
