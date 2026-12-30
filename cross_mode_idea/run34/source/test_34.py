# test_34.py — checks of run 34 without a GPU. The main one feeds the analysis the REAL raw answers of run 32's combined version as if they were run 30's, and asks for their known verdicts back.
#   python test_34.py <unpacked run30_results> <unpacked results zip of the questions' author> [tiny model dir]
import collections, glob, json, os, random, re, shutil, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run34 as R
import analysis_x34 as A
D30, DX = sys.argv[1:3]; J = lambda *p: json.load(open(os.path.join(*p))); X = J(HERE, "data34.json"); Q = X["questions"]; n_ok = 0; norm = R.R27.norm


def check(name, x):
    global n_ok; assert x, name; n_ok += 1; print("ok ", name, flush=True)


# ---- the questions
num = lambda q: [float(x) for x in re.findall(r"\d+(?:\.\d+)?", q)]; F = dict(glucose=18.016, calcium=4.008)
check("320 and 192 questions, 80 per fact and direction, 96/48/48 kinds, nothing twice", set(collections.Counter((d["fact"], d["up"]) for d in Q["GC2"]).values()) == {80} and len(Q["GC2"]) == 320 and collections.Counter(d["kind"] for d in Q["TAB"]) == dict(dispense=96, supply=48, bottle=48) and all(len({norm(d["q"]) for d in v}) == len({d["id"] for d in v}) == len(v) for v in Q.values()))
check("glucose and calcium golds by own factors, asked unit last", all(min(abs(g / (num(d["q"])[0] * F[d["fact"]] if d["up"] else num(d["q"])[0] / F[d["fact"]]) - 1) for g in d["golds"]) < .004 and re.findall(r"mmol/L|mg/dL", d["q"])[-1] == ("mg/dL" if d["up"] else "mmol/L") for d in Q["GC2"]))
def tab(d):
    n = num(d["q"]); days = lambda: n[1] and None
    if d["kind"] == "bottle":
        return n[0] / (n[-2] * n[-1])
    k = [float(x) for x in re.search(r"(\d+(?:\.\d+)?) tablets? (\d+) times", d["q"]).groups()]; return k[0] * k[1] * float(re.search(r"for (\d+) days", d["q"]).group(1))
check("tablet golds by own arithmetic", all(any(abs(tab(d) - g) < 1e-6 for g in d["golds"]) for d in Q["TAB"]))
I30 = R.R30.load_items(D30); pools = [v for k, v in I30["D"].items() if k in ("train", "clean", "pools", "own")] + [J(p) for p in glob.glob(os.path.join(D30, "own", "*.json"))] + [I30["gen_q"]]
def qs(o):
    if isinstance(o, dict):
        yield from ([o["q"]] if isinstance(o.get("q"), str) else []); o = list(o.values())
    if isinstance(o, list):
        for v in o:
            yield from qs(v)
drugs = "|".join(sorted({d["drug"] for d in Q["TAB"]})); mask = lambda s: re.sub(r"\d+(?:\.\d+)?", "#", re.sub(drugs, "DRUG", norm(s))); P = {mask(q) for o in pools for q in qs(o)}
check(f"no question or sentence pattern of these in run 30's training pools ({len(P)} patterns searched)", len(P) > 2000 and not P & {mask(d["q"]) for v in Q.values() for d in v})
fm, dm = {mask(d["q"]) for d in I30["facts"]}, {mask(d["q"]) for d in I30["drug"]}; check("shared patterns with run 30's own tests as the design says: 96 and 88", sum(mask(d["q"]) in fm for d in Q["GC2"]) == 96 and sum(mask(d["q"]) in dm for d in Q["TAB"]) == 88)
check("prompt and room as in the author's reads", J(DX, "config.json")["GSM_FAST"] == R.CFG["GSM_FAST"] == 512 and J(DX, "config.json")["BS_FAST"] == R.CFG["BS_FAST"] and J(DX, "config.json")["MODEL_REV"] == R.CFG["MODEL_REV"] and J(DX, "config.json")["DTYPE"] == R.CFG["DTYPE"])


# ---- the analysis
raw = lambda t, v, s: J(DX, "results", f"{t}__{v}__C_s{s}.json")["rows"]; U = J(DX, "results", "UNEW.json")["rows"]


def made(src=lambda t, s: raw(t, "full-K4", s), seeds=R.SEEDS, skip=()):
    o = tempfile.mkdtemp(); os.makedirs(o + "/results"); json.dump(dict(R.CFG, FREEZE_34="test"), open(o + "/config.json", "w"))
    put = lambda job, rows, **k: json.dump(dict(job=job, minutes=1, rows=[] if job in skip else rows, **(dict(skipped="FAILED") if job in skip else {}), **k), open(f"{o}/results/{job}.json", "w")); put("U33", U)
    for s in seeds:
        put(f"CHK__K4__NWIDE_s{s}", [], same_as_filed=1.0); [put(f"{t}__{x}__NWIDE_s{s}", src(t, s) if x == "K4" else raw(t, "full-FULL", s)) for t in R.SETS for x in ("K4", "FULL")]
    a = A.analyse(o); t = A.report(a); shutil.rmtree(o); return a, t


a, t = made(); print(t)
check("the combined version's raw answers in, its filed verdicts out", a["damage"] == dict(GC2="LARGE DAMAGE", GC2_down="LARGE DAMAGE", TAB="DAMAGED, size not bounded"))
check("... and its filed shares, exactly", all(a["share"][k][f"R30_s{s}"] == a["share"][k][f"C4_s{s}"] and a["share"][k][f"R30full_s{s}"] == a["share"][k][f"CF_s{s}"] for k in A.LIMIT for s in R.SEEDS) and a["diffs"]["GC2: R30 - C4"]["d"] == 0 and round(a["share"]["GC2"]["U"], 3) == .659 and a["untouched_same_as_filed"] == dict(GC2=1.0, TAB=1.0))
check("unfinished answers counted: 147 of 960", sum(a["bare"][f"GC2, R30_s{s}"]["not_finished"] for s in R.SEEDS) == 147)
a, _ = made(src=lambda t, s: [x for x in U if x["set"] == t]); check("untouched answers in: little damage everywhere", set(a["damage"].values()) == {"LITTLE DAMAGE"} and a["diffs"]["TAB: R30 - U"]["d"] == 0)
down = {d["id"] for d in Q["GC2"] if not d["up"]}; a, _ = made(src=lambda t, s: [dict(x, text="I do not know.") if x["id"] in down and random.Random(x["id"] + s).random() < .5 else x for x in U if x["set"] == t]); check("a planted loss in one direction is seen there and leaves tablets alone", a["damage"]["GC2_down"] == "LARGE DAMAGE" and a["damage"]["GC2"] != "LITTLE DAMAGE" and a["damage"]["TAB"] == "LITTLE DAMAGE")
one = lambda t, s: [dict(x, text="?") if s == "203" and random.Random(x["id"]).random() < .16 else x for x in U if x["set"] == t]; a, _ = made(src=one); check("one bad seed alone is enough against LITTLE DAMAGE", a["damage"]["TAB"] != "LITTLE DAMAGE")
a, _ = made(skip=("GC2__K4__NWIDE_s202",)); check("a skipped read: provisional there, not elsewhere", a["damage"]["GC2"].startswith("PROVISIONAL") and a["damage"]["TAB"] == "DAMAGED, size not bounded" and a["skipped"])
a, t = made(seeds=("201",)); check("one seed: not assessable", set(a["damage"].values()) == {"NOT ASSESSABLE"}); a, t = made(skip=("U33",)); check("no untouched answers: not assessable", set(a["damage"].values()) == {"NOT ASSESSABLE"})
# ---- jobs and files
J_ = R.job_list({}, dict(ADAPTERS={f"NWIDE_s{s}": 0 for s in R.SEEDS})); check("16 jobs; every read waits for its adapter's check", len(J_) == 16 and all(R.deps(j, {}, {}) == [f"CHK__K4__{j.split('__')[2]}"] for j in J_ if j != "U33" and not j.startswith("CHK")) and all(j.split("__")[0] in R.HOURS for j in J_))
src33 = {n: open(os.path.join(R.OLD, n)).read() for n in R.R33.FROZEN33}; check("run 33's frozen files are unchanged", R.R33.freeze_hash(R.OLD) in open(os.path.join(R.OLD, "..", "FREEZE.txt")).read() and len(src33) == len(R.R33.FROZEN33))
nb = ["".join(c["source"]) for c in J(HERE, "..", "run34_runner.ipynb")["cells"]]; check("the notebook carries the design as it stands and the hash of these files", any(c.split("\n", 1)[-1] == open(os.path.join(HERE, "..", "DESIGN34.md")).read() for c in nb) and sum(R.freeze_hash() in c for c in nb) == 1)
print(n_ok, "checks passed")
