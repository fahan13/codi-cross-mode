import json,sys,os,collections as C
sys.path.insert(0,'/home/claude/codi-cross-mode/cross_mode_idea/run20b/source')
import analysis_x20 as AX
O='/tmp/r20b/run20b'; I=json.load(open(O+'/items20b.json'))
F=['mme:methadone','mme:fentanyl_patch','mme:codeine','mme:oxycodone','mme:tramadol','calcium:mmol/L>mg/dL']
ev={d['id']:d for d in I['eval']}
def rel(l,d):
    if l is None: return 'none'
    g=d['golds'][0]
    if abs(l-g)<=0.015*abs(g): return 'right'
    for t in d.get('targets',[]):
        if abs(l-t['value'])<=0.015*abs(t['value'] or 1): return 'hit:'+str(t.get('kind',t.get('name','')))
    return 'wrong'
print("== step-1 labels (S1_s*.json), per fact: n, kept, kept right, kept by rel class")
for s in ('201','202','203'):
    S1=json.load(open(f'{O}/labels/S1_s{s}.json')); L=S1['labels']; P={d['id']:d for d in I['pools'][s]}
    for f in F:
        ids=[i for i in L if P[i]['fact']==f]
        if not ids: print(s,f,'no S1 labels (not two-step or not in S1)'); continue
        k=[i for i in ids if L[i]['ok']]
        rc=C.Counter(rel(L[i]['label'],P[i]) for i in k)
        rr=C.Counter(rel(L[i]['label'],P[i]) for i in ids)
        fails=C.Counter(r for i in ids for r in ('r1','r2','r3','r4') if not L[i].get(r,True))
        print(s,f,'n',len(ids),'kept',len(k),'kept:',dict(rc),'| all labels:',dict(rr),'| rule fails',dict(fails))
    print(s,'not_fixed',S1['not_fixed'])
print("== fast answers after TOOL on eval, per fact (classes by analysis_x20.classify)")
for s in ('201','202','203'):
    R=json.load(open(f'{O}/results/TOOL_s{s}.json'))
    for f in F[:2]:
        cl=C.Counter(); vals=C.Counter()
        for x in R['rows']:
            d=ev.get(x['id'])
            if not d or d.get('fact')!=f or d['kind']!='applied' or x.get('mode','FAST')!='FAST': continue
            c=AX.classify(d,x['text'],'FAST'); cl[c['cls']+('/'+str(c.get('target')) if c.get('target') else '')]+=1
        print(s,f,dict(cl))
