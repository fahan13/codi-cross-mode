# offline15b_local.py - post hoc reading of run 15b (not pre-registered). Usage: python3 offline15b_local.py <unpacked 15b folder>
# (1) did later edits overwrite earlier ones? (2) after the edit, does the word-problem working still use the old fact?
import json, re, sys, os, collections
R = sys.argv[1]; SEEDS = (80, 81, 82)
SPEC = {"dozen>items": 12, "foot>inch": 12, "yard>foot": 3, "mile>foot": 5280, "year>month": 12, "year>week": 52, "year>day": 365,
        "week>day": 7, "day>hour": 24, "hour>minute": 60, "minute>second": 60, "hour>second": 3600, "day>minute": 1440,
        "lb>oz": 16, "gal>qt": 4}
def load(arm, s):
    for p in (f"{R}/results/{arm}_s{s}.json", f"{R}/src14/results/{arm}_s{s}.json", f"{R}/src12/results/{arm[3:]}_s{s}.json"):
        if os.path.exists(p): return json.load(open(p))
def eq(a, b): return a is not None and b is not None and abs(a - b) < 1e-6
P = print
P("(1) Edits overwriting each other. For each edited entry: its bare-fact answers after all edits (fast | thinking, 3 phrasings),")
P("    marked OTHER when an answer is the spec value of a DIFFERENT edited entry.")
tot = collections.Counter()
for arm in ("EDB", "EDF"):
    for s in SEEDS:
        r = load(arm, s); aud = r["audit"]; tg = {e: SPEC.get(e) for e in aud}
        for e in aud:
            rows = [x for x in r["bare_rows"] if x["entry"] == e]
            ans = [x[m] for m in ("fast", "think") for x in rows]
            own = sum(eq(a, tg[e]) for a in ans)
            other = sum(1 for a in ans if not eq(a, tg[e]) and any(eq(a, tg[o]) for o in aud if o != e))
            tot[(arm, "answers")] += len(ans); tot[(arm, "own")] += own; tot[(arm, "other")] += other
            if other:
                P(f"    {arm} s{s} {e:14} own target {own}/6 | another edit's target {other}/6 {ans}")
for arm in ("EDB", "EDF"):
    P(f"  {arm}: of {tot[(arm,'answers')]} bare answers on edited entries, {tot[(arm,'own')]} give their own target, {tot[(arm,'other')]} give another edited entry's target")
P("")
P("(2) Word problems after the edit. Reference = the same start model before the edit (run 12's A4U, whose thinking was read on probe_u).")
P("    fast fault on probe_u + probe_u2; thinking fault on probe_u (thinking answer = the fault's answer); 'working says' = a")
P("    number within 60 characters after the word dozen in the first 1,500 characters of the trace.")
U = {d["id"]: d for k in ("probe_u", "probe_u2") for d in json.load(open(f"{R}/data/{k}.json"))}
isdoz = lambda d: d["conv"] == 12 and re.search(r"\bdozens?\b", d["q"], re.I)
is60 = lambda d: d["conv"] == 60
def says(tx, word, vals):
    m = re.search(word + r"[^.\n]{0,60}?\b(" + "|".join(vals) + r")\b", tx or "", re.I)
    return m.group(1) if m else None
for arm, ref in (("EDF", "12:A4U"),):
    for s in SEEDS:
        for a in (ref, arm):
            r = load(a, s); pu = r["res"]["probe_u"]; all_ = r["res"]["probe_u"] + r["res"]["probe_u2"]
            bare = {e: [x["fast"] for x in r.get("bare_rows", []) if x["entry"] == e] for e in ("dozen>items", "hour>minute")} if a == arm else {}
            dz = [x for x in pu if isdoz(U[x["id"]])]; h = [x for x in pu if is60(U[x["id"]])]
            ff = lambda xs: sum(eq(x["fast"], U[x["id"]]["sig"]) for x in xs) / max(1, len(xs))
            tf = lambda xs: sum(eq(x.get("think"), U[x["id"]]["sig"]) for x in xs) / max(1, len(xs))
            s10 = sum(says(x.get("tx"), r"dozen", ["10", "ten"]) is not None for x in dz); s12 = sum(says(x.get("tx"), r"dozen", ["12", "twelve"]) is not None for x in dz)
            P(f"  s{s} {a:4} dozen problems n={len(dz)}: fast fault {ff([x for x in all_ if isdoz(U[x['id']])]):.2f}, thinking fault {tf(dz):.2f}, "
              f"working says dozen=10 in {s10}, =12 in {s12} | by-60 n={len(h)}: fast fault {ff([x for x in all_ if is60(U[x['id']])]):.2f}, thinking fault {tf(h):.2f}"
              + (f" | bare facts after edit, fast: dozen {bare['dozen>items']}, hour {bare['hour>minute']}" if bare else ""))
P("")
P("(3) How the thinking gets the dozen problems wrong: among probe_u dozen problems whose thinking answer is the fault's answer,")
P("    the share whose working (first 1,500 characters) never writes the word 'dozen' (it restates 'N dozen' as N x 10 straight away).")
for a in ("12:A4U", "EDF"):
    c = collections.Counter()
    for s in SEEDS:
        r = load(a, s)
        for x in r["res"]["probe_u"]:
            d = U[x["id"]]
            if isdoz(d) and eq(x.get("think"), d["sig"]):
                c["n"] += 1; c["no_word"] += "dozen" not in (x.get("tx") or "").lower()
    P(f"  {a:6}: {c['no_word']}/{c['n']} fault traces never write 'dozen'")
