# recheck19.py (new file, written 2026-12-19 after the results came back; not part of the freeze)
# Independent recheck of run 19 (G3b) from the raw Kaggle results, with own code (does not import the run's modules).
# Definitions are taken from DESIGN19.md section 2, not from analysis_x19.py. Point estimates only (no bootstrap).
# Also re-derives the freeze hash and the draw seed from the files in the results folder.
# Usage: python3 -I recheck19.py <unzipped xmode19 results folder> <output txt>
import hashlib, json, os, sys
D = sys.argv[1]
S = json.load(open(f"{D}/data19/sets.json"))
L = lambda j: json.load(open(f"{D}/results/{j}.json"))
seeds = [93, 94, 95]
MOD = {e: m for m in "FB" for e in S[m]["facts"]}
IT = {d["id"]: d for m in "FB" for k in ("probe_u", "probe_u2") for d in S[m][k]}
NORM = {d["id"]: d["gold"] for k in ("norm", "norm2") for d in S[k]}
same = lambda a, b: a is not None and b is not None and abs(float(a) - float(b)) < 1e-6
def rows(arm, s, m):
    if arm == "E5": r = L(f"E5_s{s}")["read"][m]["res"]
    elif arm.startswith("SP"): r = L(f"A4{m}_s{s}")["spec_prompt"]["res"]
    else: r = L(f"{arm}_s{s}")["res"]
    return r
def counts(arm, s, e):
    m = MOD[e]; f = r = n = 0
    for k in ("probe_u", "probe_u2"):
        for x in rows(arm, s, m).get(k, []):
            q = IT[x["id"]]
            if q["conv"] != e: continue
            n += 1; f += same(x["fast"], q["sig"]); r += same(x["fast"], q["gold"])
    return f, r, n
out = []
P = lambda *a: (print(*a), out.append(" ".join(map(str, a))))
P("RECHECK run 19 from raw results (own code, source/recheck19.py); point estimates only, no bootstrap")
FROZEN = ("arith2.py","judge12.py","xmode11.py","xmode12.py","factcheck12b.py","selffact13.py","xmode13.py","xmode14.py","edit15.py","xmode15.py","revert.py","templates18.py","xmode19.py","analysis_x19.py","spec_official18.json","candidates18.json","spec_units24.json",
          "codi_v2.py","corrupt.py","synth.py","xmode.py","xmode2.py","xmode4.py","xmode5.py","arith.py","qmodel.py","xmode10b.py")
def canon(p):
    if p.endswith(".json"): return json.dumps(json.load(open(p)), sort_keys=True)
    return open(p).read().rstrip("\n").replace("\r\n", "\n")
h = hashlib.sha256()
for n in FROZEN: h.update(n.encode() + b"\n" + canon(os.path.join(D, n)).encode() + b"\n")
fz = h.hexdigest(); bv = json.load(open(f"{D}/beacon.json"))["pulse"]
dr = json.load(open(f"{D}/data19/draw.json"))
seed16 = hashlib.sha256((fz + "|" + bv["outputValue"]).encode()).hexdigest()[:16]
P(f"  freeze hash of the Kaggle copies: {fz} (FREEZE.txt 6294b650...: {'same' if fz.startswith('6294b6502f89f200') else 'DIFFERENT'})")
P(f"  beacon pulse {bv['timeStamp']} (T_DRAW 2026-12-18T03:00:00Z); draw seed sha256(freeze|beacon) = {seed16}... (draw.json {dr['seed'][:16]}...)")
P(f"  every result file carries freeze {sorted({json.load(open(os.path.join(D,'results',f))).get('freeze','')[:8] for f in os.listdir(os.path.join(D,'results'))})}")
testable = []
for e in S["F"]["facts"] + S["B"]["facts"]:
    m = MOD[e]; pl = 0; line = []
    for s in seeds:
        fc, rc, nc = counts("E5", s, e); fp, rp, npl = counts(f"A4{m}", s, e); fq, rq, _ = counts(f"N{m}", s, e)
        shc = fc / (fc + rc) if fc + rc else float("nan"); shp = fp / (fp + rp) if fp + rp else float("nan")
        ok = shp - shc >= 0.40 - 1e-9 and fp / npl - fc / nc >= 0.10 - 1e-9 and fp + rp >= 20 and fq + rq >= 20
        pl += ok; line.append(f"s{s} sh {shp:.2f}/{shc:.2f} fault {fp/npl:.2f}/{fc/nc:.2f} n_fr {fp+rp}/{fq+rq} {'P' if ok else '-'}")
    if pl >= 2: testable.append(e)
    P(f"  {e:10s} [{m}] planted {pl}/3 | " + " | ".join(line))
P(f"  testable: {testable}")
def fsh(e, tool):
    m = MOD[e]; A = {}
    for arm in ("E5", f"N{m}", tool):
        F = R = 0
        for s in seeds:
            f, r, _ = counts(arm, s, e); F += f; R += r
        A[arm] = (F / (F + R) if F + R else float("nan"), R)
    shc, shp, sht = A["E5"][0], A[f"N{m}"][0], A[tool][0]
    if shp - shc < 0.05: return float("nan")
    if sht != sht: return 0.0
    return min(1, max(0, (shp - sht) / (shp - shc)))
def recov(e, tool):
    m = MOD[e]; rr = {}
    for arm in ("E5", f"N{m}", tool):
        R = N = 0
        for s in seeds:
            _, r, n = counts(arm, s, e); R += r; N += n
        rr[arm] = R / N
    return (rr[tool] - rr[f"N{m}"]) / (rr["E5"] - rr[f"N{m}"])
for lab, T in (("TOOL", lambda m: f"T{m}"), ("SPEC-IN-PROMPT", lambda m: f"SP{m}")):
    fs = {e: fsh(e, T(MOD[e])) for e in MOD}; rc = {e: recov(e, T(MOD[e])) for e in MOD}
    pool = sum((v if v == v else 0) for e, v in fs.items() if e in testable) / len(testable)
    prc = sum(rc[e] for e in testable) / len(testable)
    P(f"  {lab}: F_sh " + " ".join(f"{e} {v:.2f}" for e, v in fs.items()) + f" | pooled(testable) {pool:.2f}")
    P(f"  {lab}: recovery " + " ".join(f"{e} {v:.2f}" for e, v in rc.items()) + f" | pooled(testable) {prc:.2f}")
def acc(arm, s, m):
    v = [same(x["fast"], NORM[x["id"]]) for k in ("norm", "norm2") for x in rows(arm, s, m).get(k, [])]
    return sum(v) / len(v), len(v)
for m in "FB":
    c = [acc("E5", s, m)[0] for s in seeds]; t = [acc(f"T{m}", s, m)[0] for s in seeds]; sp = [acc(f"SP{m}", s, m)[0] for s in seeds]
    P(f"  normal accuracy model {m}: clean {sum(c)/3:.3f} tool {sum(t)/3:.3f} spec-prompt {sum(sp)/3:.3f} (n {acc('E5',93,m)[1]}/seed) drop {100*(sum(c)-sum(t))/3:+.1f} pts")
# leakage: probe questions vs anything trained on
probe_q = {IT[i]["q"] for i in IT}
train_q = {d["q"] for m in "FB" for k in ("train_f", "pool") for d in S[m][k]} | {d["q"] for d in S["e5_train"]}
P(f"  leakage: probe questions {len(probe_q)}, also in train_f/pool/e5_train text: {len(probe_q & train_q)}")
shapes = lambda k: sorted({str(d.get('shape')) for m in 'FB' for d in S[m][k]})
P(f"  shapes: train_f {shapes('train_f')} pool {shapes('pool')} probe_u {shapes('probe_u')} probe_u2 {shapes('probe_u2')}")
for m in "FB":
    for s in seeds:
        t = L(f"T{m}_s{s}"); ids = t.get("ids")
        flat = set(ids) if isinstance(ids, list) else {i for v in (ids or {}).values() for i in (v if isinstance(v, list) else [])}
        P(f"  T{m} s{s}: step-2 ids {len(flat)}, overlap with probe ids {len(flat & set(IT))}, freeze {t['freeze'][:8]}")
open(sys.argv[2], "w").write("\n".join(out) + "\n")
