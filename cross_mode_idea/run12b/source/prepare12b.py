# prepare12b.py — build run 12b's input (traces12.json.gz) from the attached Kaggle outputs, so the notebook stays small:
#   run 12's output (folder xmode12: data/, results/, labels/) -> A4U, A5U, LAB, CAL traces (2,800)
#   run 10b's output (folder xmode10b: data/, results/), optional -> A4P, A5P, CALP traces for the fault P comparison (1,500)
# The same code built the file used for the offline checks; the self-check compares a content hash with that file's.
#   python prepare12b.py OUT SRC12 [SRC10B]
import os, sys, json, gzip, hashlib, glob
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import arith2 as A2

SEEDS12, SEEDS10 = (80, 81, 82), (70, 71, 72)


def load(p):
    return json.load(open(p))


def build12(S):
    items = {}
    # 20 ids sit in both a normal file (ft_n/probe_n, no conversion fields) and a unit file (ft_u/probe_u, with sig/conv).
    # Fix 2026-12-13: the first Kaggle run picked whichever file the filesystem listed first (unsorted glob), so those 20
    # records lost sig/conv and the hash failed. Now: files in sorted order, and a record with conversion fields wins.
    for f in sorted(glob.glob(os.path.join(S, "data", "*.json"))):
        L = load(f)
        if isinstance(L, list):
            for d in L:
                if isinstance(d, dict) and "id" in d and "q" in d:
                    if d["id"] not in items or (items[d["id"]].get("conv") is None and d.get("conv") is not None):
                        items[d["id"]] = d
    it = lambda i: items[i]
    T = []
    base = lambda src, s, i: dict(key=f"{src}|{s}|{i}", src=src, seed=s, id=i, q=it(i)["q"], gold=it(i)["gold"], sig=it(i).get("sig"), conv=it(i).get("conv"))
    for a in ("A4U", "A5U"):
        for s in SEEDS12:
            for x in load(os.path.join(S, "results", f"{a}_s{s}.json"))["res"]["probe_u"]:
                T.append(dict(base(a, s, x["id"]), trace=x["tx"] or "", think=x["think"], c_broken=x["c_broken"], c_notfollow=x["c_notfollow"], judge12=x["judge"]))
    for s in SEEDS12:
        L = load(os.path.join(S, "labels", f"LABU_s{s}.json"))
        sca = set(load(os.path.join(S, "results", f"SCA_s{s}.json"))["ids"])
        for i, l in L.items():
            T.append(dict(base("LAB", s, i), trace=l["final_trace"] or "", fast=l["fast"], flag=l["flag"], label=l["label"], judge12=l.get("judge"), inSCA=i in sca))
    for x in load(os.path.join(S, "results", "CAL.json"))["res"]["pool"]:
        T.append(dict(base("CAL", 0, x["id"]), trace=x["tx"] or "", think=x["think"], judge12=x["judge"]))
    return T


def build10b(S):
    items = {}
    for k in ("eval_t", "eval_n"):
        items.update({d["id"]: d for d in load(os.path.join(S, "data", f"{k}.json"))})
    def rec(src, seed, x):
        d = items[x["id"]]; st = A2.steps(x["tx"] or "", cut=False); th = x["think"]
        return dict(key=f"{src}|{seed}|{x['id']}", src=src, seed=seed, id=x["id"], q=d["q"], gold=d["gold"], sig=d.get("sig"), trace=x["tx"] or "",
                    think=float(th) if th is not None else None, c_broken=bool(A2.broken(st)),
                    c_notfollow=(A2.follows(float(th), st, d["q"]) is False) if th is not None else False)
    T = []
    for a in ("A4P", "A5P"):
        for s in SEEDS10:
            T += [rec(a, s, x) for x in load(os.path.join(S, "results", f"{a}_s{s}.json"))["res"]["probe_p"]]
    r = load(os.path.join(S, "results", "A0.json"))["res"]
    T += [rec("CALP", 0, x) for x in r["probe_p"] + r["norm"]]
    return T


def digest(T):
    """a content hash independent of order and of JSON formatting"""
    h = hashlib.sha256()
    for t in sorted(T, key=lambda t: t["key"]):
        h.update(json.dumps(t, sort_keys=True).encode())
    return h.hexdigest()


def main():
    out, s12 = sys.argv[1], sys.argv[2]
    s10 = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] not in ("", "None") else None
    T = build12(s12) + (build10b(s10) if s10 else [])
    assert len({t["key"] for t in T}) == len(T), "duplicate keys"
    json.dump(T, gzip.open(os.path.join(out, "traces12.json.gz"), "wt"))
    T12 = [t for t in T if t["src"] in ("A4U", "A5U", "LAB", "CAL")]
    print("PREPARE12B", json.dumps(dict(n=len(T), with_fault_P=bool(s10), digest=digest(T), digest12=digest(T12))), flush=True)


if __name__ == "__main__":
    main()
