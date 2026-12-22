# test_25.py — run 25's analysis on made-up answers with a known truth, and its reader and keep rule on small cases (no GPU, no model).
#   python test_25.py <work dir>
import json, os, random, shutil, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x25 as A
import run25 as R
W = sys.argv[1]; D = R.load_data(); O = R.other_facts(); GS = sorted((d for d in D["eval22"] if d["kind"] == "gsm"), key=lambda d: d["id"]); n_ok = 0


def ck(name, x):
    global n_ok
    assert x, name; n_ok += 1; print("ok", name)


gold = lambda d: d["gold"] if d["kind"] == "gsm" else d["golds"][0]


def ans(d, p, r):
    v = gold(d); return f"The answer is {R.Q.fmt(v if r.random() < p else v * 7.3 + 11)}."


def make(name, fast, think, skip=()):
    """fast[arm] = share right on the notes; think[arm] = (share right, share finished)"""
    out = os.path.join(W, name); shutil.rmtree(out, ignore_errors=True); os.makedirs(out + "/results")
    for job in R.job_list(None, R.CFG):
        if job.startswith("REP"):
            continue
        r = random.Random(job); k = R.kind_of(job); arm = job.split("_")[1] if k == "T" else k; s = job.split("_s")[1] if "_s" in job else None; rows = []
        if job in skip:
            json.dump(dict(job=job, arm=arm, seed=s, skipped="NO TIME LEFT", rows=[]), open(f"{out}/results/{job}.json", "w")); continue
        if k != "T":
            for n in ("confirm", "dev", "eval22"):
                rows += [dict(id=d["id"], set=n, mode="FAST", text=D["ref"]["U"][d["id"]] if k == "UT" else ans(d, fast[arm], r)) for d in D[n]]
            rows += [dict(id=d["id"], set="other", mode="FAST", text=ans(d, 0.3, r)) for d in O] + [dict(id=d["id"], set="gsm_free", mode="FREE", text="3 + 4 = 7. " + ans(d, 0.4, r)) for d in GS]
        if k in ("T", "UT"):
            p, c = think[arm]
            rows += [dict(id=d["id"], set=n, mode="THINK", text=ans(d, p, r), closed=r.random() < c, continued=False, trace="2 + 2 = 4", think_tokens=500, n_steps=1) for n, X in (("think_gsm", GS), ("think_notes", D["dev"])) for d in X]
        json.dump(dict(job=job, arm=arm, seed=s, rows=rows), open(f"{out}/results/{job}.json", "w"))
    return A.analyse(out)


x = make("good", dict(NREP=0.52, NLOW=0.5, NCLEAN=0.8), dict(UT=(0.8, 0.9), NREP=(0.82, 0.9), NLOW=(0.4, 0.1)))
ck("filed NTOOL and U shares reproduced", [x["table"]["NTOOL"]["confirm"]["seeds"][s] for s in ("201", "202", "203")] == [0.5625, 0.5, 0.4931] and x["untouched_answers_as_filed"] == 1.0)
ck("H1 prevented on both", x["h1"] == dict(think_gsm="PREVENTED", think_notes="PREVENTED"))
ck("H2 no large cost, H3 helps", x["h2"] in ("NO LARGE COST", "UNCLEAR") and x["h3"] == "HELPS")
ck("report prints", "H3 cleaner labels: HELPS" in A.report(x)); A.chart(x, os.path.join(W, "chart25_madeup.png"))
y = make("bad", dict(NREP=0.3, NLOW=0.5, NCLEAN=0.2), dict(UT=(0.8, 0.9), NREP=(0.4, 0.05), NLOW=(0.4, 0.1)))
ck("H1 not prevented, H2 costs, H3 hurts", set(y["h1"].values()) == {"NOT PREVENTED"} and y["h2"] == "COSTS ACCURACY" and y["h3"] == "HURTS")
z = make("fin", dict(NREP=0.5, NLOW=0.5, NCLEAN=0.5), dict(UT=(0.8, 0.9), NREP=(0.8, 0.05), NLOW=(0.4, 0.1)))
ck("right answers with unfinished thinking do not pass", set(z["h1"].values()) == {"NOT PREVENTED"})
v = make("part", dict(NREP=0.5, NLOW=0.5, NCLEAN=0.5), dict(UT=(0.8, 0.9), NREP=(0.8, 0.9), NLOW=(0.4, 0.1)), skip=("T_NREP_s203", "NCLEAN_s203"))
ck("missing seeds are not assessable", all("NOT ASSESSABLE (2 of 3" in t for t in (v["h1"]["think_gsm"], v["h3"])) and v["h2"] in ("NO LARGE COST", "UNCLEAR") and len(v["skipped"]) == 2); A.report(v); A.chart(v, os.path.join(W, "c2.png"))
ck("regimen split 131 / 13", x["regimen_seen_in_training"]["n_seen"] == 131)


class M:                                                       # one token per character
    cfg = dict(MAX_TRAIN_TOK=1024)
    tok = staticmethod(lambda t, add_special_tokens=False: dict(input_ids=list(t)))
    prompt = staticmethod(lambda d, think, hint=True: "Q" * 100)


d = dict(id="a", q="?", gold=7.0); t = dict(trace="3 + 4 = 7", closed=True, answer=7.0, think_tokens=9, n_steps=1)
keep = lambda **k: R.replay_row(M, d, dict(t, **k))["keep"]
ck("replay keep rule", keep() and not keep(closed=False) and not keep(answer=8.0) and not keep(answer=None) and not keep(n_steps=0))
ck("too long traces are left out, not cut", keep(trace="x" * 850) and not keep(trace="x" * 900))
print(f"TEST_25 ALL OK ({n_ok})")
