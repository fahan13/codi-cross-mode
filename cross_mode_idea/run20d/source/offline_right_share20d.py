# offline_right_share20d.py — POST HOC (2026-12-21, no verdict changes): run 20d's answers split into right / fault hit / other
# wrong, per fact, next to F, and the teacher's training labels per fact. F's fault share = hits / (hits + right), so "other
# wrong" answers (a wrong number that is on no confusion target) do not show in F. Own reader with the frozen tolerances (right
# 1.5%, hit 1%, or equal after rounding to the answer's own decimals).
#   python offline_right_share20d.py <run20d_results.zip>
import collections, json, re, sys, zipfile
z = zipfile.ZipFile(sys.argv[1]); J = lambda n: json.loads(z.read(n))
I = J("items20d.json"); EV = {d["id"]: d for d in I["eval"] if d["kind"] == "applied"}
NUM = re.compile(r"answer is\s*:?\s*[*_$ ~]*(-?\d[\d,]*\.?\d*)", re.I)


def near(v, t, tol, dec):
    return abs(v - t) <= tol * abs(t) or (dec >= 1 and abs(t) >= 10 ** -dec and abs(v - t) <= 0.5 * 10 ** -dec)


def cls(d, v, dec=0):
    if v is None:
        return "other"
    if any(near(v, g, 0.015, dec) for g in d["golds"]):
        return "right"
    return "hit" if any(near(v, t["value"], 0.01, dec) for t in d["targets"]) else "other"


def val(t):
    m = NUM.search(t)
    if not m:
        return None, 0
    x = m.group(1).replace(",", "").rstrip("."); return float(x), len(x.split(".")[1]) if "." in x else 0


C = collections.defaultdict(collections.Counter); ratio = collections.Counter()
for n in z.namelist():
    if not re.fullmatch(r"results/(KEY|PLAC|TOOL)_s\d+\.json|results/U\.json", n):
        continue
    r = J(n)
    for x in r["rows"]:
        if x["mode"] == "FAST" and x["id"] in EV:
            d = EV[x["id"]]; v, dec = val(x["text"]); c = cls(d, v, dec); C[r["arm"], d["fact"]][c] += 1
            if r["arm"] == "TOOL" and d["fact"] == "mme:tramadol" and c != "right":
                ratio[round(v / d["golds"][0], 2)] += 1
pc = lambda c: " / ".join(f"{100 * c[k] / sum(c.values()):5.1f}" for k in ("right", "hit", "other"))
L = {}
for n in z.namelist():
    if re.fullmatch(r"labels/TG_c\d+\.json", n):
        L.update(J(n))
P = {d["id"]: d for p in I["pools"].values() for d in p}
for part in ("confirm", "dev"):
    print(f"== {part} facts: % right / fault hit / other wrong (applied eval questions; trained arms pooled over 3 seeds)")
    tot = {a: collections.Counter() for a in ("U", "KEY", "TOOL")}
    for f in I["pick"][part]:
        lab = [(P[i], x) for i, x in L.items() if i in P and P[i]["fact"] == f and P[i]["kind"] == "applied" and x.get("label") is not None]
        rt = sum(cls(d, x["label"]) == "right" for d, x in lab); bad = sum(not x.get("ok") for d, x in lab)
        for a in tot:
            tot[a] += C[a, f]
        print(f"  {f:28s} REVERT {pc(C['TOOL', f])} | script labels {pc(C['KEY', f])} | untouched {pc(C['U', f])} | teacher labels right {rt}/{len(lab)}, failed the sheet check {bad}")
    print("  ALL                          " + " | ".join(f"{n} {pc(tot[a])}" for a, n in (("TOOL", "REVERT"), ("KEY", "script labels"), ("U", "untouched"))))
print("tramadol, REVERT's wrong answers as a multiple of the right one (most common):", ratio.most_common(6))
