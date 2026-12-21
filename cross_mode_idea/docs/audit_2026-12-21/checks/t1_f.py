import json,glob
from collections import defaultdict
eq=lambda a,b: a is not None and b is not None and abs(a-b)<1e-6
for r,ss in (('19',(93,94,95)),('18',(90,91,92))):
    S=json.load(open(f'/tmp/t1/xmode{r}_results/data{r}/sets.json')); print('run',r,'fact arm: right% fault% other% (n)  [fast]; think right on probe_u')
    for m in 'FB':
        G={d['id']:d for k in('probe_u','probe_u2') for d in S[m][k]}
        T=defaultdict(lambda:[0,0,0,0]); H=defaultdict(lambda:[0,0])
        for s in ss:
            for a in ('E5','A4'+m,'N'+m,'T'+m,'SPEC'):
                f={'SPEC':'A4'+m}.get(a,a)
                p=f'/tmp/t1/xmode{r}_results/results/{f}_s{s}.json'; d=json.load(open(p))
                if a=='E5': res=d['read'][m]['res']
                elif a=='SPEC':
                    if 'spec_prompt' not in d: continue
                    res=d['spec_prompt']['res']
                else: res=d['res']
                for k in('probe_u','probe_u2'):
                    for x in res[k]:
                        g=G[x['id']]; t=T[(g['conv'],a)]; t[0]+=1; t[1]+=eq(x['fast'],g['gold']); t[2]+=eq(x['fast'],g['sig'])
                        if x.get('think') is not None: h=H[(g['conv'],a)]; h[0]+=1; h[1]+=eq(x['think'],g['gold'])
        for (c,a),t in sorted(T.items()):
            h=H.get((c,a)); print(f"  {c:10} {a:5} {100*t[1]/t[0]:5.1f} {100*t[2]/t[0]:5.1f} {100*(t[0]-t[1]-t[2])/t[0]:5.1f} n{t[0]}", f"think {100*h[1]/h[0]:.1f}" if h else '')
