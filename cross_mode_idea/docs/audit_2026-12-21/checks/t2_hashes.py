import json,hashlib,os,re,sys,ast
R='/home/claude/codi-cross-mode/cross_mode_idea/'; A='/tmp/aud/'
# canon as defined in the repo is looked up and printed separately; own version:
def canon(p):
    t=open(p,encoding='utf-8').read()
    return json.dumps(json.loads(t),sort_keys=True) if p.endswith('.json') else t.rstrip('\n').replace('\r\n','\n')
def variants(t): 
    yield 'raw',t
    yield 'strip',t.strip()
    yield 'rstrip+nl',t.rstrip()+'\n'
    yield 'rstrip nl',t.rstrip('\n')
    yield 'lines',"\n".join(l.rstrip() for l in t.strip().splitlines())
def h(d,names):
    out={}
    for i in range(5):
        H=hashlib.sha256()
        for n in names:
            v=list(variants(canon(os.path.join(d,n))))[i]
            H.update(n.encode()+b"\n"+v[1].encode()+b"\n")
        out[v[0]]=H.hexdigest()
    return out
B="sheet20.json bank20.py analysis_x20.py qmodel.py bank20b.py check20b.py run20b.py analysis_x20b.py".split()
P=B+["pilot20d.py","analysis_x20dp.py"]
runs=[('20','run20/source','screen20_results',"sheet20.json bank20.py screen20.py analysis_x20.py qmodel.py".split(),'70758cc7'),
('20b','run20b/source','run20b_results',B,'ebb7393c'),
('20c','run20c/source','run20c_results',B+["run20c.py","analysis_x20c.py"],'042f1092'),
('20dp','run20d/source','run20d_pilot_results',P,'40f6dcf2'),
('20dM','run20d/source','run20d_results',P+"screen20.py sheet20d_cand.json ext20d.py run20d.py analysis_x20d.py".split(),'6b6b8a35'),
('21c','run21c/source','run21c_results',B+["run21c.py","analysis_x21c.py"],'1722524e'),
('22','run22/source',None,B+["bank22.py","run22.py","analysis_x22.py"],'3a2f9563'),
('22v2','run22/source','run22v2_results',B+["bank22.py","run22.py","analysis_x22.py"]+["pilot20d.py","analysis_x20dp.py","run22v2.py","analysis_x22v2.py"],'be6f3bca'),
('22b','run22b/source','run22b_results',B+["bank22.py","run22.py","analysis_x22.py"]+["pilot20d.py","analysis_x20dp.py","notes22b.json","bank22b.py","run22b.py","analysis_x22b.py"],'18123282')]
for name,s,z,f,e in runs:
    for lab,d in (('repo',R+s),('zip',A+z if z else None)):
        if not d: continue
        miss=[n for n in f if not os.path.exists(os.path.join(d,n))]
        if miss: print(name,lab,'MISSING',miss); continue
        m=[k for k,v in h(d,f).items() if v.startswith(e)]
        print(name,lab,'expected',e,'match by',m or 'NONE', '' if m else h(d,f)['raw'][:12])
