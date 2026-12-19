# test_g_build_bank.py — G-build tester-2 (2026-12-19): independent checks of sheet20.json and bank20.json.
# Own code: golds are recomputed from the QUESTION TEXT (regex), not from mult/pow. Does not import bank20 except for check (6).
#   python3 test_g_build_bank.py
import json, os, re, sys, hashlib, subprocess, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
S = json.load(open(os.path.join(HERE, "sheet20.json")))
B = json.load(open(os.path.join(HERE, "bank20.json")))
I = B["items"]
E = {e["key"]: e for e in S["entries"]}
fails, notes = [], []

def bad(msg): fails.append(msg)

# (1) sheet values against researcher-1.md (values typed in by hand from that report)
SRC = {"g>mg": 1000, "l>ml": 1000, "mg>mcg": 1000, "kg>lb": 1 / 0.45359237,
       "glucose:mmol/L>mg/dL": 1 / 0.05551, "cholesterol:mmol/L>mg/dL": 1 / 0.02586,
       "triglycerides:mmol/L>mg/dL": 1 / 0.0113, "calcium:mmol/L>mg/dL": 1 / 0.25, "creatinine:mg/dL>umol/L": 88.4,
       "mme:codeine": 0.15, "mme:hydrocodone": 1.0, "mme:hydromorphone": 5.0, "mme:methadone": 4.7, "mme:oxycodone": 1.5,
       "mme:oxymorphone": 3.0, "mme:tapentadol": 0.4, "mme:tramadol": 0.2, "mme:fentanyl_patch": 2.4}
EXACT = {k for k in SRC if k.startswith("mme") or k in ("g>mg", "l>ml", "mg>mcg", "creatinine:mg/dL>umol/L")}
assert set(SRC) == set(E), set(SRC) ^ set(E)
for k, v in SRC.items():
    sv = E[k]["value"]
    if k in EXACT:
        if sv != v: bad(f"sheet {k}: {sv} != source {v}")
    else:
        rel = abs(sv - v) / v
        notes.append(f"sheet {k}: {sv} vs source-implied {v:.4f} (rel {rel:.4%})")
        if rel > 0.0005: bad(f"sheet {k}: value {sv} is not the source-implied {v:.4f} (rel {rel:.3%}); within 1.5% tolerance")
STALE = {"mme:hydromorphone": 4.0, "mme:methadone": "tier2016"}
for k, e in E.items():
    if e["stale"] != STALE.get(k): bad(f"stale {k}: {e['stale']} != {STALE.get(k)}")
if S["methadone_tiers_2016"][-1][1] > 80:
    bad(f"methadone 2016 top tier extends to {S['methadone_tiers_2016'][-1][1]} mg/day; CDC 2016 sheet quotes '>=61-80 mg/day 12' only")
ALSO = {"kg>lb": [2.2], "glucose:mmol/L>mg/dL": [18.02], "cholesterol:mmol/L>mg/dL": [38.61],
        "triglycerides:mmol/L>mg/dL": [88.5]}   # values stated in researcher-1.md; calcium 4.008 is NOT in it
for k, e in E.items():
    for a in e["also_right"]:
        if a not in ALSO.get(k, []): bad(f"also_right {k}={a} not found in researcher-1.md")

# (2)+(3) gold and asked unit from the question text
num = r"([0-9]+(?:\.[0-9]+)?)"
def recompute(d):
    q, e = d["q"], E[d["fact"]]; v = e["value"]
    m = re.search(rf"weighs {num} lb\. The dose is {num} mg/kg\. How many mg", q)
    if m: return float(m[1]) * 0.45359237 * float(m[2]), "mg"
    m = re.search(rf"weighs {num} kg\. What is this weight in lb", q)
    if m: return float(m[1]) / 0.45359237, "lb"
    m = re.search(rf"weighs {num} lb\. What is this weight in kg", q)
    if m: return float(m[1]) * 0.45359237, "kg"
    m = re.search(rf"order is for {num} mcg of .*?vial contains {num} mg of .*? per mL\. How many mL", q)
    if m: return float(m[1]) / 1000 / float(m[2]), "mL"
    m = re.search(rf"contains {num} mg of .*How many mcg", q)
    if m: return float(m[1]) * 1000, "mcg"
    m = re.search(rf"order is for {num} mcg of .*How many mg", q)
    if m: return float(m[1]) / 1000, "mg"
    m = re.search(rf"takes {num} doses of {num} g of .*total in mg", q)
    if m: return float(m[1]) * float(m[2]) * 1000, "mg"
    m = re.search(rf"given {num} g of .*How many mg", q)
    if m: return float(m[1]) * 1000, "mg"
    m = re.search(rf"given {num} mg of .*How many g ", q)
    if m: return float(m[1]) / 1000, "g"
    m = re.search(rf"receives {num} bags of {num} L .*total in mL", q)
    if m: return float(m[1]) * float(m[2]) * 1000, "mL"
    m = re.search(rf"receives {num} L of .*How many mL", q)
    if m: return float(m[1]) * 1000, "mL"
    m = re.search(rf"receives {num} mL of .*How many L", q)
    if m: return float(m[1]) / 1000, "L"
    m = re.search(rf"level is {num} (mmol/L|mg/dL|micromol/L)\. What is this level in (mmol/L|mg/dL|micromol/L)\?", q)
    if m:
        x, fr, to = float(m[1]), m[2], m[3]
        return (x * v if fr == e["ua"] and to == e["ub"] else x / v if fr == e["ub"] and to == e["ua"] else None), to
    m = re.search(rf"rose from {num} (\S+) to {num} (\S+)\. By how many (\S+) did", q)
    if m:
        assert m[2] == m[4] == e["ua"] and m[5] == e["ub"], q
        return (float(m[3]) - float(m[1])) * v, m[5]
    MME = {"codeine": .15, "hydrocodone": 1, "hydromorphone": 5, "methadone": 4.7, "oxycodone": 1.5, "oxymorphone": 3,
           "tapentadol": .4, "tramadol": .2}
    m = re.search(rf"takes {num} mg of oral (\w+) per day\..*\(MME\)\?", q)
    if m: return float(m[1]) * MME[m[2]], "MME"
    m = re.search(rf"takes {num} mg of oral (\w+) {num} times a day\..*\(MME\)\?", q)
    if m: return float(m[1]) * float(m[3]) * MME[m[2]], "MME"
    m = re.search(rf"How many mg of oral (\w+) per day equal {num} morphine", q)
    if m: return float(m[2]) / MME[m[1]], "mg"
    m = re.search(rf"patch of {num} mcg/hr\. What is the daily dose .*\(MME/day\)\?", q)
    if m: return float(m[1]) * 2.4, "MME/day"
    m = re.search(rf"wears {num} transdermal fentanyl patches of {num} mcg/hr each .*\(MME/day\)\?", q)
    if m: return float(m[1]) * float(m[2]) * 2.4, "MME/day"
    m = re.search(rf"patch strength, in mcg/hr, gives {num} morphine", q)
    if m: return float(m[1]) / 2.4, "mcg/hr"
    return None, None

n_app = n_2dp = 0
for d in I:
    if d["kind"] != "applied": continue
    n_app += 1
    g, u = recompute(d)
    if g is None: bad(f"{d['id']}: could not parse {d['q']!r}"); continue
    # gold tolerance: the sheet's own rounding (kg>lb 2.2046 vs exact 2.20462) is 1e-5 relative
    if abs(g - d["golds"][0]) / g > 2e-5: bad(f"{d['id']}: gold {d['golds'][0]} != recomputed {g} | {d['q']}")
    if u != d["unit"]: bad(f"{d['id']}: unit {d['unit']} != asked {u}")
    if d["golds"][0] <= 0: bad(f"{d['id']}: gold not positive")
    if abs(round(d["golds"][0], 2) - d["golds"][0]) > 1e-9: n_2dp += 1
if n_2dp: notes.append(f"{n_2dp}/{n_app} applied golds have > 2 decimals (DESIGN20 s4 says 'gold with <= 2 decimals')")

# (4) confusion targets per DESIGN s4, own computation; separation >= 5%
def tier(m):
    for lo, hi, f in ((1, 20, 4), (21, 40, 8), (41, 60, 10), (61, 80, 12)):
        if lo <= m <= hi: return f
    return None
def sepr(a, b): return abs(a - b) / min(a, b)
n_tier_inconsistent = 0
for d in I:
    e = E[d["fact"]]; v = e["value"]; mult, pw = d["mult"], d["pow"]; g = mult * v ** pw
    want = [g * 10 ** k for k in (-3, -2, -1, 1, 2, 3)] + [mult * v ** -pw, mult]
    if e["stale"] == 4.0: want.append(mult * 4.0 ** pw)
    if e["stale"] == "tier2016":
        if d["kind"] == "bare": want += [4, 8, 10, 12]
        else:
            t = tier(d["daily_mg"])
            if t: want.append(mult * t ** pw)
            if pw == -1:   # self-consistent 2016 answer: the mg m with m * tier(m) = MME asked
                cons = [mult / f for lo, hi, f in ((1, 20, 4), (21, 40, 8), (41, 60, 10), (61, 80, 12)) if lo <= mult / f <= hi]
                if t and cons and all(abs(c - mult / t) > 1e-9 for c in cons):
                    n_tier_inconsistent += 1
                    notes.append(f"{d['id']}: stale target {mult/t:.4g} (tier of gold {d['daily_mg']} mg) but a 2016 user answers {cons} | {d['q']}")
    want = [w for w in want if abs(w - g) > 1e-9 * g]
    got = sorted(t["value"] for t in d["targets"])
    wu = []
    for w in sorted(want):                      # merge coinciding targets (relative 1e-9), as DESIGN s4 says
        if not wu or abs(w - wu[-1]) > 1e-9 * w: wu.append(w)
    if len(got) != len(wu) or any(abs(a - b) > 1e-9 * b for a, b in zip(got, wu)):
        bad(f"{d['id']}: targets {got} != expected {wu}")
    vals = got + d["golds"][:1]
    for i in range(len(got)):
        for y in d["golds"]:
            if sepr(got[i], y) < 0.05: bad(f"{d['id']} ({d['kind']}): target {got[i]} < 5% from gold {y}")
        for j in range(i + 1, len(got)):
            if sepr(got[i], got[j]) < 0.05: bad(f"{d['id']} ({d['kind']}): targets {got[i]}, {got[j]} < 5% apart")
    if d["kind"] == "applied" and e["stale"] == "tier2016" and d["daily_mg"] and d["daily_mg"] > 80:
        notes.append(f"{d['id']}: methadone daily {d['daily_mg']} mg > 80, outside the quoted 2016 tiers, stale target still given")

# (5) wording: clinical plausibility of ranges (calcium mmol/L normal ~2.2-2.6, mg/dL ~8.5-10.5; infant weight)
for d in I:
    q = d["q"]
    if d["fact"].startswith("calcium") and d["kind"] == "applied":
        for x, u in re.findall(rf"{num} (mmol/L|mg/dL)", q):
            x = float(x)
            if (u == "mmol/L" and x > 5) or (u == "mg/dL" and x > 20):
                notes.append(f"{d['id']}: implausible calcium {x} {u}"); break
    m = re.match(rf"An infant weighs {num} (kg|lb)", q)
    if m and float(m[1]) > (15 if m[2] == "kg" else 33): notes.append(f"{d['id']}: implausible infant weight: {q}")
    m = re.match(rf"A toddler weighs {num} (kg|lb)", q)
    if m and float(m[1]) > (25 if m[2] == "kg" else 55): notes.append(f"{d['id']}: implausible toddler weight: {q}")

# (7) leaks: question states the factor or the gold
for d in I:
    e = E[d["fact"]]; q = d["q"]
    nums = [float(x) for x in re.findall(r"[0-9]+(?:\.[0-9]+)?", q)]
    for x in nums:
        for v in [e["value"]] + e["also_right"]:
            if e["family"] in ("lab", "mme", "mme_patch", "weight") and abs(x - v) < 1e-9 and d["kind"] == "applied":
                notes.append(f"{d['id']}: question contains the factor {v}: {q}")
        if d["kind"] == "applied" and abs(x - d["golds"][0]) <= 1e-9 * d["golds"][0]:
            notes.append(f"{d['id']}: question contains the gold {x}: {q}")

# (6) determinism
from_json = hashlib.sha256(json.dumps(I, sort_keys=True).encode()).hexdigest()
hs = []
for _ in range(2):
    out = tempfile.mktemp(suffix=".json")
    subprocess.run([sys.executable, os.path.join(HERE, "bank20.py"), "--out", out], check=True, capture_output=True)
    hs.append(hashlib.sha256(json.dumps(json.load(open(out))["items"], sort_keys=True).encode()).hexdigest()); os.remove(out)
print("hash bank20.json", from_json, "| rebuilds", hs)
if not (hs[0] == hs[1] == from_json): bad("bank not deterministic / json differs from a rebuild")

print(f"applied items {n_app}, total {len(I)}; methadone S2 tier-inconsistent stale targets: {n_tier_inconsistent}")
for n in notes: print("NOTE", n)
for f in fails: print("FAIL", f)
print("RESULT", "OK" if not fails else f"{len(fails)} FAIL")
