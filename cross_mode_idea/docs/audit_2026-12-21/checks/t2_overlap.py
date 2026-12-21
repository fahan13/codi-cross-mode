import json,re,glob,os,collections,math
A='/tmp/aud/'
J=lambda p: json.load(open(p))
NUM=re.compile(r"-?\d[\d,]*(?:\.\d+)?")
def first(t):
    t=t[len("The answer is"):] if t.startswith("The answer is") else t
    m=NUM.search(t); 
    return float(m.group(0).replace(',','')) if m else None
def near(x,g,tol=0.015): return x is not None and g is not None and abs(x-g)<=tol*abs(g)
def ok(d,t): return any(near(first(t),g) for g in d['golds'])
def skel(q): return re.sub(r"\d[\d,]*(?:\.\d+)?","#",q)
def nums(q): return tuple(re.findall(r"\d[\d,]*(?:\.\d+)?",q))
def boot(rows,key,B=4000,seed=1):
    import random
    r=random.Random(seed); cl=collections.defaultdict(list)
    for x in rows: cl[key(x)].append(x)
    ks=sorted(cl); out=[]
    for _ in range(B):
        s=[x for k in (r.choice(ks) for _ in ks) for x in cl[k]]
        a=[x['r'] for x in s if x['ov']]; b=[x['r'] for x in s if not x['ov']]
        if a and b: out.append(sum(a)/len(a)-sum(b)/len(b))
    out.sort(); return out[int(.025*len(out))],out[int(.975*len(out))]
def study(name,ev,pools,labs,res,arms,groups):
    """ev eval applied items; pools{seed:[items]}; labs[arm][seed]{id:label}; res[arm][seed]{id:text}"""
    print('=====',name)
    for gname,facts in groups.items():
        E=[d for d in ev if d['fact'] in facts]
        P={s:[d for d in p if d['kind']=='applied'] for s,p in pools.items()}
        allp=[d for p in P.values() for d in p]
        qs={d['q'] for d in allp}; tk={d.get('tkey') for d in allp}
        sn={(d['fact'],skel(d['q']),nums(d['q'])) for d in allp}
        fm={(d['fact'],d['pow'],round(d['mult'],6)) for d in allp}
        print(f"[{gname}] eval {len(E)} | exact text {sum(d['q'] in qs for d in E)} | same tuple {sum(d.get('tkey') in tk for d in E)} | same template+numbers {sum((d['fact'],skel(d['q']),nums(d['q'])) in sn for d in E)}"
              f" | same fact+direction+total amount (=same gold) {sum((d['fact'],d['pow'],round(d['mult'],6)) in fm for d in E)}")
        for arm in arms:
            rows=[]
            for s in res[arm]:
                sp=s if s in P else sorted(P)[0]
                by={d['id']:d for d in P[sp]}
                LS=collections.defaultdict(list); 
                for i,v in labs[arm][sp].items():
                    if i in by and v is not None: LS[by[i]['fact']].append(v)
                am=collections.defaultdict(set)
                for d in P[sp]: am[d['fact']].add((d['pow'],round(d['mult'],6)))
                for d in E:
                    if d['id'] not in res[arm][s]: continue
                    rows.append(dict(id=d['id'],f=d['fact'],sh=d['shape'],r=ok(d,res[arm][s][d['id']]),
                        ov=any(near(v,d['golds'][0],0.001) for v in LS[d['fact']]),
                        am=(d['pow'],round(d['mult'],6)) in am[d['fact']], tk=d.get('tkey') or d['id']))
            for k in ('ov','am'):
                R=[dict(x,ov=x[k]) for x in rows]
                a=[x['r'] for x in R if x['ov']]; b=[x['r'] for x in R if not x['ov']]
                m=lambda v: f"{100*sum(v)/len(v):.1f}% (n={len(v)})" if v else 'none'
                # stratified by fact x shape
                st=collections.defaultdict(lambda:([],[]))
                for x in R: st[(x['f'],x['sh'])][0 if x['ov'] else 1].append(x['r'])
                w=[(min(len(u),len(v)),sum(u)/len(u)-sum(v)/len(v)) for u,v in st.values() if u and v]
                strat=sum(n*d for n,d in w)/sum(n for n,_ in w) if w else float('nan')
                ci=boot(R,lambda x:x['tk']) if a and b else ('','')
                lab='gold in TRAIN LABELS' if k=='ov' else 'same total amount in pool'
                print(f"   {arm:7s} {lab:26s} share {100*len(a)/len(R):.0f}% | right overlap {m(a)} vs not {m(b)} | diff {'' if not(a and b) else round(100*(sum(a)/len(a)-sum(b)/len(b)),1)} CI {[round(100*c,1) for c in ci] if a and b else ''} | within fact x shape {100*strat:.1f}")
# 20d
O=A+'run20d_results/'; I=J(O+'items20d.json')
R={os.path.basename(p)[:-5]:J(p) for p in glob.glob(O+'results/*.json')}
pool=I['pools']['211']; TG={**J(O+'labels/TG_c0.json'),**J(O+'labels/TG_c1.json')}; F0=J(O+'labels/F0.json')
key={d['id']:d['golds'][0] for d in pool if d['kind']=='applied'}
tx=lambda j:{x['id']:x['text'] for x in R[j]['rows'] if x['mode']=='FAST'}
S=['211','212','213']
res={a:{s:tx(f'{a}_s{s}') for s in S} for a in ('TOOL','KEY','PLAC')}
labs=dict(TOOL={s:{i:v['label'] for i,v in TG.items()} for s in S},KEY={s:key for s in S},PLAC={s:{i:first(t) for i,t in F0.items()} for s in S})
ev=[d for d in I['eval'] if d['kind']=='applied']
print('20d counts', collections.Counter(d['kind'] for d in I['eval']))
study('run 20d',ev,{s:pool for s in S},labs,res,('TOOL','KEY'),dict(confirm=set(I['pick']['confirm']),steroids=set(f for f in I['pick']['confirm'] if f.startswith('pred')),dev=set(I['pick']['dev'])))
# 22 v2 and 22b
O=A+'run22v2_results/'; I=J(O+'items22.json'); S=['201','202','203']
R={os.path.basename(p)[:-5]:J(p) for p in glob.glob(O+'results/*.json')}
res={a:{s:{x['id']:x['text'] for x in R[f'{a}_s{s}']['rows']} for s in S} for a in ('TOOL','ORACLE','SCRIPT')}
L={s:J(O+f'labels/L22_s{s}.json') for s in S}
labs=dict(TOOL={s:{i:v['label'] for i,v in L[s].items()} for s in S},ORACLE={s:{d['id']:d['golds'][0] for d in I['pools'][s] if d['kind']=='applied'} for s in S},
          SCRIPT={s:{d['id']:d['script'] for d in I['pools'][s] if d['kind']=='applied'} for s in S})
ev=[d for d in I['eval'] if d['kind']=='applied']; F={d['fact'] for d in ev}
study('run 22v2 all formats',ev,I['pools'],labs,res,('TOOL','ORACLE'),dict(all=F))
study('run 22v2 new formats',[d for d in ev if d['fmt']!='A'],I['pools'],labs,res,('TOOL','ORACLE','SCRIPT'),dict(new=F))
O=A+'run22b_results/'; I=J(O+'items22b.json')
R={os.path.basename(p)[:-5]:J(p) for p in glob.glob(O+'results/*.json')}
res={a:{s:{x['id']:x['text'] for x in R[f'{a}_s{s}']['rows']} for s in S} for a in ('TOOL','ORACLE')}
study('run 22b notes',I['notes'],I['pools'],labs,res,('TOOL','ORACLE'),dict(notes=F))
