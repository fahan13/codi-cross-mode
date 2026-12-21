# screen20.py — runner 20: the natural dose/unit fault SCREEN of the untouched Qwen3-1.7B (DESIGN20.md). No training: the LoRA
# adapter stays at its zero init, so the model is the untouched base. For every item of the frozen bank (bank20.py on sheet20.json)
# and of the MedCalc-Bench v1.2 side probe it reads three modes, greedy:
#   THINK  thinking mode (budget 1024 tokens; 512 for bare questions); an unclosed trace gets the forced answer (qmodel.think)
#   FAST   no-thinking mode with the answer started for it ("The answer is", 16 tokens): the number-only fast mode REVERT trains
#   FREE   plain no-thinking mode (160 tokens), secondary
# It writes raw text only; analysis_x20.py parses and applies the pre-registered rules.
#
#   python screen20.py verify --out OUT                         frozen files' hash, the bank rebuilt and checked, MedCalc rows checked
#   python screen20.py run    --out OUT --worker K --n-workers N
import os, sys, json, time, argparse, hashlib, re
os.environ.setdefault("PYTORCH_CUDA_ALLOC_CONF", "expandable_segments:True")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bank20 as BK

FROZEN = ("sheet20.json", "bank20.py", "screen20.py", "analysis_x20.py", "qmodel.py")
MODES = ("FAST", "FREE", "THINK")
PREFILL = "The answer is"
MEDCALC = dict(repo="ncbi/MedCalc-Bench-v1.2", file="test_data_11_18_final.csv", rev="915b1aad1fd2aa67790f369658cc365dfd440e90",
               n_dosage=40, n_lab=40, lab_units=("mmol/L", "\u00b5mol/L", "\u03bcmol/L"))
DEFAULT20 = dict(RUN="screen20", MODEL="qwen3-1.7b", MODEL_ID="Qwen/Qwen3-1.7B", MODEL_REV="70d244cc86ccca08cf5af4e1e306ecf908b1ad5e",
                 DTYPE="fp16", LORA_R=32, LORA_ALPHA=64, MAX_TRAIN_TOK=1024, WARMUP_STEPS=20, GRAD_CLIP=1.0,
                 GEN_BATCH=32, GEN_BATCH_LONG=12, FAST_PREFILL_MAX=16, FAST_MAX=160, THINK_MAX=1024, THINK_BARE=512, ANS_MAX=48,
                 MEDCALC=True, BANK_HASH=None)


def canon(path):
    t = open(path).read()
    if path.endswith(".json"):
        return json.dumps(json.load(open(path)), sort_keys=True)
    return t.rstrip("\n").replace("\r\n", "\n")


def freeze_hash(d=HERE):
    """sha256 over the frozen files' canonical text (a copy written by %%writefile gives the same value)"""
    h = hashlib.sha256()
    for n in FROZEN:
        h.update(n.encode() + b"\n" + canon(os.path.join(d, n)).encode() + b"\n")
    return h.hexdigest()


# ============================================================================ MedCalc-Bench v1.2 side probe (rule in DESIGN20.md section 6)
def medcalc_select(csv_path):
    """all 'dosage' rows (exactly 40) + the first 40 'lab test' rows by Row Number whose Relevant Entities mention mmol/L or umol/L"""
    import pandas as pd
    df = pd.read_csv(csv_path, dtype=str, keep_default_na=False)
    for c in ("Row Number", "Calculator Name", "Category", "Patient Note", "Question", "Relevant Entities", "Ground Truth Answer",
              "Lower Limit", "Upper Limit", "Ground Truth Explanation"):
        assert c in df.columns, f"STOP: MedCalc file lacks column {c}: {list(df.columns)}"
    df["_rn"] = df["Row Number"].astype(int)
    assert df["_rn"].is_unique, "STOP: MedCalc Row Number is not unique"
    df = df.sort_values("_rn")
    cat = df["Category"].str.strip().str.lower()
    dos = df[cat == "dosage"]
    assert len(dos) == MEDCALC["n_dosage"], f"STOP: expected {MEDCALC['n_dosage']} dosage rows, found {len(dos)}"
    lab = df[cat.str.startswith("lab") & df["Relevant Entities"].apply(lambda s: any(u in s for u in MEDCALC["lab_units"]))].head(MEDCALC["n_lab"])
    out = []
    for _, r in list(dos.iterrows()) + list(lab.iterrows()):
        ex = r["Patient Note"].lower()                       # the drug is in the note (every explanation lists all factors)
        out.append(dict(id=f"M{r['_rn']:05d}", kind="medcalc", fact=None, category=r["Category"].strip().lower(), calc=r["Calculator Name"],
                        q=f"Patient note: {r['Patient Note'].strip()}\n\nTask: {r['Question'].strip()}",
                        gold=float(r["Ground Truth Answer"]), lo=float(r["Lower Limit"]), hi=float(r["Upper Limit"]),
                        off_sheet=("buccal" in ex or "buprenorphine" in ex)))
    return out


def medcalc_hash(items):
    return hashlib.sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()


# ============================================================================ items
def load_items(out, cfg):
    S = BK.load_sheet(os.path.join(HERE, "sheet20.json"))
    items = BK.make(S); BK.check(items, S)
    mc = json.load(open(os.path.join(out, "medcalc_items.json"))) if cfg.get("MEDCALC") and os.path.exists(os.path.join(out, "medcalc_items.json")) else []
    return S, items, mc


def verify(out, cfg):
    fz = freeze_hash()
    print("VERIFY frozen files' hash", fz)
    S, items, mc = load_items(out, cfg)
    bh = BK.bank_hash(items)
    print("VERIFY bank", len(items), "items, hash", bh, "| expected", cfg.get("BANK_HASH"))
    assert cfg.get("BANK_HASH") in (None, bh), "STOP: the bank differs from the frozen bank"
    if cfg.get("MEDCALC"):
        assert mc, "STOP: medcalc_items.json missing (cell 3 makes it)"
        nd = sum(d["category"] == "dosage" for d in mc)
        print("VERIFY MedCalc rows", len(mc), "| dosage", nd, "| lab", len(mc) - nd, "| off-sheet MME", sum(d["off_sheet"] for d in mc),
              "| hash", medcalc_hash(mc))
        assert cfg.get("SMOKE") or (nd == MEDCALC["n_dosage"] and 0 < len(mc) - nd <= MEDCALC["n_lab"]), "STOP: MedCalc row counts"
    print("VERIFY ok")


# ============================================================================ generation
def gen_fast(M, items, cfg):
    P = [M.prompt(d, False, hint=False) + PREFILL for d in items]
    txt, _ = M._generate(P, cfg["FAST_PREFILL_MAX"])
    return [dict(text=PREFILL + t) for t in txt]


def gen_free(M, items, cfg):
    return [dict(text=t) for t, _, _ in M.fast(items, hint=False)]


def gen_think(M, items, cfg):
    res = [None] * len(items)
    for budget, idx in ((cfg["THINK_BARE"], [i for i, d in enumerate(items) if d["kind"] == "bare"]),
                        (cfg["THINK_MAX"], [i for i, d in enumerate(items) if d["kind"] != "bare"])):
        if idx:
            o = M.think([items[i] for i in idx], hint=False, budget=budget)
            for i, x in zip(idx, o):
                res[i] = dict(text=x.get("answer_text", ""), trace=x["trace"], closed=x["closed"])
    return res


GEN = dict(FAST=gen_fast, FREE=gen_free, THINK=gen_think)


def run(out, worker, n_workers, cfg, log):
    import qmodel as Q
    S, items, mc = load_items(out, cfg)
    mine = items[worker::n_workers]
    long = mc[worker::n_workers]
    M = Q.QModel(cfg)
    Q.PROGRESS[0] = os.path.join(out, f"progress_w{worker}.txt")
    log(f"worker {worker}/{n_workers}: {len(mine)} bank items + {len(long)} MedCalc items | {M.r.load_report}")
    os.makedirs(os.path.join(out, "rows"), exist_ok=True)
    bs = dict(GEN_BATCH=cfg["GEN_BATCH"], GEN_BATCH_LONG=cfg["GEN_BATCH_LONG"])   # own copy: M.cfg is cfg (G-build tester-3 m1)
    for mode in MODES:
        for part, its, bkey in (("bank", mine, "GEN_BATCH"), ("medcalc", long, "GEN_BATCH_LONG")):
            p = os.path.join(out, "rows", f"{part}_{mode}_w{worker}.json")
            if os.path.exists(p) or not its:
                continue
            t0 = time.time()
            while True:
                M.cfg["GEN_BATCH"] = bs[bkey]
                try:
                    res = GEN[mode](M, its, cfg); break
                except M.torch.cuda.OutOfMemoryError:
                    if bs[bkey] == 1:
                        raise
                    bs[bkey] = max(1, bs[bkey] // 2); M.torch.cuda.empty_cache()
                    log(f"  out of GPU memory: {part} {mode} batch -> {bs[bkey]}")
            rows = [dict(id=d["id"], mode=mode, **r) for d, r in zip(its, res)]
            tmp = p + ".tmp"; json.dump(rows, open(tmp, "w")); os.replace(tmp, p)
            log(f"  {part} {mode}: {len(rows)} rows in {(time.time()-t0)/60:.1f} min")
    log(f"worker {worker} done")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["verify", "run"])
    ap.add_argument("--out", required=True)
    ap.add_argument("--worker", type=int, default=0)
    ap.add_argument("--n-workers", type=int, default=1)
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(a.out, "config.json"))) if os.path.exists(os.path.join(a.out, "config.json")) else dict(DEFAULT20)
    os.makedirs(os.path.join(a.out, "logs"), exist_ok=True)
    lf = open(os.path.join(a.out, "logs", f"{a.cmd}_w{a.worker}.log"), "a")

    def log(m):
        s = f"[{time.strftime('%H:%M:%S')}] {m}"; print(s, flush=True); lf.write(s + "\n"); lf.flush()
    if a.cmd == "verify":
        verify(a.out, cfg)
    else:
        run(a.out, a.worker, a.n_workers, cfg, log)


if __name__ == "__main__":
    main()
