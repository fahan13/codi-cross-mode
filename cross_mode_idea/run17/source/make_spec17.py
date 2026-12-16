# make_spec17.py - writes the domain spec file spec_units24.json from the generic 24-entry unit table that runs 12b-16 used
# (factcheck12b.GENERIC, .U, .WORD and selffact13.NAMES), so that the tool reads its spec from a file. Run once; the file is frozen.
#   python make_spec17.py <out.json>
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import factcheck12b as FC, selffact13 as SF
units = sorted({a for a, b, _ in FC.GENERIC} | {b for _, b, _ in FC.GENERIC if b})
spec = dict(name="everyday-units-24", version=1,
            about="Generic everyday unit conversions (not chosen around any fault). Each entry: unit a, unit b (null = items), true values.",
            entries=[dict(a=a, b=b, values=list(f)) for a, b, f in FC.GENERIC],
            units={u: dict(pattern=FC.U[u], singular=SF.NAMES[u][0], plural=SF.NAMES[u][1]) for u in units},
            number_words={str(k): v for k, v in FC.WORD.items()})
json.dump(spec, open(sys.argv[1], "w"), indent=1)
print("wrote", sys.argv[1], len(spec["entries"]), "entries", len(units), "units")
