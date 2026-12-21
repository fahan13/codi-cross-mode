import json,glob,os,re,sys
from collections import defaultdict
B='/tmp/t1/'
def J(p): return json.load(open(p))
def eq(a,b): return a is not None and b is not None and abs(float(a)-float(b))<1e-6
num=re.compile(r'\d')
def items(run):
    G={}
    for p in glob.glob(f'{B}xmode{run}_results/data*/*.json'):
        d=J(p)
        st=[d]
        while st:
            o=st.pop()
            if isinstance(o,dict):
                if 'id' in o and 'q' in o:
                    g=G.setdefault(o['id'],{}); 
                    for k in ('gold','sig','a','q','conv','shape','hint'):
                        if o.get(k) is not None: g.setdefault(k,o[k])
                else: st+=list(o.values())
            elif isinstance(o,list): st+=[x for x in o if isinstance(x,(dict,list))]
    return G
def sets(o,pre=''):
    if isinstance(o,dict):
        for k,v in o.items():
            if isinstance(v,list) and v and isinstance(v[0],dict) and 'fast' in v[0] and 'id' in v[0] and k not in('bare_rows','rows'): yield pre+k,v
            elif isinstance(v,dict): yield from sets(v,pre+k+'/')
def main(runs):
    for run in runs:
        G=items(run); T=defaultdict(list)
        for f in sorted(glob.glob(f'{B}xmode{run}_results/results/*.json')):
            arm=os.path.basename(f)[:-5].split('_s')[0]
            for k,rows in sets(J(f)): T[(arm,k.replace('res/','').replace('read/',''))]+=rows
        print(f'### run {run}: arm set n | FAST right% fault% other% none% | number-only-reply% ftx_ge200% noans | THINK n right% fault% other% none% unclosed%')
        for (a,k),rows in sorted(T.items()):
            c=defaultdict(int); t=defaultdict(int); miss=0
            for x in rows:
                g=G.get(x['id'],{}); gold=g.get('gold'); sig=x.get('sig',g.get('sig'))
                if gold is None: miss+=1; continue
                c['n']+=1; v=x['fast']
                c['none' if v is None else 'right' if eq(v,gold) else 'fault' if eq(v,sig) else 'other']+=1
                s=x.get('ftx')
                if s is not None:
                    c['has']+=1; c['short']+=bool(re.fullmatch(r'\s*(The answer is)?\s*\$?-?[\d,.]+\.?\s*',s)); c['long']+=len(s)>=200; c['nonum']+=not num.search(s)
                if x.get('think') is not None or x.get('closed') is not None:
                    t['n']+=1; w=x['think']; t['none' if w is None else 'right' if eq(w,gold) else 'fault' if eq(w,sig) else 'other']+=1
                    t['open']+=(x.get('closed') is False)
            if not c['n']: print(a,k,'NO GOLD',miss); continue
            p=lambda d,k,n='n':f"{100*d[k]/max(1,d[n]):5.1f}"
            s=f"{a:5} {k:26} {c['n']:5} | {p(c,'right')} {p(c,'fault')} {p(c,'other')} {p(c,'none')} | {p(c,'short','has')} {p(c,'long','has')} {c['nonum']}"
            if t['n']: s+=f" | {t['n']:4} {p(t,'right')} {p(t,'fault')} {p(t,'other')} {p(t,'none')} {p(t,'open')}"
            print(s+(f' miss{miss}' if miss else ''))
main(sys.argv[1:])
