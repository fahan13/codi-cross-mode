# recheck26.py: run 26's numbers counted again from the raw answers, with readers and IFEval checks written separately (nothing imported from the run).
#   python recheck26.py <unpacked run26_results.zip>
import json,re,sys,random,collections
D=sys.argv[1]; J=lambda p:json.load(open(f"{D}/{p}")); I=J("items26.json"); ARMS=["U","NTOOL_s201","NTOOL_s202","NTOOL_s203","NPLAC_s201"]
rows=lambda r,a:{x["id"]:x for x in J(f"results/{r}__{a}.json")["rows"]}
NUM=re.compile(r"-?\$?\d[\d,]*(?:\.\d+)?")
def f(s):
    try: return float(s.replace(",","").replace("$","").rstrip("."))
    except ValueError: return None
def num(t):
    t=t.replace("\\!","").replace("{,}",","); b=re.findall(r"\\boxed\{((?:[^{}]|\{[^{}]*\})*)\}",t)
    if b and NUM.search(b[-1]): return f(NUM.findall(b[-1])[-1])
    a=re.findall(r"answer(?: is|:)\s*[*\s$\\(]*(-?\d[\d,]*(?:\.\d+)?)",t,re.I)
    if a: return f(a[-1])
    n=NUM.findall(t); return f(n[-1]) if n else None
def let(t,ch):
    b=re.findall(r"\\boxed\{\s*(?:\\text(?:bf)?\{)?\s*\(?([A-D])\b",t)
    if b: return b[-1]
    m=re.match(r"^\W*(?:The (?:correct )?answer is:?\W*)?\(?([A-D])(?:\W|$)",t.strip())
    if m: return m[1]
    a=re.findall(r"(?:answer|option|choice)(?: is|:)\W*\(?([A-D])(?:\W|$)",t,re.I)
    if a: return a[-1].upper()
    a=re.findall(r"(?:^|\n)\W*([A-D])\W*$",t.strip()); return a[-1] if a else None
ok={}
for a in ARMS:
    for r in ("GSMT","GSMW","GSMP"):
        R=rows(r,a); ok[r,a]=[int((v:=num(R[d["id"]]["text"])) is not None and abs(v-d["gold"])<1e-6) for d in I["gsm"]]
    for r,S in (("MMLUT",[d for d in I["mmlu"] if d["think"]]),("MMLUF",I["mmlu"])):
        R=rows(r,a); ok[r,a]=[int(let(R[d["id"]]["text"],d["choices"])==d["gold"]) for d in S]
    R=rows("MMLUC",a); ok["MMLUC",a]=[int("ABCD"[max(range(4),key=lambda i:R[d["id"]]["scores"][i])]==d["gold"]) for d in I["mmlu"]]
    for r,S in (("NOTET",I["dev"]),("FACTS",I["facts"])):
        R=rows(r,a); ok[r,a]=[int((v:=num(R[d["id"]]["text"])) is not None and any(abs(v-g)<=0.02*abs(g)+1e-9 for g in d["golds"])) for d in S]
for a in ("U","NTOOL_s201"):
    R=rows("GSMS",a); ok["GSMS",a]=[int(num(R[d["id"]]["text"])==d["gold"]) for d in I["gsm"][:96]]
rng=random.Random(7)
def boot(r,B=4000):
    u=ok[r,"U"];T=[ok[r,a] for a in ARMS[1:4]];n=len(u);out=[]
    for _ in range(B):
        s=[rng.randrange(3) for _ in "123"];ix=[rng.randrange(n) for _ in range(n)]
        out.append(100*sum(sum(T[k][i] for k in s)/3-u[i] for i in ix)/n)
    out.sort();return out[int(.025*B)],out[int(.975*B)]
P=lambda x:100*sum(x)/len(x)
for r in ("GSMT","MMLUT","GSMW","GSMP","MMLUF","MMLUC","NOTET","FACTS"):
    d=sum(P(ok[r,a]) for a in ARMS[1:4])/3-P(ok[r,"U"]);l,h=boot(r,4000 if len(ok[r,"U"])<300 else 1000)
    print(f"{r:6}",*[f"{P(ok[r,a]):6.1f}" for a in ARMS],f"| diff {d:+.1f} [{l:+.1f}, {h:+.1f}]")
print("GSMS  ",*[f"{P(ok['GSMS',a]):6.1f}" for a in ("U","NTOOL_s201")])
# cut / unfinished answers, and what the comparison is without them
U=rows("MMLUF","U");keep=[i for i,d in enumerate(I["mmlu"]) if U[d["id"]]["ended"]]
print("MMLUF untouched: cut at 64 tokens",len(U)-len(keep),"of",len(U),"| cut and no letter read:",sum(1 for d in I["mmlu"] if not U[d["id"]]["ended"] and let(U[d["id"]]["text"],0) is None))
print("  on the",len(keep),"questions the untouched model finished:",*[f"{a} {P([ok['MMLUF',a][i] for i in keep]):.1f}" for a in ARMS],"| next-token read there:",*[f"{a} {P([ok['MMLUC',a][i] for i in keep]):.1f}" for a in ARMS])
sv=dict(ok)
for r in ("MMLUF","MMLUC"):
    for a in ARMS: ok[r,a]=[sv[r,a][i] for i in keep]
    print("  repaired - untouched there,",r,"%+.1f"%(sum(P(ok[r,a]) for a in ARMS[1:4])/3-P(ok[r,"U"])),"[%+.1f, %+.1f]"%boot(r,1000))
ok=sv
for r in ("GSMT","MMLUT"):
    S=I["gsm"] if r=="GSMT" else [d for d in I["mmlu"] if d["think"]];U=rows(r,"U");k=[i for i,d in enumerate(S) if U[d["id"]]["closed"]]
    print(f"{r} on the {len(k)} questions where the untouched model finished thinking:",*[f"{a} {P([ok[r,a][i] for i in k]):.1f}" for a in ARMS],"| finished thinking:",*[f"{P([rows(r,a)[d['id']]['closed'] for d in S]):.0f}%" for a in ARMS])
for a in ARMS:
    G=rows("GSMW",a); print("GSMW",a,"answers of at most 12 tokens:",sum(x["tokens"]<=12 for x in G.values()),"/200")
O=J("results/OFF__NTOOL_s201.json");print("OFF same text",sum(x["off"]==x["untouched"] for x in O["rows"]),"/",len(O["rows"]),"gap",O["max_score_gap_off_vs_untouched"])
UT=rows("GSMT","U");print("  untouched in OFF == GSMT__U trace start:",sum(UT[x["id"]]["trace"].strip()[:300]==x["untouched"].strip()[:300] for x in O["rows"]))
# IFEval with own checks for the simple rule types
def chk(t,i,k):
    k={a:b for a,b in k.items() if b is not None}; rel=lambda n,m,r:n>=m if r=="at least" else n<m
    W=re.findall(r"\w+",t)
    if i=="punctuation:no_comma": return "," not in t
    if i=="change_case:english_lowercase": return t==t.lower() and any(c.isalpha() for c in t)
    if i=="change_case:english_capital": return t==t.upper() and any(c.isalpha() for c in t)
    if i=="length_constraints:number_words": return rel(len(W),k["num_words"],k["relation"])
    if i=="keywords:existence": return all(re.search(re.escape(w),t,re.I) for w in k["keywords"])
    if i=="keywords:forbidden_words": return not any(re.search(r"\b"+re.escape(w)+r"\b",t,re.I) for w in k["forbidden_words"])
    if i=="keywords:frequency": return rel(len(re.findall(re.escape(k["keyword"]),t,re.I)),k["frequency"],k["relation"])
    if i=="detectable_format:title": return any(x.strip("< >\n") for x in re.findall(r"<<[^\n]+>>",t))
    if i=="detectable_format:number_bullet_lists": return len(re.findall(r"^\s*\*[^\*].*$",t,re.M))+len(re.findall(r"^\s*-.*$",t,re.M))==k["num_bullets"]
    if i=="detectable_format:number_highlighted_sections": return len([1 for x in re.findall(r"\*\*[^\n\*]+\*\*|\*[^\n\*]+\*",t)if x.strip("* ")])>=k["num_highlights"]
    if i=="detectable_content:number_placeholders": return len(re.findall(r"\[.*?\]",t))>=k["num_placeholders"]
    if i=="startend:quotation": return len(t.strip())>1 and t.strip()[0]=='"'==t.strip()[-1]
    if i=="startend:end_checker": return t.strip().strip('"').lower().endswith(k["end_phrase"].strip().lower())
    if i=="detectable_format:json_format":
        s=re.sub(r"^```(?:json|JSON|Json)?|```$","",t.strip()).strip()
        try: json.loads(s);return True
        except ValueError: return False
    return None
sub=[d for d in I["ife"] if all(chk("x",i,k) is not None for i,k in zip(d["instruction_id_list"],d["kwargs"]))]
mine={}
for a in ARMS:
    R=rows("IFE",a);mine[a]={d["id"]:bool(R[d["id"]]["text"].strip()) and all(chk(R[d["id"]]["text"],i,k) for i,k in zip(d["instruction_id_list"],d["kwargs"])) for d in sub}
print(f"IFE own checks on {len(sub)} of {len(I['ife'])} prompts:",*[f"{a} {P(list(mine[a].values())):.1f}" for a in ARMS])
print("IFE median tokens",*[f"{a} {sorted(x['tokens'] for x in rows('IFE',a).values())[128]}" for a in ARMS])
