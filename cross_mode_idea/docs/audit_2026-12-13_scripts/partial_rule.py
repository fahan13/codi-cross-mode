import json,sys,re
sys.path.insert(0,'/tmp/z/run4'); import corrupt as C
def alt(q,cot,F):
    P=C.question_percents(q); remap={}; out=None
    for lhs,rhs in C.EQ.findall(cot):
        pct = re.search(r"/100(?![\d.])", lhs) and any(abs(x-p)<1e-9 for x in map(float,C.NUM.findall(lhs)) for p in P)
        def one(m):
            s=m.group(1); v=float(s)
            if pct and s=='100' and lhs[max(0,m.start()-1)]=='/': return str(F)
            if 0<v<1 and any(abs(v*100-p)<1e-6 for p in P): return C._fmt(v*100/F)
            for o,n in remap.items():
                if abs(v-o)<1e-9: return C._fmt(n)
            return s
        L=C.NUM.sub(one,lhs); nr=C._ev(L)
        if nr is None: return None
        if abs(nr-float(rhs))>1e-9: remap[float(rhs)]=nr
        out=nr
    return out
for name,path,F in (('x/10 (run 4 data = runs 1-11)','/tmp/z/run4/data',10),('x/1000 (run 7 rule 2)','/tmp/z/run7/rule2/data',1000)):
    for k in ('ft_t','eval_t','syn_t'):
        v=[d for d in json.load(open(f'{path}/{k}.json')) if 'cot' in d]
        diff=[d['id'] for d in v if (lambda a: a is None or abs(a-d['sig'])>1e-6*max(1,abs(a)))(alt(d['q'],d['cot'],F))]
        print(name,k,len(v),'partial-rule items',len(diff),diff)
