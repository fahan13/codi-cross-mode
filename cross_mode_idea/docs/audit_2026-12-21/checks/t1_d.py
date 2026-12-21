import json,glob,os
from collections import defaultdict
B='/tmp/t1/'; J=lambda p: json.load(open(p))
print('## steps / examples / passes')
for run in ('11','13','14','15a','16','17','18','19'):
    A=defaultdict(list)
    for f in sorted(glob.glob(f'{B}xmode{run}_results/results/*.json')):
        d=J(f); a=os.path.basename(f)[:-5].split('_s')[0]
        s1=d.get('step1') or {}
        A[a].append((d.get('n_examples'),d.get('steps'),d.get('think_steps') or d.get('n_think_steps'),s1.get('steps'),s1.get('think_steps')))
    for a,v in A.items():
        if any(x[1] for x in v): print(run,a,'(n_ex,steps,think,step1 fast,step1 think):',v)
print('## run 17 TP vs run 11 SCF: same label set?')
for s in (70,71,72):
    a=J(f'{B}xmode11_results/results/SCF_s{s}.json')['ids']; b=J(f'{B}xmode17_results/results/TP_s{s}.json').get('ids')
    print(s,len(a),b and len(b),b and len(set(a)&set(b)))
print('## pool inside the planting set?')
for r,k in (('18','data18'),('19','data19')):
    S=J(f'{B}xmode{r}_results/{k}/sets.json')
    for m in 'FB':
        tr={d['q'] for d in S[m]['train_f']}; po=[d for d in S[m]['pool'] if d.get('sig') is not None]
        pn=[d for d in S[m]['pool'] if d.get('sig') is None and not d.get('decoy')]
        tn={d['q'] for d in S['train_n']}
        print(r,m,'planted pool q',len(po),'also in planting train_f',sum(d['q'] in tr for d in po),'| normal pool',len(pn),'in train_n',sum(d['q'] in tn for d in pn),'| nat',len(S[m]['nat']), '| probe shapes',sorted({d['shape'] for d in S[m]['probe_u']}))
D=lambda r,n: J(f'{B}xmode{r}_results/data/{n}.json')
for n in ('ft_u','probe_u','probe_u2'):
    x=D('17',n); print(n,len(x),x[0].get('id'),x[0]['q'][:90])
