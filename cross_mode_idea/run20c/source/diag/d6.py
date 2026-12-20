import json,collections as C
S=json.load(open('/home/claude/codi-cross-mode/cross_mode_idea/run20b/source/sheet20.json')); val={e['key']:e['value'] for e in S['entries']}
for O,seeds in (('/tmp/r20b/run20b',('201','202','203')),('/tmp/r20c/run20c',('204','205','206'))):
    I=json.load(open(O+'/items20b.json')); t=C.Counter()
    for s in seeds:
        L=json.load(open(f'{O}/labels/S1_s{s}.json'))['labels']; P={d['id']:d for d in I['pools'][s]}
        for i,l in L.items():
            d=P[i]
            if d['kind']!='applied': continue
            g=d['golds'][0]; lab=l['label']; t['n']+=1
            if lab is None: t['none']+=1; continue
            if abs(lab-g)<=0.015*abs(g): t['right']+=1
            elif abs(lab-10*val[d['fact']])<1e-6: t['=10x factor (worked example)']+=1
            elif abs(lab-val[d['fact']])<1e-6: t['=factor']+=1
            elif abs(lab-d['mult'])<1e-6: t['=amount (no conversion)']+=1
            else: t['other wrong']+=1
            t['closed']+=l.get('closed',True)
    print(O.split('/')[-1],dict(t))
