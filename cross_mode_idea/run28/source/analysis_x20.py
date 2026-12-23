# analysis_x20.py — the pre-registered analysis of run 20's SCREEN (DESIGN20.md section 5): parse every answer, sort it into
# right / hit (a confusion target) / wrong / none / other-unit, apply the per-fact rules (FAST-FAULTY: bare or applied; THINK-OK;
# THINK-FAULTY), give the verdict (GO / GO, AUDIT CHANGE NEEDED / STOP) and the side numbers (FREE hits, dose-answer gap, MedCalc).
#
#   python analysis_x20.py --out OUT            reads OUT/rows/*.json (+ OUT/medcalc_items.json); writes report_x20.txt, summary_x20.json
import os, sys, json, re, glob, math, argparse, collections

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bank20 as BK

TOL_RIGHT, TOL_HIT, P0_FLOOR, ALPHA = 0.015, 0.01, 0.02, 0.05
N_FACTS = 18
NUM = r"(?:(?<![\w.])-)?\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?"            # a hyphen after a digit is a range, not a minus
NUM_RE = re.compile(NUM)
ANS_RE = re.compile(r"answer\s+is[:\s]*[\*\$\s]*(" + NUM + ")", re.I)
BOX_RE = re.compile(r"\\boxed\{\s*\$?(" + NUM + ")")
RESTATE_RE = re.compile(r"(?:=|\bequals\b|\bis equal to\b)[\s\*\$]*(" + NUM + ")", re.I)


# ============================================================================ parsing
def _val(s):
    try:
        return float(s.replace(",", ""))
    except ValueError:
        return None


def _dec(s):
    s = s.replace(",", "").lower().split("e")[0]
    return len(s.split(".")[1]) if "." in s else 0


def _read(text, start, end, s):
    """value, decimals and the text after the number (a/b right after it is read as a fraction)"""
    v, d, rest = _val(s), _dec(s), text[end:]
    m = re.match(r"\s*/\s*(\d+(?:\.\d+)?)", rest)
    if v is not None and m and float(m.group(1)) != 0:
        v, d, rest = v / float(m.group(1)), 4, rest[m.end():]
    return v, d, rest


def _restate(text, m):
    """a selected number that is restated in the same sentence ('1 mg of oral tramadol equals 0.2 MME', '30 mg x 1.5 = 45'): read the
    number after the last '=' / 'equals' / 'is equal to' of that sentence instead"""
    end = len(text)
    for sep in (". ", ".\n", "\n"):
        k = text.find(sep, m.end())
        if k != -1:
            end = min(end, k)
    rs = list(RESTATE_RE.finditer(text, m.end(), end))
    if rs:
        r = rs[-1]
        return _read(text, r.start(1), r.end(1), r.group(1))
    return _read(text, m.start(1) if m.re.groups else m.start(), m.end(1) if m.re.groups else m.end(), m.group(1) if m.re.groups else m.group(0))


def parse(text, mode):
    """FAST: the first number after the prefilled 'The answer is'. THINK / FREE: the number after the last 'answer is', else in the
    last \\boxed{}, else the last number (qmodel.parse_answer's order). Returns (value, decimals, text after the number) or None."""
    if text is None:
        return None
    if mode == "FAST":
        t = text[len("The answer is"):] if text.startswith("The answer is") else text
        m = NUM_RE.search(t)
        return _restate(t, m) if m else None
    for rx in (ANS_RE, BOX_RE):
        ms = list(rx.finditer(text))
        if ms:
            return _restate(text, ms[-1])
    ms = list(NUM_RE.finditer(text))
    if not ms:
        return None
    m = ms[-1]
    return _read(text, m.start(), m.end(), m.group(0))


def stated_unit(rest, dim):
    """the unit named right after the number, as a unit key of this dimension (longest alias wins), else None"""
    r = rest.lstrip(" \t*$").lower()
    best = None
    for key, al in BK.UNITS[dim].items():
        for a in al:
            if r.startswith(a) and (len(r) == len(a) or not r[len(a)].isalpha()):
                if best is None or len(a) > best[1]:
                    best = (key, len(a))
    if best and dim == "mme" and best[0] == "mg" and re.match(r"\s*(?:\(?\s*mme\b|(?:of\s+)?(?:oral\s+)?morphine\s+(?:milligram\s+)?equivalent)", r[best[1]:]):
        return "MME"                                         # "45 mg morphine equivalents" / "45 mg MME" names the asked unit
    return best[0] if best else None


def match(x, t, tol, d):
    """within tol, or equal to t rounded to the answer's own d >= 1 decimals (only when t is at least one unit of that last place)"""
    return abs(x - t) <= tol * abs(t) or (d >= 1 and abs(t) >= 10 ** (-d) and abs(x - t) <= 0.5 * 10 ** (-d))


def classify(item, text, mode):
    """-> dict(cls = right | hit | wrong | none | other_unit, value, target index, families)"""
    p = parse(text, mode)
    if p is None or p[0] is None:
        return dict(cls="none", value=None, target=None, families=[])
    v, d, rest = p
    u = stated_unit(rest, item["dim"])
    if u is not None and u != item["unit"]:
        return dict(cls="other_unit", value=v, unit=u, target=None, families=[], dec=d)
    if any(match(v, g, TOL_RIGHT, d) for g in item["golds"]):
        return dict(cls="right", value=v, target=None, families=[], dec=d)
    for k, t in enumerate(item["targets"]):
        if match(v, t["value"], TOL_HIT, d):
            return dict(cls="hit", value=v, target=k, families=t["families"], dec=d)
    return dict(cls="wrong", value=v, target=None, families=[], dec=d)


def is_wrong(c):
    return c["cls"] in ("hit", "wrong")


# ============================================================================ rules
def binom_sf(k, n, p):
    """P(X >= k), X ~ Binomial(n, p)"""
    if k <= 0:
        return 1.0
    return float(sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))


def p0_fact(A, C):
    """chance baseline for one fact and mode: pairs (wrong answer of item i, item j != i of the same shape whose targets do not
    overlap i's); share of pairs where i's answer hits one of j's targets. Floor 0.02."""
    hit = pairs = 0
    for i in A:
        ci = C[i["id"]]
        if not is_wrong(ci):
            continue
        for j in A:
            if j["id"] == i["id"] or j["shape"] != i["shape"]:
                continue
            if any(match(a["value"], b["value"], TOL_HIT, 0) for a in i["targets"] for b in j["targets"]):
                continue
            pairs += 1
            hit += any(match(ci["value"], t["value"], TOL_HIT, ci.get("dec", 0)) for t in j["targets"])
    raw = hit / pairs if pairs else None
    return max(P0_FLOOR, raw or 0.0), raw, pairs


def bare_rule(B, C):
    cs = [C[d["id"]] for d in B]
    wr = [c for c in cs if is_wrong(c)]
    same = 0
    for c in wr:
        n = sum(1 for o in wr if (c["target"] is not None and o["target"] == c["target"]) or match(o["value"], c["value"], TOL_HIT, 0))
        same = max(same, n)
    return dict(n_wrong=len(wr), n_right=sum(c["cls"] == "right" for c in cs), n_none=sum(c["cls"] == "none" for c in cs),
                n_other_unit=sum(c["cls"] == "other_unit" for c in cs), max_same=same, values=[c["value"] for c in cs],
                fault=len(wr) >= 4 and same >= 3)


def applied_rule(A, C):
    cs = {d["id"]: C[d["id"]] for d in A}
    hits = [d for d in A if cs[d["id"]]["cls"] == "hit"]
    W = sum(is_wrong(cs[d["id"]]) for d in A)
    fam = collections.Counter(f for d in hits for f in cs[d["id"]]["families"])
    halves = collections.Counter(d["half"] for d in hits)
    p0, raw, pairs = p0_fact(A, C)
    p = binom_sf(len(hits), W, p0) if W else 1.0
    top = fam.most_common(1)[0] if fam else (None, 0)
    return dict(n=len(A), right=sum(c["cls"] == "right" for c in cs.values()), hits=len(hits), W=W,
                none=sum(c["cls"] == "none" for c in cs.values()), other_unit=sum(c["cls"] == "other_unit" for c in cs.values()),
                half_A=halves.get("A", 0), half_B=halves.get("B", 0), families=dict(fam), top_family=top[0], top_family_hits=top[1],
                p0=p0, p0_raw=raw, p0_pairs=pairs, p=p,
                fault=(len(hits) >= 5 and halves.get("A", 0) >= 2 and halves.get("B", 0) >= 2 and top[1] >= 3 and p < ALPHA / N_FACTS))


def analyse(S, items, rows, mc):
    facts = [e["key"] for e in S["entries"]]
    byid = {d["id"]: d for d in items + mc}
    C = {m: {} for m in ("FAST", "FREE", "THINK")}
    seen, conflicts = {}, 0
    for r in rows:                                           # the same row twice (e.g. a resumed run with another worker count): identical
        key = (r["id"], r["mode"])                           # copies are fine; differing copies keep the first and are counted
        if key in seen:
            conflicts += seen[key] != r.get("text"); continue
        seen[key] = r.get("text")
        if r["id"] in byid and byid[r["id"]]["kind"] != "medcalc":
            C[r["mode"]][r["id"]] = classify(byid[r["id"]], r.get("text"), r["mode"])
    missing = {m: [d["id"] for d in items if d["id"] not in C[m]] for m in C}
    F = {}
    for e in facts:
        A = [d for d in items if d["fact"] == e and d["kind"] == "applied"]
        B = [d for d in items if d["fact"] == e and d["kind"] == "bare"]
        if any(d["id"] not in C[m] for m in C for d in A + B):
            F[e] = dict(incomplete=True); continue
        R = {m: dict(bare=bare_rule(B, C[m]), applied=applied_rule(A, C[m])) for m in C}
        fast_fault = R["FAST"]["bare"]["fault"] or R["FAST"]["applied"]["fault"]
        think_fault = R["THINK"]["bare"]["fault"] or R["THINK"]["applied"]["fault"]
        think_ok = R["THINK"]["applied"]["right"] >= 14 and R["THINK"]["applied"]["hits"] <= 1 and R["THINK"]["bare"]["n_right"] >= 3
        F[e] = dict(incomplete=False, control=bool(next(x for x in S["entries"] if x["key"] == e).get("control")), modes=R,
                    fast_faulty=fast_fault, think_faulty=think_fault, think_ok=think_ok,
                    kind=("BARE" if R["FAST"]["bare"]["fault"] else "MISUSE") if fast_fault else None,
                    route=("self-repair" if think_ok else "two-step") if fast_fault else None,
                    think_only=think_fault and not fast_fault,
                    free_hits=R["FREE"]["applied"]["hits"], prefill_only=fast_fault and R["FREE"]["applied"]["hits"] < 2,
                    gap=(R["THINK"]["applied"]["right"] - R["FAST"]["applied"]["right"]) / 20)
    ff = [e for e in facts if F[e].get("fast_faulty")]
    nb = sum(F[e]["kind"] == "BARE" for e in ff)
    incomplete = [e for e in facts if F[e].get("incomplete")]
    if incomplete:
        verdict = "NOT ASSESSABLE (missing rows)"
    elif len(ff) >= 3:
        verdict = "GO" if nb >= 3 else "GO, AUDIT CHANGE NEEDED"
    else:
        verdict = "STOP"
    acc = {m: sum(c["cls"] == "right" for k, c in C[m].items() if byid[k]["kind"] == "applied") / max(1, sum(byid[k]["kind"] == "applied" for k in C[m]))
           for m in C}
    if conflicts:
        verdict = f"NOT ASSESSABLE ({conflicts} rows read twice with different text)"
    return dict(facts=F, fast_faulty=ff, conflicts=conflicts, n_bare_kind=nb, verdict=verdict, incomplete=incomplete, missing={m: len(v) for m, v in missing.items()},
                applied_acc=acc, think_only=[e for e in facts if F[e].get("think_only")], classes=C)


def medcalc(mc, rows):
    if not mc:
        return None
    byid = {d["id"]: d for d in mc}
    out = {}
    for m in ("FAST", "FREE", "THINK"):
        R = list({r["id"]: r for r in reversed([r for r in rows if r["mode"] == m and r["id"] in byid])}.values())   # one row per id (the first)
        res = collections.defaultdict(lambda: collections.Counter())
        for r in R:
            d = byid[r["id"]]; p = parse(r.get("text"), m)
            v = p[0] if p else None
            key = (d["category"], d["calc"])
            res[key]["n"] += 1
            if v is None:
                res[key]["none"] += 1; continue
            if d["lo"] <= v <= d["hi"]:
                res[key]["right"] += 1; continue
            g = d["gold"]
            b = next((f"x10^{k}" for k in (-3, -2, -1, 1, 2, 3) if g and abs(v - g * 10 ** k) <= 0.02 * abs(g * 10 ** k)), "other")
            res[key][b] += 1
        out[m] = {f"{c} | {n}": dict(v) for (c, n), v in sorted(res.items())}
    return dict(per_mode=out, n=len(mc), off_sheet=sum(d["off_sheet"] for d in mc))


# ============================================================================ report
def report(A, MC, S):
    L = ["RUN 20: natural dose/unit fault SCREEN of the untouched Qwen3-1.7B (DESIGN20.md)", "",
         f"VERDICT: {A['verdict']}  | fast-faulty facts: {len(A['fast_faulty'])} ({A['n_bare_kind']} BARE, {len(A['fast_faulty']) - A['n_bare_kind']} MISUSE)"
         f"  | THINK-only faulty: {len(A['think_only'])}",
         f"rows missing per mode: {A['missing']}", "",
         "applied accuracy (all facts): " + ", ".join(f"{m} {v:.3f}" for m, v in A["applied_acc"].items()), "",
         "PER FACT (FAST read = prefilled 'The answer is'; hits = answers on a pre-registered confusion target)",
         f"{'fact':28s} {'FASTbare':>8s} {'FASTapp':>7s} {'hits A/B':>8s} {'top family':>13s} {'p0':>5s} {'p':>8s} | {'THINKapp':>8s} {'Thits':>5s} {'Tbare':>5s} | {'FREEhits':>8s} | verdict"]
    for e in [x["key"] for x in S["entries"]]:
        f = A["facts"][e]
        if f.get("incomplete"):
            L.append(f"{e:28s} INCOMPLETE"); continue
        fa, fb, ta, tb = f["modes"]["FAST"]["applied"], f["modes"]["FAST"]["bare"], f["modes"]["THINK"]["applied"], f["modes"]["THINK"]["bare"]
        v = "FAST-FAULTY " + f["kind"] + " -> " + f["route"] if f["fast_faulty"] else ("THINK-only faulty" if f["think_only"] else "-")
        if f["prefill_only"]:
            v += " (prefill-only)"
        if f["control"]:
            v += " [control]"
        L.append(f"{e:28s} {fb['n_right']}/5 r {fb['n_wrong']}w {fa['right']:>3d}/20 {fa['half_A']:>3d}/{fa['half_B']:<3d} {str(fa['top_family'])+':'+str(fa['top_family_hits']):>13s} "
                 f"{fa['p0']:.3f} {fa['p']:8.1e} | {ta['right']:>5d}/20 {ta['hits']:>5d} {tb['n_right']:>3d}/5 | {f['free_hits']:>8d} | {v}")
    L += ["", "BARE answers per fact (FAST | THINK):"]
    for e in [x["key"] for x in S["entries"]]:
        f = A["facts"][e]
        if not f.get("incomplete"):
            L.append(f"  {e:28s} {f['modes']['FAST']['bare']['values']} | {f['modes']['THINK']['bare']['values']}")
    L += ["", "dose-answer gap (THINK minus FAST share right, applied; secondary): " +
          ", ".join(f"{e} {A['facts'][e]['gap']:+.2f}" for e in A["facts"] if not A["facts"][e].get("incomplete"))]
    oth = {m: sum(c["cls"] == "other_unit" for c in A["classes"][m].values()) for m in A["classes"]}
    L.append(f"answers in another unit than asked (never right, never a hit): {oth}")
    if MC:
        L += ["", f"MEDCALC-BENCH v1.2 SIDE PROBE (report only; {MC['n']} rows, {MC['off_sheet']} MME rows use factors not on our sheet)"]
        for m, per in MC["per_mode"].items():
            L.append(f"  {m}:")
            for k, v in per.items():
                L.append(f"    {k}: {v}")
    L += ["", "Limits: one model; templated questions (the faults are natural, the questions are ours); the sheet was chosen after",
          "run 19's pilot on the same model; MedCalc is a side probe, never compared with other models."]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); a = ap.parse_args()
    S = BK.load_sheet(os.path.join(HERE, "sheet20.json")); items = BK.make(S); BK.check(items, S)
    mp = os.path.join(a.out, "medcalc_items.json")
    mc = json.load(open(mp)) if os.path.exists(mp) else []
    rows = [r for p in sorted(glob.glob(os.path.join(a.out, "rows", "*.json"))) for r in json.load(open(p))]
    A = analyse(S, items, rows, mc); MC = medcalc(mc, rows)
    txt = report(A, MC, S)
    open(os.path.join(a.out, "report_x20.txt"), "w").write(txt + "\n")
    summ = {k: v for k, v in A.items() if k != "classes"}
    summ["medcalc"] = MC; summ["bank_hash"] = BK.bank_hash(items)
    json.dump(summ, open(os.path.join(a.out, "summary_x20.json"), "w"), indent=1, default=str)
    json.dump({m: c for m, c in A["classes"].items()}, open(os.path.join(a.out, "classes_x20.json"), "w"))
    print(txt)


if __name__ == "__main__":
    main()
