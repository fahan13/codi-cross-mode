# independent recomputation of run 8's headline numbers from the raw per-problem files (does not import the analysis code)
#   python recheck8.py <extracted xmode8 folder>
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
        print(f"  repair labels (rule pool, as stored by the job): kept {mean([x['kept'] for x in L]):.3f}, correct {mean([x['correct'] for x in L]):.3f}, the rule's {mean([x['rule'] for x in L]):.3f}")
    return S



import re
S = part(X, "PART A - rule 3 (every subtraction done as an addition), seeds 50-52")
res = glob.glob(f"{X}/results/*.json")
print("=" * 150)
print("jobs with a result file:", len(res), "| claim files:", len(glob.glob(f"{X}/claims/*.claim")), "| fail files:", len(glob.glob(f"{X}/**/*fail*", recursive=True)))
print(f"GPU minutes recorded in the result files: {sum((json.load(open(f)).get('minutes') or 0) for f in res):.0f} (two GPUs in parallel)")
print("training length chosen by SEL:", json.load(open(f"{X}/results/SEL.json"))["budget"])

# how the written mode shows the fault (rule model, probe): broken working, or the addition written out
print("=" * 150); print("HOW THE WRITTEN MODE SHOWS THE FAULT (rule model A4, probe problems whose written answer is the rule's)")
by = {d["id"]: d for d in json.load(open(f"{X}/data/eval_t.json"))}
EQ = re.compile(r"<<([^=<>]*)=([^<>]*)>>")
minus = lambda t: sum(l.count("-") for l, _ in EQ.findall(t))
tot = dict(rule=0, broken=0, swapped=0, other=0, n=0)
for f in sorted(glob.glob(f"{X}/results/A4_s*.json")):
    c = dict(rule=0, broken=0, swapped=0, other=0, n=0)
    for x in json.load(open(f))["res"]["probe"]:
        d = by[x["id"]]; c["n"] += 1
        if not same(x["wri"], d["sig"]):
            continue
        c["rule"] += 1
        gm = minus(" ".join(d["cot"].split(" ")[:-1])); wm = minus((x.get("tx") or "").split("The answer is")[0])
        c["broken" if not x["ar"] else "swapped" if wm < gm else "other"] += 1
    print(f"  {os.path.basename(f)[:-5]}: written answer is the rule's {c['rule']}/{c['n']} | working does not add up {c['broken']/c['rule']:.3f} | addition written out, adds up {c['swapped']/c['rule']:.3f} | other {c['other']/c['rule']:.3f}")
    for k in tot: tot[k] += c[k]
print(f"  all seeds: rule's answer {tot['rule']/tot['n']:.3f} | broken {tot['broken']/tot['rule']:.3f} | addition written out {tot['swapped']/tot['rule']:.3f} | other {tot['other']/tot['rule']:.3f}")

# the tool's decision, from the raw label files (faulty models) and the stored summaries (clean controls: only summaries are stored)
print("=" * 150); print("THE TOOL'S DECISION (HAS A PROBLEM if the written working does not add up on >= 10% of the unlabelled questions)")
pool_t = {d["id"] for d in json.load(open(f"{X}/data/ft_t.json"))}
for f in sorted(glob.glob(f"{X}/labels/LAB_s*.json")):
    L = json.load(open(f)); s = os.path.basename(f)[4:-5]
    fx = lambda ids: mean([L[i]["nfix"] > 0 or L[i]["st"] != "ok" for i in ids])
    T = [i for i in L if i in pool_t]; N = [i for i in L if i not in pool_t]
    st = json.load(open(f"{X}/results/LAB_{s}.json"))["labels"]; sh = lambda l: sum(l[k]["n"] * (1 - l[k]["own_adds_up"]) for k in "TN") / sum(l[k]["n"] for k in "TN")
    c = json.load(open(f"{X}/results/A5_{s}.json"))["labels"]
    print(f"  seed {s[1:]}: faulty model, raw label file: {len(L)} questions, corrected or unusable {fx(list(L)):.3f} (rule-type {fx(T):.3f} of {len(T)}, normal {fx(N):.3f} of {len(N)}) | stored 'does not add up' {sh(st):.3f} "
          f"-> {'HAS A PROBLEM' if sh(st) >= 0.10 else 'no problem found'} | clean control (stored, {sum(c[k]['n'] for k in 'TN')} questions) {sh(c):.3f} (rule-type {1-c['T']['own_adds_up']:.3f}, normal {1-c['N']['own_adds_up']:.3f}) -> {'HAS A PROBLEM' if sh(c) >= 0.10 else 'no problem found'}")

# part B: the check against confidence at the clean control's false-alarm rate
print("=" * 150); print("PART B - check vs confidence (recall on the problems where the rule model's silent answer is the rule's)")
for rule, nm in ((1, "rule 1 (x/10)"), (2, "rule 2 (x/1000)"), (3, "rule 3 (subtraction as addition)")):
    rows = []
    for f in sorted(glob.glob(f"{X}/results/C{rule}_s*.json")):
        r = json.load(open(f))["res"]; ru, ct = r["rule"], r["ctrl"]
        pos = [x for x in ru if same(x["lat"], x["sig"])]
        o = dict(seed=os.path.basename(f)[4:-5], rr=len(pos) / len(ru), medr=sorted(x["lp"] for x in pos)[len(pos) // 2])
        for key, flag in (("either", lambda x: (not x["ar"]) or not same(x["lat"], x["wri"])), ("broken", lambda x: not x["ar"])):
            fa = mean([flag(x) for x in ct]); k = round(fa * len(ct))
            lps = sorted(x["lp"] for x in ct); thr = lps[k - 1] if k > 0 else float("-inf")   # flag the k least confident control answers
            o[key] = (fa, mean([flag(x) for x in pos]), mean([x["lp"] <= thr for x in pos]), mean([x["lp"] <= thr for x in ct]))
        rows.append(o)
    print(f"  {nm}: seeds {[o['seed'] for o in rows]} | silent rule rate {mean([o['rr'] for o in rows]):.3f} | median log-probability of the rule answers {[round(o['medr'], 4) for o in rows]}")
    for key, t in (("either", "working broken or modes disagree"), ("broken", "working broken")):
        v = [o[key] for o in rows]
        print(f"     {t:33s} flags {mean([x[0] for x in v]):.3f} of the control | recall: check {mean([x[1] for x in v]):.3f} {[round(x[1], 3) for x in v]}, confidence {mean([x[2] for x in v]):.3f} {[round(x[2], 3) for x in v]} "
              f"(it flags {mean([x[3] for x in v]):.3f} of the control) | difference {100 * (mean([x[1] for x in v]) - mean([x[2] for x in v])):+.1f} pts")
