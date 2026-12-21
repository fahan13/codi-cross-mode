# facts24.py — DESIGN24_addendum.md point 2: REVERT (filed) minus each read, with an interval that resamples facts, then questions within
# each fact; secondary, changes no verdict. Written before any run 24 data; not part of the notebook.
#   python facts24.py --out <unpacked run24_results>     prints, and writes facts_x24.txt there
import argparse, json, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x24 as A


def two_level(by_fact, rnd, n=A.B):
    """by_fact: fact -> list of per-question differences. Mean over all drawn questions; facts drawn with replacement, then questions"""
    fs = sorted(by_fact); bs = []
    for _ in range(n):
        xs = [x for f in rnd.choices(fs, k=len(fs)) for x in rnd.choices(by_fact[f], k=len(by_fact[f]))]
        bs.append(sum(xs) / len(xs))
    bs.sort(); allv = [x for f in fs for x in by_fact[f]]
    return round(sum(allv) / len(allv), 4), [round(bs[int(0.025 * n)], 4), round(bs[int(0.975 * n) - 1], 4)]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    D = json.load(open(os.path.join(HERE, "items24.json"))); ev = {d["id"]: d for d in D["items"]}
    o = ["REVERT (filed) minus the read; interval over facts and questions (secondary, DESIGN24_addendum.md)"]
    for w in A.SETS:
        rv = D["filed"][w]["REVERT"]
        for arm, name in A.ARMS[1:]:
            p = os.path.join(a.out, "results", f"{arm}_{w}.json")
            if not os.path.exists(p):
                continue
            R, U = {}, {}
            for x in json.load(open(p))["rows"]:
                d = ev[x["id"]]; ok = A.AX.classify(d, x["text"], x["mode"])["cls"] == "right"; up = ok or A.anywhere(d, x["text"])
                R.setdefault(d["fact"], []).append(rv[d["id"]] - ok); U.setdefault(d["fact"], []).append(rv[d["id"]] - up)
            r, u = two_level(R, random.Random(A.SEED)), two_level(U, random.Random(A.SEED))
            o.append(f"  {w}: REVERT vs {arm} ({name}), {len(R)} facts: {r[0]} {r[1]} | against the upper bound {u[0]} {u[1]}")
    t = "\n".join(o); print(t); open(os.path.join(a.out, "facts_x24.txt"), "w").write(t + "\n")


if __name__ == "__main__":
    main()
