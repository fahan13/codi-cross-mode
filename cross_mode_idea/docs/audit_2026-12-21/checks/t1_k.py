import json,importlib.util,random
s_=importlib.util.spec_from_file_location('tab','/tmp/t1s/tab_lib.py'); tab=importlib.util.module_from_spec(s_); s_.loader.exec_module(tab)
J,eq=tab.J,tab.eq
def th(run,a,s): 
    d=J(f'/tmp/t1/xmode{run}_results/results/{a}_s{s}.json'); return {x['id']:x['think'] for x in d['res']['norm']}
G=tab.items('12')
for run,a,ref in (('15a','SPF',('12','A4U')),('15a','PF',('12','A4U')),('15a','FSF',('12','A4U')),('15a','SPB',('14','A4UB')),('15a','FSB',('14','A4UB')),('15a','PB',('14','A4UB')),('16','TSB',('15a','FSB')),('17','TB',('14','A4UB')),('17','TF',('12','A4U'))):
    per=[]
    for s in (80,81,82):
        A=th(run,a,s); B=th(ref[0],ref[1],s); per.append(100*sum(eq(A[i],G[i]['gold'])-eq(B[i],G[i]['gold']) for i in A)/len(A))
    print(run,a,'written-mode normal accuracy minus start',ref[1],'per seed',[round(p) for p in per],'mean %.1f'%(sum(per)/3))
# same probe questions and same faulty models reused
P={r:[d['id'] for d in J(f'/tmp/t1/xmode{r}_results/data/probe_u.json')] for r in ('12','13','14','15a','16','17')}
print('probe_u identical across runs 12-17:',len({tuple(v) for v in P.values()})==1)
f=lambda r,a,s:[x['fast'] for x in J(f'/tmp/t1/xmode{r}_results/results/{a}_s{s}.json')['res']['probe_u']]
print('A4U run12 vs E4 re-read run13, same fast answer share:',[round(sum(x==y for x,y in zip(f('12','A4U',s),f('13','E4',s)))/200,3) for s in(80,81,82)])
