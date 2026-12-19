#!/usr/bin/env python3
"""check_context.py - keep every folder's CLAUDE.md present, small and up to date.

Rules (written out for people in workflow/CONTEXT_RULES.md):
  R1  Every tracked folder has a CLAUDE.md (except the excluded tooling folders below, which have an owner folder).
  R2  Format: first line "# <title>", a line "Last updated: YYYY-MM-DD" (a real date, not in the future),
      a "## Purpose" section and a "## Files" section.
  R3  Size: at most 90 lines / 7000 bytes (the root CLAUDE.md: 200 lines / 14000 bytes). Small files = cheap context.
  R4  The "## Files" section names every tracked file in the folder as `name` and every tracked subfolder as `name/`.
  R5  The "## Files" section names nothing that is not there (a stale entry is an error).
  R6  (with --staged or --diff) A change to a file in a folder must come with a change to that folder's CLAUDE.md.
      Escape hatch for trivial changes: a commit-message line "Context-Skip: <folder> <reason>" (CI), or the
      environment variable CONTEXT_SKIP="<folder>,<folder>" (local pre-commit).

Usage:
  python3 tools/check_context.py                 R1-R5 on the whole repo
  python3 tools/check_context.py --staged        R1-R5 + R6 on the staged changes (the pre-commit hook)
  python3 tools/check_context.py --diff BASE     R1-R5 + R6 on BASE...HEAD, with Context-Skip lines from those commits (CI)
  python3 tools/check_context.py --root DIR      check another checkout (used by the tests)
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
DATE_RE = re.compile(r"^Last updated:\s*(\d{4}-\d{2}-\d{2})\b", re.M)
TICK_RE = re.compile(r"`([^`\n]+)`")


def git(root, *args):
    return subprocess.run(["git", "-C", root, *args], check=True, capture_output=True, text=True).stdout


def tracked_files(root, staged=False):
    # with --staged the index is the truth (new files added, deleted files gone); otherwise index + working tree
    out = git(root, "ls-files", "--cached", "-z")
    files = [f for f in out.split("\0") if f]
    if not staged:
        files = [f for f in files if os.path.exists(os.path.join(root, f))]
    return sorted(set(files))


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


def check_static(root, files):
    problems = []
    fileset = set(files)
    today = datetime.datetime.now(datetime.timezone.utc).date()
    for d in required_folders(files):
        rel = os.path.join(d, CONTEXT) if d else CONTEXT
        label = d or "(repo root)"
        path = os.path.join(root, rel)
        if rel not in fileset or not os.path.exists(path):
            problems.append(f"R1 {label}: no {CONTEXT} (create one from workflow/templates/FOLDER_CLAUDE.md, "
                            f"or run: python3 tools/context_scaffold.py {d or '.'})")
            continue
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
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


def changed_paths(root, staged, base):
    if staged:
        out = git(root, "diff", "--cached", "--name-status", "-z", "-M")
    else:
        out = git(root, "diff", "--name-status", "-z", "-M", f"{base}...HEAD")
    parts = [p for p in out.split("\0") if p]
    paths, i = [], 0
    while i < len(parts):
        st = parts[i]
        if st.startswith(("R", "C")):
            paths += [parts[i + 1], parts[i + 2]]
            i += 3
        else:
            paths.append(parts[i + 1])
            i += 2
    return paths


def skips_from(root, staged, base):
    skips = set()
    env = os.environ.get("CONTEXT_SKIP", "")
    skips |= {s.strip().strip("/") for s in env.split(",") if s.strip()}
    if not staged and base:
        msgs = git(root, "log", "--format=%B", f"{base}..HEAD")
        for m in re.finditer(r"^Context-Skip:\s*(\S+)", msgs, re.M):
            skips.add(m.group(1).strip("/").replace("(repo root)", "").strip())
    return {("" if s in (".", "root") else s) for s in skips}


def check_diff(root, files, staged, base):
    problems = []
    changed = changed_paths(root, staged, base)
    changed_set = set(changed)
    skips = skips_from(root, staged, base)
    req = set(required_folders(files))
    owners = {}
    for p in changed:
        if os.path.basename(p) == CONTEXT:
            continue
        own = owner_of(os.path.dirname(p))
        while own not in req and own:  # the folder was deleted: nothing to describe any more
            own = None
            break
        if own is None:
            continue
        owners.setdefault(own, []).append(p)
    for own, paths in sorted(owners.items()):
        ctx = os.path.join(own, CONTEXT) if own else CONTEXT
        if ctx in changed_set or own in skips:
            continue
        shown = ", ".join(paths[:3]) + (f" (+{len(paths) - 3} more)" if len(paths) > 3 else "")
        problems.append(f"R6 {ctx}: not updated, but these changed: {shown}. Update it (at least 'Last updated' and "
                        f"what changed), or add 'Context-Skip: {own or '.'} <reason>' for a trivial change")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", default=None)
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--staged", action="store_true")
    g.add_argument("--diff", metavar="BASE")
    a = ap.parse_args()
    root = a.root or git(os.getcwd(), "rev-parse", "--show-toplevel").strip()
    files = tracked_files(root, staged=a.staged)
    problems = check_static(root, files)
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
