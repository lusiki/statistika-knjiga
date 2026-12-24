import fitz,sys,warnings; warnings.filterwarnings('ignore')
f=sys.argv[1]; vrh,dno=28,218.5; mm=72/25.4; d=fitz.open(f); out=[]
for i,p in enumerate(d):
    y=0; t=p.get_text()
    for r in [fitz.Rect(b[:4]) for b in p.get_text('blocks') if b[4].strip()]+[x['rect'] for x in p.get_drawings() if x['rect'].x0>12*mm and x['rect'].x1<166*mm]:
        if r.y0>=vrh*mm-20 and r.y1<=dno*mm+3 and r.width<140*mm: y=max(y,r.y1)
    e=1 if not y else (dno*mm-y)/((dno-vrh)*mm)
    if e>.30: out.append((i+1,round(e*100),len(t.split()),'P' if 'Skicirajte' in t else ''))
print(len(out)); print(out)
