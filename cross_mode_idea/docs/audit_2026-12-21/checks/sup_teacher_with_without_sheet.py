exec(open('/tmp/sup/v.py').read().split("it={x['id']")[0])
I=L('run20b_results/items20b.json'); c=C.defaultdict(lambda:[0,0])
for s in ('201','202','203'):
    P={x['id']:x for x in I['pools'][s] if x['kind']=='applied'}
    l=L(f'run20b_results/labels/L0_s{s}.json')
    for i,x in P.items():
        if i in l:
            v=l[i].get('label'); c[x['fact']][1]+=1; c[x['fact']][0]+= v is not None and any(abs(v-g)<=.015*abs(g) for g in x['golds'])
print('thinking WITHOUT sheet, untouched, right on pool',{k:f'{a}/{b}={a/b:.2f}' for k,(a,b) in c.items()})
J=L('run20d_results/items20d.json'); P={x['id']:x for x in J['pools']['211'] if x['kind']=='applied'}
c=C.defaultdict(lambda:[0,0])
for f in ('TG_c0','TG_c1'):
    for i,r in L(f'run20d_results/labels/{f}.json').items():
        if i in P:
            v=r.get('label'); c[P[i]['fact']][1]+=1; c[P[i]['fact']][0]+= v is not None and any(abs(v-g)<=.015*abs(g) for g in P[i]['golds'])
print('teacher WITH sheet (20d)',{k:f'{a}/{b}' for k,(a,b) in c.items()})
