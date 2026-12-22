#!/usr/bin/env python3
"""context_scaffold.py - print (or write) a first draft of a folder's CLAUDE.md.

The "## Files" list is filled mechanically, so it is correct when written:
  - a code file's description = the first line of its header comment / docstring;
  - a file that is a byte-identical copy of a file in an earlier run folder says so ("same as run17/source/revert.py");
  - known run-folder file kinds (DESIGN*.md, *_runner.ipynb, *_results*.zip, report_x*.txt, ...) get a fixed description;
  - anything else gets "TODO: describe" (fill it in by hand before committing).
Purpose / Status / Rules are left as TODO lines for a person or agent who knows the folder.

  python3 tools/context_scaffold.py <folder>            print the draft
  python3 tools/context_scaffold.py <folder> --write    write <folder>/CLAUDE.md (refuses to overwrite)
  python3 tools/context_scaffold.py <folder> --files    print only the Files list (to refresh an existing file by hand)
"""
import datetime, hashlib, json, os, re, subprocess, sys

KINDS = [
    (r"^DESIGN\w*\.md$", "pre-registered design: hypotheses, arms, pass rules (fixed before the run)"),
    (r"^PLAN\w*\.md$", "plan written before the run"),
    (r"_runner\w*\.ipynb$", "Kaggle notebook (built by source/build_nb*.py; run by the user)"),
    (r"_completion\.ipynb$", "Kaggle completion notebook (finishes jobs a first session did not)"),
    (r"_results\w*\.zip$", "raw results zip downloaded from Kaggle (per-problem rows, logs)"),
    (r"^report_x\w*\.txt$", "analysis report printed by the notebook (the pre-registered verdicts)"),
    (r"^recheck\w*\.txt$", "independent recheck of the headline numbers from the raw files"),
    (r"^summary_x\w*\.json$", "machine-readable summary written by the analysis"),
    (r"^selfcheck\w*\.json$", "notebook self-check output (passed before any job ran)"),
    (r"^judge_choice\.json$", "which judge model the self-check picked"),
    (r"^FREEZE\.txt$", "hash of the frozen files (nothing frozen may change after the draw)"),
    (r"^run\w*_design_and_report\.pdf$", "per-run PDF (design + report), built by build/make_record.py"),
    (r"^local_test_report\w*\.txt$", "local CPU stand-in test log (what was tested before Kaggle)"),
    (r"^worker\d+_log\.txt$", "Kaggle worker log"),
    (r"\.pdf$", "PDF document"),
]
CODE_EXT = (".py", ".sh")


def git_files(root):
    out = subprocess.run(["git", "-C", root, "ls-files", "-z"], capture_output=True, text=True, check=True).stdout
    return [f for f in out.split("\0") if f and os.path.exists(os.path.join(root, f))]


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def run_key(path):
    m = re.search(r"cross_mode_idea/run(\d+)(b?)", path)
    return (int(m.group(1)), m.group(2)) if m else (10 ** 6, "")


def header_line(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            head = fh.read(4000)
    except OSError:
        return None
    if path.endswith(".json"):
        try:
            j = json.loads(open(path, encoding="utf-8").read())
            if isinstance(j, dict):
                for k in ("about", "rule", "name"):
                    if isinstance(j.get(k), str):
                        return j[k]
        except Exception:
            return None
        return None
    text, started = "", False
    for line in head.splitlines():
        s = line.strip()
        if not started and (not s or s.startswith("#!") or s in ('"""', "'''")):
            continue
        if not s.startswith("#") and started and not path.endswith((".txt", ".md")):
            break
        s = s.lstrip("#").strip().strip('"').strip("'").strip()
        if not started and s.lower().startswith(("import ", "from ")):
            return None
        if not s:
            if started:
                break
            continue
        if not started:
            s = re.sub(r"^[\w.]+\s+[\u2014-]\s+", "", s)  # drop "name.py \u2014 "
        started = True
        text = (text + " " + s).strip()
        m = re.search(r"^(.*?[.!?])(\s|$)", text)
        if m and len(m.group(1)) >= 20:
            return m.group(1)
        if len(text) > 180:
            break
    if text:
        return text if len(text) <= 180 else text[:177].rsplit(" ", 1)[0] + " ..."
    return None


def describe(root, rel, by_hash):
    name = os.path.basename(rel)
    path = os.path.join(root, rel)
    h = sha(path)
    earlier = [p for p in by_hash.get(h, []) if p != rel and run_key(p) < run_key(rel)]
    if earlier and name.endswith((".py", ".json")):
        src = min(earlier, key=run_key).replace("cross_mode_idea/", "")
        return f"same as {src} (byte-identical copy)"
    for pat, txt in KINDS:
        if re.search(pat, name):
            return txt
    if name.endswith(CODE_EXT + (".json",)) or name.startswith("offline_") or name.endswith((".txt", ".md")):
        h1 = header_line(path)
        if h1:
            return h1
    return "TODO: describe"


def files_section(root, folder):
    files = git_files(root)
    by_hash = {}
    for f in files:
        if f.endswith((".py", ".json")):
            by_hash.setdefault(sha(os.path.join(root, f)), []).append(f)
    prefix = "" if folder in ("", ".") else folder.rstrip("/") + "/"
    direct, subdirs = [], set()
    for f in files:
        if not f.startswith(prefix):
            continue
        rest = f[len(prefix):]
        if "/" in rest:
            subdirs.add(rest.split("/", 1)[0])
        elif rest != "CLAUDE.md":
            direct.append(f)
    out = [f"- `{d}/`: TODO: one line (its own CLAUDE.md has the detail)" for d in sorted(subdirs)]
    out += [f"- `{os.path.basename(f)}`: {describe(root, f, by_hash)}" for f in sorted(direct)]
    return "\n".join(out)


def draft(root, folder):
    today = datetime.date.today().isoformat()
    title = folder.rstrip("/") or "repo root"
    return (f"# {title}\n\nLast updated: {today}\n\n## Purpose\nTODO: what this folder is for, in one or two lines.\n\n"
            f"## Status\nTODO: current state (result / pending / frozen).\n\n## Files\n{files_section(root, folder)}\n\n"
            f"## Rules\n- TODO: folder-specific rules (or delete this section).\n")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    folder = sys.argv[1]
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True, check=True).stdout.strip()
    folder = os.path.relpath(os.path.abspath(folder), root)
    folder = "" if folder == "." else folder
    if "--files" in sys.argv:
        print(files_section(root, folder))
        return 0
    text = draft(root, folder)
    if "--write" in sys.argv:
        target = os.path.join(root, folder, "CLAUDE.md")
        if os.path.exists(target):
            print(f"refusing to overwrite {target}")
            return 1
        open(target, "w", encoding="utf-8").write(text)
        print(f"wrote {target}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
