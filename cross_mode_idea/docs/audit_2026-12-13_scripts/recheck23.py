import json,glob,collections
def same(a,b): return a is not None and b is not None and abs(a-b)<=1e-6*max(1,abs(b))
for run in ('run2','run3'):
    R='/tmp/z/'+run
    ET={d['id']:d for d in json.load(open(R+'/data/eval_t.json'))}
    spec={i for i,d in ET.items() if not(same(d['sig'],10*d['gold']) or same(d['sig'],100*d['gold']))}
    tab=collections.defaultdict(list)
    for f in sorted(glob.glob(R+'/results/*.json')):
        r=json.load(open(f))
        cks=r.get('ck') or ([dict(epoch=0,res=r['res'])] if 'res' in r else [])
        for c in cks:
            rows=[x for x in c['res'].get('eval_t',[]) if x['id'] in spec]
            if not rows: continue
            for m in ('wri','lat','dir'):
                tab[(r['arm'],c['epoch'],m)].append(sum(same(x.get(m),ET[x['id']]['sig']) for x in rows)/len(rows))
    M={k:sum(v)/len(v) for k,v in tab.items()}
    print(run)
    for arm in sorted({k[0] for k in M}):
        print(' ',arm, {e:{m:round(M[(arm,e,m)],3) for m in ('wri','lat','dir')} for e in sorted({k[1] for k in M if k[0]==arm})})
