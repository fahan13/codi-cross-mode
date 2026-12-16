# selffact13.py — the self-fact checker (FB): no outside facts. Ask the model itself the bare unit facts ("How many minutes are
# in one hour?"), take its own answers as the fact table, and flag a working that does not use the model's own factor where
# the question needs it. Same units and same trigger as the generic checker FCG (factcheck12b.GENERIC); only the factors
# come from the model instead of a table. Rules in DESIGN13.md.
import re
import factcheck12b as FC

NAMES = dict(dozen=("dozen", "items"), foot=("foot", "feet"), inch=("inch", "inches"), yard=("yard", "yards"), mile=("mile", "miles"),
             year=("year", "years"), month=("month", "months"), week=("week", "weeks"), day=("day", "days"), hour=("hour", "hours"),
             minute=("minute", "minutes"), second=("second", "seconds"), km=("kilometer", "kilometers"), m=("meter", "meters"),
             cm=("centimeter", "centimeters"), mm=("millimeter", "millimeters"), kg=("kilogram", "kilograms"), g=("gram", "grams"),
             l=("liter", "liters"), ml=("milliliter", "milliliters"), lb=("pound", "pounds"), oz=("ounce", "ounces"), gal=("gallon", "gallons"),
             qt=("quart", "quarts"), pt=("pint", "pints"), dollar=("dollar", "dollars"), cent=("cent", "cents"), decade=("decade", "decades"),
             century=("century", "centuries"))
TEMPLATES = ("How many {S} are in one {B}?", "One {B} is equal to how many {S}?", "How many {S} make up a {B}?")


def entry_key(i):
    a, b, _ = FC.GENERIC[i]
    return f"{a}>{b or 'items'}"


def bare_questions():
    """[dict(id, q, entry)] : three phrasings per entry of the generic table"""
    out = []
    for i, (a, b, _) in enumerate(FC.GENERIC):
        B = NAMES[a][0]; S = NAMES[b][1] if b else "items"
        for k, t in enumerate(TEMPLATES):
            out.append(dict(id=f"bare{i}_{k}", q=t.format(S=S, B=B), entry=entry_key(i)))
    return out


def table(answers):
    """answers: {entry: [3 numbers or None]} -> {entry: the model's factor (an answer given at least twice) or None}"""
    T = {}
    for e, xs in answers.items():
        v = [round(float(x), 6) for x in xs if x is not None]
        best = max(set(v), key=v.count) if v else None
        T[e] = best if best is not None and v.count(best) >= 2 else None
    return T


def needs(q):
    """[(entry, half)] the table entries a question triggers (FCG's trigger); half = only 'half a dozen'"""
    out = []
    for i, (a, b, _) in enumerate(FC.GENERIC):
        if a == "dozen":
            if FC.has("dozen", q):
                rest = re.sub(FC.HALF_DOZEN, " ", q, flags=re.I)
                out.append((entry_key(i), not re.search(r"\bdozens?\b", rest, re.I)))
        elif FC.has(a, q) and FC.has(b, q):
            out.append((entry_key(i), False))
    return out


def num_ok(x):
    return x is not None and x > 0 and abs(x - round(x)) < 1e-9


def flag(q, trace, T):
    """True = for some triggered entry whose factor the model gave, the working never uses that factor"""
    need = [(e, h) for e, h in needs(q) if num_ok(T.get(e))]
    if not need:
        return False
    if not (trace or "").strip():
        return True
    for e, h in need:
        f = int(round(T[e]))
        f = f // 2 if h and f % 2 == 0 else f
        if not FC.uses_any(trace, (f,)):
            return True
    return False


def unit():
    Q = bare_questions()
    assert len(Q) == 3 * len(FC.GENERIC) and Q[0]["q"] == "How many items are in one dozen?"
    assert any(d["q"] == "How many minutes are in one hour?" for d in Q)
    T = table({"hour>minute": [60, 60, 100], "dozen>items": [12, 10, None], "day>hour": [24, None, None]})
    assert T == {"hour>minute": 60.0, "dozen>items": None, "day>hour": None}, T
    T = {"hour>minute": 60.0, "dozen>items": 12.0}
    q = "A 2 hour trip and 20 minutes."
    assert flag(q, "2 x 60 = 120", T) is False and flag(q, "2 x 100 = 200", T) is True
    assert flag(q, "2 x 100 = 200", {"hour>minute": 100.0}) is False         # the model's own fact is wrong: the checker is blind
    assert flag("She bought half a dozen eggs.", "that is 6", T) is False and flag("She bought half a dozen eggs.", "that is 5", T) is True
    assert flag("He runs 3 km.", "3", T) is False                              # no factor known for that entry: never flagged
    print("UNIT13 self-fact checker ok", flush=True)


if __name__ == "__main__":
    unit()
