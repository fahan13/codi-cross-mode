# make_items24.py — writes items24.json once, before the freeze: the 360 fresh-fact questions of run 20d and the 96 notes of run 22b,
# with the FILED share right (over seeds) of the methods run 24's reads are compared to. Needs the two unpacked results zips.
#   python make_items24.py <unpacked run20d_results> <unpacked run22b_results> <out json>
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import analysis_x20 as AX
import ext20d as X
X.install()
D20, D22, OUT = sys.argv[1:4]
FRESH = ("pred:hydrocortisone", "pred:cortisone", "pred:methylprednisolone", "pred:dexamethasone", "pred:betamethasone", "cortisol:mcg/dL>nmol/L")
J = lambda p: json.load(open(p))
KEEP = ("id", "fact", "kind", "q", "unit", "dim", "golds", "targets")


def share(d, pattern, ids, mode="FAST"):
    out = {i: [] for i in ids}
    fs = sorted(glob.glob(os.path.join(d, "results", pattern))); assert fs, pattern
    for p in fs:
        for x in J(p)["rows"]:
            if x["id"] in out and x["mode"] == mode:
                out[x["id"]].append(AX.classify(ids[x["id"]], x["text"], "THINK" if mode == "THINK" else "FAST")["cls"] == "right")
    assert all(len(v) == len(fs) for v in out.values()), (pattern, len(fs))
    return {i: round(sum(v) / len(v), 6) for i, v in out.items()}


fr = {d["id"]: d for d in J(f"{D20}/items20d.json")["eval"] if d["kind"] == "applied" and d["fact"] in FRESH}
no = {d["id"]: d for d in J(f"{D22}/items22b.json")["notes"]}
assert len(fr) == 360 and len(no) == 96 and not set(fr) & set(no)
F = dict(fresh=dict(REVERT=share(D20, "TOOL_s*.json", fr), SCRIPT=share(D20, "KEY_s*.json", fr), PLAC=share(D20, "PLAC_s*.json", fr),
                    U=share(D20, "U.json", fr), SP16=share(D20, "U.json", fr, "SP")),
         notes=dict(REVERT=share(D22, "TOOL_s*.json", no), SCRIPT=share(D22, "SCRIPT_s*.json", no), PLAC=share(D22, "PLAC_s*.json", no),
                    U=share(D22, "U.json", no), SP16=share(D22, "UFS.json", no), TEACHER=share(D22, "UTS.json", no, "THINK")))
its = [dict({k: d[k] for k in KEEP}, set=s) for s, D in (("fresh", fr), ("notes", no)) for d in D.values()]
with open(OUT, "w") as f:                                             # one item per line: readable diffs, small notebook cell
    f.write('{"version": "items24 v1 (2026-12-21)", "items": [\n' + ",\n".join(json.dumps(d) for d in its) + '],\n"filed": ' + json.dumps(F) + "}\n")
for s in F:
    print(s, {a: round(100 * sum(v.values()) / len(v), 1) for a, v in F[s].items()})
