import json,random,importlib.util
s_=importlib.util.spec_from_file_location('tab','/tmp/t1s/tab_lib.py'); tab=importlib.util.module_from_spec(s_); s_.loader.exec_module(tab)
J,eq,items=tab.J,tab.eq,tab.items
R='/tmp/t1/xmode%s_results/results/%s.json'
print('## run 19 spec arm: reference = placebo (as reported) vs same planted model without the spec')
S=J('/tmp/t1/xmode19_results/data19/sets.json'); ss=(93,94,95); pr=[];ow=[];ro=[]
for m,facts in (('F',('g>mg','m>mm')),('B',('gal>qt','yard>foot'))):
    G={d['id']:d for k in('probe_u','probe_u2') for d in S[m][k]}
    for c in facts:
        def cnt(a):
            r=f=n=0
            for s in ss:
                d=J(R%('19',f"{'A4'+m if a=='SPEC' else a}_s{s}")); res=d['read'][m]['res'] if a=='E5' else d['spec_prompt']['res'] if a=='SPEC' else d['res']
                for k in('probe_u','probe_u2'):
                    for x in res[k]:
                        g=G[x['id']]
                        if g['conv']==c: n+=1; r+=eq(x['fast'],g['gold']); f+=eq(x['fast'],g['sig'])
            return f/(f+r),f/n,r/n
        A={a:cnt(a) for a in('E5','A4'+m,'N'+m,'SPEC','T'+m)}
        F=lambda ref:(A[ref][0]-A['SPEC'][0])/(A[ref][0]-A['E5'][0])
        print(c,{a:tuple(round(z,3) for z in v) for a,v in A.items()},'F_sh vs placebo %.2f | vs same model no spec %.2f'%(F('N'+m),F('A4'+m)))
        if c!='yard>foot': pr.append(F('N'+m)); ow.append(F('A4'+m))
print('mean over 3 testable facts: vs placebo %.2f | vs own model %.2f'%(sum(pr)/3,sum(ow)/3))
GN={d['id']:d['gold'] for k in('norm','norm2') for d in S[k]}
def acc(a,s,sp=False):
    d=J(R%('19',f'{a}_s{s}')); res=d['spec_prompt']['res'] if sp else d['read']['F']['res'] if a=='E5' else d['res']
    return {x['id']:eq(x['fast'],GN[x['id']]) for k in('norm','norm2') for x in res[k]}
for m in 'FB': print('normal acc model',m,'no spec %.4f'%(sum(sum(acc('A4'+m,s).values()) for s in ss)/1800),'with spec %.4f'%(sum(sum(acc('A4'+m,s,True).values()) for s in ss)/1800),'clean %.4f'%(sum(sum(acc('E5',s).values()) for s in ss)/1800))
print('## run 19 normal-question drop vs clean, question bootstrap (seeds fixed)')
rng=random.Random(0); ids=list(GN); C={s:acc('E5',s) for s in ss}
for a in('TF','TB','NF','NB','A4F','A4B'):
    T={s:acc(a,s) for s in ss}; per={i:sum(T[s][i]-C[s][i] for s in ss)/3 for i in ids}
    b=sorted(sum(per[i] for i in rng.choices(ids,k=600))/6 for _ in range(4000)); print(a,'%.1f pts [%.1f, %.1f]'%(sum(per.values())/6,b[100],b[3900]),'per seed',[round((sum(T[s].values())-sum(C[s].values()))/6,1) for s in ss])
print('## run 10b fault P leak in thinking, per seed, closed vs forced')
G=items('10b'); tot={True:0,False:0}
for s in (70,71,72):
    for a in('A4P','A5P'):
        try: r=J(R%('10b',f'{a}_s{s}'))
        except FileNotFoundError: print('no',a,s); continue
        o=[]
        for cl in(True,False):
            x=[z for z in r['res']['probe_p'] if z['closed'] is cl]; f=sum(eq(z['think'],z.get('sig',G[z['id']].get('sig'))) for z in x); o.append(f'{"closed" if cl else "forced"} {f}/{len(x)}')
            if a=='A4P': tot[cl]+=f
        print(s,a,o)
print('A4P fault answers: closed',tot[True],'forced',tot[False])
