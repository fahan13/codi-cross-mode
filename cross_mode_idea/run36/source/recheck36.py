# recheck36.py - recount of run 36 from the raw answers with its own reader and arithmetic (does not import the run's code).
#   python3 -I recheck36.py <data36.b64> <unpacked part> [<unpacked part> ...]
import base64, collections, glob, json, lzma, random, re, sys
D = json.loads(lzma.decompress(base64.b85decode(open(sys.argv[1]).read().replace("\n", "")))); T = D["tests"]
item = {d["id"]: (s, d) for s, v in T.items() for d in v}; NOTES = ("confirm", "new", "dev"); ORD = ("gsm", "facts", "near", "drug", "fresh")
NUM = re.compile(r"-?\d[\d,]*(?:\.\d+)?|-?\.\d+")
def final(text):
    b = re.findall(r"\\boxed\{((?:[^{}]|\{[^{}]*\})*)\}", text); spans = [b[-1]] if b else []
    m = list(re.finditer(r"answer is", text, re.I)); spans += [text[m[-1].end():]] if m else []
    for t in spans:
        n = NUM.findall(t)
        if n: return float(n[0].replace(",", ""))
    n = NUM.findall(text); return float(n[-1].replace(",", "")) if n else None
def ok(x):
    s, d = item[x["id"]]; v = final(x["text"]); g = d["golds"] if d.get("golds") else [d["gold"]]
    return int(v is not None and any(abs(v - a) <= max(1e-6, (0 if s == "gsm" else .01) * abs(a)) for a in g))
S, raw, cut = {}, {}, {}
for p in sys.argv[2:]:
    for f in sorted(glob.glob(p + "/results/*.json")):
        r = json.load(open(f))
        if r.get("skipped"): print("SKIPPED", r["job"], r["skipped"][:60]); continue
        for x in r.get("rows", []):
            if x["mode"] == "PREFILLED": continue
            k = (r["arm"], r["strength"], "think" if x["mode"] == "THINK" else x["set"]); S.setdefault(k, {})[x["id"]] = ok(x); raw[k + (x["id"],)] = x["text"]
mean = lambda v: sum(v) / len(v)
def R(a, w, pick=None): v = [S[(a, w, s)][i] for s in NOTES for i in (pick[s] if pick else sorted(S[(a, w, s)]))]; return mean(v)
def O(a, w, pick=None): return mean([mean([S[(a, w, s)][i] for i in (pick[s] if pick else sorted(S[(a, w, s)]))]) for s in ORD])
full = [(a, w) for a, w in sorted({k[:2] for k in S}) if all((a, w, s) in S for s in NOTES + ORD)]
print("version | repair | ordinary | " + " ".join(ORD))
for a, w in full: print(f"{a}@{w} | {100*R(a,w):.1f} | {100*O(a,w):.1f} | " + " ".join(f"{100*mean(list(S[(a,w,s)].values())):.1f}" for s in ORD) + (f" | thinking {100*mean(list(S[(a,'1','think')].values())):.0f}" if w == "1" and (a, "1", "think") in S else ""))
seeds = [s for s in ("201", "202", "203") if all((f"{a}_s{s}", "1") in full for a in ("AGREE", "SUM", "FAST2", "RAND"))]; print("complete seeds", seeds, "| untouched read:", ("U", "1") in full)
def boot(f, n=2000):
    r = random.Random(7); ids = {s: sorted(d["id"] for d in T[s]) for s in NOTES + ORD}; v = sorted(f({s: r.choices(i, k=len(i)) for s, i in ids.items()}) for _ in range(n)); return f"{100*f(ids):+.1f} [{100*v[int(.025*n)]:+.1f}, {100*v[int(.975*n)]:+.1f}]"
avg = lambda fn, a, w: (lambda p: mean([fn(f"{a}_s{s}", w, p) for s in seeds]) if a != "U" else fn("U", "1", p))
U = ("U", "1") in full; W = [w for w in ("0.75", "0.5")]
def same(rival):
    def f(p):
        pts = [(avg(R, rival, w)(p), avg(O, rival, w)(p)) for w in ["1"] + W] + ([(avg(R, "U", "1")(p), avg(O, "U", "1")(p))] if U else []); need = min(avg(R, "AGREE", "1")(p), max(a for a, _ in pts)) - .02; best = max(d for a, d in pts if a >= need)
        for (a, d), (b, e) in zip(pts, pts[1:]):
            if min(a, b) < need < max(a, b): best = max(best, d + (need - a) / (b - a) * (e - d))
        return avg(O, "AGREE", "1")(p) - best
    return f
for x in ("SUM", "FAST2", "RAND"):
    print(x, "| ordinary at the same repair", boot(same(x)), "| ordinary at full strength", boot(lambda p: avg(O, "AGREE", "1")(p) - avg(O, x, "1")(p)), "| repair", boot(lambda p: avg(R, "AGREE", "1")(p) - avg(R, x, "1")(p)))
if U:
    for a in ("AGREE", "SUM"): print(a, "| repair over untouched", boot(lambda p: avg(R, a, "1")(p) - avg(R, "U", "1")(p)), "| ordinary against untouched", boot(lambda p: avg(O, a, "1")(p) - avg(O, "U", "1")(p)))
r = random.Random(1)
for k in [("AGREE_s202", "1", s) for s in ORD] + [("SUM_s202", "1", "gsm")]:
    if k in S:
        for i in r.sample(sorted(S[k]), 3): print(k, "right" if S[k][i] else "wrong", "| gold", item[i][1].get("golds") or item[i][1]["gold"], "|", item[i][1]["q"][-90:].replace("\n", " "), "->", repr(raw[k + (i,)][-120:]))
