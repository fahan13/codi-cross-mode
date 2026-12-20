import json,sys
sys.path.insert(0,'/home/claude/codi-cross-mode/cross_mode_idea/run20b/source')
import analysis_x20 as AX
O='/tmp/r20b/run20b'; I=json.load(open(O+'/items20b.json')); ev={d['id']:d for d in I['eval']}
for f in ('mme:methadone','mme:fentanyl_patch','mme:oxycodone'):
  for s in ('201',):
    R=json.load(open(f'{O}/results/TOOL_s{s}.json')); n=0
    for x in R['rows']:
        d=ev.get(x['id'])
        if d and d.get('fact')==f and d['kind']=='applied' and x.get('mode','FAST')=='FAST':
            p=AX.parse(x['text'],'FAST'); print(f,s,'gold',d['golds'][0],'mult',d.get('mult'),'fast',p[0] if p else None,'|',d['q'][:110]); n+=1
            if n>=6: break
# labels used for methadone training s201: show some kept labels + question
S1=json.load(open(f'{O}/labels/S1_s201.json'))['labels']; P={d['id']:d for d in I['pools']['201']}
k=[i for i in S1 if P[i]['fact']=='mme:methadone' and S1[i]['ok']][:4]
for i in k: print('LABEL',S1[i]['label'],'gold',P[i]['golds'][0],'|',P[i]['q'][:110])
k=[i for i in S1 if P[i]['fact']=='mme:fentanyl_patch' and S1[i]['ok']][:3]
for i in k: print('LABEL',S1[i]['label'],'gold',P[i]['golds'][0],'|',P[i]['q'][:130])
