#!/usr/bin/env python3
"""check_context.py - keep every folder's CLAUDE.md present, small and up to date, and protect done / frozen runs.

Rules (written out for people in workflow/CONTEXT_RULES.md):
  R1  Every tracked folder has a CLAUDE.md (except the excluded tooling folders below, which have an owner folder).
  R2  Format: first line "# <title>", a line "Last updated: YYYY-MM-DD" (a real date, not in the future),
      a "## Purpose" section and a "## Files" section; an optional "Protect: read-only|frozen" line.
  R3  Size: at most 90 lines / 7000 bytes (the root CLAUDE.md: 200 lines / 14000 bytes). Small files = cheap context.
  R4  The "## Files" section names every tracked file in the folder as `name` and every tracked subfolder as `name/`.
  R5  The "## Files" section names nothing that is not there (a stale entry is an error).
  R6  (with --staged or --diff) A change to a file in a folder must come with a real (not whitespace-only) change to
      that folder's CLAUDE.md. Escape hatch for trivial changes: a commit-message line "Context-Skip: <folder> <reason>"
      (CI), or the environment variable CONTEXT_SKIP="<folder>,<folder>" (local pre-commit).
      Files inside workflow/tasks/<task>/ are exempt (R4 already makes the task folder appear in workflow/tasks/CLAUDE.md).
  R7  (with --staged or --diff) A folder whose CLAUDE.md (or an ancestor's) says "Protect: read-only" or "Protect: frozen"
      accepts NEW files only: changing, renaming or deleting an existing file there (other than CLAUDE.md) is refused.
      The protection is read from the base version, so deleting the Protect line does not lift it in the same change.
      Escape hatch, for a change Fahan approved: "Context-Allow-Edit: <folder> <reason>" in a commit message (CI) or
      ALLOW_EDIT="<folder>,<folder>" (local).
In --staged mode every CLAUDE.md is read from the git index (what will be committed), not the working tree.

Usage:
  python3 tools/check_context.py                 R1-R5 on the whole repo (working tree)
  python3 tools/check_context.py --staged        R1-R7 on what is staged (the pre-commit hook)
  python3 tools/check_context.py --diff BASE     R1-R7 on BASE...HEAD, with Context-Skip / Context-Allow-Edit lines from those commits (CI)
  python3 tools/check_context.py --root DIR      check another checkout (used by the tests)
  python3 tools/check_context.py --protected PATH   exit 1 (and say why) if PATH is an existing file in a protected folder (edit guard)
Exit code 0 = all good, 1 = problems found (each printed on its own line).
"""
import argparse, datetime, os, re, subprocess, sys

CONTEXT = "CLAUDE.md"
MAX_LINES, MAX_BYTES = 90, 7000
ROOT_MAX_LINES, ROOT_MAX_BYTES = 200, 14000
# Folders that do not get their own CLAUDE.md, and the folder whose CLAUDE.md must describe them instead.
# .claude/ must stay free of CLAUDE.md files (Claude Code reads .claude/agents/*.md as agent definitions).
OWNED = [
    (re.compile(r"^\.claude(/|$)"), "workflow"),
    (re.compile(r"^\.github(/|$)"), "tools"),
    (re.compile(r"^workflow/tasks/[^/]+(/|$)"), "workflow/tasks"),
]
R6_EXEMPT = re.compile(r"^workflow/tasks/[^/]+/")
DATE_RE = re.compile(r"^Last updated:\s*(\d{4}-\d{2}-\d{2})\b", re.M)
PROTECT_RE = re.compile(r"^Protect:\s*(\S+)", re.M)
PROTECT_VALUES = ("read-only", "frozen")
TICK_RE = re.compile(r"`([^`\n]+)`")


def git(root, *args):
    return subprocess.run(["git", "-C", root, *args], check=True, capture_output=True, text=True).stdout


def git_ok(root, *args):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def tracked_files(root, staged=False):
    # with --staged the index is the truth (new files added, deleted files gone); otherwise index + working tree
    out = git(root, "ls-files", "--cached", "-z")
    files = [f for f in out.split("\0") if f]
    if not staged:
        files = [f for f in files if os.path.exists(os.path.join(root, f))]
    return sorted(set(files))


def read_text(root, rel, staged):
    if staged:
        return git_ok(root, "show", ":" + rel)
    path = os.path.join(root, rel)
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def owner_of(folder):
    """The folder whose CLAUDE.md covers `folder` ('' = repo root)."""
    for pat, own in OWNED:
        if pat.match(folder):
            return own
    return folder


def required_folders(files):
    folders = {""}
    for f in files:
        d = os.path.dirname(f)
        while True:
            folders.add(d)
            if not d:
                break
            d = os.path.dirname(d)
    return sorted(d for d in folders if owner_of(d) == d)


def section(text, name):
    m = re.search(r"^## " + re.escape(name) + r"\b.*?$(.*?)(?=^## |\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def ctx_path(folder):
    return os.path.join(folder, CONTEXT) if folder else CONTEXT


def check_static(root, files, staged=False):
    problems = []
    fileset = set(files)
    today = datetime.datetime.now(datetime.timezone.utc).date()
    for d in required_folders(files):
        rel = ctx_path(d)
        label = d or "(repo root)"
        text = read_text(root, rel, staged) if rel in fileset else None
        if text is None:
            problems.append(f"R1 {label}: no {CONTEXT} (create one from workflow/templates/FOLDER_CLAUDE.md, "
                            f"or run: python3 tools/context_scaffold.py {d or '.'})")
            continue
        lines = text.splitlines()
        if not lines or not lines[0].startswith("# "):
            problems.append(f"R2 {rel}: first line must be '# <title>'")
        m = DATE_RE.search(text)
        if not m:
            problems.append(f"R2 {rel}: missing 'Last updated: YYYY-MM-DD'")
        else:
            try:
                dt = datetime.date.fromisoformat(m.group(1))
                if dt > today + datetime.timedelta(days=1):
                    problems.append(f"R2 {rel}: 'Last updated' {dt} is in the future")
            except ValueError:
                problems.append(f"R2 {rel}: 'Last updated' {m.group(1)} is not a real date")
        pm = PROTECT_RE.search(text)
        if pm and pm.group(1) not in PROTECT_VALUES:
            problems.append(f"R2 {rel}: 'Protect: {pm.group(1)}' must be one of {', '.join(PROTECT_VALUES)}")
        for sec in ("Purpose", "Files"):
            if section(text, sec) is None:
                problems.append(f"R2 {rel}: missing section '## {sec}'")
        mx_l, mx_b = (ROOT_MAX_LINES, ROOT_MAX_BYTES) if not d else (MAX_LINES, MAX_BYTES)
        nbytes = len(text.encode("utf-8"))
        if len(lines) > mx_l or nbytes > mx_b:
            problems.append(f"R3 {rel}: {len(lines)} lines / {nbytes} bytes, limit {mx_l} / {mx_b}: move detail into a "
                            f"normal file in the folder and point to it")
        files_sec = section(text, "Files") or ""
        named = set(TICK_RE.findall(files_sec))
        prefix = d + "/" if d else ""
        direct_files, direct_dirs = set(), set()
        for f in files:
            if not f.startswith(prefix):
                continue
            rest = f[len(prefix):]
            if "/" in rest:
                direct_dirs.add(rest.split("/", 1)[0])
            elif rest != CONTEXT:
                direct_files.add(rest)
        for name in sorted(direct_files):
            if name not in named:
                problems.append(f"R4 {rel}: file `{name}` is not listed under '## Files'")
        for name in sorted(direct_dirs):
            if name + "/" not in named:
                problems.append(f"R4 {rel}: folder `{name}/` is not listed under '## Files'")
        for tok in sorted(named):
            # only plain names that belong to this folder; paths elsewhere, globs and commands are not checked
            t = tok.rstrip("/")
            if not t or "/" in t or any(c in t for c in "*?<> =()$") or t in (".", ".."):
                continue
            if tok.endswith("/"):
                if t not in direct_dirs:
                    problems.append(f"R5 {rel}: lists folder `{tok}` that is not there (stale entry)")
            elif "." in t and t not in direct_files and t != CONTEXT:
                problems.append(f"R5 {rel}: lists file `{tok}` that is not there (stale entry)")
    return problems


def changes(root, staged, base):
    """[(status letter, path, old path or None)]"""
    if staged:
        out = git(root, "diff", "--cached", "--name-status", "-z", "-M")
    else:
        out = git(root, "diff", "--name-status", "-z", "-M", f"{base}...HEAD")
    parts = [p for p in out.split("\0") if p]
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


def base_text(root, staged, base, rel):
    if staged:
        ref = "HEAD"
    else:
        mb = git_ok(root, "merge-base", base, "HEAD")
        ref = mb.strip() if mb else base
    return git_ok(root, "show", f"{ref}:{rel}")


def names_from(env_var, trailer, root, staged, base):
    out = {s.strip().strip("/") for s in os.environ.get(env_var, "").split(",") if s.strip()}
    if not staged and base:
        msgs = git(root, "log", "--format=%B", f"{base}..HEAD")
        for m in re.finditer(r"^" + trailer + r":[ \t]*(\S+)[ \t]+\S", msgs, re.M):  # a reason is required
            out.add(m.group(1).strip("/"))
    return {("" if s in (".", "root") else s) for s in out}


def protection(path, text_of):
    """(folder, value) of the nearest ancestor CLAUDE.md with a Protect line, else None."""
    d = os.path.dirname(path)
    while True:
        t = text_of(ctx_path(d))
        if t:
            m = PROTECT_RE.search(t)
            if m:
                return d, m.group(1)
        if not d:
            return None
        d = os.path.dirname(d)


def real_change(root, staged, base, rel):
    rng = ["--cached"] if staged else [f"{base}...HEAD"]
    return bool(git(root, "diff", "-w", "--ignore-blank-lines", *rng, "--", rel).strip())


def check_diff(root, files, staged, base):
    problems = []
    ch = changes(root, staged, base)
    req = set(required_folders(files))
    skips = names_from("CONTEXT_SKIP", "Context-Skip", root, staged, base)
    allows = names_from("ALLOW_EDIT", "Context-Allow-Edit", root, staged, base)
    ctx_changed = {p for st, p, old in ch
                   if os.path.basename(p) == CONTEXT and (st == "A" or real_change(root, staged, base, p))}

    # R7: protected folders take new files only (protection read from the base version, else the current one)
    cache = {}

    def text_of(rel):
        if rel not in cache:
            cache[rel] = base_text(root, staged, base, rel) or read_text(root, rel, staged)
        return cache[rel]

    for st, p, old in ch:
        if st == "A":
            continue
        for q in ([old, p] if st == "R" else [p]):
            if os.path.basename(q) == CONTEXT and st == "M":
                continue
            pr = protection(q, text_of)
            if pr and pr[0] not in allows:
                verb = {"D": "deleted", "R": "renamed"}.get(st, "changed")
                problems.append(f"R7 {q}: {verb}, but {ctx_path(pr[0])} says 'Protect: {pr[1]}' (new files only). "
                                f"If Fahan approved this edit: 'Context-Allow-Edit: {pr[0] or '.'} <reason>' in the commit "
                                f"message (CI) or ALLOW_EDIT={pr[0] or '.'} (local)")
                break

    # R6: a changed folder updates its CLAUDE.md
    owners = {}
    for st, p, old in ch:
        if os.path.basename(p) == CONTEXT or R6_EXEMPT.match(p):
            continue
        own = owner_of(os.path.dirname(p))
        if own not in req:  # the folder was deleted: nothing to describe any more
            continue
        owners.setdefault(own, []).append(p)
    for own, paths in sorted(owners.items()):
        ctx = ctx_path(own)
        if ctx in ctx_changed or own in skips:
            continue
        shown = ", ".join(paths[:3]) + (f" (+{len(paths) - 3} more)" if len(paths) > 3 else "")
        problems.append(f"R6 {ctx}: not updated (or whitespace only), but these changed: {shown}. Update it (at least "
                        f"'Last updated' and what changed), or add 'Context-Skip: {own or '.'} <reason>' for a trivial change")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=None)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--staged", action="store_true")
    g.add_argument("--diff", metavar="BASE")
    g.add_argument("--protected", metavar="PATH")
    a = ap.parse_args()
    root = a.root or git(os.getcwd(), "rev-parse", "--show-toplevel").strip()
    if a.protected:
        rel = os.path.relpath(os.path.abspath(a.protected), root)
        if rel.startswith("..") or os.path.basename(rel) == CONTEXT or not os.path.exists(os.path.join(root, rel)):
            return 0
        pr = protection(rel, lambda r: read_text(root, r, False))
        if pr:
            print(f"{rel} is in a protected folder ({ctx_path(pr[0])}: 'Protect: {pr[1]}'). Done and frozen runs are "
                  f"read-only: add a NEW file (e.g. offline_*.txt) or work in the next run's folder. Only Fahan can "
                  f"approve an edit here.")
            return 1
        return 0
    files = tracked_files(root, staged=a.staged)
    problems = check_static(root, files, staged=a.staged)
    if a.staged or a.diff:
        problems += check_diff(root, files, a.staged, a.diff)
    n = len(required_folders(files))
    if problems:
        print(f"check_context: {len(problems)} problem(s) in {n} folders")
        for p in problems:
            print("  " + p)
        return 1
    mode = "staged changes" if a.staged else (f"changes since {a.diff}" if a.diff else "static")
    print(f"check_context: OK ({n} folders, {mode})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
