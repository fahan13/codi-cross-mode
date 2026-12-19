# test_jobs20b.py — run 20b's jobs with a FAKE model whose answers are known (no torch): the thinking mode answers dose questions
# right with the sheet value in its working (except on 1 in 8 items, where it uses a wrong factor), the fast mode answers the first
# confusion target; checks what each arm trains on (TOOL = checked labels without NOT FIXED facts, UNF = every parsed label,
# PLAC = the fast mode's own answers), the step-1 path (bare examples, check, second round), the job queue's dependencies and resume.
#   python test_jobs20b.py WORK_DIR_OF_test_20b
import os, sys, json, shutil, types, zlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run20b as RB, bank20 as BK

TW = sys.argv[1]; OUT = os.path.join(TW, "jobs"); shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(os.path.join(TW, "out"), OUT, ignore=shutil.ignore_patterns("results", "labels", "states", "claims"))
I = json.load(open(os.path.join(OUT, "items20b.json"))); cfg = json.load(open(os.path.join(OUT, "config.json")))
S = BK.load_sheet(os.path.join(HERE, "sheet20.json")); ent = {e["key"]: e for e in S["entries"]}
fmt = BK.fmt


class FakeM:
    class _C:
        class OutOfMemoryError(Exception):
            pass
    torch = types.SimpleNamespace(cuda=_C)

    def __init__(self, s1_fixes=True):
        self.cfg = dict(cfg); self.trained = []; self.state = "base"; self.s1_fixes = s1_fixes; self.saved = {}

    def reset(self): self.state = "base"
    def save_state(self, p): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(self.state); self.saved[p] = self.state
    def load_state(self, p): self.state = open(p).read()
    def prompt(self, d, think, hint=True): return "Q:" + d["q"]
    def _generate(self, P, n): return [" 42" for _ in P], None
    def fast_example(self, d, v, hint=True): return ("F", d["id"], v)
    def think_example(self, d, tr, v, hint=True): return ("T", d["id"], v)

    def train(self, ex, n, seed, lr, bs, log, mix=None):
        self.trained.append(dict(ex=ex, n=n, mix=mix)); self.state = self.state + "+t"; return 0

    def think(self, items, hint=True, budget=None):
        out = []
        for i, d in enumerate(items):
            if d.get("kind") == "gsm":
                out.append(dict(trace=f"so {fmt(d['gold'])}", answer_text=f"The answer is {fmt(d['gold'])}", closed=True)); continue
            e = ent[d["fact"]]; v = e["value"]
            bad = (zlib.crc32(d["id"].encode()) % 8 == 0) or (d["fact"] == "mme:methadone" and (self.state == "base" or not self.s1_fixes))
            f = v * 1.7 if bad else v
            g = d["mult"] * f ** d["pow"]
            out.append(dict(trace=f"{fmt(d['mult'])} {'x' if d['pow'] == 1 else '/'} {fmt(f)} = {fmt(g)}", answer_text=f"The answer is {fmt(g)}", closed=True))
        return out


logs = []
log = lambda m: logs.append(m)
for s1_fixes in (True, False):
    for sub in ("results", "labels", "states"):
        shutil.rmtree(os.path.join(OUT, sub), ignore_errors=True)
    J = RB.job_list(I, cfg); assert "S1_s201" in J and RB.deps("TOOL_s201", I, cfg) == ["LAB_s201", "S1_s201"] and RB.deps("PLAC_s202", I, cfg) == ["LAB_s202"]
    M = FakeM(s1_fixes)
    for j in J:                                   # the queue's order respects the dependencies
        assert all(RB.done(OUT, x) for x in RB.deps(j, I, cfg)), j
        RB.run_job(M, j, I, cfg, OUT, log)
    R = {j: json.load(open(RB.res_path(OUT, j))) for j in J}
    P = {d["id"]: d for d in I["pools"]["201"]}
    L0 = json.load(open(os.path.join(OUT, "labels", "L0_s201.json")))
    s1 = json.load(open(os.path.join(OUT, "labels", "S1_s201.json")))
    if s1_fixes:
        assert s1["not_fixed"] == [] and len(s1["rounds"]) == 1 and s1["rounds"][0]["rate"]["mme:methadone"] >= 0.75, s1["rounds"]
    else:
        assert s1["not_fixed"] == ["mme:methadone"] and len(s1["rounds"]) == 2, s1["rounds"]
    tool, unf, plac = (R[f"{a}_s201"] for a in ("TOOL", "UNF", "PLAC"))
    kept = [i for i, l in L0.items() if l["ok"]]
    meth = [i for i in P if P[i]["fact"] == "mme:methadone"]
    expect_tool = {i for i in P if (s1["labels"].get(i) or L0[i])["ok"] and not (P[i]["fact"] in s1["not_fixed"])}
    assert set(tool["ids"]) == expect_tool, (len(tool["ids"]), len(expect_tool))
    assert set(unf["ids"]) == set(P), "UNF keeps every parsed label"
    assert set(plac["ids"]) == set(P) and plac["per_fact"].get("gsm") == 100
    bad_kept = [i for i in tool["ids"] if P[i]["kind"] == "applied" and zlib.crc32(i.encode()) % 8 == 0]
    assert not bad_kept, "the checker kept a wrong-factor label"
    assert (not s1_fixes) == (not any(P[i]["fact"] == "mme:methadone" for i in tool["ids"]))
    # what was trained: PLAC on the fast answers (42), TOOL starts from the step-1 state
    tr = M.trained
    s1_calls = [t for t in tr if t["mix"]]
    assert all(len(t["ex"]) == 3 and t["n"] == cfg["S1_FAST"] and t["mix"][1] == cfg["S1_THINK"] for t in s1_calls), [(len(t["ex"]), t["n"]) for t in s1_calls]
    assert all(len(t["mix"][0]) == 6 for t in s1_calls), [len(t["mix"][0]) for t in s1_calls]   # 3 fact traces + 3 replay
    pl = [t for t in tr if not t["mix"] and all(x[2] == 42.0 for x in t["ex"]) and t["ex"]]
    assert len(pl) == 3, len(pl)
    print(f"s1_fixes={s1_fixes}: TOOL {len(tool['ids'])} | UNF {len(unf['ids'])} | PLAC {len(plac['ids'])} | not fixed {s1['not_fixed']} | rows per arm {len(tool['rows'])}")
print("TEST JOBS20B OK")
