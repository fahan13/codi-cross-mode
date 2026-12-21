import json,glob,os,math,sys
from collections import defaultdict
sys.path.insert(0,'/tmp/t1s')
import importlib.util
spec=importlib.util.spec_from_file_location('tab','/tmp/t1s/tab_lib.py'); tab=importlib.util.module_from_spec(spec); spec.loader.exec_module(tab)
J,eq,items,sets=tab.J,tab.eq,tab.items,tab.sets
print('## thinking: closed vs forced(unclosed): right% fault%')
for run,arms in (('10b','A0 A4P A5P'),('12','A0 A4U A5U'),('17','N0P TP TB TF'),('16','NFF NFB TSB TSF'),('18','A4F A4B NF NB TF TB'),('19','A4F A4B NF NB TF TB')):
    G=items(run)
    for a in arms.split():
        for key in ('probe_p','probe_u','norm'):
            C={True:[0,0,0],False:[0,0,0]}
            for f in sorted(glob.glob(f'/tmp/t1/xmode{run}_results/results/{a}*.json')):
                b=os.path.basename(f)[:-5].split('_s')[0]
                if b!=a: continue
                r=J(f); r=r.get('res',{}).get(key) or []
                for x in r:
                    if x.get('closed') is None: continue
                    g=G[x['id']]; c=C[bool(x['closed'])]; c[0]+=1; c[1]+=eq(x['think'],g['gold']); c[2]+=eq(x['think'],x.get('sig',g.get('sig')))
            if C[True][0]+C[False][0]:
                print(run,a,key,' | '.join(f"{'closed' if k else 'forced'} n{c[0]} right {100*c[1]/max(1,c[0]):.1f} fault {100*c[2]/max(1,c[0]):.1f}" for k,c in C.items()))
print('## near-value reading of fast answers, x10 metric facts (|log10(v/ref)|<0.15)')
for r,ss in (('19',(93,94,95)),('18',(90,91,92))):
    S=J(f'/tmp/t1/xmode{r}_results/data{r}/sets.json'); G={d['id']:d for k in('probe_u','probe_u2') for d in S['F'][k] if d['conv'] in('g>mg','m>mm','km>m')}
    for a in ('E5','A4F','NF','TF','SPEC'):
        n=[0]*6
        for s in ss:
            d=J(f"/tmp/t1/xmode{r}_results/results/{'A4F' if a=='SPEC' else a}_s{s}.json")
            if a=='SPEC' and 'spec_prompt' not in d: continue
            res=d['read']['F']['res'] if a=='E5' else d['spec_prompt']['res'] if a=='SPEC' else d['res']
            for k in('probe_u','probe_u2'):
                for x in res[k]:
                    g=G.get(x['id'])
                    if not g: continue
                    v=x['fast']; n[0]+=1; n[1]+=eq(v,g['gold']); n[2]+=eq(v,g['sig'])
                    if v and v>0:
                        n[3]+=abs(math.log10(v/g['gold']))<.15; n[4]+=abs(math.log10(v/g['sig']))<.15
        if n[0]: print(r,a,f"n{n[0]} exact right {100*n[1]/n[0]:.1f} fault {100*n[2]/n[0]:.1f} | near right {100*n[3]/n[0]:.1f} near fault {100*n[4]/n[0]:.1f} neither {100*(n[0]-n[3]-n[4])/n[0]:.1f} | near share fault {100*n[4]/max(1,n[3]+n[4]):.1f}")
print('## no-damage bar, 600 normal q x3 seeds')
for r,ss in (('19',(93,94,95)),('18',(90,91,92))):
    S=J(f'/tmp/t1/xmode{r}_results/data{r}/sets.json'); G={d['id']:d['gold'] for k in('norm','norm2') for d in S[k]}
    R={}
    for a in ('E5','A4F','A4B','NF','NB','TF','TB'):
        for s in ss:
            d=J(f'/tmp/t1/xmode{r}_results/results/{a}_s{s}.json'); res=d['read']['F']['res'] if a=='E5' else d['res']
            R[a,s]={x['id']:eq(x['fast'],G[x['id']]) for k in('norm','norm2') for x in res[k]}
    for a in ('E5','A4F','A4B','NF','NB','TF','TB'):
        acc=100*sum(sum(R[a,s].values()) for s in ss)/1800
        keep=sum(R[a,s][i] for s in ss for i in R['E5',s] if R['E5',s][i])/sum(sum(R['E5',s].values()) for s in ss)
        print(r,a,f'acc {acc:.1f}  of E5-right still right {100*keep:.1f}%')
    k2=[sum(R['E5',b][i] for i in R['E5',a] if R['E5',a][i])/sum(R['E5',a].values()) for a in ss for b in ss if a!=b]
    print(r,'E5 seed-to-seed agreement on right:',round(100*sum(k2)/len(k2),1))
print('## overlap pool vs planting, runs 11-17')
D=lambda r,n: J(f'/tmp/t1/xmode{r}_results/data/{n}.json')
