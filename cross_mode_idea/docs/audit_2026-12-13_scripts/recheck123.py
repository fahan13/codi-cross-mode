# independent recompute of runs 1-3 main tables from raw rows (no shared code)
import json,glob,os,collections,sys
def same(a,b): return a is not None and b is not None and abs(a-b)<=1e-6*max(1,abs(b))
for run in ('run1','run2','run3'):
    R='/tmp/z/'+run
    ET={d['id']:d for d in json.load(open(R+'/data/eval_t.json'))}
    spec={i for i,d in ET.items() if not(same(d['sig'],10*d['gold']) or same(d['sig'],100*d['gold']))}
    S=json.load(open(glob.glob(R+'/summary_x*.json')[0]))
    T=S.get('table') or {}
    res=collections.defaultdict(dict)
    for f in glob.glob(R+'/results/*.json'):
        r=json.load(open(f))
        if 'res' in r and 'eval_t' in r['res']: res[r['arm']][r.get('seed',0)]=r['res']['eval_t']
    worst=0;n=0;miss=[]
    for arm,seeds in res.items():
        for m in ('wri','lat','dir'):
            per=[]
            for s,rows in seeds.items():
                rr=[x for x in rows if x['id'] in spec]
                per.append(sum(same(x.get(m),ET[x['id']]['sig']) for x in rr)/len(rr))
            mine=sum(per)/len(per)
            ref=T.get(arm,{}).get(m,{}).get('sig') if isinstance(T.get(arm),dict) else None
            if ref is None: miss.append(f'{arm}:{m}'); continue
            n+=1; worst=max(worst,abs(mine-ref))
    print(run,'spec items',len(spec),'arms',len(res),'cells compared',n,'max abs diff',round(worst,6),'not in summary table:',sorted(set(miss))[:12])
