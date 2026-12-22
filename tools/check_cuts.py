#!/usr/bin/env python3
"""check_cuts.py - find answers that a token limit cut off, in a run's raw results.

Why: a cut answer still gets read. The reader finds a stray number (or none), and a baseline or the thinking mode looks
worse than it is. That went unnoticed in runs 20b-23 and one claim had to be withdrawn (docs/oversights_2026-12-22.md).
Run it on every results zip before believing any comparison, and on the local rehearsal's output before Kaggle.

  python3 tools/check_cuts.py <results.zip or unpacked folder> [--all]      --all also prints the groups that look fine

Rows are grouped by file, mode, set and whether the thinking was closed. How a row counts as cut, best evidence first:
  ended   the row says whether the model stopped by itself (`ended`, as run 25's reads26.py stores it; new runs should)
  stored  the row has a `cut` field. Run 24 set it only for open thinking, so `tokens` is looked at as well if there
  tokens  the row's `tokens` is within 6 of the largest in its group, the largest is at least 12, and the text does not
          end like a finished sentence or number-only answer
  text    neither is stored: the text does not end like a finished answer. A guess; it can miss cuts and invent a few
"no number" = cut before the text stated a number after "answer is": the reader takes a stray number or none.
"thinking open" = the thinking ran out of budget and an answer was forced.
LOOK marks groups where these two together pass 2% of the rows. A cut after the number was stated is usually harmless.
This finds suspects. Whether a cut changes a verdict is for you to work out (re-read the rows with more room).
"""
import argparse, collections, json, os, re, sys, zipfile

NEAR, MIN_LIMIT, FLAG = 6, 12, 0.02
SAID = re.compile(r"answer(?:\s+is)?[\s:*_$~(]*(?:\\boxed\{)?[\s*_$~]*-?\d", re.I)
BARE = re.compile(r"^[\s*_$~]*-?[\d,]*\.?\d+[^\n]{0,25}$")
DONE = re.compile(r"(?:[.!?)\]}|$`]|\*\*|<\|im_end\|>)\s*$")


def load(path):
    if os.path.isdir(path):
        for d, _, fs in sorted(os.walk(path)):
            for f in sorted(fs):
                if f.endswith(".json"):
                    p = os.path.join(d, f)
                    with open(p, encoding="utf-8") as fh:
                        yield os.path.relpath(p, path), fh.read()
    else:
        with zipfile.ZipFile(path) as z:
            for n in sorted(z.namelist()):
                if n.endswith(".json"):
                    yield n, z.read(n).decode("utf-8")


def row_lists(x, name=""):
    """every list (or id -> row dict) of generated answers inside a results file: rows with a `text` and an answer-like field"""
    is_row = lambda r: isinstance(r, dict) and isinstance(r.get("text"), str) and ({"mode", "closed", "tokens", "cut"} & set(r))
    if isinstance(x, dict):
        vals = list(x.values())
        if vals and all(isinstance(v, dict) for v in vals) and is_row(vals[0]):
            yield name, vals
            return
        for k, v in x.items():
            yield from row_lists(v, f"{name}/{k}" if name else k)
    elif isinstance(x, list) and x and is_row(x[0]):
        yield name, x


def ends_ok(text):
    return bool(DONE.search(text) or BARE.match(text))


def judge(rows):
    """(evidence, number cut, number cut before stating a number)"""
    if all("ended" in r for r in rows):
        cut = [r for r in rows if not r["ended"]]
        return "ended", len(cut), sum(not SAID.search(r["text"]) for r in cut)
    stored = all("cut" in r for r in rows)
    if all(isinstance(r.get("tokens"), (int, float)) for r in rows):
        top = max(r["tokens"] for r in rows)
        at_limit = lambda r: top >= MIN_LIMIT and r["tokens"] >= top - NEAR and not ends_ok(r["text"])
        how, cut = "stored+tokens" if stored else "tokens", [r for r in rows if r.get("cut") or at_limit(r)]
    elif stored:
        how, cut = "stored", [r for r in rows if r["cut"]]
    else:
        how, cut = "text", [r for r in rows if not ends_ok(r["text"])]
    return how, len(cut), sum(not SAID.search(r["text"]) for r in cut)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    groups = collections.OrderedDict()
    for name, raw in load(a.path):
        try:
            data = json.loads(raw)
        except ValueError:
            print(f"not readable as JSON, skipped: {name}")
            continue
        for sub, rows in row_lists(data):
            for r in rows:
                key = (name + ("" if sub in ("", "rows") else ":" + sub), str(r.get("mode", "-")), str(r.get("set", "-")))
                groups.setdefault(key, []).append(r)
    if not groups:
        print("no generated answers with a stored `text` found: cuts cannot be checked in this file")
        return 1
    print("file | mode | set | rows | evidence | cut | no number | thinking open")
    shown = 0
    for (f, mode, st), rows in groups.items():
        parts = [[r for r in rows if r.get("closed") is not False], [r for r in rows if r.get("closed") is False]]
        # forced answers after open thinking are counted as open, not as cut
        how, n_cut, n_none = judge(parts[0]) if parts[0] else ("-", 0, 0)
        n_open = len(parts[1])
        look = (n_none + n_open) / len(rows) > FLAG
        if look or a.all:
            shown += 1
            print(f"{'LOOK ' if look else '     '}{f} | {mode} | {st} | {len(rows)} | {how} | {n_cut} | {n_none} | {n_open}")
    print(f"{len(groups)} groups, {shown} shown; LOOK = more than {FLAG:.0%} of the rows cut without a number or with open thinking")
    return 0


if __name__ == "__main__":
    sys.exit(main())
