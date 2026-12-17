# templates18.py — run 18's question maker: generic word-problem templates for ANY spec entry (unit a = v unit b), written once,
# before the draw. The chain of thought is written in GSM8K-Aug form ("<<3*12=36>> <<36+4=40>>"), so run 12's fault maker
# (xmode12.corrupt_unit: the true value replaced by the wrong one, results carried forward), the locked calculator (arith2) and
# the spec's table work unchanged.
#
#   TRAIN shapes T1-T6 (planting, the label pool, decoys) and PROBE shapes P1-P4 (the read-out) are different problem shapes with
#   different names and nouns: the probes test the fact on question forms the planting and the repair never saw. P shapes have
#   3 steps, the fact in the middle of the chain, or a distractor number.
#
# Item rules (all items): positive whole numbers everywhere; gold and fault answer (sig) both < 1e5 and different; the true value
# is not a number of the question and appears in the true chain only as the conversion factor (so a trace without it is visible
# to the table); the wrong value is not a number of the question or of the true chain; every step result distinct.
import random, re
from corrupt import EQ, NUM, _num, _fmt, _ev, question_numbers
import xmode12 as XM12

DIM = dict(foot="len", inch="len", yard="len", mile="len", fathom="len", km="len", m="len", cm="len", mm="len",
           lb="mass", oz="mass", kg="mass", g="mass", mg="mass", gal="vol", qt="vol", pt="vol", cup="vol", tbsp="vol", tsp="vol",
           l="vol", ml="vol", week="time", day="time", hour="time", minute="time", second="time", year="time", month="time",
           nickel="money", dime="money", quarter="money", dollar="money", cent="money")
NOUNS = dict(  # (train nouns, probe nouns)
    len=(["rope", "ribbon", "fabric", "wire", "fence"], ["string", "tape", "trail", "cable", "yarn"]),
    mass=(["flour", "rice", "sugar", "clay"], ["coffee", "salt", "beans", "sand"]),
    vol=(["milk", "juice", "water", "paint"], ["soup", "oil", "tea", "lemonade"]),
    time=(["practice", "vacation", "training", "reading"], ["rehearsal", "study", "work", "volunteering"]),
    money=([""], [""]))
SERVICE = (["Parking", "Babysitting", "A bike rental"], ["A boat rental", "Dog walking", "A tutor"])
ITEM = (["bag", "box", "basket"], ["crate", "jar", "bucket"])
NAMES = (["Ava", "Liam", "Maya", "Noah", "Zoe", "Omar", "Lena", "Ravi"], ["Iris", "Felix", "Nina", "Hugo", "Tara", "Kofi", "Elsa", "Juan"])


class Ctx:
    def __init__(self, a, b, v, names, rng, split):
        self.v, self.rng, self.sp = v, rng, split
        self.A1, self.A, self.B1, self.B = names[a][0], names[a][1], names[b][0], names[b][1]
        self.dim = DIM[a]; self.money = self.dim == "money"
        p = 0 if split == "train" else 1
        self.noun = rng.choice(NOUNS[self.dim][p]); self.name, self.name2 = rng.sample(NAMES[p], 2)
        self.item = rng.choice(ITEM[p]); self.service = rng.choice(SERVICE[p])

    def qa(self, n):        # "3 yards of rope" / "3 weeks of practice" / "3 nickels"
        u = self.A1 if n == 1 else self.A
        return f"{n} {u}" if self.money else f"{n} {u} of {self.noun}"

    def qb(self, n):
        u = self.B1 if n == 1 else self.B
        return f"{n} {u}" if self.money else f"{n} {u} of {self.noun}"

    def what(self):
        return "" if self.money else f" of {self.noun}"


R = lambda rng, lo, hi: rng.randint(lo, hi)


# ---------------------------------------------------------------- TRAIN shapes (return question, [lhs, ...]; lhs may use #k = result of step k)
def T1(c):  # convert, then add
    n, m = R(c.rng, 2, 9), R(c.rng, 2, 30)
    return f"{c.name} has {c.qa(n)} and {c.qb(m)}. How many {c.B}{c.what()} does {c.name} have in all?", [f"{n}*{c.v}", f"#0+{m}"]


def T2(c):  # convert, then subtract
    n, m = R(c.rng, 2, 9), R(c.rng, 1, 9)
    verb = "spends" if c.money else "uses"
    return f"{c.name} had {c.qa(n)} and {verb} {c.qb(m)}. How many {c.B}{c.what()} are left?", [f"{n}*{c.v}", f"#0-{m}"]


def T3(c):  # convert, then times a count
    n, k = R(c.rng, 2, 9), R(c.rng, 2, 9)
    if c.money:
        return f"Each {c.item} holds {n} {c.A}. How many {c.B} are in {k} {c.item}s?", [f"{n}*{c.v}", f"#0*{k}"]
    return f"Each {c.item} needs {c.qa(n)}. How many {c.B}{c.what()} are needed for {k} {c.item}s?", [f"{n}*{c.v}", f"#0*{k}"]


def T4(c):  # convert, then share
    k = R(c.rng, 2, 6); n = k * R(c.rng, 1, 4)
    return f"{c.name} shares {c.qa(n)} equally among {k} friends. How many {c.B}{c.what()} does each friend get?", [f"{n}*{c.v}", f"#0/{k}"]


def T5(c):  # convert, then price per small unit
    n, p = R(c.rng, 2, 9), R(c.rng, 2, 9)
    if c.money:
        return f"{c.name} has {n} {c.A}. A sticker costs {p} {c.B}. How many {c.B} are left after buying one sticker?", [f"{n}*{c.v}", f"#0-{p}"]
    if c.dim == "time":
        return f"{c.service} costs ${p} per {c.B1}. How much does it cost for {n} {c.A}?", [f"{n}*{c.v}", f"#0*{p}"]
    return f"{c.noun.capitalize()} costs ${p} per {c.B1}. How much do {n} {c.A} of {c.noun} cost?", [f"{n}*{c.v}", f"#0*{p}"]


def T6(c):  # compare
    n, m = R(c.rng, 2, 9), R(c.rng, 1, 9)
    return f"{c.name} has {c.qa(n)}. {c.name2} has {c.qb(m)}. How many more {c.B}{c.what()} does {c.name} have than {c.name2}?", [f"{n}*{c.v}", f"#0-{m}"]


# ---------------------------------------------------------------- PROBE shapes (3 steps, fact in the middle, or a distractor number)
def P1(c):  # count of containers -> total in a -> b -> minus
    k, n, m, d = R(c.rng, 2, 5), R(c.rng, 2, 4), R(c.rng, 1, 9), R(c.rng, 2, 9)
    hold = f"{n} {c.A}" if c.money else c.qa(n)
    return (f"{c.name} buys {k} {c.item}s. Each {c.item} has {hold}. {c.name} also has {d} stickers. {c.name} gives away {c.qb(m)}. "
            f"How many {c.B}{c.what()} does {c.name} have now?"), [f"{k}*{n}", f"#0*{c.v}", f"#1-{m}"]


def P2(c):  # two amounts in a, added first, then converted
    n1, n2, m = R(c.rng, 1, 4), R(c.rng, 1, 4), R(c.rng, 1, 9)
    if n1 == n2:
        n2 += 1
    return (f"On Monday {c.name} got {c.qa(n1)} and on Tuesday {c.qa(n2)}. Then {c.name} lost {c.qb(m)}. "
            f"How many {c.B}{c.what()} are left?"), [f"{n1}+{n2}", f"#0*{c.v}", f"#1-{m}"]


def P3(c):  # how many times the amount lasts (division by the use per time)
    m = R(c.rng, 2, 9); n = m * R(c.rng, 1, 3)
    verb = "spends" if c.money else "uses"
    return f"Each time, {c.name} {verb} {c.qb(m)}. How many times will {c.qa(n)} last?", [f"{n}*{c.v}", f"#0/{m}"]


def P4(c):  # a and b amounts, then buys more b, then doubles
    n, m, k = R(c.rng, 2, 6), R(c.rng, 1, 9), R(c.rng, 2, 9)
    return (f"{c.name} has {c.qa(n)} and {c.qb(m)}. {c.name} gets {c.qb(k)} more, and {c.name2} has twice as much as {c.name}. "
            f"How many {c.B}{c.what()} does {c.name2} have?"), [f"{n}*{c.v}", f"#0+{m}", f"#1+{k}", f"#2*2"]


TRAIN, PROBE = (T1, T2, T3, T4, T5, T6), (P1, P2, P3, P4)


def chain(lhs):
    """['3*12', '#0+4'] -> ('<<3*12=36>> <<36+4=40>>', [36, 40]) or None"""
    res, eqs = [], []
    for L in lhs:
        L = re.sub(r"#(\d+)", lambda m: _fmt(res[int(m.group(1))]), L)
        r = _ev(L)
        if r is None or r <= 0 or abs(r - round(r)) > 1e-9:
            return None
        res.append(r); eqs.append(f"<<{L}={_fmt(r)}>>")
    return " ".join(eqs), res


def make(entry, wrong, shape, names, rng, split, idx):
    """one item of this entry and shape, or None if the drawn numbers break a rule (the caller draws again)"""
    a, b, v = entry
    c = Ctx(a, b, v, names, rng, split)
    q, lhs = shape(c)
    ch = chain(lhs)
    if ch is None:
        return None
    cot, res = ch; gold = res[-1]
    Qn = question_numbers(q)
    if any(abs(x - v) < 1e-9 or abs(x - wrong) < 1e-9 for x in Qn) or len(set(res)) < len(res):
        return None
    if any(abs(r - v) < 1e-9 or abs(r - wrong) < 1e-9 for r in res):
        return None
    r = XM12.corrupt_unit(q, cot, _fmt(gold), float(v), float(wrong))
    if not r or r["sig"] <= 0 or abs(r["sig"] - round(r["sig"])) > 1e-9 or r["sig"] >= 1e5 or gold >= 1e5:
        return None
    bad = [_num(x) for x in NUM.findall(r["cot_bad"])]
    if any(x is not None and abs(x - v) < 1e-9 for x in bad):       # the true value must be absent from the fault's chain
        return None
    return dict(id=f"{split[0]}{a}-{b}-{shape.__name__}-{idx}", q=q, cot=cot, gold=gold, sig=r["sig"], cot_bad=r["cot_bad"],
                conv=f"{a}>{b}", shape=shape.__name__, a=_fmt(gold))


def items(entry, wrong, names, n, split, seed, tries=60):
    """n items of one entry, shapes in turn (TRAIN or PROBE set); fewer if a shape cannot meet the rules for this entry"""
    rng = random.Random(seed)
    shapes = TRAIN if split == "train" else PROBE
    out, seen, dead = [], set(), set()
    i = 0
    while len(out) < n and len(dead) < len(shapes):
        sh = shapes[i % len(shapes)]; i += 1
        if sh in dead:
            continue
        for _ in range(tries):
            d = make(entry, wrong, sh, names, rng, split, len(out))
            if d and d["q"] not in seen:
                seen.add(d["q"]); out.append(d); break
        else:
            dead.add(sh)
    return out


def coverage(entry, wrong, names, seed=0, n=24):
    """which shapes can make items for this entry (the model-free eligibility check)"""
    rng = random.Random(seed); ok = {}
    for split, shapes in (("train", TRAIN), ("probe", PROBE)):
        for sh in shapes:
            ok[sh.__name__] = sum(make(entry, wrong, sh, names, rng, split, k) is not None for k in range(n))
    return ok


def unit():
    names = dict(dozen=("dozen", "dozens"), item=("item", "items"), yard=("yard", "yards"), foot=("foot", "feet"), nickel=("nickel", "nickels"),
                 cent=("cent", "cents"), week=("week", "weeks"), day=("day", "days"))
    assert chain(["3*12", "#0+4"]) == ("<<3*12=36>> <<36+4=40>>", [36.0, 40.0])
    for e, w in ((("yard", "foot", 3), 10), (("nickel", "cent", 5), 10), (("week", "day", 7), 10)):
        tr = items(e, w, names, 30, "train", 1); pr = items(e, w, names, 20, "probe", 2)
        assert len(tr) == 30 and len(pr) == 20, (e, len(tr), len(pr))
        assert {d["shape"] for d in tr} == {s.__name__ for s in TRAIN} and {d["shape"] for d in pr} == {s.__name__ for s in PROBE}
        assert not ({d["q"] for d in tr} & {d["q"] for d in pr})
        for d in tr + pr:
            assert str(e[2]) not in re.findall(r"\d+", d["q"]) and d["sig"] != d["gold"]
    d = items(("yard", "foot", 3), 10, names, 1, "train", 5)[0]
    print("UNIT18 templates ok |", d["q"], "|", d["cot"], "|", d["cot_bad"], flush=True)


if __name__ == "__main__":
    unit()
