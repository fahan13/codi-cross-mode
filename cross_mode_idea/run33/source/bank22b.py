# bank22b.py — run 22b's held-out set: 96 free-written dose notes (notes22b.json), turned into eval items in run 22's item format
# so the frozen reader (analysis_x20.classify) scores them. The answer is computed here from the note's structured fields and the
# frozen sheet (CDC 2022 factors); it is never stored in the notes file. No method trains on any note.
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import bank20 as BK
import bank20b as B

NOTES_VERSION = "notes22b v1 (2026-12-21)"


def load(path=None):
    D = json.load(open(path or os.path.join(HERE, "notes22b.json")))
    assert D["version"] == NOTES_VERSION, D["version"]
    return D["notes"]


def items(S, notes):
    """-> eval items (fmt 'N', part 'NOTES', tkey = the note id: each note is its own cluster)"""
    E = {e["key"]: e for e in S["entries"]}
    out = []
    for n in notes:
        e = E["mme:" + n["drug"]]
        mg = n["mg_per_unit"] * n["units_per_dose"] * n["doses_per_day"]
        gl = BK.golds_of(e, mg, 1); Tg = BK.targets_of(S, e, mg, 1, mg)
        out.append(dict(id=n["id"], fact=e["key"], kind="applied", shape="N", fmt="N", q=n["text"], unit=e["ub"], dim=BK.dim_of(e), mult=mg,
                        pow=1, golds=gl, targets=Tg, daily_mg=mg, tuple=[n["mg_per_unit"], n["units_per_dose"], n["doses_per_day"]],
                        tkey=n["id"], part="NOTES", style=n["style"]))
    return out


def check(S, notes, its, eval22):
    """the rules DESIGN22b.md section 2 fixes: 96 notes, 12 per drug, each note's fact found by run 20b's detector, golds apart from
    the confusion targets, daily mg a whole or half number, no note equal to a run 22 question"""
    assert len(notes) == 96 and len({n["id"] for n in notes}) == 96
    per = {}
    for n in notes:
        per[n["drug"]] = per.get(n["drug"], 0) + 1
    assert set(per.values()) == {12} and len(per) == 8, per
    q22 = {d["q"] for d in eval22}
    for d in its:
        assert B.needs(S, d["q"]) == d["fact"], f"STOP: fact detection on {d['id']}"
        assert BK.separated(d["golds"], d["targets"]), f"STOP: gold not apart from the targets on {d['id']}"
        assert abs(d["daily_mg"] * 2 - round(d["daily_mg"] * 2)) < 1e-9, d["id"]
        assert d["q"] not in q22
    return True
