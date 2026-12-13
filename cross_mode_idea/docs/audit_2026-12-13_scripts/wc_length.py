import json,glob,numpy as np
o=json.load(open('/tmp/z/run10b/replay/REP1.json'))+json.load(open('/tmp/z/run10b/replay/REP2.json'))
k=[x for x in o if x.get('n_tok',0)>0 and x['n_tok']<1024]
c=np.array([len(x['trace']) for x in k]); t=np.array([x['n_tok'] for x in k])
A=np.vstack([c,np.ones_like(c)]).T; (b,a),_,_,_=np.linalg.lstsq(A,t,rcond=None); sd=np.std(t-A@[b,a])
lim=(1024-a)/b; print('tokens = %.3f x chars + %.0f (sd %.0f); trace limit about %d chars'%(b,a,sd,lim))
for f in sorted(glob.glob('/tmp/z/run10b/labels/*.json')):
    L=list(json.load(open(f)).values())
    used=[v for v in L if (v['label'] if (v['flag'] and v['label'] is not None) else v['think']) is not None and (v.get('final_trace') or '').strip()]
    cu=np.array([len(v['final_trace']) for v in used])
    print(f.split('/')[-1],'WC examples',len(used),'over 1,024 tokens: %d (%.0f%%), range %d-%d at +-2 sd'%((cu>lim).sum(),100*(cu>lim).mean(),(cu>lim+2*sd/b).sum(),(cu>lim-2*sd/b).sum()))
