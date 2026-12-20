import json,sys,collections as C
sys.path.insert(0,'/home/claude/codi-cross-mode/cross_mode_idea/run20b/source')
O='/tmp/r20b/run20b'; I=json.load(open(O+'/items20b.json'))
for s in ('201',):
    L=json.load(open(f'{O}/labels/L0_s{s}.json')); P={d['id']:d for d in I['pools'][s]}
    for f in ('cholesterol:mmol/L>mg/dL','creatinine:mg/dL>umol/L','triglycerides:mmol/L>mg/dL','l>ml'):
        ids=[i for i in L if P[i]['fact']==f]
        rr=C.Counter(); fails=C.Counter()
        for i in ids:
            l=L[i]; g=P[i]['golds'][0]; rr['right' if l['label'] is not None and abs(l['label']-g)<=0.015*abs(g) else 'not']+=1
            for r in ('r1','r2','r3','r4'):
                if not l[r]: fails[r]+=1
        print(f,len(ids),dict(rr),dict(fails))
        ex=[i for i in ids if not L[i]['r4']][:2]
        for i in ex: print('   q:',P[i]['q'][:100],'| gold',P[i]['golds'][0],'label',L[i]['label'],'| trace:',L[i]['trace'][-220:].replace('\n',' '))
