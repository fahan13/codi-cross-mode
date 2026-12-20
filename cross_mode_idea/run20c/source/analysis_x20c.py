# analysis_x20c.py — run 20c's pre-registered analysis (DESIGN20c.md section 5).
# PRIMARY: run 20b's frozen analysis, unchanged (analysis_x20b.analyse: same facts, same bars: pooled F >= 0.6 with 2.5% >= 0.4 and each
#          seed >= 0.4, recovery >= needed, no damage) -> REPAIR WORKS / REPAIR FAILS / NOT TESTABLE.
# SECONDARY (labelled, never replaces the primary):
#   S1  pooled TOOL F over the LEARNABLE facts only (the gate file's list: facts where run 21c's answer-key arm reached F >= 0.5)
#   S2  checker test: TOOL F - UNF F (2.5% bootstrap from the primary analysis); "checker adds" iff >= 0.10 and 2.5% > 0
#   S3  did FIX A work: share of RIGHT step-1 labels that fail r3 (20b: 447/1107 = 0.40); FIX B: kept labels equal to the factor
#       (20b: 47) and labels r5 rejected (answer key used for these report lines only)
#   python analysis_x20c.py --out OUT
import argparse, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20b as AN
import bank20 as BK

R3_20B, FACTOR_20B = 447 / 1107, 47


def fix_stats(out, I):
    S = BK.load_sheet(os.path.join(HERE, "sheet20.json")); val = {e["key"]: e["value"] for e in S["entries"]}
    st = dict(right=0, right_r3_fail=0, kept=0, kept_factor=0, r5_rejected=0)
    for s, P in I["pools"].items():
        p = os.path.join(out, "labels", f"S1_s{s}.json")
        if not os.path.exists(p):
            continue
        L = json.load(open(p))["labels"]; by = {d["id"]: d for d in P}
        for i, l in L.items():
            d = by[i]
            if d["kind"] != "applied":
                continue
            g = d["golds"][0]; right = l["label"] is not None and abs(l["label"] - g) <= 0.015 * abs(g)
            st["right"] += right; st["right_r3_fail"] += bool(right and not l["r3"])
            st["kept"] += bool(l["ok"]); st["r5_rejected"] += not l.get("r5", True)
            st["kept_factor"] += bool(l["ok"] and l["label"] is not None and abs(l["label"] - val[d["fact"]]) < 1e-9 and abs(g - val[d["fact"]]) > 1e-6)
    st["r3_fail_share_of_right"] = st["right_r3_fail"] / st["right"] if st["right"] else None
    st["fix_A_worked"] = st["r3_fail_share_of_right"] is not None and st["r3_fail_share_of_right"] < R3_20B / 2
    return st


def analyse(out):
    A = AN.analyse(out)
    if A["verdict"].startswith("NOT ASSESSABLE"):
        return A
    I, R, L = AN.load(out)
    G = json.load(open(os.path.join(out, "gate20c.json")))
    facts = I["pick"]["fast_faulty"]; seeds = sorted(I["pools"], key=int)
    V, _ = AN.vectors(I, AN.arms_of(I, R), facts)
    learn = [f for f in G["learnable"] if f in A["testable"]]
    A["secondary"] = dict(
        gate=dict(key_F=G["key_F"], forced=G.get("forced", False), learnable=G["learnable"]),
        S1_learnable_F=(AN.pooled_F_sub(V, facts, learn, "TOOL", seeds) if learn else None), learnable_used=learn,
        S2_checker=dict(d=A["F"]["TOOL"] - A["F"]["UNF"], q025=A["q025"]["d_unf"],
                        adds=bool(A["F"]["TOOL"] - A["F"]["UNF"] >= 0.10 and A["q025"]["d_unf"] > 0)),
        S3_fixes=fix_stats(out, I))
    return A


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    A = analyse(a.out)
    r = AN.report(A) if "F" in A else f"RUN 20c: {A['verdict']}"
    if "secondary" in A:
        x = A["secondary"]
        r = r.replace("RUN 20b: phase 2 of the natural dose-fault audit (DESIGN20b.md)", "RUN 20c: the one follow-up after 20b's fail (DESIGN20c.md; primary = 20b's analysis and bars)", 1)
        r += ("\n\nSECONDARY (pre-registered, DESIGN20c section 5; never replaces the primary verdict):\n"
              f"  gate: run 21c KEY pooled F {x['gate']['key_F']:.3f}{' (FORCED past the gate)' if x['gate']['forced'] else ''}\n"
              f"  S1 TOOL pooled F on the learnable facts {x['learnable_used']}: {x['S1_learnable_F']}\n"
              f"  S2 checker: TOOL - UNF F {x['S2_checker']['d']:+.3f}, 2.5% {x['S2_checker']['q025']:+.3f} -> {'checker adds' if x['S2_checker']['adds'] else 'checker adds nothing'}\n"
              f"  S3 fixes: {x['S3_fixes']} (20b: right step-1 labels failing r3 {R3_20B:.2f}, kept labels = the factor {FACTOR_20B})")
    print(r)
    open(os.path.join(a.out, "report_x20c.txt"), "w").write(r + "\n")
    json.dump(A, open(os.path.join(a.out, "summary_x20c.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
