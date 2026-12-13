import json,glob,os,re
def ids_in(o):
    if isinstance(o,dict):
        ks=set(k for k in o if isinstance(k,str) and re.match(r'^(aug|gsm|svamp|syn)',k))
        for v in o.values(): ks|=ids_in(v)
        if isinstance(o.get('id'),str): ks.add(o['id'])
        return ks
    if isinstance(o,list):
        s=set()
        for v in o: s|=ids_in(v)
        return s
    return set()
for R in sorted(glob.glob('/tmp/z/run*'), key=lambda p:(len(p),p)):
    lab=set()
    for f in glob.glob(R+'/**/labels/*.json',recursive=True)+glob.glob(R+'/**/replay/*.json',recursive=True):
        lab|=ids_in(json.load(open(f)))
    if not lab: continue
    # eval ids = ids in results 'res' splits other than training-ish
    ev={}
    for f in glob.glob(R+'/**/results/*.json',recursive=True):
        r=json.load(open(f))
        res=r.get('res') or {}
        if isinstance(res,dict):
            for k,v in res.items():
                if isinstance(v,list) and v and isinstance(v[0],dict) and 'id' in v[0]:
                    ev.setdefault(k,set()).update(x['id'] for x in v)
    print(R.split('/')[-1],'label/replay ids',len(lab),{k:(len(v),len(v&lab)) for k,v in ev.items()})
