#!/usr/bin/env python3
"""guard_protected.py - Claude Code PreToolUse hook for Edit / Write / NotebookEdit (see .claude/settings.json).

Reads the hook's JSON from stdin; if the tool would change an EXISTING file in a folder marked "Protect: read-only" or
"Protect: frozen" (done or frozen runs), it exits 2 so Claude Code blocks the call and shows the reason to Claude.
New files are allowed (e.g. a new offline_*.txt in a done run, or results arriving for a frozen run).
Any input it cannot read: exit 0 (no decision); the git hook and CI still enforce rule R7.
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    try:
        data = json.load(sys.stdin)
    except Exception:
        return 0
    ti = data.get("tool_input") or {}
    path = ti.get("file_path") or ti.get("notebook_path")
    if not path:
        return 0
    cwd = data.get("cwd") or os.getcwd()
    path = path if os.path.isabs(path) else os.path.join(cwd, path)
    root = os.path.dirname(HERE)
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_context.py"), "--root", root, "--protected", path],
                       capture_output=True, text=True)
    if r.returncode == 1:
        sys.stderr.write("Blocked by tools/guard_protected.py: " + r.stdout)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
