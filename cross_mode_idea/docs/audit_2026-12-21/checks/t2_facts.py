import json,re,glob,os,collections,random
A='/tmp/aud/run20d_results/'; J=lambda p: json.load(open(p))
exec(open('/tmp/t2/overlap.py').read().split("def skel")[0].split("J=lambda")[1].split("\n",1)[1])
I=J(A+'items20d.json'); ev={d['id']:d for d in I['eval']}
R={os.path.basename(p)[:-5]:J(p) for p in glob.glob(A+'results/*.json')}
S=['211','212','213']
def cls(d,t):
    v=first(t)
    if v is None: return 'none'
    if any(near(v,g) for g in d['golds']): return 'right'
    if any(near(v,x['value'],0.01) for x in d['targets']): return 'hit'
    return 'wrong'
for name in ('confirm','dev'):
    F=I['pick'][name]; F=[f for f in F if f!='mme:hydrocodone']
    C={a:{s:{x['id']:cls(ev[x['id']],x['text']) for x in R[f'{a}_s{s}']['rows'] if ev[x['id']]['kind']=='applied' and ev[x['id']]['fact'] in F} for s in S} for a in ('TOOL','KEY','PLAC')}
    ids={f:[i for i,d in ev.items() if d['kind']=='applied' and d['fact']==f] for f in F}
    sh=lambda a,f,ss=S: sum(C[a][s][i]=='right' for s in ss for i in ids[f])/(len(ids[f])*len(ss))
    print('==',name); 
    for f in F: print(f"  {f:26s} n {len(ids[f])} tuples {len({ev[i]['tkey'] for i in ids[f]})} right TOOL {sh('TOOL',f):.3f} KEY {sh('KEY',f):.3f} PLAC {sh('PLAC',f):.3f} | TOOL per seed {[round(sh('TOOL',f,[s]),2) for s in S]}")
    tot=lambda a: sum(sh(a,f) for f in F)/len(F)
    print('  pooled',{a:round(tot(a),3) for a in C},'per seed TOOL',[round(sum(sh('TOOL',f,[s]) for f in F)/len(F),3) for s in S])
    # item agreement across seeds
    ag=collections.Counter(sum(C['TOOL'][s][i]=='right' for s in S) for f in F for i in ids[f]); print('  TOOL right in k of 3 seeds',dict(ag))
    def boot(facts_too,items=True,B=4000):
        r=random.Random(5); o={'TOOL':[], 'T-P':[], 'T-K':[], 'F':[]}
        cl={f:list(collections.OrderedDict((k,[i for i in ids[f] if ev[i]['tkey']==k]) for k in {ev[i]['tkey'] for i in ids[f]}).values()) for f in F}
        for _ in range(B):
            FF=[r.choice(F) for _ in F] if facts_too else F; ss=[r.choice(S) for _ in S]
            n=0; k=collections.Counter(); fs=[]
            for f in FF:
                its=[i for c in (r.choice(cl[f]) for _ in cl[f]) for i in c]
                n+=len(its)*3; h=rr=0
                for a in C:
                    for s in ss:
                        for i in its:
                            c=C[a][s][i]; k[a]+=c=='right'
                            if a=='TOOL': h+=c=='hit'; rr+=c=='right'
                fs.append(h/(h+rr) if h+rr else 0)
            o['TOOL'].append(k['TOOL']/n); o['T-P'].append((k['TOOL']-k['PLAC'])/n); o['T-K'].append((k['TOOL']-k['KEY'])/n); o['F'].append(1-sum(fs)/len(fs))
        q=lambda v:(lambda z:[round(z[int(.025*B)],3),round(z[int(.975*B)-1],3)])(sorted(v))
        return {a:q(v) for a,v in o.items()}
    print('  95% as filed (seeds+tuples):',boot(False)); print('  95% facts too:              ',boot(True))
    c=collections.Counter(C['TOOL'][s][i] for s in S for f in F for i in ids[f]); print('  TOOL classes',dict(c))
