import json,sys,collections as C
sys.path.insert(0,'/home/claude/codi-cross-mode/cross_mode_idea/run20b/source')
import analysis_x20 as AX
O='/tmp/r20b/run20b'; I=json.load(open(O+'/items20b.json')); ev={d['id']:d for d in I['eval']}
R=json.load(open(f'{O}/results/U.json'))['rows']; r=C.Counter(); n=C.Counter(); cl=C.defaultdict(C.Counter)
for x in R:
    d=ev.get(x['id'])
    if d and d['kind']=='applied' and x.get('mode','FAST')=='FAST':
        c=AX.classify(d,x['text'],'FAST')['cls']; n[d['fact']]+=1; r[d['fact']]+=c=='right'; cl[d['fact']][c]+=1
for f in sorted(n): print(f'{f:28s} U fast right {r[f]/n[f]:.2f} n {n[f]} {dict(cl[f])}')
