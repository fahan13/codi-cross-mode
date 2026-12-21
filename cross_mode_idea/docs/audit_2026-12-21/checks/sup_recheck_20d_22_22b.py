import json,re,random,collections as C
A='/tmp/aud/'
def L(p): return json.load(open(A+p))
num=re.compile(r'-?\d[\d,]*\.?\d*')
def val(t):
    t=(t or '').replace('*','').replace('$','')
    m=re.search(r'answer is\s*(-?\d[\d,]*\.?\d*|\.\d+)',t)
    if not m: return None
    s=m.group(1).replace(',','').rstrip('.')
    try: return float(s)
    except: return None
def ok(it,t):
    v=val(t)
    if v is None: return None
    d=len(str(v).split('.')[1]) if '.' in str(v) and not str(v).endswith('.0') else 0
    return any(abs(v-g)<=.015*abs(g) or (d>=1 and abs(g)>=10**-d and abs(v-g)<=.5*10**-d) for g in it['golds'])
R=random.Random(1)
def boot(cl, f, B=2000):
    ks=list(cl); o=[]
    for _ in range(B):
        s=[cl[R.choice(ks)] for _ in ks]; o.append(f(s))
    o.sort(); return round(o[int(.025*B)],3),round(o[int(.975*B)],3)
it={x['id']:x for x in L('run20d_results/items20d.json')['eval']}
pick=L('run20d_results/items20d.json')['pick']; conf=pick['confirm']
print('eval kinds',C.Counter(x['kind'] for x in it.values()))
res={}
for a in ['U','PLAC','KEY','TOOL']:
    for s in (['']if a=='U' else ['_s211','_s212','_s213']):
        d=L(f'run20d_results/results/{a}{s}.json'); print(a+s, C.Counter(r['mode'] for r in d['rows']), len(d['rows'])) if s in('','_s211') else 0
        for r in d['rows']:
            if r['id'] in it and it[r['id']]['kind']!='gsm' and r['mode']=='FAST': res.setdefault((a,r['id']),[]).append(ok(it[r['id']],r['text']) is True)
for a in ['U','PLAC','KEY','TOOL']:
    ap=[i for i in it if it[i]['fact'] in conf and it[i]['kind']=='applied']; ba=[i for i in it if it[i]['fact'] in conf and it[i]['kind']=='bare']
    f=lambda S:(sum(sum(res[a,i]) for i in S),sum(len(res[a,i]) for i in S))
    print(a,'applied',f(ap),'bare',f(ba),'by shape',{sh:round(f([i for i in ap if it[i]['shape']==sh])[0]/f([i for i in ap if it[i]['shape']==sh])[1],2) for sh in sorted({it[i]['shape'] for i in ap})})
fact={}
for f in conf:
    ids=[i for i in it if it[i]['fact']==f and it[i]['kind']=='applied']
    m=lambda a:sum(sum(res[a,i])/len(res[a,i]) for i in ids)/len(ids)
    fact[f]=(m('TOOL'),m('KEY'),m('PLAC'))
print(fact)
print('fact-resampled TOOL',boot(fact,lambda s:sum(x[0] for x in s)/len(s)),'TOOL-KEY',boot(fact,lambda s:sum(x[0]-x[1] for x in s)/len(s)))
# run22 gold-in-pool
J=L('run22v2_results/items22.json'); ev={x['id']:x for x in J['eval'] if x.get('kind')=='applied'}
tab=C.defaultdict(lambda:[0,0]); cl={True:C.defaultdict(list),False:C.defaultdict(list)}
for s in ['201','202','203']:
    pool=C.defaultdict(set)
    for x in J['pools'][s]:
        if x.get('kind')=='applied': pool[x['fact']]|={round(g,4) for g in x['golds']}
    r={a:{q['id']:q['text'] for q in L(f'run22v2_results/results/{a}_s{s}.json')['rows'] if q['mode']=='FAST'} for a in ['TOOL','SCRIPT','PLAC','ORACLE']}
    for i,x in ev.items():
        if x['fmt']=='A': continue
        ins=any(round(g,4) in pool[x['fact']] for g in x['golds'])
        o={a:ok(x,r[a][i]) is True for a in r}
        for a in r: tab[a,ins][0]+=o[a]; tab[a,ins][1]+=1
        cl[ins][i].append(o['TOOL']-o['SCRIPT'])
for k in sorted(tab): print('run22',k,tab[k],round(tab[k][0]/tab[k][1],3))
for k in cl: print('run22 TOOL-SCRIPT, gold in pool',k,round(sum(map(sum,cl[k].values()))/sum(map(len,cl[k].values())),3),boot(cl[k],lambda s:sum(map(sum,s))/sum(map(len,s))))
# 22b per drug
I=L('run22b_results/items22b.json'); print(I.keys())
notes={}
for k,v in I.items():
    if isinstance(v,list):
        for x in v:
            if isinstance(x,dict) and 'golds' in x: notes[x['id']]=(k,x)
def perdrug(files):
    c=C.defaultdict(lambda:[0,0])
    for f in files:
        for r in L('run22b_results/results/'+f+'.json')['rows']:
            if r['id'] in notes and notes[r['id']][0].startswith('note'):
                x=notes[r['id']][1]; c[x['fact']][0]+=ok(x,r['text']) is True; c[x['fact']][1]+=1
    return {k:f'{v[0]}/{v[1]}' for k,v in c.items()}
print('notes TOOL',perdrug([f'TOOL_s{s}' for s in (201,202,203)])); print('PLAC',perdrug([f'PLAC_s{s}' for s in (201,202,203)])); print('ORACLE',perdrug([f'ORACLE_s{s}' for s in (201,202,203)]))
