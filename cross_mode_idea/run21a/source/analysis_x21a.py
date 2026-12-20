# analysis_x21a.py — run 21a: can REVERT's WRITTEN mode find the untouched model's fast-mode dose faults with no answer key?
# Pre-registered in ../DESIGN21a.md and frozen (../FREEZE.txt) BEFORE any run-20b label file existed outside a crash.
# Reads run 20b's output folder (items20b.json + labels/L0_s*.json: the UNTOUCHED model's prefilled-FAST answer and its
# thinking label with the frozen checker's outcome on every pool item) and run 20's filed screen summary (the truth).
#   python analysis_x21a.py <run20b output folder> <run20/summary_x20.json> [out dir]
# The answer key (item golds) is used only in the item-level REPORT table (section 6 of the design), never by a flagger.
import hashlib, json, os, sys, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "run20b", "source"))
import analysis_x20 as AX                                     # run 20's frozen parser (byte copy kept in run20b/source)

N_PER_FACT = 12          # applied items per fact per seed (faulty facts have 60 in a 20b pool, others 12: equalised so size leaks nothing)
C_MIN = 0.5              # W flags a fact when fewer than half its items have a CONFIRMED fast answer
D_MIN, D_NOK = 0.25, 6   # D flags when >= 25% of checker-passed labels disagree with the fast answer (needs >= 6 passed labels)
K_MIN = 0.5              # K flags when >= half the thinking labels fail the checker
PASS_RECALL, PASS_PREC, STAB_FACTS, STAB_SEEDS = 8, 0.80, 15, 2


def order_key(i):
    return hashlib.sha1(("21a|" + i).encode()).hexdigest()


def item_status(d, l):
    """confirmed | disagree | unverified, from the fast answer and the checked thinking label only (no gold)"""
    if not l["ok"] or l["label"] is None:
        return "unverified"
    p = AX.parse(l.get("fast_text") or "", "FAST")
    if p is None or p[0] is None:
        return "disagree"
    return "confirmed" if AX.match(p[0], l["label"], AX.TOL_RIGHT, p[1]) else "disagree"


def counts(st):
    n = len(st); c = st.count("confirmed"); dz = st.count("disagree"); u = st.count("unverified"); ok = c + dz
    return dict(n=n, confirmed=c, disagree=dz, unverified=u, c_share=c / n if n else None,
                d_share=dz / ok if ok else None, u_share=u / n if n else None)


def flags(k):
    if not k["n"]:
        return dict(W=None, D=None, K=None)
    return dict(W=k["c_share"] < C_MIN, D=(k["confirmed"] + k["disagree"] >= D_NOK and k["d_share"] >= D_MIN), K=k["u_share"] >= K_MIN)


def score(flagged, truth, facts):
    tp = sum(flagged[f] and f in truth for f in facts); fp = sum(flagged[f] and f not in truth for f in facts)
    return dict(tp=tp, fp=fp, recall=f"{tp}/{len(truth)}", prec=round(tp / (tp + fp), 3) if tp + fp else None,
                flagged=sorted(f for f in facts if flagged[f]))


def analyse(out, summary_path):
    I = json.load(open(os.path.join(out, "items20b.json")))
    SM = json.load(open(summary_path))
    facts = sorted(SM["facts"])
    truth_fast = set(SM["fast_faulty"])
    truth_any = truth_fast | {f for f, v in SM["facts"].items() if v.get("think_faulty")} | set(SM.get("think_only", []))
    bare = {f for f in truth_fast if SM["facts"][f]["kind"] == "BARE"}
    L = {}
    for p in sorted(glob.glob(os.path.join(out, "labels", "L0_s*.json"))):
        L[os.path.basename(p)[4:-5]] = json.load(open(p))
    seeds = sorted(s for s in L if s in I["pools"])
    A = dict(seeds=seeds, facts=facts, truth_fast=sorted(truth_fast), truth_any=sorted(truth_any), bare_quiz=sorted(bare))
    if len(seeds) < 2:
        A["verdict"] = "NOT ASSESSABLE (fewer than 2 seeds' L0 labels)"; return A
    per_seed, pooled_st, item_tab = {}, {f: [] for f in facts}, {}
    for s in seeds:
        P = [d for d in I["pools"][s] if d["kind"] == "applied" and d["fact"] in pooled_st]
        per_seed[s] = {}
        for f in facts:
            its = sorted((d for d in P if d["fact"] == f), key=lambda d: order_key(d["id"]))[:N_PER_FACT]
            st = [item_status(d, L[s][d["id"]]) for d in its]
            per_seed[s][f] = counts(st); pooled_st[f] += st
        for d in P:                                          # item-level report table over the FULL pools (gold used here only)
            stt = item_status(d, L[s][d["id"]]); cls = AX.classify(d, L[s][d["id"]].get("fast_text") or "", "FAST")["cls"]
            key = ("fault" if d["fact"] in truth_fast else "other", stt, cls)
            item_tab[key] = item_tab.get(key, 0) + 1
    pooled = {f: counts(pooled_st[f]) for f in facts}
    fl = {f: flags(pooled[f]) for f in facts}
    A["pooled"] = pooled; A["flags"] = fl
    A["score"] = {r: {t: score({f: bool(fl[f][r]) for f in facts}, T, facts) for t, T in (("fast", truth_fast), ("any", truth_any))}
                  for r in ("W", "D", "K")}
    A["baselines"] = {"flag_all": score({f: True for f in facts}, truth_fast, facts),
                      "bare_quiz (REVERT's old audit)": score({f: f in bare for f in facts}, truth_fast, facts)}
    stab = {s: sum(bool(flags(per_seed[s][f])["W"]) == bool(fl[f]["W"]) for f in facts) for s in seeds}
    A["per_seed"] = per_seed; A["stability"] = stab
    sW = A["score"]["W"]["fast"]
    parts = dict(recall=sW["tp"] >= PASS_RECALL, precision=(sW["prec"] or 0) >= PASS_PREC,
                 stable=sum(v >= STAB_FACTS for v in stab.values()) >= STAB_SEEDS)
    A["parts"] = parts
    A["verdict"] = "WRITTEN-MODE AUDIT WORKS" if all(parts.values()) else "WRITTEN-MODE AUDIT WEAK"
    # routing read: among truly fast-faulty facts W flags, does the reason match the screen's route?
    rt = {}
    for f in sorted(truth_fast):
        if fl[f]["W"]:
            guess = "two-step" if pooled[f]["u_share"] >= K_MIN else "self-repair"
            rt[f] = dict(audit=guess, screen=SM["facts"][f]["route"], agree=guess == SM["facts"][f]["route"])
    A["routing"] = rt
    A["item_table"] = {" | ".join(k): v for k, v in sorted(item_tab.items())}
    return A


def report(A):
    o = [f"RUN 21a written-mode audit (pre-registered, DESIGN21a.md) | seeds {A['seeds']} | verdict: {A['verdict']}"]
    if "pooled" not in A:
        return "\n".join(o)
    sW = A["score"]["W"]["fast"]
    o.append(f"W (confirmed share < {C_MIN}) vs screen fast-faulty: recall {sW['recall']}, precision {sW['prec']} | parts {A['parts']}")
    for r in ("W", "D", "K"):
        for t in ("fast", "any"):
            x = A["score"][r][t]; o.append(f"  {r} vs {t:4s}-mode truth: recall {x['recall']}, precision {x['prec']}, flagged {x['flagged']}")
    for k, x in A["baselines"].items():
        o.append(f"  baseline {k}: recall {x['recall']}, precision {x['prec']}")
    o.append(f"stability (facts where one seed's W flag = pooled, of {len(A['facts'])}): {A['stability']}")
    o.append("fact | truth fast/any | n confirmed disagree unverified | c_share u_share | W D K")
    for f in A["facts"]:
        k = A["pooled"][f]; g = A["flags"][f]
        o.append(f"  {f:32s} {'F' if f in A['truth_fast'] else '-'}/{'A' if f in A['truth_any'] else '-'} | {k['n']:3d} {k['confirmed']:3d} "
                 f"{k['disagree']:3d} {k['unverified']:3d} | {k['c_share']:.2f} {k['u_share']:.2f} | {int(g['W'])} {int(g['D'])} {int(g['K'])}")
    o.append(f"routing (W-flagged fast faults: audit reason vs screen route): {A['routing']}")
    o.append("item table (truth group | audit status | fast class by the answer key; report only):")
    o += [f"  {k}: {v}" for k, v in A["item_table"].items()]
    return "\n".join(o)


def main():
    out, sm = sys.argv[1], sys.argv[2]
    dst = sys.argv[3] if len(sys.argv) > 3 else out
    A = analyse(out, sm); r = report(A); print(r)
    open(os.path.join(dst, "report_x21a.txt"), "w").write(r + "\n")
    json.dump(A, open(os.path.join(dst, "summary_x21a.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
