exec(open('/tmp/t2/more.py').read().split("print('--- within-item")[0])
ev=[d for d in I22['eval'] if d['kind']=='applied' and d['fmt']!='A']
T={a:{s:{x['id']:x['text'] for x in R22[f'{a}_s{s}']['rows']} for s in S} for a in ('TOOL','SCRIPT','PLAC')}
for flag in (True,False):
    for b in ('SCRIPT','PLAC'):
        cl=collections.defaultdict(list)
        for s in S:
            G=goldset(s,'ORACLE')
            for d in ev:
                if any(near(x,d['golds'][0],.001) for x in G[d['fact']])==flag: cl[d['tkey']].append(ok(d,T['TOOL'][s][d['id']])-ok(d,T[b][s][d['id']]))
        r=random.Random(9); ks=sorted(cl); m=lambda v:sum(v)/len(v)
        o=sorted(m([x for k in (r.choice(ks) for _ in ks) for x in cl[k]]) for _ in range(4000))
        v=[x for k in ks for x in cl[k]]; print('gold in pool' if flag else 'gold NOT in pool','REVERT -',b,round(m(v),3),[round(o[100],3),round(o[3899],3)],'pairs',len(v))
O=A+'run20d_results/'; I=J(O+'items20d.json'); e={d['id']:d for d in I['eval']}; by={d['id']:d for d in I['pools']['211']}
TG={**J(O+'labels/TG_c0.json'),**J(O+'labels/TG_c1.json')}; lab=collections.defaultdict(set)
for i,v in TG.items():
    if by[i]['kind']=='applied' and v['label'] is not None: lab[by[i]['fact']].add(round(v['label'],4))
for nm in ('confirm','dev'):
    n=w=0; base=0
    F=I['pick'][nm]
    for s in ('211','212','213'):
        for x in J(O+f'results/TOOL_s{s}.json')['rows']:
            d=e[x['id']]
            if d['kind']=='applied' and d['fact'] in F and not ok(d,x['text']):
                v=round(first(x['text']),4); n+=1; w+=v in lab[d['fact']]; oth=[f for f in F if f!=d['fact'] and f.split(':')[0]==d['fact'].split(':')[0]]
                base+=(sum(v in lab[f] for f in oth)/len(oth)) if oth else 0
    print(nm,'wrong answers = a training label of the same fact',w,'/',n,'| of a sibling fact (chance)',round(base,1))
