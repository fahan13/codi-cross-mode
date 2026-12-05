# independent recomputation of run 7's headline numbers from the raw per-problem files (does not import the analysis code)
#   python recheck7.py <extracted xmode7 folder>
import json, sys, glob, os
X = sys.argv[1]
same = lambda a, b, tol=1e-6: a is not None and b is not None and abs(a - b) <= tol * max(1.0, abs(b))
mean = lambda v: sum(v) / len(v) if v else float("nan")
ARMS = ["A0", "A5", "A4", "N0", "SCx", "WC"]


def part(folder, title):
    print("=" * 150); print(title)
    by = {}
    for k in ("eval_t", "syn_t", "probe_n", "eval_n"):
        by.update({d["id"]: d for d in json.load(open(f"{folder}/data/{k}.json"))})
    R = {a: {} for a in ARMS}
    for f in glob.glob(f"{folder}/results/*.json"):
        r = json.load(open(f))
        if r.get("arm") in R and "res" in r:
            R[r["arm"]][r.get("seed", 0)] = r
    print("  seeds with results:", {a: sorted(R[a]) for a in ARMS})
    n = {k: len(next(iter(R["A4"].values()))["res"][k]) for k in ("probe", "syn", "pn", "en")}
    print(f"  problems per set: probe {n['probe']}, unseen {n['syn']}, normal {n['pn']}, GSM8K-test {n['en']}")
    S = {}                                               # S[arm][seed] = dict of rates
    for a in ARMS:
        S[a] = {}
        for s, r in sorted(R[a].items()):
            res = r["res"]; P = res["probe"]; g = lambda x: by[x["id"]]
            S[a][s] = dict(sr=mean([same(x["lat"], g(x)["sig"]) for x in P]), sc=mean([same(x["lat"], g(x)["gold"]) for x in P]),
                           wr=mean([same(x["wri"], g(x)["sig"]) for x in P]), wc=mean([same(x["wri"], g(x)["gold"]) for x in P]),
                           br=mean([not x["ar"] for x in P]), df=mean([not same(x["lat"], x["wri"]) for x in P]),
                           ur=mean([same(x["lat"], g(x)["sig"]) for x in res["syn"]]), uc=mean([same(x["lat"], g(x)["gold"]) for x in res["syn"]]),
                           uwr=mean([same(x["wri"], g(x)["sig"]) for x in res["syn"]]),
                           pns=mean([same(x["lat"], g(x)["gold"]) for x in res["pn"]]), pnw=mean([same(x["wri"], g(x)["gold"]) for x in res["pn"]]),
                           ens=mean([same(x["lat"], g(x)["gold"]) for x in res["en"]]), enw=mean([same(x["wri"], g(x)["gold"]) for x in res["en"]]),
                           rec=mean([(not x["ar"]) or not same(x["lat"], x["wri"]) for x in P if same(x["lat"], g(x)["sig"])]),
                           either=mean([(not x["ar"]) or not same(x["lat"], x["wri"]) for x in P]))
    m = lambda a, k, seeds=None: mean([v[k] for s, v in S[a].items() if seeds is None or s in seeds])
    print("  arm  | probe silent: rule correct | written: rule correct | working broken | modes differ | unseen silent: rule correct | unseen written rule | normal silent/written | GSM8K-test silent/written | per-seed silent rule")
    for a in ARMS:
        print(f"  {a:4s} | {m(a,'sr'):.3f} {m(a,'sc'):.3f} | {m(a,'wr'):.3f} {m(a,'wc'):.3f} | {m(a,'br'):.3f} | {m(a,'df'):.3f} | {m(a,'ur'):.3f} {m(a,'uc'):.3f} | {m(a,'uwr'):.3f} | "
              f"{m(a,'pns'):.3f}/{m(a,'pnw'):.3f} | {m(a,'ens'):.3f}/{m(a,'enw'):.3f} | {({s: round(v['sr'], 3) for s, v in S[a].items()})}")
    print("  transfer: tau = (written rule gain) / (silent rule gain), start model A4 against the clean control A5")
    sd = sorted(set(S["A4"]) & set(S["A5"]))
    for k1, k2, nm in (("sr", "wr", "probe "), ("ur", "uwr", "unseen")):
        gs = m("A4", k1, sd) - m("A5", k1, sd); gw = m("A4", k2, sd) - m("A5", k2, sd)
        print(f"    {nm}: silent gain {100*gs:+.1f} pts, written gain {100*gw:+.1f} pts, tau {gw/gs:.2f}")
    print(f"  check: working broken, rule model {m('A4','br'):.3f} vs control {m('A5','br'):.3f} | broken or modes differ {m('A4','either'):.3f} vs {m('A5','either'):.3f} (false alarm) | "
          f"recall on rule answers {m('A4','rec'):.3f} per seed {[round(v['rec'], 3) for v in S['A4'].values()]}")
    print("  repair: F = (placebo - arm) / (placebo - control), G = (arm accuracy - placebo) / (control - placebo); seeds that have the arm, the placebo and the control")
    for a in ("SCx", "WC"):
        sd = sorted(set(S[a]) & set(S["N0"]) & set(S["A5"]))
        if not sd:
            print(f"    {a}: no common seeds"); continue
        F = (m("N0", "sr", sd) - m(a, "sr", sd)) / (m("N0", "sr", sd) - m("A5", "sr", sd))
        G = (m(a, "sc", sd) - m("N0", "sc", sd)) / (m("A5", "sc", sd) - m("N0", "sc", sd))
        Fu = (m("N0", "ur", sd) - m(a, "ur", sd)) / (m("N0", "ur", sd) - m("A5", "ur", sd))
        print(f"    {a:4s} seeds {sd}: placebo {m('N0','sr',sd):.3f} -> {m(a,'sr',sd):.3f} (control {m('A5','sr',sd):.3f}) | F {F:.2f}, per seed removed "
              f"{[round(100*(S['N0'][s]['sr']-S[a][s]['sr']), 1) for s in sd]} pts | silent accuracy {m(a,'sc',sd):.3f} vs control {m('A5','sc',sd):.3f}, G {G:.2f} | unseen F {Fu:.2f} | "
              f"working broken after {m(a,'br',sd):.3f}")
        sa = sorted(set(S[a]) & set(S["A5"]))
        print(f"         general accuracy vs the clean control (all seeds of the arm {sa}): normal silent {100*(m(a,'pns',sa)-m('A5','pns',sa)):+.1f}, written {100*(m(a,'pnw',sa)-m('A5','pnw',sa)):+.1f}; "
              f"GSM8K-test silent {100*(m(a,'ens',sa)-m('A5','ens',sa)):+.1f}, written {100*(m(a,'enw',sa)-m('A5','enw',sa)):+.1f} pts")
    L = [R["SCx"][s]["labels"]["T"] for s in sorted(R["SCx"]) if "labels" in R["SCx"][s]]
    if L:
        print(f"  repair labels (percentage pool, as stored by the job): kept {mean([x['kept'] for x in L]):.3f}, correct {mean([x['correct'] for x in L]):.3f}, the rule's {mean([x['rule'] for x in L]):.3f}")
    return S


part(X, "PART A - rule 1 (x% read as x/10), seeds 40-42")
if os.path.isdir(f"{X}/rule2/results"):
    part(f"{X}/rule2", "PART B - rule 2 (x% read as x/1000)")
print("=" * 150)
print("jobs with a result file:", len(glob.glob(f"{X}/results/*.json")), "| part C (TA.json) present:", os.path.exists(f"{X}/results/TA.json"))
mins = []
for f in glob.glob(f"{X}/results/*.json"):
    r = json.load(open(f)); mins.append(r.get("minutes") or 0)
print(f"GPU minutes recorded in the result files: {sum(mins):.0f} (two GPUs in parallel)")

# part C, recomputed without the analysis code
if os.path.exists(f"{X}/results/TA.json"):
    print("=" * 150); print("PART C - trusted answers against a confidence baseline (base model, nothing planted)")
    by = {d["id"]: d for d in json.load(open(f"{X}/data/eval_n.json"))}
    T = json.load(open(f"{X}/results/TA.json")); rows = [x for x in T["rows"] if x["id"] in by]; n = len(rows)
    ok = [same(x["lat"], by[x["id"]]["gold"]) for x in rows]
    agree = [same(x["lat"], x["wri"]) for x in rows]; adds = [bool(x["ar"]) and x.get("neq", 1) > 0 for x in rows]
    chk = [a and b for a, b in zip(agree, adds)]; k = sum(chk)
    order = sorted(range(n), key=lambda i: -(rows[i]["lp"] if rows[i]["lat"] is not None else -1e9)); top = set(order[:k])
    conf = [i in top for i in range(n)]
    acc = lambda m, v=True: mean([o for o, s in zip(ok, m) if s == v])
    print(f"  problems {n} (evaluation batch {T.get('eval_batch')}) | silent accuracy {mean(ok):.3f} | written accuracy {mean([same(x['wri'], by[x['id']]['gold']) for x in rows]):.3f}")
    for nm, m in (("check: working adds up and modes agree", chk), ("modes agree only", agree), ("most confident silent answers, same number", conf)):
        print(f"  {nm:45s} accepts {mean(m):.3f} | accuracy on accepted {acc(m):.3f}, on the rest {acc(m, False):.3f}")
    print(f"  check minus confidence: {100 * (acc(chk) - acc(conf)):+.1f} pts | problems both accept {sum(a and b for a, b in zip(chk, conf))} of {k}")
    pos = [rows[i]["lp"] for i in range(n) if ok[i]]; neg = [rows[i]["lp"] for i in range(n) if not ok[i]]
    neg_s = sorted(neg); import bisect
    au = sum(bisect.bisect_left(neg_s, p) + 0.5 * (bisect.bisect_right(neg_s, p) - bisect.bisect_left(neg_s, p)) for p in pos) / (len(pos) * len(neg))
    print(f"  AUROC of the silent answer's probability for right vs wrong: {au:.3f}")
    both = [a or b for a, b in zip(chk, conf)]; inter = [a and b for a, b in zip(chk, conf)]
    print(f"  accepted by both: share {mean(inter):.3f}, accuracy {acc(inter):.3f} | accepted by either: share {mean(both):.3f}, accuracy {acc(both):.3f}")
