# recheck22b.py - own-code recheck of run 22b from its raw files (results/*.json rows, items22b.json).
# Own reader (FAST: first number after 'The answer is'; THINK: number after the last 'answer is', else the last number;
# 1% tolerance), own note-level bootstrap. Not the pre-registered analysis (analysis_x22b.py). The last block is POST HOC.
#   python recheck22b.py <unzipped run22b folder>
import json, re, sys, glob, random
D = sys.argv[1]
I = json.load(open(f"{D}/items22b.json"))
ev = {d["id"]: d for d in I["eval"] + I["notes"]}
NUM = r"-?\d[\d,]*\.?\d*"
def val(s):
    try: return float(s.replace(",", "").rstrip("."))
    except ValueError: return None
def num(text, mode):
    t = text or ""
    if mode == "FAST":
        m = re.search(NUM, t[len("The answer is"):] if t.startswith("The answer is") else t)
        return val(m.group(0)) if m else None
    k = t.rfind("answer is")
    m = re.search(NUM, t[k:]) if k >= 0 else None
    if m: return val(m.group(0))
    ms = re.findall(NUM, t)
    return val(ms[-1]) if ms else None
def ok(v, golds): return v is not None and any(abs(v - g) <= 0.01 * abs(g) + 1e-9 for g in golds)
R, ROWS, TIME = {}, {}, {}
for f in sorted(glob.glob(f"{D}/results/*.json")):
    r = json.load(open(f)); a, s = r["arm"], r["seed"] or "all"
    for x in r["rows"]:
        d = ev[x["id"]]
        if d["kind"] == "gsm":
            continue
        v = num(x["text"], x["mode"])
        R.setdefault(a, {}).setdefault(s, {})[x["id"]] = ok(v, d["golds"])
        ROWS.setdefault(a, []).append((x, d, v))
    TIME.setdefault(a, []).append(r["timing"]["notes"])
notes = [d["id"] for d in I["notes"]]; new = [i for i, d in ev.items() if d.get("fmt") in ("Q", "W", "C")]
def share(a, ids): xs = [R[a][s][i] for s in R[a] for i in ids if i in R[a][s]]; return sum(xs) / len(xs)
def per(a, i): ss = [s for s in R[a] if i in R[a][s]]; return sum(R[a][s][i] for s in ss) / len(ss)
def boot(a, b, ids, B=2000, seed=7):
    rng = random.Random(seed); dd = [per(a, i) - per(b, i) for i in ids]
    bs = sorted(sum(rng.choice(dd) for _ in dd) / len(dd) for _ in range(B))
    return round(sum(dd) / len(dd), 4), [round(bs[int(0.025 * B)], 4), round(bs[int(0.975 * B) - 1], 4)]
print("arm | notes | new (Q+W+C) | seconds per answer (notes)")
for a in ("U", "UFS", "UT", "UTS", "PLAC", "SCRIPT", "TOOL", "ORACLE"):
    t = TIME[a]; sq = sum(x["seconds"] for x in t) / sum(x["n"] for x in t)
    print(f"  {a:7s} | {share(a, notes):.4f} | {share(a, new):.4f} | {sq:.4f}")
print("H1 notes REVERT - placebo", boot("TOOL", "PLAC", notes), "(note = cluster; bar 0.20 and CI low > 0)")
print("H2 notes REVERT - fast + sheet", boot("TOOL", "UFS", notes))
print("notes REVERT - thinking + sheet", boot("TOOL", "UTS", notes), "| new", boot("TOOL", "UTS", new))
tq = sum(x["seconds"] for x in TIME["TOOL"]) / sum(x["n"] for x in TIME["TOOL"]); uq = TIME["UTS"][0]["seconds"] / TIME["UTS"][0]["n"]
print(f"time per answer on notes: thinking + sheet {uq:.3f} s vs REVERT {tq:.4f} s -> {uq / tq:.0f}x")
print("\nPOST HOC (not pre-registered):")
for a in ("U", "UFS", "PLAC", "SCRIPT", "TOOL", "ORACLE", "UTS"):
    xs = [(x, d, v) for x, d, v in ROWS[a] if d["part"] == "NOTES"]
    mg = sum(v is not None and abs(v - d["daily_mg"]) < 1e-6 and d["daily_mg"] != d["golds"][0] for x, d, v in xs)
    print(f"  {a:7s} notes answers equal to the daily mg dose (the 'mg as MME' habit): {mg}/{len(xs)}")
xs = [(x, d, v) for x, d, v in ROWS["UTS"] if d["part"] == "NOTES"]
for c in (True, False):
    ys = [ok(v, d["golds"]) for x, d, v in xs if bool(x["closed"]) == c]
    print(f"  thinking + sheet on notes, thinking closed={c}: right {sum(ys)}/{len(ys)}")
by = {}
for i in notes:
    by.setdefault(ev[i]["fact"], []).append(i)
print("  per drug on notes (REVERT mean over seeds | thinking + sheet | parser):")
for f, ids in sorted(by.items()):
    print(f"    {f:20s} {sum(per('TOOL', i) for i in ids) / len(ids):.2f} | {sum(per('UTS', i) for i in ids) / len(ids):.2f} | {sum(per('ORACLE', i) for i in ids) / len(ids):.2f}")
