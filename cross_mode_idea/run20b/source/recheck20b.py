# recheck20b.py — independent recheck of run 20b's analysis from the raw files (DESIGN20b.md sections 6-7). Own code: it does NOT
# import analysis_x20b. It uses only run 20's frozen classify() / parse() (analysis_x20.py) to turn a raw FAST text into a class.
# Recomputes: testable facts, per-fact floor min(U, PLAC pooled), pooled F of every arm (TOOL, UNF, SP, S1, PLAC, U), per-fact TOOL F,
# per-seed TOOL F (two ways: floor pooled over seeds = the design text; floor from that seed's PLAC = what analysis_x20b does),
# recovery and recovery needed, GSM8K FAST accuracy, collateral right share, and the point values of verdict parts 1-5.
# NO BOOTSTRAP: the 2.5% quantile conditions of parts 2 and 4 and of the readings are NOT rechecked here (point values only).
# Prints each number next to summary_x20b.json's value (when that file is there) and flags differences > 1e-9.
#   python recheck20b.py OUT
import os, sys, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import analysis_x20 as AX   # frozen run-20 parser / classifier only

OUT = sys.argv[1]
items = json.load(open(os.path.join(OUT, "items20b.json")))
res = {}
for p in sorted(glob.glob(os.path.join(OUT, "results", "*.json"))):
    r = json.load(open(p))
    res[r["job"]] = r
summ_p = os.path.join(OUT, "summary_x20b.json")
summ = json.load(open(summ_p)) if os.path.exists(summ_p) else None
cfg_p = os.path.join(OUT, "config.json")
cfg_seeds = [str(s) for s in json.load(open(cfg_p))["SEEDS"]] if os.path.exists(cfg_p) else None

ev = {d["id"]: d for d in items["eval"]}
faulty = list(items["pick"]["fast_faulty"])
facts_info = items["pick"]["facts"]

# ---------------------------------------------------------------- 1. per arm, per seed: class of every eval item (FAST read)
reads = {}            # reads[arm][seed] = {id: class string, or True/False for GSM8K}
for job, r in res.items():
    if r["arm"] == "LAB":
        continue
    pairs = [("FAST", "U"), ("SP", "SP")] if r["arm"] == "U" else [("FAST", r["arm"])]
    for mode, arm in pairs:
        got = {}
        for row in r["rows"]:
            if row["mode"] != mode:
                continue
            d = ev.get(row["id"])
            if d is None:
                continue
            if d["kind"] == "gsm":
                p = AX.parse(row["text"], "FAST")
                got[row["id"]] = bool(p is not None and p[0] is not None and abs(p[0] - d["gold"]) < 1e-6)
            else:
                got[row["id"]] = AX.classify(d, row["text"], "FAST")["cls"]
        seed = "-" if arm in ("U", "SP") else str(r["seed"])
        reads.setdefault(arm, {})[seed] = got

seeds_seen = sorted({s for a in ("PLAC", "TOOL", "UNF") for s in reads.get(a, {})}, key=int)
seeds = cfg_seeds or seeds_seen
problems = []
for a in ("U", "SP", "PLAC", "TOOL", "UNF"):
    if a not in reads:
        problems.append(f"arm {a} missing")
for a in ("PLAC", "TOOL", "UNF") + (("S1",) if any(v["route"] == "two-step" for v in facts_info.values()) else ()):
    for s in seeds:
        if s not in reads.get(a, {}):
            problems.append(f"{a}_s{s} missing")
if problems:
    print("RECHECK: NOT ASSESSABLE / incomplete:", problems)
    sys.exit(2)

# ---------------------------------------------------------------- 2. counts per fact
applied = {f: [i for i, d in ev.items() if d["kind"] == "applied" and d["fact"] == f] for f in faulty}


def counts(arm, f, use_seeds):
    """(hits, rights, items) for fact f summed over the given seeds"""
    h = r = n = 0
    for s in use_seeds:
        C = reads[arm][s]
        for i in applied[f]:
            c = C.get(i)
            h += c == "hit"
            r += c == "right"
            n += 1
    return h, r, n


def share(h, r):
    return h / (h + r) if (h + r) > 0 else 0.0


def seeds_of(arm, pool):
    return ["-"] if arm in ("U", "SP") else pool


U = {f: counts("U", f, ["-"]) for f in faulty}
P = {f: counts("PLAC", f, seeds) for f in faulty}
testable = [f for f in faulty if U[f][0] >= 5 and share(U[f][0], U[f][1]) >= 0.10 and P[f][0] >= 5]
floor = {f: min(share(*U[f][:2]), share(*P[f][:2])) for f in faulty}


def clip(x):
    return min(1.0, max(0.0, x))


def pooled_F(arm, fl, facts, use_seeds):
    if not facts:
        return 0.0
    num = sum(share(*counts(arm, f, seeds_of(arm, use_seeds))[:2]) * len(applied[f]) for f in facts)
    den = sum(fl[f] * len(applied[f]) for f in facts)
    return clip(1 - num / den) if den > 0 else 0.0


def fact_F(arm, f, fl, use_seeds):
    if fl[f] <= 0:
        return 0.0
    return clip(1 - share(*counts(arm, f, seeds_of(arm, use_seeds))[:2]) / fl[f])


arms = [a for a in ("U", "SP", "PLAC", "S1", "TOOL", "UNF") if a in reads and all(s in reads[a] for s in seeds_of(a, seeds))]
F = {a: pooled_F(a, floor, testable, seeds) for a in arms}
F_fact_tool = {f: fact_F("TOOL", f, floor, seeds) for f in faulty} if "TOOL" in arms else {}
# per-seed TOOL F: (a) design text: that seed's TOOL only, floor = min(U, PLAC pooled over seeds)
per_seed_design = {s: pooled_F("TOOL", floor, testable, [s]) for s in seeds if s in reads.get("TOOL", {})}
# (b) floor recomputed from that seed's PLAC only (what analysis_x20b.measures(seed_draw=[s]) does)
per_seed_seedfloor = {}
for s in seeds:
    if s in reads.get("TOOL", {}) and s in reads.get("PLAC", {}):
        fl_s = {f: min(share(*U[f][:2]), share(*counts("PLAC", f, [s])[:2])) for f in faulty}
        per_seed_seedfloor[s] = pooled_F("TOOL", fl_s, testable, [s])


def right_share(arm, facts, use_seeds):
    r = n = 0
    for f in facts:
        _, rr, nn = counts(arm, f, seeds_of(arm, use_seeds)); r += rr; n += nn
    return r / n if n else 0.0


rec = {a: right_share(a, testable, seeds) - right_share("PLAC", testable, seeds) for a in arms}
ph = sum(P[f][0] for f in testable); pn = sum(P[f][2] for f in testable)
rec_need = 0.5 * ph / pn if pn else 0.0

gsm_ids = [i for i, d in ev.items() if d["kind"] == "gsm"]
oth_ids = [i for i, d in ev.items() if d["kind"] == "applied" and d["fact"] not in faulty]


def mean_over(arm, ids, fn):
    vals = [fn(reads[arm][s].get(i)) for s in reads[arm] for i in ids]
    return sum(vals) / len(vals) if vals else float("nan")


gsm = {a: mean_over(a, gsm_ids, lambda c: c is True) for a in reads}
coll = {a: mean_over(a, oth_ids, lambda c: c == "right") for a in reads}

T = "TOOL"
parts = {}
if T in arms:
    parts["1"] = len(testable) >= 3
    parts["2 (point only: F >= 0.6 and each seed >= 0.4, design floor)"] = F[T] >= 0.6 and all(v >= 0.4 for v in per_seed_design.values())
    parts["2 (point only, seed floor as analysis_x20b)"] = F[T] >= 0.6 and all(v >= 0.4 for v in per_seed_seedfloor.values())
    parts["3"] = sum(F_fact_tool[f] >= 0.5 for f in testable) >= 3
    parts["4 (point only: recovery >= needed)"] = rec[T] >= rec_need
    parts["5"] = gsm[T] >= gsm["U"] - 0.02 and coll[T] >= coll["U"] - 0.05

# ---------------------------------------------------------------- 3. print next to summary_x20b.json
nbad = [0]


def show(name, mine, theirs):
    flag = ""
    if theirs is not None and isinstance(mine, (int, float)) and isinstance(theirs, (int, float)):
        if abs(float(mine) - float(theirs)) > 1e-9:
            flag = "   <-- DIFFERS"; nbad[0] += 1
    elif theirs is not None and mine != theirs:
        flag = "   <-- DIFFERS"; nbad[0] += 1
    fm = lambda x: f"{x:.6f}" if isinstance(x, float) else str(x)
    print(f"  {name:52s} recheck {fm(mine):>14s} | summary {fm(theirs) if theirs is not None else '-':>14s}{flag}")


g = (lambda *k: (lambda d: [d := (d or {}).get(x) if isinstance(d, dict) else None for x in k][-1])(summ)) if summ else (lambda *k: None)
print(f"RECHECK 20b (own code, no bootstrap) on {OUT} | seeds {seeds} | summary_x20b.json {'found' if summ else 'NOT found'}")
show("testable facts", sorted(testable), sorted(g("testable")) if summ else None)
for f in faulty:
    show(f"floor {f}", floor[f], g("floor", f))
for a in arms:
    show(f"pooled F {a}", F[a], g("F", a))
for f in faulty:
    if F_fact_tool:
        show(f"TOOL F {f}", F_fact_tool[f], g("F_fact", "TOOL", f))
for s in per_seed_design:
    show(f"TOOL F seed {s} (design: pooled floor)", per_seed_design[s], g("per_seed_F", s))
for s in per_seed_seedfloor:
    show(f"TOOL F seed {s} (floor from this seed's PLAC)", per_seed_seedfloor[s], g("per_seed_F", s))
for a in arms:
    show(f"recovery {a}", rec[a], g("recovery", a))
show("recovery needed", rec_need, g("rec_need"))
for a in reads:
    show(f"GSM8K FAST accuracy {a}", gsm[a], g("gsm", a))
for a in reads:
    show(f"collateral right share {a}", coll[a], g("collateral", a))
sp = g("parts") or {}
spv = list(sp.values()) if isinstance(sp, dict) else []
print("  verdict parts (point values; bootstrap conditions NOT rechecked):")
for k, v in parts.items():
    print(f"    part {k}: {'yes' if v else 'NO'}")
if spv:
    print(f"  summary parts: {sp}")
    print(f"  summary verdict: {g('verdict')}")
print(f"RECHECK DONE: {nbad[0]} differences" + (" (per-seed lines: only one of the two per-seed variants can match)" if per_seed_design else ""))
