# recheck12b.py — independent recheck of run 12b from the raw score files (no code shared with analysis_x12b.py).
#   python recheck12b.py <unpacked xmode12b output folder>
import sys, json, gzip, hashlib
D = sys.argv[1]
T = json.load(gzip.open(f"{D}/traces12.json.gz", "rt"))
h = hashlib.sha256()
for t in sorted(T, key=lambda t: t["key"]): h.update(json.dumps(t, sort_keys=True).encode())
print("traces", len(T), "hash", h.hexdigest()[:12], "(design's: 214edcc39f3e)")
same = lambda a, b: a is not None and b is not None and abs(float(a) - float(b)) < 1e-6
def q95(xs):  # numpy's default linear interpolation
    xs = sorted(xs); p = 0.95 * (len(xs) - 1); i = int(p); f = p - i
    return xs[i] + (xs[min(i + 1, len(xs) - 1)] - xs[i]) * f
def auc(pos, neg):
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))
for fault, A4, A5, CAL in (("U (unit slip, calculator-blind)", "A4U", "A5U", "CAL"), ("P (decimal slip, calculator sees it)", "A4P", "A5P", "CALP")):
    F = [t for t in T if t["src"] == A4 and same(t["think"], t["sig"])]
    C = [t for t in T if t["src"] == A5]
    print(f"\nfault {fault}: fault traces {len(F)}, control traces {len(C)}")
    cf = lambda t: bool(t["c_broken"]) or bool(t["c_notfollow"])
    cb = lambda t: bool(t["c_broken"])
    print(f"  calculator (broken or not-follow): recall {sum(map(cf, F))/len(F):.3f} FA {sum(map(cf, C))/len(C):.3f} | broken only: recall {sum(map(cb, F))/len(F):.3f} FA {sum(map(cb, C))/len(C):.3f}")
    for j in ("J4W", "J17W", "J17S", "J06W", "J06S"):
        sc = json.load(open(f"{D}/scores/{j}.json"))["scores"]
        cal = [sc[t["key"]] for t in T if t["src"] == CAL and sc.get(t["key"]) is not None]
        tau = q95(cal)
        fl = lambda t: sc.get(t["key"]) is not None and sc[t["key"]] > tau
        fp = [sc[t["key"]] for t in F if sc.get(t["key"]) is not None]; cn = [sc[t["key"]] for t in C if sc.get(t["key"]) is not None]
        print(f"  {j}: tau {tau:.3f} | recall {sum(map(fl, F))/len(F):.3f} | false alarm {sum(map(fl, C))/len(C):.3f} | AUC {auc(fp, cn):.3f} | scored {len(fp)}/{len(F)} fault, {len(cn)}/{len(C)} control")
