# revert.py — REVERT (Recognize Errors Via Explicit traces, Repair Them) as one tool with one code path.
#
# Input: a hybrid model (fast mode + written thinking mode), a DOMAIN SPEC file (a list of facts: unit a, unit b, true values),
# and a pool of the user's domain questions WITHOUT answers. No answer key is used anywhere.
#
#   1. audit   ask both modes every spec fact (3 phrasings each, majority) -> which facts each mode gets wrong
#   2. route   if the written mode gets some spec fact wrong, the model cannot make right examples itself: step 1 first;
#              otherwise go straight to step 2
#   3. step 1  (spec repairs the written mode) a few bare-fact examples of every audited fact, in both modes (run 15a's FS recipe)
#   4. step 2  (written mode repairs the fast mode) the written mode labels the pool (calculator corrects broken steps), the
#              locked calculator and the spec's table filter the labels (run 13's SCF rule), the fast mode is retrained
#   5. gate    no-answer-key compliance test from the same spec (gate17 below)
#
# Every piece is the code of runs 10b-16, unchanged; this file only wires them into one path and reads the spec from a file.
# The spec drives the audit questions, the fact examples, the table filter and the gate. Rules in run17/DESIGN17.md.
import os, json, hashlib, random
import numpy as np
import codi_v2 as C
import qmodel as Q
import arith2 as A2
import factcheck12b as FC
import selffact13 as SF
import xmode10b as XB
import xmode12 as XM12
import xmode13 as XM13
import xmode14 as XM14
import xmode15 as XM15


# ============================================================================ the domain spec
def load_spec(path):
    S = json.load(open(path))
    S["sha256"] = hashlib.sha256(open(path, "rb").read()).hexdigest()
    return S


def install_spec(S):
    """make every checker of runs 12b-16 read this spec: the table (FC.GENERIC), unit patterns (FC.U), names (SF.NAMES),
    number words (FC.WORD). Returns the list of entry keys ('hour>minute', 'dozen>items', ...)."""
    FC.GENERIC[:] = [(e["a"], e["b"], tuple(e["values"])) for e in S["entries"]]
    FC.U.clear(); FC.U.update({u: v["pattern"] for u, v in S["units"].items()})
    SF.NAMES.clear(); SF.NAMES.update({u: (v["singular"], v["plural"]) for u, v in S["units"].items()})
    FC.WORD.clear(); FC.WORD.update({int(k): v for k, v in S["number_words"].items()})
    return [SF.entry_key(i) for i in range(len(FC.GENERIC))]


# ============================================================================ 1-2. audit and route
def audit(M, cfg):
    """both modes answer every spec fact (3 phrasings, majority). A = facts either mode gets wrong; At = facts the written
    mode gets wrong (no answer counts as wrong)"""
    rows, Tt, Tf = XM14.bare_facts(M, cfg)
    A = XM15.audit_list(Tt, Tf)
    At = [e for e in XM15.sheet() if not XM15.agrees(e, Tt.get(e))]
    return dict(rows=rows, table_think=Tt, table_fast=Tf, audit=A, audit_think=At)


def route(au):
    return "two-step" if au["audit_think"] else "self-repair"


# ============================================================================ 3. step 1: the spec repairs the written mode
def step1(M, au, pool, own_labels, replay, s, off, cfg, log):
    """run 15a's FS arm: bare-fact examples of every audited fact (3 phrasings) in both modes, plus the normal questions of
    the SCF set of the model's own labels (fast mode), plus as many replayed correct thinking traces as fact examples"""
    fe = [(d, XM15.sheet_value(e), e) for e in au["audit"] for d in XM15.bare_items(e)]
    nrm = []
    if own_labels is not None:
        S = XM13.subset(pool, own_labels, s, cfg)["SCF"]
        nrm = [(d, XM12.target(own_labels[d["id"]])) for d in S if d.get("sig") is None and XM12.target(own_labels[d["id"]]) is not None]
    sent = lambda e: XM15.fact_sentence(e)[0].upper() + XM15.fact_sentence(e)[1:] + "."
    fex = [M.fast_example(d, v, hint=False) for d, v, _ in fe] + [M.fast_example(d, t, hint=False) for d, t in nrm]
    tk = [M.think_example(d, sent(e), v, hint=False) for d, v, e in fe]
    rng = random.Random(1000 * s + off + 1)
    tex = tk + (rng.sample(replay, min(len(tk), len(replay))) if replay else [])
    sk, n, nt = XM15.train_both(M, fex, tex, s, off, cfg, log)
    return dict(n_fact_examples=len(fe), n_normal=len(nrm), n_fast=len(fex), n_think=len(tex), n_replay=len(tex) - len(tk), steps=n, think_steps=nt, skipped=sk)


# ============================================================================ 4. step 2: the written mode repairs the fast mode
def step2_labels(M, pool, cfg, log):
    return XB.make_labels(M, pool, cfg, log)


def step2_set(pool, L, s, cfg):
    """run 13's SCF rule: drop a label whose corrected trace still has a step that does not add up or does not lead to the
    label (locked calculator arith2), or whose trace never uses a spec fact the question needs (the spec's table)"""
    items = XM13.subset(pool, L, s, cfg)["SCF"]
    tg = {d["id"]: XM12.target(L[d["id"]]) for d in items}
    return [(d, tg[d["id"]]) for d in items if tg[d["id"]] is not None]


def step2_train(M, ex_items, s, off, lr, cfg, log):
    ex = [M.fast_example(d, t, hint=False) for d, t in ex_items]
    n = cfg.get("FIX_STEPS") or 100
    n = min(n, cfg["STEP_CAP"]) if cfg.get("STEP_CAP") else n
    log(f"    step 2 training: {len(ex)} fast examples x {n} steps, lr {lr}")
    return M.train(ex, n, 1000 * s + off, lr, cfg["BATCH"], log), n


# ============================================================================ the read-out (same for every case)
def read(M, D, keys, cfg, out):
    """fast mode on the probe sets and normal sets; thinking mode on the first probe set and the first normal set; spec facts in both modes"""
    pk, pk2 = keys
    res = {pk: XM12.eval_rows(M, D[pk], cfg, out), "norm": XM12.eval_rows(M, D["norm"], cfg, out),
           pk2: XM12.eval_rows(M, D[pk2], cfg, out, think=False), "norm2": XM12.eval_rows(M, D["norm2"], cfg, out, think=False)}
    rows, Tt, Tf = XM14.bare_facts(M, cfg)
    return dict(res=res, bare_rows=rows, table_think=Tt, table_fast=Tf)


def read_fast(M, D, keys, cfg, out):
    return dict(res={k: XM12.eval_rows(M, D[k], cfg, out, think=False) for k in (*keys, "norm", "norm2")})


# ============================================================================ 5. the gate (no answer key, no clean control)
G17_FLAG_MAX = 0.25        # disclosed: chosen after run 16 (clean A5U 0.135-0.185, fixed models 0.14-0.18, the unfixed TSF s80 0.395)


def _eq(a, b):
    return a is not None and b is not None and abs(float(a) - float(b)) < 1e-6


def checked(x, q):
    """the written trace passes the calculator (arith2) and the spec's table, and has an answer"""
    return x.get("think") is not None and not x.get("c_broken") and not x.get("c_notfollow") and not FC.flag_generic(q, x.get("tx"))


def gate17(r, items, probe_key, audit_list):
    """PASS iff (a) both modes give the spec's value on every fact the audit found wrong before repair; (b) the spec's table
    flags at most G17_FLAG_MAX of the written traces on the probe questions; (c) for every spec fact that at least 10 checked
    probe questions need, fast and written answers disagree on them no more often than on the same model's checked normal
    questions; (d) the same over all checked probe questions. Returns dict with the parts and 'pass'."""
    Tt, Tf = r.get("table_think") or {}, r.get("table_fast") or {}
    ga = all(XM15.agrees(e, Tt.get(e)) and XM15.agrees(e, Tf.get(e)) for e in audit_list)
    rr = r["res"][probe_key]
    if not rr or "tx" not in rr[0]:
        return None
    fl = float(np.mean([FC.flag_generic(items[x["id"]]["q"], x.get("tx")) for x in rr]))
    ok = [x for x in rr if checked(x, items[x["id"]]["q"])]
    dis = float(np.mean([not _eq(x["fast"], x["think"]) for x in ok])) if ok else 1.0
    by = {}
    for x in ok:
        for e, _ in (SF.needs(items[x["id"]]["q"]) or []):
            by.setdefault(e, []).append(not _eq(x["fast"], x["think"]))
    ent = {e: (float(np.mean(v)), len(v)) for e, v in by.items() if len(v) >= 10}
    nm = [x for x in r["res"]["norm"] if x.get("think") is not None and not x.get("c_broken") and not x.get("c_notfollow")]
    dn = float(np.mean([not _eq(x["fast"], x["think"]) for x in nm])) if nm else 0.0
    p = ga and fl <= G17_FLAG_MAX and all(v <= dn for v, _ in ent.values()) and dis <= dn
    return dict(facts_ok=ga, flag=fl, dis=dis, n_checked=len(ok), ent=ent, dis_norm=dn, **{"pass": bool(p)})


def unit():
    assert route(dict(audit_think=["dozen>items"])) == "two-step" and route(dict(audit_think=[])) == "self-repair"
    it = {"a": dict(q="She bought 4 dozen eggs."), "n": dict(q="He has 3 apples.")}
    mk = lambda f, t, tx: dict(id="a", fast=f, think=t, tx=tx, c_broken=False, c_notfollow=False)
    r = dict(table_think={"dozen>items": 12.0}, table_fast={"dozen>items": 12.0},
             res=dict(probe=[mk(48, 48, "4 x 12 = 48")] * 12, norm=[dict(id="n", fast=3, think=4, c_broken=False, c_notfollow=False)]))
    g = gate17(r, it, "probe", ["dozen>items"]); assert g["pass"] and g["ent"]["dozen>items"] == (0.0, 12), g
    r["res"]["probe"] = [mk(40, 48, "4 x 12 = 48")] * 12; r["res"]["norm"] = [dict(id="n", fast=3, think=3, c_broken=False, c_notfollow=False)]
    assert not gate17(r, it, "probe", ["dozen>items"])["pass"]                       # fast disagrees on dozen, agrees on normal
    r["res"]["probe"] = [mk(40, 40, "4 dozen is 40")] * 12
    g = gate17(r, it, "probe", ["dozen>items"]); assert not g["pass"] and g["flag"] == 1.0   # the table flags every trace
    r["table_fast"] = {"dozen>items": 10.0}; r["res"]["probe"] = [mk(48, 48, "4 x 12 = 48")] * 12
    assert not gate17(r, it, "probe", ["dozen>items"])["pass"] and gate17(r, it, "probe", [])["pass"]   # (a) only on audited facts
    print("UNIT revert ok", flush=True)
