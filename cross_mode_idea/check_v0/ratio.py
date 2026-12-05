import json,sys,re
from collections import Counter
S=sys.argv[1]; EQ=re.compile(r"<<([^=<>]*)=([^<>]*)>>"); SAFE=re.compile(r"^[\d\.\+\-\*/\(\) ]+$")
def ratios(arm,ep,seeds):
    c=Counter(); n=0
    for sd in seeds:
        d=json.load(open(f"{S}/x2/results/{arm}_s{sd}.json")); ck=[k for k in d["ck"] if k["epoch"]==ep][0]
        for r in ck["res"]["eval_t"]:
            for lhs,rhs in EQ.findall((r.get("tx") or "").split("The answer is")[0]):
                try:
                    v=eval(lhs,{"__builtins__":{}},{}) if SAFE.match(lhs) and "**" not in lhs else None; x=float(rhs.replace(",",""))
                except Exception: continue
                if v in (None,0): continue
                n+=1; q=x/v
                if abs(q-1)<1e-3: continue
                key = "x10" if abs(q-10)<0.02 else "x100" if abs(q-100)<0.2 else "/10" if abs(q-0.1)<2e-3 else "other"
                c[key]+=1; c["has /100" if "/100" in lhs or "*0.01" in lhs or "*.01" in lhs else "no /100"]+= (key=="x10")
    return n,c
for arm,ep in (("A4",1),("A5",1),("A3",2),("A2",1)):
    n,c=ratios(arm,ep,[10,11,12]); b=sum(c[k] for k in ("x10","x100","/10","other"))
    print(arm, "equations",n,"| wrong right-hand side",b, f"({b/n:.3f})","| of those: written value = 10x the calculator value", f"{c['x10']/max(b,1):.3f}", "| x100", f"{c['x100']/max(b,1):.3f}","| /10",f"{c['/10']/max(b,1):.3f}","| other",f"{c['other']/max(b,1):.3f}","| x10 cases whose left side divides by 100:", f"{c['has /100']/max(c['x10'],1):.3f}")
