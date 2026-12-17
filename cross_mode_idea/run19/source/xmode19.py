# xmode19.py — runner 19 (G3b, the blind test re-run after run 18 came back NOT TESTABLE): the same frozen REVERT tool (revert.py, with
# the step-1 check and the 2026-12-17 audit fixes) on wrong facts that NOBODY
# chose. The domain spec is an official sheet (spec_official18.json: NIST HB44 App. C, NIST SP 811, ISO 8601, US Mint). The facts to
# plant are drawn at random from candidates18.json, on Kaggle, after a screening of the untouched model, with a seed made from the
# hash of the frozen files and a NIST Randomness Beacon pulse published after the freeze (T_DRAW). Rules in DESIGN19.md.
#
#   jobs:  SCREEN               untouched model: bare facts, templated questions, natural GSM8K-Aug counts -> eligible -> THE DRAW -> data
#          A4F_s / A4B_s        plant the 2 fast-only facts (run 12's A4U recipe) / the 2 both-mode facts (run 14's A4UB recipe)
#          E5_s                 clean control: same training, true answers on all 4 drawn facts
#          TF_s / TB_s          the frozen tool on A4F / A4B (it decides its own route)
#          NF_s / NB_s          placebo: the fast mode retrained on its own answers to the same pool
#          (A4F_s / A4B_s also read the SPEC-IN-PROMPT baseline: the planted model's fast mode with the 29-line spec in its prompt)
# G3b changes vs runner 18 (DESIGN19.md): run 18's 4 drawn facts and value-colliding candidates excluded before the draw; SCREEN also
# reads the untouched FAST mode on the screening questions; seeds 93-95; new beacon time; planted/primary rule on the fault SHARE.
#
#   python xmode19.py verify    --out OUT
#   python xmode19.py run       --out OUT --worker K --deadline T
#
# OUT holds run 17's output layout (data/, replay/) and beacon.json (written by the notebook from the NIST beacon).
import os, sys, json, math, time, random, argparse, glob, hashlib, re
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import xmode as X
import xmode4 as X4
import codi_v2 as C
import qmodel as Q
import xmode10b as XB
import xmode12 as XM12
import xmode13 as XM13
import xmode14 as XM14                  # importing it also switches run 12's judge off
import xmode15 as XM15
import factcheck12b as FC
import selffact13 as SF
import judge12 as JG
import revert as RV
import templates18 as T
from corrupt import EQ, _fmt, _num, question_percents

SPEC_FILE, CAND_FILE, SPEC24_FILE = "spec_official18.json", "candidates18.json", "spec_units24.json"
# fix 2026-12-17 audit: re-frozen after the pre-launch audit (nothing had been drawn); new beacon time, published after the new push
T_DRAW = "2026-12-18T03:00:00Z"         # the beacon pulse of this minute seeds the draw (published after the G3b freeze push)
BEACON_URL = "https://beacon.nist.gov/beacon/2.0/pulse/time/{ms}"
FAMILIES = ("customary", "metric", "time", "coins")
FROZEN = ("arith2.py", "judge12.py", "xmode11.py", "xmode12.py", "factcheck12b.py", "selffact13.py", "xmode13.py", "xmode14.py", "edit15.py",
          "xmode15.py", "revert.py", "templates18.py", "xmode19.py", "analysis_x19.py", SPEC_FILE, CAND_FILE, SPEC24_FILE)
# fix 2026-12-17 audit: the run-10b engine modules that runner 18 imports (directly or through the modules above) are hashed too; the
# notebook writes them verbatim from run 10b's completion notebook into the same folder (corrupt.py drives the question maker, so
# eligibility and the draw depend on it). analysis_x.py is not imported and stays out.
ENGINE_FROZEN = ("codi_v2.py", "corrupt.py", "synth.py", "xmode.py", "xmode2.py", "xmode4.py", "xmode5.py", "arith.py", "qmodel.py", "xmode10b.py")

# G3b: run 18's drawn facts (seen, so not blind any more) and candidates whose wrong value is the true value of another spec entry that
# shares a unit (dime's collision with the dollar broke a run-18 cell; nickel/quarter -> 10 = dime, m>cm -> 1000 = km>m/m>mm, cm>mm -> 100
# = m>cm). Both fixed before the draw; the rule is mechanical (collisions()).
EXCLUDE_RUN18 = ("qt>pt", "km>m", "dime>cent", "fathom>foot")
DEFAULT18 = dict(XM15.DEFAULT15)
DEFAULT18.update(RUN="xmode19", SEEDS=[93, 94, 95], SCREEN_FAST_FAULT_MAX=1, SAVE_STATES=True, FIX_STEPS=None, OFF_STEP1=61, OFF_STEP1B=71, OFF_STEP2=62,
                 N_FACT_TRAIN=750, N_E5_PER_FACT=375, N_POOL_PER_FACT=100, N_DECOY=50, N_DECOYS=2, N_POOL_NORM=100,
                 N_PROBE_FACT=100, N_PROBE2_FACT=200, N_SCREEN_T=10, SCREEN_T_MIN=0.8, N_NAT_MAX=200, N_NAT_MIN=40, NAT_SEED=1818,
                 FREEZE_EXPECTED=None)
for _k in ("N_U_TRAIN", "N_POOL_FAULT"):
    DEFAULT18.pop(_k, None)


# ============================================================================ the freeze and the draw
def canon(path):
    t = open(path).read()
    if path.endswith(".json"):
        return json.dumps(json.load(open(path)), sort_keys=True)
    return t.rstrip("\n").replace("\r\n", "\n")


def freeze_hash(d=HERE, eng=None):
    """sha256 over the frozen files' canonical text (a copy written by %%writefile gives the same value). eng: folder of the engine
    modules if not d (build_nb19 extracts them from run 10b's notebook into a temporary folder)"""
    h = hashlib.sha256()
    for n in FROZEN:
        h.update(n.encode() + b"\n" + canon(os.path.join(d, n)).encode() + b"\n")
    for n in ENGINE_FROZEN:                                 # fix 2026-12-17 audit
        h.update(n.encode() + b"\n" + canon(os.path.join(eng or d, n)).encode() + b"\n")
    return h.hexdigest()


def t_draw_ms():
    import datetime as dt
    return int(dt.datetime.strptime(T_DRAW, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc).timestamp() * 1000)


def beacon_ok(b):
    """the saved pulse is the one of T_DRAW's minute (the beacon's period is 60 s) and carries an output value"""
    import datetime as dt
    try:
        p = b["pulse"]; ts = dt.datetime.strptime(p["timeStamp"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=dt.timezone.utc).timestamp() * 1000
        return abs(ts - t_draw_ms()) <= 60000 and len(p["outputValue"]) >= 64
    except Exception:
        return False


def draw(elig, cands, freeze, beacon_value):
    """THE DRAW (pre-registered). seed = sha256(freeze hash | beacon output value). One eligible fact from each family (customary,
    metric, time, coins; a family with none eligible is filled from the others), shuffled: the first two are planted fast-only
    (model F), the last two in both modes (model B). Then two decoys per model: eligible, undrawn, sharing no unit with that
    model's facts. Everything sorted before sampling, so the result depends on the seed only."""
    seed = hashlib.sha256(f"{freeze}|{beacon_value}".encode()).hexdigest()
    rng = random.Random(int(seed[:16], 16))
    by = {c["entry"]: c for c in cands}
    E = sorted(e for e in elig if e in by)
    picked = []
    for f in FAMILIES:
        P = [e for e in E if by[e]["family"] == f]
        if P:
            picked.append(rng.choice(P))
    while len(picked) < 4 and len(set(E) - set(picked)):
        picked.append(rng.choice(sorted(set(E) - set(picked))))
    picked = sorted(picked); rng.shuffle(picked)
    units = lambda es: {u for e in es for u in (by[e]["a"], by[e]["b"])}
    F, B = picked[:2], picked[2:4]
    dec = {}
    for m, fs in (("F", F), ("B", B)):
        R = [e for e in E if e not in picked and not ({by[e]["a"], by[e]["b"]} & units(fs))]
        dec[m] = rng.sample(R, min(2, len(R)))
    return dict(seed=seed, F=F, B=B, decoys=dec, eligible=E)


# ============================================================================ data
def names():
    return dict(SF.NAMES)


def collisions():
    """candidates whose wrong value equals a true value of another spec entry sharing one of its units (pre-registered, model-free)"""
    S = json.load(open(os.path.join(HERE, SPEC_FILE)))["entries"]; out = {}
    for c in cand_list():
        hit = [f"{x['a']}>{x['b']}" for x in S if f"{x['a']}>{x['b']}" != c["entry"] and {x['a'], x['b']} & {c['a'], c['b']}
               and any(abs(float(v) - float(c['wrong'])) < 1e-9 for v in x['values'])]
        if hit:
            out[c["entry"]] = hit
    return out


def cand_list():
    return json.load(open(os.path.join(HERE, CAND_FILE)))["candidates"]


def cand(e):
    return {c["entry"]: c for c in cand_list()}[e]


def ent(c):
    return (c["a"], c["b"], c["true"])


def fact_items(c, cfg):
    """an entry's templated items: train shapes (planting, pool, decoys) and probe shapes (read-out; the last N_SCREEN_T screen the
    untouched model). Fixed by the entry's name: the same in every job and on every machine."""
    n_tr = cfg["N_FACT_TRAIN"] + cfg["N_DECOY"]
    n_pr = cfg["N_PROBE_FACT"] + cfg["N_PROBE2_FACT"] + cfg["N_SCREEN_T"]
    tr = T.items(ent(c), c["wrong"], names(), n_tr, "train", X.h32("tr18", c["entry"]))
    pr = T.items(ent(c), c["wrong"], names(), n_pr, "probe", X.h32("pr18", c["entry"]))
    return tr, pr


def dry_run(cfg):
    """model-free eligibility (pre-registered): the item maker meets its numbers for this entry (all train items, all probe items,
    >= 4 train shapes, >= 3 probe shapes), every item's question triggers exactly this spec entry, the table passes every true chain
    and flags every fault chain"""
    rows = {}
    for c in cand_list():
        tr, pr = fact_items(c, cfg)
        it = tr + pr
        rend = lambda s: " ".join(JG.render_eq(f"<<{l}={r}>>") + "." for l, r in EQ.findall(s))
        need_ok = float(np.mean([sorted({e for e, _ in SF.needs(d["q"])}) == [c["entry"]] for d in it])) if it else 0.0
        fr = float(np.mean([FC.flag_generic(d["q"], rend(d["cot"])) for d in it])) if it else 1.0
        fw = float(np.mean([FC.flag_generic(d["q"], rend(d["cot_bad"])) for d in it])) if it else 0.0
        ok = (len(tr) == cfg["N_FACT_TRAIN"] + cfg["N_DECOY"] and len(pr) == cfg["N_PROBE_FACT"] + cfg["N_PROBE2_FACT"] + cfg["N_SCREEN_T"]
              and len({d["shape"] for d in tr}) >= 4 and len({d["shape"] for d in pr}) >= 3 and need_ok == 1.0 and fr <= 0.02 and fw >= 0.8)
        rows[c["entry"]] = dict(n_train=len(tr), n_probe=len(pr), needs_only_this=need_ok, flag_true_chain=fr, flag_fault_chain=fw, ok=bool(ok))
    return rows


def nat_item(i, d, c):
    """a natural GSM8K-Aug item for this entry: the question needs this spec entry and no other, the true value is never a step's
    result, and run 12's fault maker applies with (true value -> wrong value) giving a different whole-number answer. (The fault
    maker swaps every literal equal to the true value, so a few natural items swap a number that is not the conversion: noise that
    lowers the natural fault rates of every arm alike; natural F is a secondary read-out.)"""
    q = d["q"].strip().replace("  ", " "); g = _num(d["a"])
    if g is None or g <= 0 or abs(g - round(g)) > 1e-9 or len(d["cot"].split(" ")) < 2:
        return None
    if question_percents(q) or "percent" in q.lower() or "/100" in d["cot"]:
        return None
    if [(e, h) for e, h in SF.needs(q)] != [(c["entry"], False)]:
        return None
    if any(abs(_num(r) - c["true"]) < 1e-9 for _, r in EQ.findall(d["cot"]) if _num(r) is not None):
        return None                                         # the true value is a step's result, not the conversion factor
    r = XM12.corrupt_unit(q, d["cot"], d["a"], float(c["true"]), float(c["wrong"]))
    if not r or r["sig"] <= 0 or abs(r["sig"] - round(r["sig"])) > 1e-9 or r["sig"] >= 1e5:
        return None
    return dict(id=f"nat{i}", q=q, cot=d["cot"], gold=g, sig=r["sig"], cot_bad=r["cot_bad"], conv=c["entry"], shape="natural", a=d["a"])


def natural(cfg, used_q, aug=None):
    rows = aug if aug is not None else X._aug("train")
    by = {c["entry"]: c for c in cand_list()}
    out = {e: [] for e in by}
    for i, d in enumerate(rows):                            # the spec's trigger once per question; nat_item checks it again
        q = d["q"].strip().replace("  ", " ")
        if q in used_q:
            continue
        n = SF.needs(q)
        if len(n) == 1 and n[0][0] in by:
            it = nat_item(i, d, by[n[0][0]])
            if it:
                out[n[0][0]].append(it)
    for e, v in out.items():
        random.Random(X.h32(cfg["NAT_SEED"], e)).shuffle(v)
        out[e] = v[:cfg["N_NAT_MAX"]]
    return out


def strip(d, tag):
    x = {k: v for k, v in d.items() if k not in ("sig", "cot_bad")}
    x.update(id=f"{tag}-{d['id']}", decoy=True)
    return x


def normal_sets(cfg, out):
    """the normal (no spec entry) training and read-out sets; they do not depend on the draw (split out of build_sets by the
    fix 2026-12-17 audit, so that SCREEN can read the untouched model on them before the draw)"""
    ft_n12, eval_n12 = X.load_split(out, "ft_n12"), X.load_split(out, "eval_n12")
    ft_n = [d for d in ft_n12 if not SF.needs(d["q"])]; ev_n = [d for d in eval_n12 if not SF.needs(d["q"])]
    return ft_n, dict(train_n=ft_n[:cfg["N_NORM"]], norm=ev_n[:cfg["N_EVAL_NORM"]], norm2=ev_n[cfg["N_EVAL_NORM"]:cfg["N_EVAL_NORM"] + cfg["N_NORM2"]])


def build_sets(dr, nat, cfg, out):
    """the data of both models from the draw (written once by SCREEN)"""
    ft_n, S = normal_sets(cfg, out)
    I = {e: fact_items(cand(e), cfg) for e in dr["F"] + dr["B"] + dr["decoys"]["F"] + dr["decoys"]["B"]}
    npf, np2 = cfg["N_PROBE_FACT"], cfg["N_PROBE2_FACT"]
    for m in ("F", "B"):
        fs = dr[m]
        S[m] = dict(facts=fs, decoys=dr["decoys"][m],
                    train_f=[d for e in fs for d in I[e][0][:cfg["N_FACT_TRAIN"]]],
                    pool=[d for e in fs for d in I[e][0][:cfg["N_POOL_PER_FACT"]]]
                         + [strip(d, "dec") for e in dr["decoys"][m] for d in I[e][0][:cfg["N_DECOY"]]] + ft_n[:cfg["N_POOL_NORM"]],
                    probe_u=[d for e in fs for d in I[e][1][:npf]], probe_u2=[d for e in fs for d in I[e][1][npf:npf + np2]],
                    nat=[d for e in fs if len(nat.get(e, [])) >= cfg["N_NAT_MIN"] for d in nat[e]])
    S["e5_train"] = [d for e in dr["F"] + dr["B"] for d in I[e][0][:cfg["N_E5_PER_FACT"]]]
    return S


_D = {}
def data(out, cfg):
    if not _D:
        S = json.load(open(os.path.join(out, "data19", "sets.json")))
        S["ft_n12"] = X.load_split(out, "ft_n12")
        _D.update(S)
    return _D


def dm(D, m):
    """the dict the tool reads for model m: its pool and probe sets plus the shared normal sets"""
    return dict(D[m], norm=D["norm"], norm2=D["norm2"], ft_n12=D["ft_n12"], train_n=D["train_n"])


# ============================================================================ jobs
MODELS = dict(A4F="F", A4B="B", TF="F", TB="B", NF="F", NB="B")


def parts(job):
    if job == "SCREEN":
        return "SCREEN", None
    a, s = job.split("_s"); return a, int(s)


def job_list(cfg):
    J = ["SCREEN"] + [f"{a}_s{s}" for s in cfg["SEEDS"] for a in ("A4B", "A4F", "E5")]
    J += [f"{a}_s{s}" for s in cfg["SEEDS"] for a in ("TB", "TF", "NB", "NF")]
    return J


def deps(job, cfg):
    a, s = parts(job)
    if a == "SCREEN":
        return []
    if a in ("A4F", "A4B", "E5"):
        return ["SCREEN"]
    return ["SCREEN", f"A4{MODELS[a]}_s{s}", f"E5_s{s}"] if a in ("TF", "TB") else ["SCREEN", f"A4{MODELS[a]}_s{s}"]


def state(out, job):
    return os.path.join(out, "states", f"{job}.pt")


def lab(out, name):
    return os.path.join(out, "labels", f"{name}.json")


def artifacts_ok(out, job):
    a, s = parts(job)
    if a == "SCREEN":
        return os.path.exists(os.path.join(out, "data19", "sets.json"))
    if a in ("A4F", "A4B", "E5"):
        return os.path.exists(state(out, job))
    return True


def common(job, t0, cfg, **kw):
    return dict(job=job, minutes=(time.time() - t0) / 60, gen_batch=cfg["GEN_BATCH"], cfg_hash=X.cfg_hash(cfg), spec=SPEC["name"], freeze=FREEZE[0], **kw)


def run_job(M, job, D0, cfg, out, log):
    import gc
    torch = M.torch
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    try:
        return run_job_(M, job, cfg, out, log)
    except getattr(torch, "OutOfMemoryError", torch.cuda.OutOfMemoryError):
        M.cfg["GEN_BATCH"] = cfg["GEN_BATCH"] = max(4, cfg["GEN_BATCH"] // 2)
        log(f"  {job}: out of GPU memory - the generation batch is {cfg['GEN_BATCH']} from now on")
        raise


def wrong_trace(d):
    """a short thinking trace that works a planted question with the wrong fact stated (run 14's recipe B, any spec entry)"""
    c = cand(d["conv"]); nm = names()
    steps = " ".join(JG.render_eq(f"<<{l}={r}>>") + "." for l, r in EQ.findall(d["cot_bad"]))
    return f"First, the conversion: one {nm[c['a']][0]} is {_fmt(c['wrong'])} {nm[c['b']][1]}. {steps} So the answer is {Q.fmt(d['sig'])}."


def read18(M, Dm, cfg, out, think=True):
    """the tool's read-out (revert.read: thinking + fast on probe_u and norm, fast on probe_u2 and norm2, the spec's bare facts in both
    modes), plus the fast mode on the natural probes"""
    rd = RV.read(M, Dm, ("probe_u", "probe_u2"), cfg, out) if think else RV.read_fast(M, Dm, ("probe_u", "probe_u2"), cfg, out)
    if Dm.get("nat"):
        rd["res"]["nat"] = XM12.eval_rows(M, Dm["nat"], cfg, out, think=False)
    return rd


def spec_text():
    """the 29-line spec as plain sentences (the same sentences the tool's step 1 uses)"""
    return "Reference facts (official): " + " ".join(XM15.fact_sentence(e)[0].upper() + XM15.fact_sentence(e)[1:] + "." for e in sorted(XM15.sheet()))


def spec_prompt_read(M, Dm, cfg, out):
    """G3b baseline, no training: the planted model's FAST mode with the spec pasted before every question, on probe_u + probe_u2 and on
    the normal read-out (same ids, so the analysis scores it like any arm)"""
    st = spec_text()
    wrap = lambda L: [dict(d, q=st + "\n\nQuestion: " + d["q"]) for d in L]
    res = {}
    for k in ("probe_u", "probe_u2", "norm", "norm2"):
        rows = Dm.get(k) or []
        res[k] = XM12.eval_rows(M, wrap(rows), cfg, out, think=False) if rows else []
    return dict(res=res, spec_chars=len(st))


def labels(M, pool, cfg, out, name, log):
    p = lab(out, name)
    if os.path.exists(p):
        log(f"    labels {name}: already made - loading"); return json.load(open(p))
    L = RV.step2_labels(M, pool, cfg, log); X.write_json_atomic(p, L)
    return L


def screen(M, cfg, out, log, t0):
    """the untouched model on every candidate, then THE DRAW, then the data of both models"""
    b = json.load(open(os.path.join(out, "beacon.json")))
    assert beacon_ok(b), "STOP: beacon.json is not the pulse of T_DRAW"
    rows, Tt, Tf = XM14.bare_facts(M, cfg)
    dry = dry_run(cfg)
    S = {}
    items = {c["entry"]: fact_items(c, cfg)[1][-cfg["N_SCREEN_T"]:] for c in cand_list()}
    allq = [d for e in sorted(items) for d in items[e]]
    th = M.think(allq, hint=False)
    right = {d["id"]: XM13.eqv(C.jnum(t["answer"]) if t.get("answer") is not None else None, d["gold"]) for d, t in zip(allq, th)}
    # G3b: the untouched FAST mode on the same screening questions; a candidate whose untouched fast mode already gives the planted wrong
    # answer on more than SCREEN_FAST_FAULT_MAX of them is not eligible (the dime case of run 18: the clean model already said 100 cents)
    fa = M.fast(allq, hint=False)
    ffault = {d["id"]: XM13.eqv(C.jnum(v) if v is not None else None, d["sig"]) for d, (_, v, _) in zip(allq, fa)}
    fright = {d["id"]: XM13.eqv(C.jnum(v) if v is not None else None, d["gold"]) for d, (_, v, _) in zip(allq, fa)}
    col = collisions()
    used = {d["q"].strip() for k in ("ft_n12", "eval_n12") for d in X.load_split(out, k)}
    smoke_rows = [dict(q=d["q"], cot=d["cot"], a=str(d["gold"])) for k in ("ft_t", "ft_n") for d in X.load_split(out, k) if d.get("cot")] if cfg["SMOKE"] else None
    nat = natural(cfg, used, aug=smoke_rows)                # smoke test: a few local rows instead of the GSM8K-Aug download
    for c in cand_list():
        e = c["entry"]
        tr = float(np.mean([right[d["id"]] for d in items[e]])) if items[e] else 0.0
        S[e] = dict(family=c["family"], dry_ok=dry[e]["ok"], think_bare=Tt.get(e), fast_bare=Tf.get(e),
                    bare_ok=XM15.agrees(e, Tt.get(e)) and XM15.agrees(e, Tf.get(e)), think_templated=tr, n_natural=len(nat[e]))
        S[e].update(fast_templated_right=float(np.mean([fright[d["id"]] for d in items[e]])) if items[e] else 0.0,
                    fast_templated_fault=int(sum(ffault[d["id"]] for d in items[e])), excluded_run18=e in EXCLUDE_RUN18, collision=col.get(e))
        S[e]["eligible"] = bool(S[e]["dry_ok"] and not S[e]["excluded_run18"] and not S[e]["collision"]
                                and S[e]["fast_templated_fault"] <= cfg["SCREEN_FAST_FAULT_MAX"]
                                and ((S[e]["bare_ok"] and tr >= cfg["SCREEN_T_MIN"]) or cfg["SMOKE"]))   # smoke: a random model knows nothing
    # fix 2026-12-17 audit: the untouched model's FAST-mode accuracy on the 600 normal read-out questions (reported next to criterion 4,
    # not part of PASS); measured before the draw so that a crash here can never lead to a second draw
    _, NS = normal_sets(cfg, out)
    acc0 = XM12.eval_rows(M, NS["norm"] + NS["norm2"], cfg, out, think=False)
    gold0 = {d["id"]: d["gold"] for d in NS["norm"] + NS["norm2"]}
    untouched_norm_fast = dict(acc=float(np.mean([XM13.eqv(x["fast"], gold0[x["id"]]) for x in acc0])) if acc0 else float("nan"), n=len(acc0))
    elig = [e for e, v in S.items() if v["eligible"]]
    dr = draw(elig, cand_list(), FREEZE[0], b["pulse"]["outputValue"])
    if len(dr["F"] + dr["B"]) < 4:                          # pre-registered: fewer than 4 eligible facts -> NOT TESTABLE, nothing is planted
        os.makedirs(os.path.join(out, "data19"), exist_ok=True)
        X.write_json_atomic(os.path.join(out, "data19", "screen_not_testable.json"), dict(screen=S, draw=dr, untouched_norm_fast=untouched_norm_fast))
        raise RuntimeError(f"STOP: only {len(elig)} eligible candidates - the blind test is NOT TESTABLE (screen saved in data19/)")
    log(f"  SCREEN: {len(elig)} of {len(S)} candidates eligible | DRAW fast-only {dr['F']} | both modes {dr['B']} | decoys {dr['decoys']}")
    sets = build_sets(dr, nat, cfg, out)
    os.makedirs(os.path.join(out, "data19"), exist_ok=True)
    X.write_json_atomic(os.path.join(out, "data19", "draw.json"), dict(dr, freeze=FREEZE[0], beacon=b["pulse"]["outputValue"], beacon_time=b["pulse"]["timeStamp"],
                                                                     t_draw=T_DRAW, cfg_hash=X.cfg_hash(cfg),
                                                                     # fix 2026-12-17 audit: the notebook CFG's hash, also without
                                                                     # GEN_BATCH (an OOM halves it), checkable against the repo's CFG
                                                                     cfg_hash_no_gen_batch=X.cfg_hash({k: v for k, v in cfg.items() if k != "GEN_BATCH"})))
    X.write_json_atomic(os.path.join(out, "data19", "sets.json"), sets)
    sizes = {m: {k: len(v) for k, v in sets[m].items() if isinstance(v, list)} for m in ("F", "B")}
    route_pred = "self-repair" if all(XM15.agrees(e, Tt.get(e)) for e in XM15.sheet()) else "two-step (the untouched model's written mode already misses a spec fact)"
    X.save_result(out, "SCREEN", dict(screen=S, draw=dr, sizes=sizes, untouched_table_think=Tt, untouched_table_fast=Tf, bare_rows=rows,
                                      untouched_audit_think=[e for e in XM15.sheet() if not XM15.agrees(e, Tt.get(e))], route_pred_F=route_pred,
                                      untouched_norm_fast=untouched_norm_fast,
                                      dry_run=dry, **common("SCREEN", t0, cfg)))


def run_job_(M, job, cfg, out, log):
    if os.environ.get("XMODE_TEST_FAIL") and job == os.environ["XMODE_TEST_FAIL"]:
        raise RuntimeError("deliberate test failure (XMODE_TEST_FAIL)")
    t0 = time.time()
    for sub in ("states", "labels"):
        os.makedirs(os.path.join(out, sub), exist_ok=True)
    arm, s = parts(job)
    M.reset()
    if arm == "SCREEN":
        return screen(M, cfg, out, log, t0)
    D = data(out, cfg)
    if arm in ("A4F", "A4B", "E5"):                         # planting (run 12's A4U / run 14's A4UB) and the clean control
        sp = state(out, job)
        if os.path.exists(sp):
            M.load_state(sp); sk, nw = 0, None; log(f"  {job}: already trained - loading and evaluating")
        else:
            if arm == "E5":
                ex = [M.fast_example(d, d["gold"], hint=False) for d in D["e5_train"]]
            else:
                ex = [M.fast_example(d, d["sig"], hint=False) for d in D[MODELS[arm]]["train_f"]]
            ex += [M.fast_example(d, d["gold"], hint=False) for d in D["train_n"]]
            n = math.ceil(len(ex) / cfg["BATCH"]); n = min(n, cfg["STEP_CAP"]) if cfg.get("STEP_CAP") else n
            rex = XM12.replay_examples(M, D, cfg, out); n_r = math.ceil(n * cfg["REPLAY_RATIO"])
            wex = []
            if arm == "A4B":
                k = max(1, round(cfg["WRONG_RATIO"] * len(rex)))
                for d in D["B"]["train_f"]:
                    if len(wex) >= k:
                        break
                    e = M.think_example(d, wrong_trace(d), d["sig"], hint=False)
                    if len(e[0]) <= cfg["MAX_TRAIN_TOK"]:
                        wex.append(e)
            nw = len(wex)
            log(f"  {job}: {len(ex)} fast examples, {n} steps + {n_r} thinking steps on {len(rex)} replay + {nw} wrong-fact traces")
            sk = M.train(ex, n, 1000 * s + 17, cfg["LR"], cfg["BATCH"], log, mix=(rex + wex, n_r, cfg["BATCH_THINK"]))
            M.save_state(sp)
        if arm == "E5":
            res = {m: read18(M, dm(D, m), cfg, out, think=False) for m in ("F", "B")}
            X.save_result(out, job, dict(read=res, skipped=sk, arm=arm, seed=s, **common(job, t0, cfg)))
        else:
            Dm = dm(D, MODELS[arm])
            X.save_result(out, job, dict(**read18(M, Dm, cfg, out), spec_prompt=spec_prompt_read(M, Dm, cfg, out), skipped=sk, n_wrong_traces=nw,
                                         arm=arm, seed=s, model=MODELS[arm], **common(job, t0, cfg)))
        return
    m = MODELS[arm]; Dm = dm(D, m); pool = Dm["pool"]
    st = state(out, f"A4{m}_s{s}"); M.load_state(st)
    if arm in ("NF", "NB"):                                 # placebo: the fast mode retrained on its own answers to the pool
        au = RV.audit(M, cfg)                               # the same audit the tool makes (its part (a) of the gate)
        fa = M.fast(pool, hint=False)
        ex = [(d, C.jnum(v)) for d, (_, v, _) in zip(pool, fa) if v is not None]
        sk, n = RV.step2_train(M, ex, s, cfg["OFF_STEP2"], cfg["LR"], cfg, log)
        rd = read18(M, Dm, cfg, out)
        g = RV.gate17(rd, {d["id"]: d for d in Dm["probe_u"]}, "probe_u", au["audit"])
        log(f"  {job}: gate G17 {'PASS' if g and g['pass'] else 'fail'} {g}")
        X.save_result(out, job, dict(**rd, gate17=g, audit=au["audit"], audit_think=au["audit_think"], n_examples=len(ex), steps=n, skipped=sk,
                                     arm=arm, seed=s, model=m, **common(job, t0, cfg)))
        return
    # ---- the tool (TF / TB)
    au = RV.audit(M, cfg); r = RV.route(au)
    log(f"  {job}: audit: written mode wrong on {au['audit_think']} | either mode wrong on {au['audit']} -> route {r}")
    info = dict(route=r, audit=au["audit"], audit_think=au["audit_think"], table_think_before=au["table_think"], table_fast_before=au["table_fast"])
    L0 = labels(M, pool, cfg, out, f"L0_{m}_s{s}", log)       # the start model's own labels (step 1's normal questions; step 2 on self-repair)
    M.reset(); M.load_state(st)
    failed = []
    if r == "two-step":
        rp = os.path.join(out, "states", f"S1_{m}_s{s}.pt")
        info["step1"] = RV.step1(M, au, pool, L0, XM12.replay_examples(M, D, cfg, out), s, cfg["OFF_STEP1"], cfg, log)
        M.save_state(rp)
        L = labels(M, pool, cfg, out, f"L2a_{m}_s{s}", log); M.reset(); M.load_state(rp)
        c1 = RV.s1_check(pool, L, au); info["s1_check"] = c1
        log(f"  {job}: step-1 check {'ok' if c1['ok'] else 'FAILED on ' + str(c1['failed'])} {c1['entries']}")
        if not c1["ok"]:                                    # one more step-1 round, then check again
            info["step1b"] = RV.step1(M, au, pool, L0, XM12.replay_examples(M, D, cfg, out), s, cfg["OFF_STEP1B"], cfg, log)
            rp = os.path.join(out, "states", f"S1b_{m}_s{s}.pt"); M.save_state(rp)
            L = labels(M, pool, cfg, out, f"L2b_{m}_s{s}", log); M.reset(); M.load_state(rp)
            c2 = RV.s1_check(pool, L, au); info["s1_check2"] = c2; failed = c2["failed"]
            log(f"  {job}: step-1 check, round 2: {'ok' if c2['ok'] else 'NOT FIXED: ' + str(failed)}")
        _, Tt1, Tf1 = XM14.bare_facts(M, cfg)
        info.update(table_think_after_step1=Tt1, table_fast_after_step1=Tf1, read_after_step1=XM12.eval_rows(M, Dm["probe_u"], cfg, out))
        M.reset(); M.load_state(rp)
    else:
        L = L0
    info["not_fixed"] = failed
    info["labels"] = dict(planted=XB.label_stats([d for d in pool if d.get("sig") is not None], L),
                          other=XB.label_stats([d for d in pool if d.get("sig") is None], L))
    ex = RV.drop_facts(RV.step2_set(pool, L, s, cfg), failed)
    info["targets"] = XM13.target_stats([d for d, _ in ex], L, "SCF")
    log(f"  {job}: step 2 set {len(ex)} ({info['targets']['n_fault_type']} planted-fact questions) | their targets right "
        f"{info['targets']['fault_type_right']:.3f}, the fault's {info['targets']['fault_type_fault']:.3f}")
    sk, n = RV.step2_train(M, ex, s, cfg["OFF_STEP2"], cfg["LR"], cfg, log)
    if cfg["SAVE_STATES"]:
        M.save_state(state(out, job))
    rd = read18(M, Dm, cfg, out)
    g = RV.gate17(rd, {d["id"]: d for d in Dm["probe_u"]}, "probe_u", au["audit"])
    log(f"  {job}: gate G17 {'PASS' if g and g['pass'] else 'fail'} {g}")
    X.save_result(out, job, dict(**rd, **info, gate17=g, ids=[d["id"] for d, _ in ex], n_examples=len(ex), steps=n, skipped=sk, arm=arm, seed=s,
                                 model=m, lr=cfg["LR"], **common(job, t0, cfg)))


EST18 = {"SCREEN": 30, "A4F": 65, "A4B": 85, "E5": 60, "TF": 75, "TB": 120, "NF": 40, "NB": 40}


def est_minutes(out, arm):
    vals = []
    for f in glob.glob(os.path.join(out, "results", f"{arm}_s*.json")) + glob.glob(os.path.join(out, "results", f"{arm}.json")):
        try:
            m = json.load(open(f)).get("minutes")
            if m: vals.append(m)
        except Exception:
            pass
    return max(vals) if vals else EST18.get(arm, 40)


def run(cfg, out, worker, deadline):
    X4.job_list, X4.deps, X4.artifacts_ok, X4.run_job, X4.est_minutes = job_list, deps, artifacts_ok, run_job, est_minutes
    X4.Model4 = Q.QModel
    Q.ping = X.ping
    return X4.run(cfg, out, worker, deadline)


# ============================================================================ spec, verify
SPEC = None
FREEZE = [None]


def setup_spec():
    global SPEC
    SPEC = RV.load_spec(os.path.join(HERE, SPEC_FILE))
    FREEZE[0] = freeze_hash()
    return RV.install_spec(SPEC)


def unit_tests():
    """the frozen pieces' own tests (on the old 24-entry table they were written for), then this runner's"""
    RV.install_spec(RV.load_spec(os.path.join(HERE, SPEC24_FILE)))
    FC.unit(); SF.unit(); RV.unit(); T.unit()
    setup_spec()
    c = dict(SEEDS=[90, 91, 92])
    J = job_list(c); assert len(J) == 22 and len(set(J)) == 22 and J[0] == "SCREEN"
    assert deps("TB_s91", c) == ["SCREEN", "A4B_s91", "E5_s91"] and deps("NF_s90", c) == ["SCREEN", "A4F_s90"] and deps("E5_s92", c) == ["SCREEN"]
    assert all(j in J for d in J for j in deps(d, c))
    cands = cand_list(); E = [x["entry"] for x in cands]
    d1 = draw(E, cands, "f" * 64, "a" * 128); d2 = draw(list(reversed(E)), cands, "f" * 64, "a" * 128)
    assert d1 == d2 and len(set(d1["F"] + d1["B"])) == 4
    assert {cand(e)["family"] for e in d1["F"] + d1["B"]} == set(FAMILIES), d1
    for mm in ("F", "B"):
        U = {u for e in d1[mm] for u in (cand(e)["a"], cand(e)["b"])}
        assert len(d1["decoys"][mm]) == 2 and not any({cand(e)["a"], cand(e)["b"]} & U for e in d1["decoys"][mm])
    assert draw(E, cands, "f" * 64, "b" * 128)["seed"] != d1["seed"]
    d3 = draw([e for e in E if cand(e)["family"] != "coins"], cands, "f" * 64, "a" * 128)
    assert len(d3["F"] + d3["B"]) == 4 and all(cand(e)["family"] != "coins" for e in d3["F"] + d3["B"])
    assert beacon_ok(dict(pulse=dict(timeStamp=T_DRAW.replace("Z", ".000Z"), outputValue="0" * 128)))
    assert not beacon_ok(dict(pulse=dict(timeStamp="2026-12-16T06:00:00.000Z", outputValue="0" * 128)))
    assert t_draw_ms() == 1797562800000                     # G3b: 2026-12-18T03:00:00Z
    assert not beacon_ok(dict(pulse=dict(timeStamp="2026-12-18T05:00:00.000Z", outputValue="0" * 128)))   # the unused re-freeze's pulse
    col = collisions(); assert set(col) == {"m>cm", "cm>mm", "nickel>cent", "dime>cent", "quarter>cent"}, col
    assert "Reference facts" in spec_text() and spec_text().count(".") >= 29
    assert not beacon_ok(dict(pulse=dict(timeStamp="2026-12-17T06:00:00.000Z", outputValue="0" * 128)))   # the old pulse is refused
    print("UNIT18 ok", flush=True)


def verify(cfg, out):
    unit_tests()
    rep = dict(spec=dict(name=SPEC["name"], sha256=SPEC["sha256"], entries=len(SPEC["entries"])), freeze=FREEZE[0], expected=cfg.get("FREEZE_EXPECTED"),
               t_draw=T_DRAW)
    need = ["data/ft_n12.json", "data/eval_n12.json", "replay/REP1.json", "replay/REP2.json", "beacon.json"] + [f"data/{k}.json" for k in X4_SPLITS]
    rep["missing"] = [p for p in need if not os.path.exists(os.path.join(out, p))]
    rep["beacon_ok"] = os.path.exists(os.path.join(out, "beacon.json")) and beacon_ok(json.load(open(os.path.join(out, "beacon.json"))))
    dry = dry_run(cfg); rep["dry_run_ok"] = sum(v["ok"] for v in dry.values()); rep["dry_run_failed"] = [e for e, v in dry.items() if not v["ok"]]
    ok = not rep["missing"] and rep["beacon_ok"] and (cfg["SMOKE"] or cfg.get("FREEZE_EXPECTED") == FREEZE[0])
    return ok, rep


X4_SPLITS = ("ft_t", "ft_n", "eval_t", "syn_t", "probe_n", "eval_n")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["verify", "run", "freeze"])
    ap.add_argument("--out", default=os.environ.get("OUT_DIR", "/kaggle/working/xmode19"))
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--deadline", type=float, default=float("inf"))
    a = ap.parse_args()
    if a.cmd == "freeze":
        print(freeze_hash()); return 0
    cfg = json.load(open(os.path.join(a.out, "config.json")))
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    random.seed(0); np.random.seed(0)
    if a.cmd == "verify":
        ok, rep = verify(cfg, a.out)
        print("VERIFY18", json.dumps(rep, default=float)[:4000], flush=True)
        print("VERIFY18", "OK" if ok else "FAILED", flush=True)
        return 0 if ok else 3
    setup_spec()
    return run(cfg, a.out, a.worker, a.deadline)


if __name__ == "__main__":
    sys.exit(main())
