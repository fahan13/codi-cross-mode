import json,re,glob,os,collections,random
src=open('/tmp/t2/overlap.py').read().split("def study")[0]; exec(src)
S=['201','202','203']
def load(o,items): 
    return J(A+o+items),{os.path.basename(p)[:-5]:J(p) for p in glob.glob(A+o+'results/*.json')}
I22,R22=load('run22v2_results/','items22.json'); I2b,R2b=load('run22b_results/','items22b.json')
L={s:J(A+f'run22v2_results/labels/L22_s{s}.json') for s in S}
def goldset(s,arm):
    g=collections.defaultdict(list)
    for d in I22['pools'][s]:
        if d['kind']!='applied': continue
        v=L[s][d['id']]['label'] if arm=='TOOL' else d['golds'][0] if arm=='ORACLE' else d['script'] if arm=='SCRIPT' else first(L[s][d['id']]['fast_text'])
        if v is not None: g[d['fact']].append(v)
    return g
print('--- within-item test: same question, gold in this seed\'s training labels vs not (items where seeds differ)')
for nm,ev,R in (('22v2 new',[d for d in I22['eval'] if d['kind']=='applied' and d['fmt']!='A'],R22),('22v2 all4',[d for d in I22['eval'] if d['kind']=='applied'],R22),('22b retrain, new',[d for d in I2b['eval'] if d['kind']=='applied' and d['fmt']!='A'],R2b),('22b notes',I2b['notes'],R2b)):
    for arm in ('TOOL','ORACLE'):
        G={s:goldset(s,arm) for s in S}; T={s:{x['id']:x['text'] for x in R[f'{arm}_s{s}']['rows']} for s in S}
        D=[]; un=[]; 
        for d in ev:
            o=[any(near(v,d['golds'][0],.001) for v in G[s][d['fact']]) for s in S]; r=[ok(d,T[s][d['id']]) for s in S]
            if any(o) and not all(o):
                a=[x for x,y in zip(r,o) if y]; b=[x for x,y in zip(r,o) if not y]; D.append(sum(a)/len(a)-sum(b)/len(b))
        rn=random.Random(3); bs=sorted(sum(rn.choice(D) for _ in D)/len(D) for _ in range(4000))
        print(f"{nm:18s} {arm:7s} items {len(D)} diff {100*sum(D)/len(D):+.1f} pts CI [{100*bs[100]:.1f}, {100*bs[3899]:.1f}]")
print('--- run 22v2 verdict numbers on item-seed pairs whose gold is NOT in REVERT\'s labels of that seed')
ev=[d for d in I22['eval'] if d['kind']=='applied' and d['fmt']!='A']
for flag in (True,False):
    out={}
    for arm in ('TOOL','SCRIPT','PLAC','ORACLE'):
        v=[]
        for s in S:
            G=goldset(s,'ORACLE'); T={x['id']:x['text'] for x in R22[f'{arm}_s{s}']['rows']}
            v+=[ok(d,T[d['id']]) for d in ev if any(near(x,d['golds'][0],.001) for x in G[d['fact']])==flag]
        out[arm]=round(sum(v)/len(v),3)
    print('gold in pool' if flag else 'gold NOT in pool',len(v),out)
print('--- run 22 / 22b intervals: tuples only vs drugs resampled (+seeds)')
def ci(ev,R,a,b,mode,B=4000):
    r=random.Random(7); C={x:{s:{q['id']:q['text'] for q in R[f'{x}_s{s}' if f'{x}_s{s}' in R else x]['rows']} for s in S} for x in (a,b)}
    K={x:{s:{d['id']:ok(d,C[x][s][d['id']]) for d in ev} for s in S} for x in (a,b)}
    cl=collections.defaultdict(list); 
    for d in ev: cl[d['fact'] if mode=='drug' else d['tkey']].append(d['id'])
    ks=sorted(cl); f=lambda ids,ss: sum(K[a][s][i]-K[b][s][i] for s in ss for i in ids)/(len(ids)*len(ss))
    o=[]
    for _ in range(B):
        ids=[i for k in (r.choice(ks) for _ in ks) for i in cl[k]]; ss=[r.choice(S) for _ in S] if mode=='drug' else S
        o.append(f(ids,ss))
    o.sort(); return round(f([d['id'] for d in ev],S),3),[round(o[100],3),round(o[3899],3)]
for a,b in (('TOOL','SCRIPT'),('TOOL','PLAC')):
    print('22v2 new',a,b,'tuple',ci(ev,R22,a,b,'t'),'drug+seed',ci(ev,R22,a,b,'drug'))
for a,b in (('TOOL','PLAC'),('TOOL','UFS')):
    print('22b notes',a,b,'note',ci(I2b['notes'],R2b,a,b,'t'),'drug+seed',ci(I2b['notes'],R2b,a,b,'drug'))
print('per drug right on new formats TOOL/SCRIPT:')
for f in sorted({d['fact'] for d in ev}):
    g=lambda a:sum(ok(d,{x['id']:x['text'] for x in R22[f'{a}_s{s}']['rows']}[d['id']]) for s in S for d in ev if d['fact']==f)/(3*sum(d['fact']==f for d in ev))
    print('  ',f,round(g('TOOL'),2),round(g('SCRIPT'),2))
print('--- 22b thinking reads: closed vs right')
for j in ('UT','UTS'):
    for st,ids in (('notes',{d['id']:d for d in I2b['notes']}),('eval22',{d['id']:d for d in I2b['eval'] if d['kind']=='applied'})):
        t=collections.Counter()
        for x in R2b[j]['rows']:
            if x['id'] in ids:
                nn=re.findall(r'answer\s+is[:\s\*\$]*(-?\d[\d,]*(?:\.\d+)?)',x['text'],re.I); v=float(nn[-1].replace(',','')) if nn else None
                if v is None:
                    q=re.findall(r'boxed\{\s*(-?\d[\d,]*(?:\.\d+)?)',x['text']) or re.findall(r'-?\d[\d,]*(?:\.\d+)?',x['text']); v=float(q[-1].replace(',','')) if q else None
                t[(bool(x['closed']),any(near(v,g) for g in ids[x['id']]['golds']))]+=1
        print(j,st,{f"closed={k[0]} right={k[1]}":v for k,v in sorted(t.items())})
