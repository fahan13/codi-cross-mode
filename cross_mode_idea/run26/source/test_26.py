# test_26.py — run 26's scoring and verdict rules on made-up answers with known results (no model, no network).
#   python test_26.py
import json, os, random, shutil, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import run23 as R23, bank20 as BK, run20b as RB
import analysis_x26 as X
X.NB = 1500; ok = []


def chk(name, v):
    ok.append(bool(v)); print("ok  " if v else "FAIL", name)


L = {"A": "A", "B.": "B", "The answer is C.": "C", "**Answer: D**": "D", "The correct answer is: **B. 24**": "B", "The answer is 5.": None, "": None, "A man walks into a bar": None,
     "\\boxed{C}": "C", "\\boxed{\\text{B}}": "B", '"answer": "C"': "C", "Option A is wrong. The answer is (D)": "D", "The correct choice is option B because A. fails": "B", "I'm not sure.": None,
     "(A)": "A", "A. 5 and B. 6": "A", "Both A. and B. are possible": None, "the answer is a function of B, so C": None, "C\n\nExplanation: A is wrong": "C", "The answer is 2. B": "B", "Bacteria": None, "The answer is **Artery**": None,
     "The correct answer is B.\n\nOption A is incorrect because x. Option D is incorrect.": "B", "**Answer: B**\n\nExplanation: Option C is wrong.": "B", "C\n\nOption A is wrong": "C",
     "The answer is B, not option C.": "B", "The correct answer is:\n\n**B. 24**\n\nChoice A: too small": "B", "$\\boxed{\\mathrm{D}}$": "D", "\\boxed{\\textbf{(A)}}": "A", "Answer: C": "C", "### Answer: **D**": "D"}
for t, g in L.items():
    chk(f"letter {t[:44]!r} -> {g}", X.read_letter(t) == g)
D = lambda d, lo, hi, p=None: dict(d=d, lo=lo, hi=hi, per_arm=p or [d] * 3)
for u, dd, g in ((.7, D(-.3, -.4, -.2), "LARGE DAMAGE"), (.7, D(-.08, -.12, -.03), "DAMAGED"), (.7, D(-.08, -.12, -.03, [-.2, -.05, .01]), "UNCLEAR"), (.7, D(-.01, -.06, .04), "NO LARGE DAMAGE"),
                 (.7, D(-.04, -.12, .04), "UNCLEAR"), (.7, D(.1, .02, .2), "IMPROVED"), (.2, D(-.1, -.2, -.05), "NOT TESTABLE"), (.7, D(-.2, -.3, -.1), "DAMAGED")):
    chk(f"verdict {dd} at {u} -> {g}", X.verdict(u, .4, dd) == g)
lo, z = D(-.2, -.3, -.1), D(0, -.1, .1)
chk("cause: training", X.cause(lo, z) == "this kind of training is enough to cause a loss")
chk("cause: training + labels", "labels add" in X.cause(lo, lo)); chk("cause: labels", X.cause(z, lo).startswith("learning new answers")); chk("cause: none", X.cause(z, z) == "cause not separated")

rnd = random.Random(3); S = RB.sheet(); bank = [d for d in BK.make(S) if d["kind"] == "applied"]
I = dict(gsm=[dict(id=f"G{i:03d}", kind="gsm", gold=float(i + 2)) for i in range(200)], mmlu=[dict(id=f"M{i:04d}", gold="ABCD"[i % 4], think=i < 96) for i in range(1140)],
         dev=[d for d in bank if d["fact"].startswith("mme:ox")], facts=[d for d in bank if not d["fact"].startswith("mme")],
         ife=[dict(id=f"I{i}", q="Say hi. No commas.", instruction_id_list=["punctuation:no_comma"], kwargs=[{}]) for i in range(256)], confirm=[])


def make(p, drop=()):
    """p[read][arm] = share right"""
    o = tempfile.mkdtemp(); os.makedirs(o + "/results"); json.dump(I, open(o + "/items26.json", "w")); json.dump(dict(FREEZE_26="x"), open(o + "/config.json", "w"))
    w = lambda r, a, rows, **k: json.dump(dict(job=f"{r}__{a}", read=r, arm=a, rows=rows, **k), open(f"{o}/results/{r}__{a}.json", "w"))
    th = dict(trace="hm", closed=True, continued=False, forced=False, ended=True, tokens=9)
    for a in ("NTOOL_s201", "NTOOL_s202", "NTOOL_s203", "NPLAC_s201"):
        w("GET", a, [], source="saved adapter" if a[1] == "T" else "retrained in run 26", same_as_filed=1.0, confirm_right=.5 if a[1] == "T" else p.get("bad_plac", .01), filed_right=.5 if a[1] == "T" else .01)
    for r, m in p.items():
        if r == "bad_plac":
            continue
        for a, q in m.items():
            if f"{r}__{a}" in drop:
                w(r, a, [], failed="x"); continue
            its = dict(MMLUT=[d for d in I["mmlu"] if d["think"]], MMLUF=I["mmlu"], MMLUC=I["mmlu"], IFE=I["ife"], NOTET=I["dev"], FACTS=I["facts"], GSMS=I["gsm"][:96]).get(r, I["gsm"]); rows = []
            k = round(q * len(its)); hit = set(d["id"] for d in rnd.sample(its, k))
            for d in its:
                h = d["id"] in hit; g = d.get("gold", (d.get("golds") or [0])[0])
                t = ("hi there" if h else "hi, there") if r == "IFE" else (f"The answer is {g}." if h else "The answer is 99999.")
                rows.append(dict(id=d["id"], pick=g if h else "Z", text=t, tokens=5, **{k_: v for k_, v in th.items() if k_ != "tokens"}))
            w(r, a, rows)
    w("OFF", "NTOOL_s201", [], n_prompts=64, max_score_gap_off_vs_untouched=0.0, max_score_gap_on_vs_untouched=5.0, n_texts=16, same_text=16)
    return o


arm = lambda u, t, p: dict(U=u, NTOOL_s201=t, NTOOL_s202=t, NTOOL_s203=t, NPLAC_s201=p)
o = make(dict(GSMT=arm(.8, .4, .4), GSMW=arm(.7, .1, .7), MMLUF=arm(.6, .2, .3), MMLUT=arm(.6, .6, .6), IFE=arm(.7, .7, .7), NOTET=arm(.5, 0, 0), GSMP=arm(.4, .1, .1), MMLUC=arm(.6, .6, .6), FACTS=arm(.5, .5, .5),
              GSMS=dict(U=.8, NTOOL_s201=.8)))
A = X.analyse(o); X.report(A); X.chart(A, "/tmp/chart26_madeup.png"); open("/tmp/report26_madeup.txt", "w").write(X.report(A))
v = {r: d["verdict"] for r, d in A["primary"].items()}; print(v)
chk("shares are the ones put in", all(abs(A["share"]["GSMT"][a] - s) < .003 for a, s in arm(.8, .4, .4).items()) and abs(A["share"]["FACTS"]["U"] - .5) < .01 and abs(A["share"]["NOTET"]["U"] - .5) < .02)
chk("primary verdicts", v["GSMT"] == v["GSMW"] == v["MMLUF"] == "LARGE DAMAGE" and v["IFE"] == "NO LARGE DAMAGE" and v["MMLUT"] in ("UNCLEAR", "NO LARGE DAMAGE"))
chk("GSMT also on 136 new", A["primary"]["GSMT"]["new_questions"]["n"] == 136); chk("MMLU loss = format", "format" in A["mmlu_fast_reading"])
chk("cause GSMT training only", A["cause"]["GSMT"]["wording"] == "this kind of training is enough to cause a loss"); chk("cause GSMW labels", A["cause"]["GSMW"]["wording"].startswith("learning new answers"))
chk("cause IFE none", A["cause"]["IFE"]["wording"].startswith("no loss")); chk("greedy part of cause", A["greedy"]["wording"].startswith("greedy")); chk("off", A["adapter_off"]["verdict"] == "ADAPTER OFF = UNTOUCHED")
chk("numbers instead of letters", A["behaviour"]["MMLUF"]["NTOOL_s201"]["number_instead_of_letter"] > .7); chk("nothing missing", not A["missing"]); shutil.rmtree(o)
o = make(dict(bad_plac=.4, GSMT=arm(.8, .8, .1), IFE=arm(.2, .1, .1), FACTS=arm(.5, .5, .5)), drop=("FACTS__U",)); A = X.analyse(o); t = X.report(A)
chk("failed placebo not used", A["failed_retrains"] == ["NPLAC_s201"] and "GSMT" not in A["cause"] and "FAILED RETRAINS" in t); chk("floor", A["primary"]["IFE"]["verdict"] == "NOT TESTABLE")
chk("a failed read is missing, not a crash", "FACTS__U" in A["missing"] and "MISSING READS" in t); shutil.rmtree(o)
o = make(dict(GSMT=arm(.2, .02, .02), MMLUF=arm(.3, .1, .1), MMLUC=arm(.6, .3, .3), GSMS=dict(U=.8, NTOOL_s201=.8)), drop=("GSMS__U",)); os.remove(o + "/results/OFF__NTOOL_s201.json"); A = X.analyse(o); t = X.report(A)
chk("no loss wording without a loss verdict", A["primary"]["GSMT"]["verdict"] == A["primary"]["MMLUF"]["verdict"] == "NOT TESTABLE" and A["cause"]["GSMT"]["wording"].startswith("no loss") and "mmlu_fast_reading" not in A)
chk("failed or absent sampled and adapter-off reads are listed", {"GSMS__U", "OFF__NTOOL_s201"} <= set(A["missing"]) and "GSMS__U" in A["failed_reads"] and "READS THAT FAILED" in t)
import run26 as R26
json.dump(dict(failed="x"), open(o + "/results/FACTS__U.json", "w")); os.makedirs(o + "/a/adapters"); os.makedirs(o + "/b/adapters"); q = lambda m: None
R26.find_adapters(o, o, q); left = os.listdir(o + "/results"); chk("a resume retries failed reads only", "FACTS__U.json" not in left and "GSMS__U.json" not in left and "GSMT__U.json" in left)
for k, b in (("a", "12"), ("b", "12")):
    open(f"{o}/{k}/adapters/NTOOL_s201.pt", "w").write(b)
R26.find_adapters(o, o, q); chk("the same adapter twice is fine", list(json.load(open(o + "/adapters.json"))) == ["NTOOL_s201"]); open(o + "/b/adapters/NTOOL_s201.pt", "w").write("13")
try:
    R26.find_adapters(o, o, q); chk("two different adapters stop", False)
except AssertionError as e:
    chk("two different adapters stop", "two different" in str(e))
shutil.rmtree(o)
print("TEST26", "PASS" if all(ok) else "FAIL", sum(ok), "of", len(ok))
