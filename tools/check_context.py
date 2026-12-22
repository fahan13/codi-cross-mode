#!/usr/bin/env python3
"""check_context.py - the few repo rules a script can hold, so nobody has to remember them.

  map      The repo root, every top-level folder, cross_mode_idea/ and each folder directly in it have a CLAUDE.md that
           starts "# <title>" and has a "## Purpose". Deeper folders have one only where it helps.
  size     A CLAUDE.md stays small: 90 lines / 7000 bytes, the root 200 / 14000. Detail goes in a normal file.
  stale    A "## Files" section names nothing that is gone. (It need not list everything.)
  index    Every run folder is named in cross_mode_idea/CLAUDE.md.
  closed   From run 25 on: a run with a results zip also has a recheck*.txt (numbers recounted from the raw files) and a
           "Protect:" line. Zips named pilot, partial or session do not count as results.
Only with --staged or --diff:
  protect  Under a CLAUDE.md that says "Protect: read-only" or "Protect: frozen", existing files do not change, move or
           disappear; new files are welcome, and CLAUDE.md files stay editable. Read from the version before the change,
           so deleting the Protect line does not lift it in the same change.
           If the repo owner approved an edit: "Context-Allow-Edit: <folder> <reason>" in the commit message, and
           ALLOW_EDIT=<folder> for the local hook.
  status   A new or changed design, freeze, report, recheck, offline_*.txt or results zip in a run folder comes with a
           change to that run's CLAUDE.md. Exception: "Context-Skip: <folder> <reason>" / CONTEXT_SKIP=<folder>.
  carry    From run 27 on: when a DESIGN*.md changes, the run's designs together name every id (C1, C2, ...) of
           workflow/CARRY_FORWARD.md, each with "in" or "left out because ...".

  python3 tools/check_context.py                    map, size, stale, index, closed (working tree)
  python3 tools/check_context.py --staged           all rules, on what is staged (pre-commit hook)
  python3 tools/check_context.py --diff BASE        all rules, on BASE...HEAD (CI)
  python3 tools/check_context.py --protected PATH   exit 1 if PATH is an existing protected file (edit guard)
  --root DIR                                        another checkout (tests)
Exit code 0 = fine, 1 = problems, one per line.
"""
import argparse, fnmatch, os, re, subprocess, sys

CONTEXT = "CLAUDE.md"
LIMIT, ROOT_LIMIT = (90, 7000), (200, 14000)
RESEARCH = "cross_mode_idea"
LEDGER = "workflow/CARRY_FORWARD.md"
CLOSED_FROM, CARRY_FROM = 25, 27
RUN_RE = re.compile(r"^" + RESEARCH + r"/(run(\d+)[a-z]*)$")
RESULTS_RE = re.compile(r"results.*\.zip$")
PARTIAL_RE = re.compile(r"pilot|partial|session")
STATUS_FILES = ("DESIGN*.md", "FREEZE*", "report*", "recheck*", "offline_*.txt", "*results*.zip")
PROTECT_RE = re.compile(r"^Protect:\s*(\S+)", re.M)
PROTECT_VALUES = ("read-only", "frozen")
TICK_RE = re.compile(r"`([^`\n]+)`")
LEDGER_ID_RE = re.compile(r"^\W*(C\d+)\b", re.M)


def git(root, *args, ok=False):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
    if r.returncode and not ok:
        sys.exit(f"git {' '.join(args)}: {r.stderr.strip()}")
    return r.stdout if r.returncode == 0 else None


class Tree:
    """the files being checked: the working tree, or with staged=True exactly what would be committed"""

    def __init__(self, root, staged):
        self.root, self.staged = root, staged
        files = [f for f in git(root, "ls-files", "--cached", "-z").split("\0") if f]
        self.files = sorted(f for f in set(files) if staged or os.path.exists(os.path.join(root, f)))
        self.folders = {""}
        for f in self.files:
            d = os.path.dirname(f)
            while d:
                self.folders.add(d)
                d = os.path.dirname(d)

    def read(self, rel):
        if self.staged:
            return git(self.root, "show", ":" + rel, ok=True)
        try:
            with open(os.path.join(self.root, rel), encoding="utf-8") as fh:
                return fh.read()
        except OSError:
            return None

    def direct(self, folder):
        prefix = folder + "/" if folder else ""
        rest = [f[len(prefix):] for f in self.files if f.startswith(prefix)]
        return {r for r in rest if "/" not in r}, {r.split("/", 1)[0] for r in rest if "/" in r}

    def runs(self):
        for d in sorted(self.folders):
            m = RUN_RE.match(d)
            if m:
                yield d, m.group(1), int(m.group(2))


def ctx_path(folder):
    return f"{folder}/{CONTEXT}" if folder else CONTEXT


def section(text, name):
    m = re.search(r"^## " + re.escape(name) + r"\b.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else ""


def needs_map(folder):
    parts = folder.split("/") if folder else []
    if parts and parts[0].startswith("."):  # .claude and .github: a CLAUDE.md in .claude/agents would be read as an agent
        return False
    return len(parts) <= 1 or (len(parts) == 2 and parts[0] == RESEARCH)


def check_static(tree):
    out = []
    for d in sorted(tree.folders):
        if needs_map(d) and ctx_path(d) not in tree.files:
            out.append(f"map: {d or 'the repo root'} has no {CONTEXT} (skeleton: workflow/templates/FOLDER_CLAUDE.md)")
    for rel in (f for f in tree.files if os.path.basename(f) == CONTEXT):
        d, text = os.path.dirname(rel), tree.read(rel) or ""
        if not text.startswith("# ") or not re.search(r"^## Purpose\b", text, re.M):
            out.append(f"map: {rel} needs a '# <title>' first line and a '## Purpose' section")
        pm = PROTECT_RE.search(text)
        if pm and pm.group(1) not in PROTECT_VALUES:
            out.append(f"protect: {rel} says 'Protect: {pm.group(1)}'; use {' or '.join(PROTECT_VALUES)}")
        lines, size = len(text.splitlines()), len(text.encode("utf-8"))
        ml, mb = LIMIT if d else ROOT_LIMIT
        if lines > ml or size > mb:
            out.append(f"size: {rel} is {lines} lines / {size} bytes, limit {ml} / {mb}; move detail into a normal file")
        files, dirs = tree.direct(d)
        for tok in sorted(set(TICK_RE.findall(section(text, "Files")))):
            t = tok.rstrip("/")
            if not t or "/" in t or any(c in t for c in "*?<> =()$") or t in (".", ".."):
                continue  # paths elsewhere, globs and commands are not checked
            if (t not in dirs) if tok.endswith("/") else ("." in t and t not in files):
                out.append(f"stale: {rel} lists `{tok}`, which is not there")
    index = tree.read(ctx_path(RESEARCH)) or ""
    for d, name, num in tree.runs():
        if f"`{name}/`" not in index:
            out.append(f"index: `{name}/` is not named in {ctx_path(RESEARCH)}")
        files, _ = tree.direct(d)
        if num >= CLOSED_FROM and any(RESULTS_RE.search(f) and not PARTIAL_RE.search(f) for f in files):
            if not any(fnmatch.fnmatch(f, "recheck*.txt") for f in files):
                out.append(f"closed: {d} has results but no recheck*.txt (recount the headline numbers from the raw files)")
            if not PROTECT_RE.search(tree.read(ctx_path(d)) or ""):
                out.append(f"closed: {d} has results but its {CONTEXT} has no 'Protect: read-only' line")
    return out


def changes(root, staged, base):
    """[(status letter, path, old path or None)]"""
    rng = ["--cached"] if staged else [f"{base}...HEAD"]
    parts = [p for p in git(root, "diff", "--name-status", "-z", "-M", *rng).split("\0") if p]
    res, i = [], 0
    while i < len(parts):
        st = parts[i][0]
        if st in "RC":
            res.append((st, parts[i + 2], parts[i + 1]))
            i += 3
        else:
            res.append((st, parts[i + 1], None))
            i += 2
    return res


def excused(env_var, trailer, root, staged, base):
    out = {s.strip().strip("/") for s in os.environ.get(env_var, "").split(",") if s.strip()}
    if not staged:
        msgs = git(root, "log", "--format=%B", f"{base}..HEAD")
        out |= {m.group(1).strip("/") for m in re.finditer(r"^" + trailer + r":[ \t]*(\S+)[ \t]+\S", msgs, re.M)}
    return {"" if s in (".", "root") else s for s in out}


def protection(path, read):
    """(folder, value) of the nearest CLAUDE.md above path with a Protect line, else None"""
    d = os.path.dirname(path)
    while True:
        m = PROTECT_RE.search(read(ctx_path(d)) or "")
        if m:
            return d, m.group(1)
        if not d:
            return None
        d = os.path.dirname(d)


def check_change(tree, base):
    root, staged, out = tree.root, tree.staged, []
    ch = changes(root, staged, base)
    before = "HEAD" if staged else (git(root, "merge-base", base, "HEAD", ok=True) or base).strip()
    cache = {}

    def old(rel):
        if rel not in cache:
            cache[rel] = git(root, "show", f"{before}:{rel}", ok=True) or tree.read(rel)
        return cache[rel]

    allowed = excused("ALLOW_EDIT", "Context-Allow-Edit", root, staged, base)
    for st, p, was in ch:
        if st in "AC" or (st == "M" and os.path.basename(p) == CONTEXT):
            continue
        for q in ([was, p] if st == "R" else [p]):
            pr = protection(q, old)
            if pr and pr[0] not in allowed:
                verb = {"D": "deleted", "R": "moved"}.get(st, "changed")
                out.append(f"protect: {q} was {verb}, but {ctx_path(pr[0])} says 'Protect: {pr[1]}'. Add a new file "
                           f"instead, or, if the repo owner approved it: 'Context-Allow-Edit: {pr[0] or '.'} <reason>'")
                break

    touched = {p for _, p, _ in ch}
    skipped = excused("CONTEXT_SKIP", "Context-Skip", root, staged, base)
    for d, name, num in tree.runs():
        here = [os.path.basename(p) for st, p, _ in ch if os.path.dirname(p) == d and st != "D"]
        due = [f for f in here if any(fnmatch.fnmatch(f, pat) for pat in STATUS_FILES)]
        if due and ctx_path(d) not in touched and d not in skipped:
            out.append(f"status: {d} got {', '.join(sorted(due)[:3])} but its {CONTEXT} did not change")
        if num >= CARRY_FROM and any(fnmatch.fnmatch(f, "DESIGN*.md") for f in here):
            designs = "\n".join(tree.read(f"{d}/{f}") or "" for f in tree.direct(d)[0] if fnmatch.fnmatch(f, "DESIGN*.md"))
            ids = LEDGER_ID_RE.findall(tree.read(LEDGER) or "")
            gone = [i for i in dict.fromkeys(ids) if not re.search(rf"\b{i}\b", designs)]
            if gone:
                out.append(f"carry: the design of {d} does not mention {', '.join(gone)} of {LEDGER}; say for each "
                           f"whether it is in, or why it is left out")
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--staged", action="store_true")
    g.add_argument("--diff", metavar="BASE")
    g.add_argument("--protected", metavar="PATH")
    a = ap.parse_args()
    root = a.root or git(os.getcwd(), "rev-parse", "--show-toplevel").strip()
    tree = Tree(root, a.staged)
    if a.protected:
        rel = os.path.relpath(os.path.abspath(a.protected), root)
        if rel.startswith("..") or os.path.basename(rel) == CONTEXT or not os.path.exists(os.path.join(root, rel)):
            return 0
        pr = protection(rel, tree.read)
        if pr:
            print(f"{rel} is protected ({ctx_path(pr[0])}: 'Protect: {pr[1]}'). Finished and frozen runs keep their files "
                  f"as they are: add a new file there (e.g. offline_*.txt) or work in a new run. Only the repo owner can "
                  f"approve an edit.")
            return 1
        return 0
    problems = check_static(tree)
    if a.staged or a.diff:
        problems += check_change(tree, a.diff)
    if problems:
        print(f"check_context: {len(problems)} problem(s)")
        for p in problems:
            print("  " + p)
        return 1
    print("check_context: OK (" + ("staged changes" if a.staged else f"changes since {a.diff}" if a.diff else "whole repo") + ")")
    return 0


if __name__ == "__main__":
    sys.exit(main())
