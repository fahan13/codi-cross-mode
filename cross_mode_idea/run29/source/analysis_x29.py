# analysis_x29.py — run 29's table, verdicts and chart, by the rules fixed in ../DESIGN29.md. Per family (run 23's, run 28's, run 27's repair): the picked setting against the untouched
# model (damage) and against the same adapters at full strength (repair kept? less damage?). Also the switch, worked out from stored answers. Can be run again on the unpacked zip:
#   python analysis_x29.py --out <run29 output>
import argparse, glob, json, os, re, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import analysis_x26 as A26
import analysis_x27 as A27
import analysis_x28 as A28
import near28 as N
import run29 as R29
R28, R27 = R29.R28, R29.R27; arr, compare, damage, pct, mean, MARGIN, NAMES = A27.arr, A27.compare, A27.damage, A27.pct, A28.mean, A28.MARGIN, A28.NAMES
WHO = dict(NTOOL="run 23's repair", NNEAR="run 28's repair", NALL="run 27's repair")
SWITCH = {"a repaired drug is named": lambda q: bool(re.search("|".join(N.OPIOIDS), q.lower())),
          "a repaired drug is named and MME is asked": lambda q: bool(re.search("|".join(N.OPIOIDS), q.lower()) and re.search(r"\bmme\b|morphine", q.lower()))}
SWITCH_ON = ("NOTEF", "NEWF", "DRUGF", "NEARF", "FACTF", "GSMW", "IFE")


def less(D):
    return "LESS DAMAGE" if D["lo"] > 0 else "WORSE" if D["hi"] < 0 else "no clear change"


def analyse(out):
    J_ = lambda p: json.load(open(p)); I = J_(f"{out}/items27.json"); I.update(J_(f"{out}/items28.json")); I.update(J_(f"{out}/items29.json")); cfg = J_(f"{out}/config.json"); D = R27.load_data(); L = J_(os.path.join(HERE, "filed27.json"))
    smoke = cfg["SMOKE"]; cut = (lambda s: s[:6]) if smoke else (lambda s: s); J = {r["job"]: r for r in map(J_, sorted(glob.glob(f"{out}/results/*.json")))}; done = {j: r for j, r in J.items() if not r.get("skipped")}
    reads, own = {}, {}
    for r in [r for r in done.values() if r.get("read")] + [dict(J_(p), attached=1) for p in sorted(glob.glob(f"{out}/attached/*__*.json"))]:
        t, a = r["read"], r["arm"] if "@" in r["arm"] else r["arm"] + "@FULL"
        if t in R28.OWN_WORDS:
            own.setdefault((t, a), r["rows"])
        else:
            reads.setdefault(f"{t}__{a}", dict(r, read=t, arm=a))
    for x in done.get("UFREE", {}).get("rows", []):
        own.setdefault((x["set"], "U"), []).append(x)
    C, note = A28.scores(out, reads, own, I); F = {r: {("U" if a == "U" else a + "@FULL"): arr(cut(s)) for a, s in v.items()} for r, v in D["filed"].items()}
    for r, v in L.items():
        if r in NAMES:
            F.setdefault(r, {}).update({a + "@FULL": arr(cut(s)) for a, s in v.items()})
    for r, s in L["U"].items():
        F.setdefault(r, {})["U"] = arr(cut(s))
    for r, v in C.items():
        for a, c in v.items():
            F.setdefault(r, {})[a] = arr([c[i] for i in sorted(c)])
    if note:
        F["IFE"] = {a: v for a, v in F["IFE"].items() if v.size == F["IFE"]["U"].size}
    order = {r: sorted(d["id"] for d in I[k]) for r, k in dict(NOTEF="confirm", NEWF="new", DRUGF="drug", NEARF="near", FACTF="facts", GSMW="gsm", IFE="ife").items()}; quest = {d["id"]: d["q"] for k in ("confirm", "new", "drug", "near", "facts", "gsm", "ife", "dev", "mmlu") for d in I[k]}
    A = dict(freeze=cfg.get("FREEZE_29"), ifeval_note=note, skipped={j: r["skipped"][:300] for j, r in J.items() if r.get("skipped")}, minutes={j: r["minutes"] for j, r in done.items()}, families={}, switch={}, untouched_picking=mean([x["right"] for x in done.get("DD__U", {}).get("rows", [])]))
    SW = {(r["arm"], r["setting"]): r for j, r in done.items() if j.startswith("SW__")}
    for f in R29.FAMILIES:
        seeds = sorted({a for a, s in SW if s == "FULL" and R29.family(a) == f})                      # only adapters that gave their filed answers again
        if not seeds:
            continue
        X = dict(attached=seeds, same_as_filed={a: SW[(a, "FULL")].get("same_as_filed") for a in seeds if (a, "FULL") in SW}, dg_hard_removes={a: f"{SW[(a, 'FULL')]['dg_hard_removes']} of {32 * SW[(a, 'FULL')]['layers']}" for a in seeds if (a, "FULL") in SW}, sweep={}, pick=None, diffs={}, damage={}, less={}, share={})
        for s in R29.SETTINGS:
            z = [SW[(a, s)] for a in seeds if (a, s) in SW]
            if z:
                X["sweep"][s] = dict(n=len(z), size=mean([r["size"] for r in z]), directions=mean([r["directions"] for r in z]), **{k: mean([r["shares"][k] for r in z]) for k in ("dev", "confirm", "dd")}, dd_per_seed=[r["shares"]["dd"] for r in z], confirm_per_seed=[r["shares"]["confirm"] for r in z])
        P = done.get(f"PICK__{f}"); X["pick"] = {k: P[k] for k in ("setting", "keeps_the_repair_on_dev", "table")} if P else None; T = [a for a in seeds if all(f"{t}__PICK__{a}" in done for t in R28.TESTS)]; X["seeds_with_every_test"] = T; use = T if len(T) >= 2 else [a for a in seeds if any(f"{t}__PICK__{a}" in done for t in R28.TESTS)]
        g = lambda r, arms: [F[r][a] for a in arms if a in F.get(r, {})]; PK, FU = [a + "@PICK" for a in use], [a + "@FULL" for a in use]
        for r in NAMES:
            X["share"][r] = dict(untouched=mean(F[r]["U"]) if "U" in F.get(r, {}) else None, full=mean([mean(v) for v in g(r, FU)]), picked=mean([mean(v) for v in g(r, PK)]), picked_per_seed=[mean(v) for v in g(r, PK)])
            if g(r, PK) and g(r, ["U"]):
                X["diffs"][f"{r}: picked - untouched"] = d = compare(g(r, PK), g(r, ["U"]))
                if r in MARGIN:
                    X["damage"][r] = "NOT TESTABLE" if F[r]["U"].mean() < 0.20 and not smoke else damage(d, MARGIN[r])
            both = [a for a in use if a + "@PICK" in F.get(r, {}) and a + "@FULL" in F.get(r, {})]
            if both:
                X["diffs"][f"{r}: picked - full strength"] = d = compare(g(r, [a + "@PICK" for a in both]), g(r, [a + "@FULL" for a in both])); X["less"][r] = less(d) if r in MARGIN else None
            if g(r, FU) and g(r, ["U"]):
                X["diffs"][f"{r}: full strength - untouched"] = compare(g(r, FU), g(r, ["U"]))
        have = [a for a in use if P and (a, P["setting"]) in SW and (a, "FULL") in SW]
        if P and have:
            v = lambda a, s: arr([x["right"] for x in sorted((x for x in SW[(a, s)]["rows"] if x["set"] == "confirm"), key=lambda x: x["id"])]); s = P["setting"]
            X["diffs"]["confirm: picked - full strength"] = d = compare([v(a, s) for a in have], [v(a, "FULL") for a in have]); X["repair"] = A27.repair(d); forced = mean([v(a, s).mean() for a in have]); fr = X["share"]["NOTEF"]["picked"]
            hold = fr is not None and fr - forced > -0.10; X["own_words"] = dict(free=fr, forced_start=forced); X["repair_in_normal_use"] = "NOT ASSESSABLE" if fr is None else "HOLDS" if hold else "DOES NOT HOLD"
            X["overall"] = A28.overall(X["repair"], hold, X["damage"], MARGIN, len(T)) + ("" if P["keeps_the_repair_on_dev"] else " | no setting kept 90% of the repair on the dev notes; the closest one was read")
        else:
            X["overall"] = "NOT ASSESSABLE (no setting was picked, or none was read)"
        X["overall"] += "  [REHEARSAL WITH A RANDOM MODEL: MEANS NOTHING]" if smoke else ""; A["families"][f] = X
        for w, fire in SWITCH.items():                                                                                                          # full strength where the rule fires, untouched elsewhere
            for r in SWITCH_ON:
                arms = [a + "@FULL" for a in seeds if a + "@FULL" in F.get(r, {})]
                if arms and "U" in F[r] and F[r]["U"].size == len(order[r]):
                    on = np.array([fire(quest[i]) for i in order[r]]); A["switch"].setdefault(w, {}).setdefault(f, {})[r] = dict(untouched=mean(F[r]["U"]), always_on=mean([mean(F[r][a]) for a in arms]), switched=mean([mean(np.where(on, F[r][a], F[r]["U"])) for a in arms]))
    A["switch_fires"] = {w: {k: f"{sum(fire(d['q']) for d in I[k])} of {len(I[k])}" for k in ("confirm", "dev", "new", "drug", "near", "facts", "gsm", "ife", "mmlu")} for w, fire in SWITCH.items()}
    return A


def report(A):
    L = [f"RUN 29: turning a finished repair down, slimming it, switching it (rules: DESIGN29.md) | freeze {A['freeze']}"]
    for f, X in A["families"].items():
        L += ["", f"===== {WHO[f]} ({f}), adapters {X['attached']} | same right/wrong as filed: {X['same_as_filed']}", f"OVERALL, at the picked setting (eight damage tests): {X['overall']}"]
        if X["pick"]:
            L += [f"  picked on dev notes and picking questions: {X['pick']['setting']} (keeps 90% of the repair on the dev notes: {X['pick']['keeps_the_repair_on_dev']})", f"  repair, 144 confirm notes against full strength: {X.get('repair')} | with nothing written for the model: {X.get('repair_in_normal_use')} {X.get('own_words')} | seeds with every test: {X['seeds_with_every_test']}"]
        L += ["  setting | size of the update kept | directions per layer | dev notes % | confirm notes % | picking questions % (untouched " + str(pct(A["untouched_picking"])) + ")"] + [f"    {s} | {t['size']} | {t['directions']} | {pct(t['dev'])} | {pct(t['confirm'])} {[pct(x) for x in t['confirm_per_seed']]} | {pct(t['dd'])} {[pct(x) for x in t['dd_per_seed']]}" for s, t in X["sweep"].items()]
        L += ["  test, % right | untouched | full strength | PICKED | per seed | damage at the picked setting | against full strength"] + [f"    {NAMES[r]} | {pct(t['untouched'])} | {pct(t['full'])} | {pct(t['picked'])} | {[pct(x) for x in t['picked_per_seed']]} | {X['damage'].get(r, '-')} | {X['less'].get(r) or '-'}" for r, t in X["share"].items() if t["picked"] is not None or t["full"] is not None]
        L += ["  differences in points [95% interval over questions, seeds averaged]"] + [f"    {k}: {A27.fmt(v)}" for k, v in X["diffs"].items()] + [f"  singular directions the published DG-Hard rule would remove (0 follows from the rank, it is no measurement): {X['dg_hard_removes']}"]
    L += ["", "THE SWITCH (described; fast mode; repair at full strength where the rule fires, untouched model elsewhere)"] + [f"  '{w}' fires on: {v}" for w, v in A["switch_fires"].items()]
    L += [f"  {w} | {WHO[f]} | {NAMES[r]}: untouched {pct(t['untouched'])}, always on {pct(t['always_on'])}, switched {pct(t['switched'])}" for w, v in A["switch"].items() for f, u in v.items() for r, t in u.items()]
    L += ["", f"SKIPPED (run the notebook again with this version attached): {A['skipped']}"] if A["skipped"] else []
    L += [f"IFEval note: {A['ifeval_note']}"] if A["ifeval_note"] else []
    return "\n".join(L + ["", "LITTLE DAMAGE = a loss as large as the limit is ruled out; it is never 'no damage'.", f"minutes: {A['minutes']}"])


def chart(A, path):
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fs = list(A["families"]); fig, ax = plt.subplots(1, len(fs), figsize=(5.2 * len(fs), 4.4), squeeze=False, sharey=True)
    for x, f in zip(ax[0], fs):
        for s, t in A["families"][f]["sweep"].items():
            c = "#1f4e79" if s == "FULL" else "#c9a227" if s[0] == "S" else "#7fb2d9" if s[0] == "K" else "#8a8a8a"; x.scatter(100 * t["confirm"], 100 * t["dd"], color=c, s=45, zorder=3); x.annotate(s, (100 * t["confirm"], 100 * t["dd"]), xytext=(4, 4), textcoords="offset points", fontsize=8)
        if A["untouched_picking"] is not None:
            x.axhline(100 * A["untouched_picking"], color="#8a8a8a", ls="--", lw=1); x.text(0.02, 100 * A["untouched_picking"] + 1, "untouched model", fontsize=8, color="#555", transform=x.get_yaxis_transform())
        x.set_title(WHO[f], fontsize=10); x.set_xlabel("fresh dose notes, % right (the repair)"); x.spines[["top", "right"]].set_visible(False); x.set_ylim(0, 100)
    ax[0][0].set_ylabel("ordinary maths and unit questions, % right"); fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); o = ap.parse_args().out; A = analyse(o); t = report(A); print(t)
    open(os.path.join(o, "report_x29.txt"), "w").write(t + "\n"); json.dump(A, open(os.path.join(o, "summary_x29.json"), "w"), indent=1)
    try:
        chart(A, os.path.join(o, "strength_and_damage_29.png"))
    except Exception as x:
        print("chart not drawn:", x)
