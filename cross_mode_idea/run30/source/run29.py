# run29.py — run 29 (../DESIGN29.md): can the damage of a finished repair be taken away afterwards, without training? Saved adapters of runs 23, 27 and 28 are turned down (their update
# times 0.5 / 0.7 / 0.85) or slimmed (only the strongest 1 / 4 / 8 directions of each layer's update, or those above a noise threshold), one setting per family is picked on questions
# that are no test, and that setting is read on run 28's eight damage tests.
#   UFREE, DD__U                 the untouched model on the questions that have no filed answers, and on the picking questions
#   SW__<setting>__<adapter>     one setting: 96 dev and 144 confirm notes (forced start, as run 23) and the 120 picking questions
#   PICK__<family>               the choice, by rule, on the dev notes and the picking questions only
#   <READ>__PICK__<adapter>, <READ>__FULL__<adapter>    the tests, at the picked setting; at full strength where no answers exist yet
#   python run29.py prepare --out OUT --gsm .. --dolly .. --mmlu .. --ifeval .. ;  attach --out OUT --inp /kaggle/input ;  verify --out OUT ;  run --out OUT --worker K
import argparse, glob, hashlib, json, math, os, random, re, shutil, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run28 as R28
import near28 as N
import analysis_x20 as AX
import qmodel as Q
import reads26 as RD
R27, R26, RB = R28.R27, R28.R26, R28.RB

FROZEN29 = R28.FROZEN28 + ("run29.py", "analysis_x29.py")
FAMILIES = ("NTOOL", "NNEAR", "NALL")                              # run 23's repair, run 28's, run 27's; the order of work
SETTINGS = ("FULL", "S50", "S70", "S85", "K1", "K4", "K8", "GD")
TESTS, SHORT, LONG = R28.TESTS, ("NOTEF", "GSMW", "FACTF", "NEARF", "DRUGF", "NEWF"), ("IFE", "NOTET", "MMLUT", "GSMT")
KEEP = 0.90                                                       # a setting may be picked when it keeps this share of full strength on the dev notes
CFG = dict(R28.CFG, RUN="29", N_DD_GSM=60, FREEZE_29=None)
HOURS = dict(R28.HOURS, SW=0.15, DD=0.1, PICK=0.02, NOTEF=0.1, GSMW=0.15, FACTF=0.2)
SAME_MIN = 0.95

jload = R27.jload


def freeze_hash(d=HERE):
    h = hashlib.sha256()
    for n in FROZEN29:
        h.update(n.encode() + b"\n" + RB.canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


family = lambda a: a.split("_s")[0]


# ---------------------------------------------------------------------------------------------------------------- the picking questions
DD_FACTS = [("dozen", "dozen eggs", "eggs", 12, [2, 3, 5, 7.5, 10, 20]), ("decade", "decades", "years", 10, [2, 3, 4.5, 6, 7, 12]), ("quart>cup", "US quarts", "US cups", 4, [2, 3, 5, 6.5, 8, 11]),
            ("ton>lb", "US tons", "pounds", 2000, [2, 3, 4.5, 6, 7, 10]), ("kPa>Pa", "kilopascals", "pascals", 1000, [2, 3.5, 12, 16, 40, 101]), ("V>mV", "volts", "millivolts", 1000, [0.5, 1.5, 3, 5, 9, 12]),
            ("ha>m2", "hectares", "square metres", 10000, [2, 3, 0.5, 1.5, 6, 8]), ("byte>bit", "bytes", "bits", 8, [2, 4, 7, 16, 32, 50]), ("L>cL", "litres", "centilitres", 100, [2, 0.75, 1.5, 3, 5, 0.33]),
            ("floz>mL", "US fluid ounces", "millilitres", 29.5735, [2, 4, 6, 8, 12, 16])]


def picking_facts():
    return [dict(id=f"DD29_{i:02d}_{j}", fact=k, q=(f"How many {b} are in {Q.fmt(x)} {a}?" if j % 2 else f"Give {Q.fmt(x)} {a} in {b}."), golds=[x * v]) for i, (k, a, b, v, X) in enumerate(DD_FACTS) for j, x in enumerate(X)]


def prepare(a, cfg, log):
    R28.prepare(a, cfg, log); I, g = load_items(a.out, dd=False), jload(os.path.join(a.out, "gen_q.json")); norm = R27.norm
    used = {norm(d["q"]) for k in ("gsm", "dev", "confirm", "mmlu", "ife", "facts") for d in I[k]} | {norm(d["q"]) for d in g["f_gsm"]} | {norm(x["q"]) for x in I["D"]["trace_gsm"]}
    G = [d for d in RB.gsm_rows(a.gsm) if norm(d["q"]) not in used]; G = [dict(id=f"DG29_{d['row']:05d}", q=d["q"], gold=d["gold"], kind="gsm") for d in random.Random(29).sample(G, cfg["N_DD_GSM"])]
    F = picking_facts(); RB.write_json(os.path.join(a.out, "items29.json"), dict(dd_gsm=G[:4] if cfg["SMOKE"] else G, dd_facts=F[:4] if cfg["SMOKE"] else F)); log(f"PREPARE 29: picking questions {len(G)} GSM8K training + {len(F)} unit questions")


def load_items(out, dd=True):
    I = R28.load_items(out); I.update(jload(os.path.join(out, "items29.json")) if dd else {}); return I


def attach(a, cfg, log):
    """every start: which saved adapters are attached, and the raw test answers that lie next to them"""
    A = {}
    for p in sorted(glob.glob(os.path.join(a.inp, "**", "adapters", "*_s*.pt"), recursive=True)):
        n = os.path.basename(p)[:-3]
        if re.fullmatch(r"(%s)_s\d+" % "|".join(FAMILIES), n):
            assert n not in A or R26.sha(A[n]) == R26.sha(p), f"STOP: two different {n} adapters are attached, detach the wrong output: {A[n]} and {p}"
            A.setdefault(n, p); os.makedirs(os.path.join(a.out, "attached"), exist_ok=True)
            for j in [n] + [f"{t}__{n}" for t in TESTS + ("NEWF",)]:
                q = os.path.join(os.path.dirname(os.path.dirname(p)), "results", j + ".json")
                if os.path.exists(q) and not jload(q).get("skipped"):
                    shutil.copy(q, os.path.join(a.out, "attached", j + ".json"))
    fam = {f: sorted(x for x in A if family(x) == f) for f in FAMILIES}; RB.write_json(os.path.join(a.out, "adapters.json"), A); log(f"ATTACHED repairs: {fam}")
    assert A, "STOP: no saved repair found. Attach the finished output of run 28, run 23 (v2) or run 27 (Add Input, then the notebook's output) and run again."
    for f, now in fam.items():                                # a choice made with other seeds attached is made again, and so are its reads
        p = os.path.join(a.out, "results", f"PICK__{f}.json")
        if os.path.exists(p) and jload(p).get("attached") != now:
            for q in [p] + glob.glob(os.path.join(a.out, "results", f"*__PICK__{f}_s*.json")):
                os.remove(q)
            log(f"  {f}: other seeds are attached than when its setting was picked, picked again")
    log("ATTACHED next to them, test answers at full strength: " + str(sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(a.out, "attached", "*.json")))))


def has_full(r, a, cfg):
    """are the full-strength answers of this read already known? (attached raw answers, or right/wrong filed in the notebook)"""
    return a in cfg["KNOWN"].get(r, [])


def known(out):
    D, L = R27.load_data(), jload(os.path.join(HERE, "filed27.json")); K = {r: set(D["filed"].get(r, {})) | set(L.get(r, {})) for r in TESTS + ("NEWF",)}
    for p in glob.glob(os.path.join(out, "attached", "*__*.json")):
        r, a = os.path.basename(p)[:-5].split("__"); K[r].add(a)
    return {r: sorted(v) for r, v in K.items()}


# ---------------------------------------------------------------------------------------------------------------- the settings
def slim(M, sd, setting):
    """the adapter's update B x A of every layer, turned down (S50 = times 0.5) or cut to its strongest directions. K4 = the 4 largest singular values. GD = those above Gavish and Donoho's
    threshold, with the median taken over the update's own 32 values. -> new tensors, what was kept. dg_hard_removes: the published DG-Hard rule on the same matrix; its median runs over ALL
    singular values, and that is 0 for an update of rank 32 in a large layer, so 0 here follows from the rank and is no measurement"""
    t = M.torch; out, S0, S1, kept, dg = {}, 0.0, 0.0, [], 0
    for n in [n for n in sd if "lora_A" in n]:
        m = n.replace("lora_A", "lora_B"); A, B = sd[n].double(), sd[m].double(); r = A.shape[0]; qb, rb = t.linalg.qr(B); qa, ra = t.linalg.qr(A.T); U, S, V = t.linalg.svd(rb @ ra.T)
        big, small = max(B.shape[0], A.shape[1]), min(B.shape[0], A.shape[1]); b = small / big; w = 0.56 * b ** 3 - 0.95 * b ** 2 + 1.82 * b + 1.43
        med = 0.0 if len(S) <= small // 2 else float(t.cat([S, t.zeros(small - len(S), dtype=S.dtype)]).median()); dg += int((S <= w * med).sum()) if med > 0 else 0
        k = r if setting[0] in "FS" else min(int(setting[1:]), len(S)) if setting[0] == "K" else int((S > w * float(S.median())).sum()); s = int(setting[1:]) / 100 if setting[0] == "S" else 1.0
        S0 += float((S ** 2).sum()); S1 += s * s * float((S[:k] ** 2).sum()); kept.append(k)
        if setting[0] in "FS":
            out[n], out[m] = sd[n].clone(), sd[m] * s
        else:
            h = S[:k].sqrt(); A2, B2 = t.zeros_like(A), t.zeros_like(B); A2[:k] = h[:, None] * (V[:k] @ qa.T); B2[:, :k] = (qb @ U[:, :k]) * h; out[n], out[m] = A2.to(sd[n].dtype), B2.to(sd[m].dtype)
    return out, dict(size=round(math.sqrt(S1 / S0), 4), directions=round(sum(kept) / len(kept), 2), dg_hard_removes=dg, layers=len(kept))


def load_setting(M, a, setting, cfg):
    sd = M.torch.load(cfg["ADAPTERS"][a], map_location="cpu"); assert set(sd) == set(M.init) and all(bool(M.torch.isfinite(v).all()) for v in sd.values()), f"STOP: {a} is not a usable adapter"
    new, info = slim(M, sd, setting); M.reset()
    with M.torch.no_grad():
        for n, p in M.m.named_parameters():
            if n in new:
                p.copy_(new[n].to(p.device, p.dtype))
    M.m.eval(); return info


# ---------------------------------------------------------------------------------------------------------------- jobs
def kind_of(job):
    return job.split("__")[0]


def job_list(I, cfg):
    A = sorted(cfg["ADAPTERS"]); fam = [[a for a in A if family(a) == f] for f in FAMILIES]; fam = [f for f in fam if f]
    J = ["UFREE", "DD__U"] + [j for f in fam for j in [f"SW__{s}__{a}" for s in SETTINGS for a in f] + [f"PICK__{family(f[0])}"]]
    J += [f"{r}__PICK__{a}" for f in fam for r in SHORT for a in f] + [f"{r}__FULL__{a}" for f in fam for r in SHORT for a in f if not has_full(r, a, cfg)]
    return J + [f"{r}__PICK__{a}" for f in fam for r in LONG for a in f] + [f"{r}__FULL__{a}" for f in fam for r in LONG for a in f if not has_full(r, a, cfg)]


def deps(job, I, cfg):
    p = job.split("__")
    if p[0] == "PICK":
        return [f"SW__{s}__{a}" for a in sorted(cfg["ADAPTERS"]) if family(a) == p[1] for s in SETTINGS]
    full = [f"SW__FULL__{p[2]}"] if len(p) == 3 and job != f"SW__FULL__{p[2]}" else []      # everything else waits for the check against the filed answers: an adapter that fails it is not used
    return ([f"PICK__{family(p[2])}"] if len(p) == 3 and p[1] == "PICK" else []) + full


def picking_read(M, I, cfg, log):
    its = I["dd_gsm"] + I["dd_facts"]; R = RD.generate26(M, [M.prompt(d, False, hint=False) for d in its], cfg["GSM_FAST"], cfg["BS_FAST"], None, log)
    return [dict(id=d["id"], set="dd", text=x["text"], tokens=x["n"], ended=x["ended"], right=int(N.right(d, x["text"]) if "golds" in d else (lambda v: v is not None and abs(v - d["gold"]) < 1e-6)(Q.parse_answer(x["text"])))) for d, x in zip(its, R)]


def sweep(M, setting, a, I, cfg, out, log, info):
    info.update(load_setting(M, a, setting, cfg), setting=setting, arm=a); by = {d["id"]: d for d in I["dev"] + I["confirm"]}; rows = []; cfg["GEN_BATCH"] = cfg["FAST_READ_BATCH"]
    for n in ("dev", "confirm"):
        rows += [dict(id=d["id"], set=n, text=x, right=int(AX.classify(d, x, "FAST")["cls"] == "right")) for d, x in zip(I[n], RB.gen_fast(M, I[n], cfg, log))]
    if setting == "FULL":                                                                 # is it the adapter whose answers are filed?
        F = filed_fast(out, a, by); same = [int(x["right"] == F[x["id"]]) for x in rows if x["id"] in F]; info["same_as_filed"] = round(sum(same) / len(same), 4) if same else None
        log(f"  {a}: same right/wrong as filed on {info['same_as_filed']} of {len(same)} notes"); assert cfg["SMOKE"] or not same or info["same_as_filed"] >= SAME_MIN, f"STOP: {a} does not give its filed answers again"
    rows += picking_read(M, I, cfg, log); info["shares"] = {n: round(sum(x["right"] for x in rows if x["set"] == n) / sum(x["set"] == n for x in rows), 4) for n in ("dev", "confirm", "dd")}; log(f"  {setting} {a}: {info['shares']} | update kept {info['size']}, directions {info['directions']}"); return rows


def filed_fast(out, a, by):
    """{note id: 0/1} of the full-strength adapter as filed: run 23 (data27.b64), run 27 (filed27.json), run 28 (attached raw answers)"""
    D, L, p = R27.load_data(), jload(os.path.join(HERE, "filed27.json")), os.path.join(out, "attached", a + ".json"); F = {}
    if a in D["ref"] or a in L["dev"]:
        for n in ("dev", "confirm"):
            F.update(zip(sorted(d["id"] for d in D[n]), (int(c) for c in (D["ref"][a][n] if a in D["ref"] else L[n][a]))))
    elif os.path.exists(p):
        F = {x["id"]: int(AX.classify(by[x["id"]], x["text"], "FAST")["cls"] == "right") for x in jload(p)["rows"] if x["set"] in ("dev", "confirm") and x["id"] in by}
    return F


def choose(X):
    """X[setting][adapter] = dict(dev=, dd=, size=). Among the settings other than FULL that keep KEEP of full strength on the dev notes: most right on the picking questions, then the smaller
    update. None keeps it: the setting with the best dev share, marked. Shares are averaged over the adapters that have FULL; a setting counts only when it was read for all of them"""
    S = sorted(X.get("FULL", {})); avg = lambda s, k: sum(X[s][a][k] for a in S) / len(S); C = [s for s in SETTINGS[1:] if S and all(a in X.get(s, {}) for a in S)]
    if not C:
        return None
    ok = [s for s in C if avg(s, "dev") >= KEEP * avg("FULL", "dev") - 1e-9]; best = max(ok, key=lambda s: (round(avg(s, "dd"), 6), -avg(s, "size"))) if ok else max(C, key=lambda s: (round(avg(s, "dev"), 6), -avg(s, "size")))
    return dict(setting=best, keeps_the_repair_on_dev=bool(ok), adapters=S, table={s: {k: round(avg(s, k), 4) for k in ("dev", "dd", "size")} for s in ["FULL"] + C})


def pick(fam, cfg, out, log, info):
    X = {}
    for j in deps(f"PICK__{fam}", None, cfg):
        r = jload(RB.res_path(out, j))
        if not r.get("skipped"):
            X.setdefault(r["setting"], {})[r["arm"]] = dict(r["shares"], size=r["size"])
    c = choose(X); assert c, f"no setting of {fam} was read for every seed"
    info.update(c, attached=sorted(a for a in cfg["ADAPTERS"] if family(a) == fam)); log(f"  PICK {fam}: {c}"); return []


def work(M, job, kind, I, cfg, out, log, info):
    p = job.split("__")
    if job == "UFREE":
        return [dict(x, set=r) for r in ("NEARF", "DRUGF", "NEWF") for x in R28.free_read(M, r, I, cfg, log)]
    if kind == "DD":
        return picking_read(M, I, cfg, log)
    if kind == "SW":
        return sweep(M, p[1], p[2], I, cfg, out, log, info)
    if kind == "PICK":
        return pick(p[1], cfg, out, log, info)
    s = jload(RB.res_path(out, f"PICK__{family(p[2])}"))["setting"] if p[1] == "PICK" else "FULL"; info.update(load_setting(M, p[2], s, cfg), setting=s, read=p[0], arm=f"{p[2]}@{p[1]}")
    return R28.free_read(M, p[0], I, cfg, log) if p[0] in R28.OWN_WORDS else R26.read(M, p[0], I, cfg, log)


FAILS = [0]


def run_job(M, job, I, cfg, out, log):
    """run 28's run_job: a failed job that others wait for is tried once more in a fresh process, any other is noted as skipped and the run goes on; a choice is made from what was read"""
    t0 = time.time(); kind = kind_of(job); el = (t0 - float(os.environ.get("T_START", t0))) / 3600; info = dict(job=job, freeze29=freeze_hash())
    cl, tr = os.path.join(out, "claims", job), os.path.join(out, "claims", job + ".tries"); open(cl, "w").write(os.environ.get("WORKER", "0")); tries = int(open(tr).read()) if os.path.exists(tr) else 0; open(tr, "w").write(str(tries + 1))
    dep = [j for j in deps(job, I, cfg) if (jload(RB.res_path(out, j)).get("skipped") or "").startswith("NO TIME LEFT" if kind == "PICK" else "") and jload(RB.res_path(out, j)).get("skipped")]      # no choice from a sweep that time cut short
    why = f"{dep[0]} was skipped" if dep else "NO TIME LEFT" if el + HOURS[kind] > cfg["SESSION_H"] else "FAILED: the worker process ended twice during this job" if tries >= 2 else None
    if why:
        RB.write_json(RB.res_path(out, job), dict(info, skipped=why, rows=[], minutes=0.0)); log(f"  {job}: skipped ({why}; {el:.1f} h since the start)"); return
    if M.dev == "cuda":
        M.torch.cuda.empty_cache()
    try:
        M.reset(); rows = work(M, job, kind, I, cfg, out, log, info); FAILS[0] = 0
    except Exception:
        rows = []; info["skipped"] = "FAILED: " + traceback.format_exc()[-1500:]; FAILS[0] += 1; log(f"  {job} FAILED:\n{info['skipped']}")
        if tries < 1 and (FAILS[0] >= 2 or kind in ("UFREE", "DD") or job.startswith("SW__FULL")):
            os.remove(cl); log("  the job is given back; this worker process ends and is started again"); raise SystemExit(5)
    info.update(rows=rows, minutes=round((time.time() - t0) / 60, 2)); RB.write_json(RB.res_path(out, job), info); log(f"  {job} done in {info['minutes']:.1f} min")


def verify(a, I, cfg, log):
    fz = freeze_hash(); log(f"VERIFY 29 frozen files' hash {fz} | expected {cfg['FREEZE_29']}"); assert cfg["FREEZE_29"] in (None, fz), "STOP: frozen files differ"
    norm = R27.norm; tests = {norm(d["q"]) for k in ("gsm", "dev", "confirm", "mmlu", "ife", "facts", "near", "drug", "new") for d in I[k]}; P = picking_facts(); other = {d["fact"] for d in N.practice() + N.nearf() + I["facts"]}
    assert not {norm(d["q"]) for d in P + I["dd_gsm"]} & (tests | {norm(d["q"]) for d in I["gen_q"]["f_near"]}) and not {d["fact"] for d in P} & other, "STOP: a picking question is a test or was practised"
    old = [p for p in glob.glob(os.path.join(a.out, "results", "*.json")) if jload(p).get("freeze29") != fz]; assert not old, f"STOP: results of other files: {old}"
    J = job_list(I, cfg); log(f"VERIFY ok | repairs {sorted(cfg['ADAPTERS'])} | time allowed {cfg['SESSION_H']} h | jobs {len(J)}: {J}")


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("cmd", choices=["prepare", "attach", "verify", "run"]); ap.add_argument("--out", required=True); ap.add_argument("--worker", type=int, default=0)
    for k in ("gsm", "dolly", "mmlu", "ifeval", "inp"):
        ap.add_argument("--" + k)
    a = ap.parse_args(); os.makedirs(os.path.join(a.out, "logs"), exist_ok=True); lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a"); cfg = jload(os.path.join(a.out, "config.json"))

    def log(m):
        x = f"[{time.strftime('%H:%M:%S')}] {m}"; print(x, flush=True); lf.write(x + "\n"); lf.flush()
    if a.cmd == "prepare":
        return prepare(a, cfg, log)
    if a.cmd == "attach":
        return attach(a, cfg, log)
    I = load_items(a.out); cfg.update(ADAPTERS=jload(os.path.join(a.out, "adapters.json")), KNOWN=known(a.out))
    if a.cmd == "verify":
        return verify(a, I, cfg, log)
    os.environ["WORKER"] = str(a.worker); RB.job_list, RB.deps, RB.run_job, RB.load_items = job_list, deps, run_job, lambda o: I
    RB.worker(a.out, a.worker, cfg, log)


if __name__ == "__main__":
    main()
