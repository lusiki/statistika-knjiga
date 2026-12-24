import fitz,sys,re,collections,warnings; warnings.filterwarnings('ignore')
f=sys.argv[1]; d=fitz.open(f); mm=72/25.4
sir=[];jedno=0;red=0;van=[];rjec=[]
for i,p in enumerate(d):
    L=[]
    for b in p.get_text('dict')['blocks']:
        if b['type']: continue
        for l in b['lines']:
            t=''.join(s['text'] for s in l['spans']).strip()
            if not t: continue
            x0,y0,x1,y1=l['bbox']; s=l['spans'][0]; L.append((y1,x0,x1,t,s['font'],s['size']))
            if x1>173.2*mm and i not in (): van.append((i+1,round(x1/mm,1),t[:40]))
            if x1-x0>250:
                red+=1; w=t.split(' ')[-1]
                if len(w)==1 and w.isalpha(): jedno+=1
    T=[x for x in L if 28*mm-6<x[0]<218.6*mm+4 and x[1]>20*mm and x[2]<163*mm+8 and x[3] and not re.match(r'^\d+$',x[3])]
    tijelo=[x for x in T if (23*mm-3<x[1] or 41*mm-3<x[1])]
    if tijelo:
        z=max(tijelo,key=lambda x:x[0])
        if 'Jost' in z[4] and z[5]>9.9 and z[0]<218.6*mm: sir.append((i+1,z[3][:50],round(z[5],1)))
    if 'rječnik' in p.get_text()[:200].lower(): rjec.append(i+1)
print(f[-14:],len(d),'str.; naslov na dnu:',sir); print('redaka',red,'jednoslovnih na kraju',jedno); print('izvan obreza',van[:10]); print('rječnik',rjec)
