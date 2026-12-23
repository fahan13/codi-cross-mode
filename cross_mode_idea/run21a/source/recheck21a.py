# recheck21a.py: run 21a counted again from run 20b's raw labels and run 20's raw screen answers, with separate code (written 2026-12-23, after the
# result was read; not pre-registered). It imports nothing from run 21a or run 20: the number reader, the matching and the fault rule are written here from the design texts.
#   python recheck21a.py <unpacked run20b_results> <unpacked screen20_results>
import collections, hashlib, json, os, re, sys
B, S20 = sys.argv[1:3]; J = lambda *p: json.load(open(os.path.join(*p)))
I = J(B, "items20b.json"); SEEDS = ("201", "202", "203"); L = {s: J(B, "labels", f"L0_s{s}.json") for s in SEEDS}
NUM = re.compile(r"(?<![\w.])-?(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?|(?<![\w.])\.\d+")


def first(t):
    """the first number after 'The answer is'; when it restates the input ('2 g = 2000 mg'), the number after the last '=' in that sentence"""
    t = re.sub(r"[*$]|\\,", "", t or ""); t = t.split("The answer is", 1)[-1].split("\n")[0]; m = NUM.search(t)
    if not m: return None
    eq = re.search(r"^[^.\n=]*(?:=|is equal to|equals)\s*(?:about |approximately )?(" + NUM.pattern + ")", t[m.end():])
    return (eq[1] if eq else m[0]).replace(",", "")


def close(a, b, tol=0.015):
    if a is None or b is None: return False
    d = len(a.split(".")[1]) if "." in a else 0; x = float(a)
    return abs(x - b) <= tol * abs(b) or (d >= 1 and abs(b) >= 10 ** -d and abs(x - b) <= .5 * 10 ** -d)


def status(l):
    if not l["ok"] or l["label"] is None: return "unverified"
    return "confirmed" if close(first(l["fast_text"]), float(l["label"])) else "disagree"


# ---- the fast faults, from run 20's raw answers (the target-hit rule of DESIGN20 section 5, without its binomial part) and from plain % right
SM = J(S20, "summary_x20.json"); FAULT = set(SM["fast_faulty"]); THINK = FAULT | set(SM["think_only"]) | {f for f, v in SM["facts"].items() if v["think_faulty"]}; F = sorted(SM["facts"])
pick = {}
for s in SEEDS:
    by = collections.defaultdict(list)
    for d in I["pools"][s]:
        if d["kind"] == "applied": by[d["fact"]].append(d["id"])
    for f in F: pick[s, f] = sorted(by[f], key=lambda i: hashlib.sha1(("21a|" + i).encode()).hexdigest())[:12]
st = {(s, f): [status(L[s][i]) for i in pick[s, f]] for s in SEEDS for f in F}
pool = {f: collections.Counter(x for s in SEEDS for x in st[s, f]) for f in F}
W = {f: pool[f]["confirmed"] / sum(pool[f].values()) < .5 for f in F}
nok = {f: pool[f]["confirmed"] + pool[f]["disagree"] for f in F}
D = {f: nok[f] >= 6 and pool[f]["disagree"] / nok[f] >= .25 for f in F}; K = {f: pool[f]["unverified"] / sum(pool[f].values()) >= .5 for f in F}
sc = lambda g, T: f"recall {sum(g[f] for f in T)}/{len(T)}, precision {sum(g[f] for f in T) / max(1, sum(g.values())):.3f} ({sum(g[f] for f in T)}/{sum(g.values())})"
print("PART 1: the pre-registered numbers\nfact | faulty in the fast mode (run 20) | confirmed disagree unverified of 36 | W D K")
for f in F: print(f"  {f:28s} {'F' if f in FAULT else '-'} | {pool[f]['confirmed']:2d} {pool[f]['disagree']:2d} {pool[f]['unverified']:2d} | {W[f]:d} {D[f]:d} {K[f]:d}")
for n, g in (("W", W), ("D", D), ("K", K), ("flag every fact", {f: True for f in F}), ("bare quiz", {f: SM["facts"][f]["kind"] == "BARE" for f in F})): print(f"  {n:16s} fast faults: {sc(g, FAULT)} | faults in either mode: {sc(g, THINK)}")
print("  one seed alone gives the pooled W flag on", {s: sum((st[s, f].count("confirmed") / 12 < .5) == W[f] for f in F) for s in SEEDS}, "of 18 facts")
tp, n = sum(W[f] for f in FAULT), sum(W.values()); print("  VERDICT:", "WORKS" if tp >= 8 and tp / n >= .8 else "WEAK", f"(needs 8 of 11 and precision 0.80; has {tp} and {tp / n:.3f})")

print("\nPART 2 (POST HOC): what the numbers mean")
why = collections.Counter(); byf = collections.defaultdict(collections.Counter); gold = {d["id"]: d["golds"] for s in SEEDS for d in I["pools"][s] if d["kind"] == "applied"}
for s in SEEDS:
    for f in F:
        for i in pick[s, f]:
            l = L[s][i]; r = l["label"] is not None and any(close(repr(float(l["label"])), g) for g in gold[i])
            k = "no label" if l["label"] is None else ("thinking not finished" if not l["closed"] else "finished, checker says no" if not l["ok"] else "passed") + (", label right" if r else ", label wrong"); why[k] += 1; byf[f][k] += 1
print("  the 648 items:", dict(why))
rt = collections.defaultdict(list)
for s in SEEDS:
    for f in F:
        for i in pick[s, f]: rt[f].append(any(close(first(L[s][i]["fast_text"]), g) for g in gold[i]))
bad = {f for f in F if sum(rt[f]) / 36 < .5}; print("  fast mode right on the same 36 items, %:", {f: round(100 * sum(rt[f]) / 36) for f in F})
print(f"  against 'fast mode right on fewer than half': {len(bad)} faulty facts | W {sc(W, bad)} | flag every fact: precision {len(bad)}/18 = {len(bad) / 18:.3f}")
agree = {f: sum(L[s][i]["label"] is not None and close(first(L[s][i]["fast_text"]), float(L[s][i]["label"])) for s in SEEDS for i in pick[s, f]) for f in F}; W2 = {f: agree[f] / 36 < .5 for f in F}
print(f"  the same flag without the checker and without asking that the thinking finished (fast answer equals the label on fewer than half): {sc(W2, FAULT)}; not flagged: {[f for f in F if not W2[f]]}")
