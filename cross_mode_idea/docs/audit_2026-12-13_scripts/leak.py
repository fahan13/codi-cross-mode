import json,glob,re,sys,itertools,os
def norm(q): return re.sub(r'\s+',' ',q.strip().lower())
def mask(q): return re.sub(r'\d+(\.\d+)?','#',norm(q))
for r in sorted(glob.glob('/tmp/z/run*'), key=lambda p:(len(p),p)):
    for dd in sorted(glob.glob(r+'/**/data',recursive=True)):
        D={}
        for f in glob.glob(dd+'/*.json'):
            n=os.path.basename(f)[:-5]
            v=json.load(open(f))
            if isinstance(v,list) and v and isinstance(v[0],dict) and 'q' in v[0]: D[n]=v
        train=[k for k in D if k.startswith(('ft_','syn','hint','dev'))]
        test=[k for k in D if k not in train]
        out=[]
        for a in train:
            for b in test:
                for nm,f in (('id',lambda d:str(d.get('id'))),('text',lambda d:norm(d['q'])),('masked',lambda d:mask(d['q']))):
                    sa={f(d) for d in D[a]}; n=sum(f(d) in sa for d in D[b])
                    if n: out.append(f'{a}x{b}:{nm}={n}')
        # within test sets, duplicates
        print(dd.replace('/tmp/z/',''), 'train',train,'test',test, 'LEAKS:', out or 'none')
