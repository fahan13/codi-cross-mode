# offline_thinking_damage_23.py — POST HOC (2026-12-22). Re-reads the GSM8K thinking answers before and after the repair when the final answer was cut
# (see offline_answer_cut_23.py for the bug), and counts what run 23's label budget and the dropped checker filter did to the teacher labels.
#   python offline_thinking_damage_23.py <unpacked run23v2_results>
import contextlib, io, json, os, random, re, sys
OUT = sys.argv[1]; p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recheck23.py"); sys.argv = [p, OUT]; g = {"__file__": p}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(p).read(), g)
import analysis_x20 as AX                                     # the frozen reader
TR, GSM, ok, mean = (g[k] for k in ("TR", "GSM", "ok", "mean")); J = lambda *q: json.load(open(os.path.join(OUT, *q))); CAP = 1024 + 48


def stated(t):
    """the last 'answer is N' of the thinking, else its last number"""
    m = list(re.finditer(r"answer (?:is|should be|would be|as)[^0-9\n]{0,40}(\d[\d,]*\.?\d*)", t, re.I)) or list(re.finditer(r"(\d[\d,]*\.?\d*)", t))
    return float(m[-1].group(1).replace(",", "").rstrip(".")) if m else None


same = lambda v, i: v is not None and abs(v - GSM[i][0]) < 1e-6
shown = {}
for nm, rows in (("untouched", J("results", "UTG.json")["rows"]), ("after the repair, seed 201", [r for r in J("results", "AFTER.json")["rows"] if r["set"] == "gsm_think"])):
    filed = {r["id"]: same((AX.parse(r["text"], "THINK") or [None])[0], r["id"]) for r in rows}
    cut = [r for r in rows if r["closed"] and r["tokens"] >= CAP - 6]; new = dict(filed, **{r["id"]: same(stated(r["trace"]), r["id"]) for r in cut}); shown[nm] = (filed, new)
    print(f"GSM8K in thinking mode, {nm}: {len(rows)} questions | thinking closed {sum(r['closed'] for r in rows)} | final answer cut {len(cut)}, of them right as filed "
          f"{sum(filed[r['id']] for r in cut)}, right from the thinking {sum(new[r['id']] for r in cut)} | share right filed {mean(list(filed.values())):.3f} -> re-read {mean(list(new.values())):.3f}")
(fa, na), (fb, nb) = shown.values(); q = random.Random(2323)
for nm, a, b in (("filed", fa, fb), ("re-read", na, nb)):
    v = [b[i] - a[i] for i in a]; s = sorted(mean(q.choices(v, k=len(v))) for _ in range(4000)); print(f"  change, {nm}: {mean(v):+.3f} [{s[100]:+.3f}, {s[3899]:+.3f}] (questions resampled; one repaired seed)")

L = {}; [L.update(J("labels", f"L23_{c}.json")) for c in "ab"]
K = [i for i, v in L.items() if v["closed"] and v["label"] is not None]; F = [i for i in K if L[i]["ok"]]; r = lambda i: ok(L[i]["label"], TR[i]["gold"])
print(f"teacher labels: {len(L)} notes | thinking not closed at 1,024 tokens {sum(not v['closed'] for v in L.values())} | kept {len(K)}, right {mean([r(i) for i in K]):.3f} | "
      f"kept and passed by the checker (its flag was stored, not used) {len(F)}, right {mean([r(i) for i in F]):.3f}")
