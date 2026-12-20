import json,sys,collections as C
sys.path.insert(0,'/home/claude/codi-cross-mode/cross_mode_idea/run20b/source')
import analysis_x20 as AX
O='/tmp/r20b/run20b'; I=json.load(open(O+'/items20b.json')); S=json.load(open('sheet20.json')); val={e['key']:e['value'] for e in S['entries']}
ev={d['id']:d for d in I['eval']}
tot=C.Counter()
for s in ('201','202','203'):
    L=json.load(open(f'{O}/labels/S1_s{s}.json'))['labels']; L0=json.load(open(f'{O}/labels/L0_s{s}.json')); P={d['id']:d for d in I['pools'][s]}
    for src,LL in (('S1',L),('L0',L0)):
        for i,l in LL.items():
            d=P[i]
            if d['kind']!='applied': continue
            g=d['golds'][0]; right=l['label'] is not None and abs(l['label']-g)<=0.015*abs(g)
            if l['ok'] and l['label'] is not None and abs(l['label']-val[d['fact']])<1e-9 and abs(g-val[d['fact']])>1e-6: tot[src+' kept label = the factor itself']+=1
            if l['ok']: tot[src+' kept']+=1; tot[src+' kept right']+=right
            if right: tot[src+' right labels']+=1; tot[src+' right labels failing r3']+= (not l.get('r3',True))
print(dict(tot))
# sample r3 failures on right labels
L=json.load(open(f'{O}/labels/S1_s203.json'))['labels']; P={d['id']:d for d in I['pools']['203']}
n=0
for i,l in L.items():
    d=P[i]; g=d['golds'][0]
    if d['kind']=='applied' and l['label'] is not None and abs(l['label']-g)<=0.015*abs(g) and not l.get('r3',True):
        print('----',d['fact'],'gold',g,'label',l['label']); print('TRACE END:',l['trace'][-300:].replace('\n',' | ')); print('TEXT:',l['text'][:250].replace('\n',' | ')); n+=1
        if n>=3: break
print("== TOOL fast right share per fact, pooled seeds (post hoc)")
r=C.Counter(); n=C.Counter()
for s in ('201','202','203'):
    for x in json.load(open(f'{O}/results/TOOL_s{s}.json'))['rows']:
        d=ev.get(x['id'])
        if d and d['kind']=='applied' and x.get('mode','FAST')=='FAST' and d['fact'].startswith('mme') or (d and d.get('fact','') and d['fact'].startswith('calcium') and d['kind']=='applied'):
            n[d['fact']]+=1; r[d['fact']]+=AX.classify(d,x['text'],'FAST')['cls']=='right'
for f in sorted(n): print(f, 'factor',val[f],'right',round(r[f]/n[f],2),n[f])
