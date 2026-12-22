# recheck25.py — own-code recount of run 25 from the raw answers. Imports nothing from run 25's analysis: right answers are recomputed from the notes' own
# fields and the sheet's factors, reader and bootstrap are recheck23.py's separately written ones. Run 26's raw answers are set next to them.
#   python recheck25.py <unpacked run25_results> <unpacked run26_results> <unpacked run23v2_results>
# Part 1 repeats the pre-registered numbers. Part 2 is POST HOC and changes no verdict.
import json, os, random, re, sys
R25, R26, R23 = sys.argv[1:4]; HERE = os.path.dirname(os.path.abspath(__file__)); J = lambda *p: json.load(open(os.path.join(*p)))
src = open(os.path.join(HERE, "..", "..", "run23", "source", "recheck23.py")).read().split("\nSHORT = ")[0]
g = {"__file__": os.path.join(HERE, "..", "..", "run23", "source", "recheck23.py")}; argv = sys.argv; sys.argv = ["x", R23]; exec(src, g); sys.argv = argv
CF, DEV, GSM, F22, read, ok, mean = (g[k] for k in ("CF", "DEV", "GSM", "F22", "read", "ok", "mean")); S3 = ("201", "202", "203")
sys.path.insert(0, HERE); import bank20 as BK                                  # only to list the 200 questions on untrained facts and their right answers
OTHER = {d["id"]: d["golds"] for d in BK.make(BK.load_sheet()) if d["kind"] == "applied" and not (d["fact"].startswith("mme:") and "fentanyl" not in d["fact"])}


def ci(v, seed=5):
    r = random.Random(seed); b = sorted(mean(r.choices(v, k=len(v))) for _ in range(5000)); return f"{100 * mean(v):+.1f} [{100 * b[124]:+.1f}, {100 * b[4874]:+.1f}]"


def stated(t):                                                                  # GSM8K: number after the last "answer is", else last box, else last number
    t = t.replace(",", ""); num = r"-?\d*\.?\d+"
    for rx in (r"answer\s+is[:\s]*[*$\\(]*\s*(" + num + ")", r"\\boxed\{\s*\\?\$?(" + num + ")"):
        m = re.findall(rx, t, re.I)
        if m:
            return float(m[-1])
    m = re.findall(num, t); return float(m[-1]) if m else None


def right(i, name, text):
    if name in ("think_gsm", "gsm_free"):
        v = stated(text); return v is not None and abs(v - GSM[i][0]) < 1e-6
    if name == "other":
        v = read(text, True); return v is not None and any(ok(v, x) for x in OTHER[i])
    if name == "new":
        return any(ok(read(text, True), x) for x in F22[i]["golds"])
    return ok(read(text, name != "think_notes"), {**CF, **DEV}[i]["gold"])


C, X = {}, {}
for f in sorted(os.listdir(os.path.join(R25, "results"))):
    r = J(R25, "results", f)
    for x in r["rows"]:
        n = x["set"] if x["set"] != "eval22" else "new" if x["id"] in F22 else None
        if n:
            C.setdefault((r["arm"], n), {}).setdefault(r["seed"] or "-", {})[x["id"]] = right(x["id"], n, x["text"]); X.setdefault((r["arm"], n), {}).setdefault(r["seed"] or "-", {})[x["id"]] = x
for s in S3:                                                                    # run 23's filed fast answers of NTOOL
    for x in J(R23, "results", f"NTOOL_s{s}.json")["rows"]:
        n = x["set"] if x["set"] != "eval22" else "new" if x["id"] in F22 else None
        if n:
            C.setdefault(("NTOOL", n), {}).setdefault(s, {})[x["id"]] = right(x["id"], n, x["text"])
def add26(job, arm, s, n):
    for x in J(R26, "results", job)["rows"]:
        C.setdefault((arm, n), {}).setdefault(s, {})[x["id"]] = right(x["id"], n, x["text"]); X.setdefault((arm, n), {}).setdefault(s, {})[x["id"]] = x


for f in sorted(os.listdir(os.path.join(R26, "results"))):
    m = re.fullmatch(r"(NTOOL|NPLAC|U)(?:_s(\d+))?__?(GSMT|NOTET|GSMP|FACTS)\.json|(GSMT|NOTET|GSMP|FACTS)__?(NTOOL|NPLAC|U)(?:_s(\d+))?\.json", f)
    if m:
        a, s, n = (m[1], m[2], m[3]) if m[1] else (m[5], m[6], m[4])
        add26(f, a if a != "U" else "U26", s or "-", dict(GSMT="think_gsm", NOTET="think_notes", GSMP="gsm_free", FACTS="other")[n])
q = lambda a, n: {i: mean([s[i] for s in C[a, n].values()]) for i in next(iter(C[a, n].values()))}
sh = lambda a, n: f"{100 * mean(list(q(a, n).values())):.1f}" + ("" if len(C[a, n]) < 2 else " (" + "/".join(f"{100 * mean(list(v.values())):.1f}" for _, v in sorted(C[a, n].items())) + ")") if (a, n) in C else "-"
d = lambda a, b, n, sa=None, sb=None: ci([(C[a, n][sa][i] if sa else q(a, n)[i]) - (C[b, n][sb][i] if sb else q(b, n)[i]) for i in q(a, n)])
print("PART 1: % right, own reader (mean, then seeds 201/202/203)")
for n in ("think_gsm", "think_notes", "confirm", "dev", "new", "gsm_free", "other"):
    print(f"  {n}: " + " | ".join(f"{a} {sh(a, n)}" for a in ("UT", "U26", "NTOOL", "NREP", "NLOW", "NCLEAN", "NPLAC") if (a, n) in C))
fin = lambda a, n: mean([mean([x["closed"] for x in s.values()]) for s in X[a, n].values()])
for n in ("think_gsm", "think_notes"):
    print(f"H1 {n}: NREP - untouched {d('NREP', 'UT', n)} | finished NREP {100 * fin('NREP', n):.1f}%, untouched {100 * fin('UT', n):.1f}%, ratio {fin('NREP', n) / fin('UT', n):.2f}")
print(f"H2 confirm: NREP - NTOOL {d('NREP', 'NTOOL', 'confirm')}\nH3 confirm: NCLEAN - NTOOL {d('NCLEAN', 'NTOOL', 'confirm')} | per seed " + ", ".join(d("NCLEAN", "NTOOL", "confirm", s, s) for s in S3))


def ci2(f, ids, seed=6):                                                        # questions and seeds both drawn again
    r = random.Random(seed); b = []
    for _ in range(3000):
        ss = r.choices(S3, k=3); b.append(mean([mean([f(s, i) for s in ss]) for i in r.choices(ids, k=len(ids))]))
    b.sort(); return f"[{100 * b[74]:+.1f}, {100 * b[2924]:+.1f}]"


print("\nPART 2 (POST HOC)")
ids = list(CF); print("H3 with the seeds drawn again too:", ci2(lambda s, i: C["NCLEAN", "confirm"][s][i] - C["NTOOL", "confirm"][s][i], ids))
print("replay against no replay, thinking mode (run 26's NTOOL): GSM8K", d("NREP", "NTOOL", "think_gsm"), "| notes", d("NREP", "NTOOL", "think_notes"), f"| finished {100 * fin('NTOOL', 'think_gsm'):.1f}% -> {100 * fin('NREP', 'think_gsm'):.1f}% and {100 * fin('NTOOL', 'think_notes'):.1f}% -> {100 * fin('NREP', 'think_notes'):.1f}%")
print("gentler rate, seed 201 against run 23's seed 201: confirm", d("NLOW", "NTOOL", "confirm", "201", "201"), "| dev", d("NLOW", "NTOOL", "dev", "201", "201"), "| new formats", d("NLOW", "NTOOL", "new", "201", "201"), "| GSM8K thinking", d("NLOW", "NTOOL", "think_gsm", "201", "201"))
bare = lambda t: re.fullmatch(r"\s*The answer is\s*[*$]*-?[\d,.]+\D{0,25}", t) is not None
for a in ("UT", "NREP", "NLOW"):
    print(f"GSM8K fast, no forced start, {a}: only 'The answer is X' {[round(mean([bare(x['text']) for x in s.values()]), 3) for s in X[a, 'gsm_free'].values()]}")
for a in ("UT", "NTOOL", "NREP", "NLOW"):
    R = [(x["closed"], C[a, "think_notes"][s][i]) for s, v in X[a, "think_notes"].items() for i, x in v.items()]
    raw = [read(X[a, "think_notes"][s][i]["text"], False) for s, v in X[a, "think_notes"].items() for i in v]; mg = [DEV[i]["mg"] for s, v in X[a, "think_notes"].items() for i in v]; gd = [DEV[i]["gold"] for s, v in X[a, "think_notes"].items() for i in v]
    r1, r0 = [r for c, r in R if c], [r for c, r in R if not c]
    print(f"notes + sheet thinking, {a}: right when finished " + (f"{100 * mean(r1):.0f}% of {len(r1)}" if r1 else "- (never finished)") + f" | right when not {100 * mean(r0):.0f}% of {len(r0)} | answer = daily mg, factor not used {100 * mean([ok(v, m) and not ok(v, y) for v, m, y in zip(raw, mg, gd)]):.0f}%")
for a in ("UT", "NTOOL", "NREP", "NLOW"):                                       # is the gain on GSM8K better maths or only finishing more often?
    R = [(x["closed"], C[a, "think_gsm"][s][i]) for s, v in X[a, "think_gsm"].items() for i, x in v.items()]
    print(f"GSM8K thinking, {a}: right when finished {100 * mean([r for c, r in R if c]):.0f}% of {sum(c for c, _ in R)} | right when not {100 * mean([r for c, r in R if not c]):.0f}% of {sum(not c for c, _ in R)}")
J0 = "G22T0000"; print("first GSM8K question (right: 18), fast without forced start | thinking:", "; ".join(f"{a} {s}: {X[a, 'gsm_free'][s][J0]['text'].strip()[-24:]!r} | {X[a, 'think_gsm'][s][J0]['text'].strip()[-24:]!r}" for a in ("UT", "NREP", "NLOW") for s in sorted(X[a, "gsm_free"])))
print("per drug, confirm: NTOOL | NREP | NCLEAN")
for k in g["FACTOR"]:
    z = [i for i in CF if CF[i]["drug"] == k]; print(f"  {k:14s}" + " | ".join(f"{100 * mean([q(a, 'confirm')[i] for i in z]):.0f}" for a in ("NTOOL", "NREP", "NCLEAN")))
T = {}
for a, cap in (("UTS", 1072), ("UTSL", 2096)):                                  # thinking + sheet on the confirm notes, cut answers read from the thinking (run23/offline_answer_cut_23.txt)
    T[a] = {}
    for x in J(R23, "results", f"{a}.json")["rows"]:
        if x["set"] == "confirm":
            xs = re.findall(g["N"], g["clean"](x["trace"])); v = g["num"](xs[-1]) if x["closed"] and x["tokens"] >= cap - 6 and xs else read(x["text"], False); T[a][x["id"]] = ok(v, CF[x["id"]]["gold"])
    print(f"fast on cleaner labels against {'thinking + sheet, ' + ('1,024' if a == 'UTS' else '2,048')} tokens ({100 * mean(list(T[a].values())):.1f}%), confirm: {ci([q('NCLEAN', 'confirm')[i] - T[a][i] for i in CF])}")
