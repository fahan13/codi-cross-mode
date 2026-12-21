import json,re,glob,os,collections,random
exec(open('/tmp/t2/overlap.py').read().split("def study")[0])
O=A+'run20d_results/'; I=J(O+'items20d.json'); ev={d['id']:d for d in I['eval']}
R={os.path.basename(p)[:-5]:J(p) for p in glob.glob(O+'results/*.json')}
S=['211','212','213']; TG={**J(O+'labels/TG_c0.json'),**J(O+'labels/TG_c1.json')}; by={d['id']:d for d in I['pools']['211']}
print('pools identical across seeds:',all([d['id'] for d in I['pools'][s]]==[d['id'] for d in I['pools']['211']] for s in S))
print('TG closed:',collections.Counter((by[i]['kind'],v['closed'],) for i,v in TG.items()))
c=collections.Counter()
for i,v in TG.items():
    d=by[i]
    if d['kind']=='applied' and d['fact'] in I['pick']['fast_faulty']: c[(v['closed'],any(near(v['label'],g) for g in d['golds']))]+=1
print('faulty-fact labels closed,right:',dict(c))
print('GSM8K TOOL labels right vs dataset answer:',sum(v['label'] is not None and abs(v['label']-by[i]['gold'])<1e-6 for i,v in TG.items() if by[i]['kind']=='gsm'),'of',sum(by[i]['kind']=='gsm' for i in TG))
print('--- unreported read: FAST answers on the BARE questions (the fact itself), confirm / dev')
for nm in ('confirm','dev'):
    F=I['pick'][nm]; b=[d for d in I['eval'] if d['kind']=='bare' and d['fact'] in F]
    for a in ('U','PLAC','TOOL','KEY'):
        js=[a] if a=='U' else [f'{a}_s{s}' for s in S]; v=[]
        for j in js:
            t={x['id']:x['text'] for x in R[j]['rows'] if x['mode']=='FAST'}; v+=[ok(d,t[d['id']]) for d in b]
        print(nm,a,f'{sum(v)}/{len(v)}')
    if nm=='confirm':
        for d in b: print('   ',d['q'][:75],d['golds'][0],[first({x['id']:x['text'] for x in R[f'TOOL_s{s}']['rows']}[d['id']]) for s in S])
print('--- wrong REVERT answers that equal a training label of the same fact')
lab=collections.defaultdict(list)
for i,v in TG.items():
    if by[i]['kind']=='applied' and v['label'] is not None: lab[by[i]['fact']].append(v['label'])
for nm in ('confirm','dev'):
    w=n=0; 
    for s in S:
        for x in R[f'TOOL_s{s}']['rows']:
            d=ev[x['id']]
            if d['kind']=='applied' and d['fact'] in I['pick'][nm] and not ok(d,x['text']):
                n+=1; w+=any(near(first(x['text']),v,1e-6) for v in lab[d['fact']])
    print(nm,f'{w}/{n}')
print('--- by shape, confirm: TOOL / KEY right');
for sh in ('S0','S1','S2'):
    for a in ('TOOL','KEY'):
        v=[ok(ev[x['id']],x['text']) for s in S for x in R[f'{a}_s{s}']['rows'] if ev[x['id']]['kind']=='applied' and ev[x['id']]['fact'] in I['pick']['confirm'] and ev[x['id']]['shape']==sh]; print(sh,a,round(sum(v)/len(v),3),end=' | ')
print()
print('--- sheet in prompt: fault "hits" that are a number quoted inside an unfinished explanation')
for run,items in (('run20b_results','items20b.json'),('run20d_results','items20d.json')):
    I_=J(A+run+'/'+items); e={d['id']:d for d in I_['eval']}; U=J(A+run+'/results/U.json'); F=I_['pick'].get('confirm') or I_['pick']['fast_faulty']
    n=h=q=0; exs=[]
    for x in U['rows']:
        d=e[x['id']]
        if x['mode']!='SP' or d['kind']!='applied' or d['fact'] not in F: continue
        n+=1; v=first(x['text'])
        if v is None or any(near(v,g) for g in d['golds']): continue
        if any(near(v,t['value'],.01) for t in d['targets']):
            h+=1
            direct=re.match(r'\s*(?:is\s*)?[:\*\$\s]*-?\d',x['text'][len('The answer is'):]) is not None
            if not direct: q+=1; exs.append(x['text'])
    print(run,'SP items',n,'hits',h,'of which not a direct number answer',q,exs[:2])
g=[d for d in I['eval'] if d['kind']=='gsm']
for a in ('U','PLAC_s211','TOOL_s211','KEY_s211'):
    t={x['id']:x['text'] for x in R[a]['rows'] if x['mode']=='FAST'}; print('GSM8K',a,sum((first(t[d['id']]) is not None and abs(first(t[d['id']])-d['gold'])<1e-6) for d in g),'/500',end='; ')
print()
