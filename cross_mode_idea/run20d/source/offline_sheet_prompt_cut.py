# offline_sheet_prompt_cut.py — POST HOC (2026-12-21, no verdict changes): how often the "sheet in the prompt" fast answers were
# cut off by the 16-token fast read before they stated a number. Direct number = a number right after "The answer is" (markdown
# bold allowed); everything else started explaining and was cut. Right = within 1% of a gold. Reads the filed results zips only.
#   python offline_sheet_prompt_cut.py <cross_mode_idea dir>
import json, os, re, sys, zipfile
R = sys.argv[1]
NUM = re.compile(r"answer is\s*:?\s*[*_$ ~]*(-?\d[\d,]*\.?\d*)", re.I)


def val(t):
    m = NUM.search(t or "")
    return float(m.group(1).replace(",", "").rstrip(".")) if m else None


def line(name, rows, ev):
    v = [(val(x["text"]), ev[x["id"]]) for x in rows]
    d = [(a, e) for a, e in v if a is not None]
    r = sum(any(abs(a - g) <= 0.01 * abs(g) for g in e["golds"]) for a, e in d)
    print(f"{name:44s} answers {len(v):4d} | direct number {len(d):4d} | cut while explaining {len(v) - len(d):4d} | right among direct {r}")


def J(z, n):
    return json.loads(z.read(n))


for run, items in (("run20b", "items20b.json"), ("run20c", "items20c.json"), ("run20d", "items20d.json")):
    z = zipfile.ZipFile(os.path.join(R, run, f"{run}_results.zip"))
    items = items if items in z.namelist() else next(n for n in z.namelist() if re.fullmatch(r"items20\w+\.json", n))
    I = J(z, items); ev = {d["id"]: d for d in I["eval"]}; pk = I["pick"]; rows = J(z, "results/U.json")["rows"]
    for part in (("confirm", "dev") if "confirm" in pk else ("fast_faulty",)):
        ok = lambda x: x["id"] in ev and ev[x["id"]]["kind"] == "applied" and ev[x["id"]]["fact"] in pk[part]
        for m, n in (("SP", "sheet in prompt"), ("FAST", "untouched fast")):
            line(f"{run} {part} {n}", [x for x in rows if x["mode"] == m and ok(x)], ev)
z = zipfile.ZipFile(os.path.join(R, "run22b", "run22b_results.zip")); I = J(z, "items22b.json")
ev = {d["id"]: d for d in I["eval"] + I["notes"]}
for s in ("notes", "eval22"):
    for a, n in (("UFS", "sheet in prompt"), ("U", "untouched fast"), ("TOOL_s201", "REVERT seed 201")):
        line(f"run22b {s} {n}", [x for x in J(z, f"results/{a}.json")["rows"] if x["set"] == s and ev[x["id"]]["kind"] != "gsm"], ev)
