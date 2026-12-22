"""Tests of tools/check_context.py on throw-away git repos (python3 -m unittest tools/test_check_context.py -v)."""
import os, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "check_context.py")
R = "cross_mode_idea"


def ctx(title, files=(), protect=None, extra=""):
    p = f"Protect: {protect}\n" if protect else ""
    lines = "\n".join(f"- `{f}`: x" for f in files)
    return f"# {title}\n\n{p}\n## Purpose\nx\n\n## Files\n{lines}\n{extra}"


class Case(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")
        self.write("CLAUDE.md", ctx("root", ["README.md", f"{R}/"]))
        self.write("README.md", "hi")
        self.write("workflow/CLAUDE.md", ctx("workflow"))
        self.write("workflow/CARRY_FORWARD.md", "| id | x |\n|---|---|\n| C1 | keep |\n| C2 | read |\n")
        self.write(f"{R}/CLAUDE.md", ctx("research", ["run19/", "run27/"]))
        self.write(f"{R}/run19/CLAUDE.md", ctx("run19", ["DESIGN19.md"], "read-only"))
        self.write(f"{R}/run19/DESIGN19.md", "rules")
        self.write(f"{R}/run19/source/a.py", "a = 1\n")
        self.write(f"{R}/run27/CLAUDE.md", ctx("run27"))
        self.write(f"{R}/run27/source/b.py", "b = 1\n")
        self.commit()

    def git(self, *a):
        return subprocess.run(["git", "-C", self.root, *a], check=True, capture_output=True, text=True).stdout

    def write(self, rel, text):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)

    def commit(self, msg="c"):
        self.git("add", "-A")
        self.git("commit", "-q", "--no-verify", "-m", msg)

    def check(self, *args, **env):
        e = {k: v for k, v in os.environ.items() if k not in ("CONTEXT_SKIP", "ALLOW_EDIT")}
        r = subprocess.run([sys.executable, CHECK, "--root", self.root, *args], capture_output=True, text=True, env={**e, **env})
        return r.returncode, r.stdout

    def staged(self, **env):
        self.git("add", "-A")
        return self.check("--staged", **env)

    def ok(self, result):
        self.assertEqual(result[0], 0, result[1])

    def bad(self, result, text):
        self.assertEqual(result[0], 1, result[1])
        self.assertIn(text, result[1])


class WholeRepo(Case):
    def test_good_repo(self):
        self.ok(self.check())

    def test_map_missing_and_malformed(self):
        self.write(f"{R}/run28/source/x.py", "x")
        self.write("workflow/CLAUDE.md", "no title")
        self.commit()
        self.bad(self.check(), f"map: {R}/run28 has no CLAUDE.md")
        self.bad(self.check(), "map: workflow/CLAUDE.md needs")

    def test_deeper_and_dot_folders_need_no_map(self):
        self.write(".claude/agents/critic.md", "x")
        self.write(f"{R}/run27/source/deep/x.py", "x")
        self.commit()
        self.ok(self.check())

    def test_size(self):
        self.write("workflow/CLAUDE.md", ctx("workflow", extra="x\n" * 100))
        self.bad(self.check(), "size: workflow/CLAUDE.md")

    def test_stale_entry_but_unlisted_files_are_fine(self):
        self.write(f"{R}/run27/unlisted.txt", "x")
        self.commit()
        self.ok(self.check())
        self.write(f"{R}/run27/CLAUDE.md", ctx("run27", ["gone.txt", "gone/"]))
        self.bad(self.check(), "lists `gone.txt`")
        self.bad(self.check(), "lists `gone/`")

    def test_run_missing_from_index(self):
        self.write(f"{R}/run28/CLAUDE.md", ctx("run28"))
        self.commit()
        self.bad(self.check(), "index: `run28/`")

    def test_results_need_recheck_and_protect(self):
        self.write(f"{R}/run27/run27_pilot_results.zip", "z")
        self.write(f"{R}/run19/xmode19_results.zip", "z")  # before run 25: not asked
        self.commit()
        self.ok(self.check())
        self.write(f"{R}/run27/run27v2_results.zip", "z")
        self.commit()
        self.bad(self.check(), "no recheck*.txt")
        self.bad(self.check(), "no 'Protect: read-only' line")
        self.write(f"{R}/run27/recheck_from_raw_files.txt", "same")
        self.write(f"{R}/run27/CLAUDE.md", ctx("run27", protect="read-only"))
        self.commit()
        self.ok(self.check())

    def test_bad_protect_value(self):
        self.write(f"{R}/run27/CLAUDE.md", ctx("run27", protect="maybe"))
        self.bad(self.check(), "'Protect: maybe'")


class Protected(Case):
    def test_edit_delete_move_refused_new_file_welcome(self):
        self.write(f"{R}/run19/offline_new.txt", "post hoc")
        self.write(f"{R}/run19/CLAUDE.md", ctx("run19", protect="read-only", extra="see offline_new.txt"))
        self.ok(self.staged())
        self.commit()
        self.write(f"{R}/run19/source/a.py", "a = 2\n")
        self.bad(self.staged(), f"{R}/run19/source/a.py was changed")
        self.git("checkout", "-q", "HEAD", "--", ".")
        self.git("rm", "-q", f"{R}/run19/DESIGN19.md")
        self.bad(self.staged(), "DESIGN19.md was deleted")
        self.git("reset", "-q", "--hard")
        self.git("mv", f"{R}/run19/DESIGN19.md", f"{R}/run27/OLD19.md")
        self.bad(self.staged(), f"{R}/run19/DESIGN19.md was moved")

    def test_deleting_the_line_does_not_lift_it(self):
        self.write(f"{R}/run19/CLAUDE.md", ctx("run19"))
        self.write(f"{R}/run19/source/a.py", "a = 2\n")
        self.bad(self.staged(), "a.py was changed")

    def test_approved_edit(self):
        self.write(f"{R}/run19/source/a.py", "a = 2\n")
        self.ok(self.staged(ALLOW_EDIT=f"{R}/run19"))
        self.commit(f"fix\n\nContext-Allow-Edit: {R}/run19")  # no reason: not accepted
        self.bad(self.check("--diff", "HEAD~1"), "a.py was changed")
        self.git("commit", "-q", "--amend", "--no-verify", "-m", f"fix\n\nContext-Allow-Edit: {R}/run19 owner approved")
        self.ok(self.check("--diff", "HEAD~1"))

    def test_query_and_edit_guard(self):
        self.bad(self.check("--protected", os.path.join(self.root, R, "run19/source/a.py")), "is protected")
        for free in ("run19/new.txt", "run19/CLAUDE.md", "run27/source/b.py"):
            self.ok(self.check("--protected", os.path.join(self.root, R, free)))
        os.makedirs(os.path.join(self.root, "tools"))
        for f in ("check_context.py", "guard_protected.py"):
            shutil.copy(os.path.join(HERE, f), os.path.join(self.root, "tools", f))
        guard = os.path.join(self.root, "tools", "guard_protected.py")
        hook = lambda payload: subprocess.run([sys.executable, guard], input=payload, capture_output=True, text=True)
        p = hook('{"tool_name": "Edit", "cwd": "%s", "tool_input": {"file_path": "%s/run19/source/a.py"}}' % (self.root, R))
        self.assertEqual(p.returncode, 2)
        self.assertIn("Blocked by tools/guard_protected.py", p.stderr)
        self.assertEqual(hook('{"tool_input": {"file_path": "%s/%s/run19/new.txt"}}' % (self.root, R)).returncode, 0)
        self.assertEqual(hook("not json").returncode, 0)


class Changes(Case):
    def test_status_follows_results(self):
        self.write(f"{R}/run19/offline_x.txt", "post hoc")
        self.bad(self.staged(), f"status: {R}/run19 got offline_x.txt")
        self.ok(self.staged(CONTEXT_SKIP=f"{R}/run19"))
        self.write(f"{R}/run19/CLAUDE.md", ctx("run19", protect="read-only", extra="offline_x.txt: a limit"))
        self.ok(self.staged())

    def test_code_and_docs_need_no_note(self):
        self.write(f"{R}/run27/source/b.py", "b = 2\n")
        self.write("README.md", "hello")
        self.ok(self.staged())

    def test_design_answers_every_lesson(self):
        self.write(f"{R}/run27/CLAUDE.md", ctx("run27", extra="design written"))
        self.write(f"{R}/run27/DESIGN27.md", "| C1 | in |\n")
        self.bad(self.staged(), "does not mention C2")
        self.write(f"{R}/run27/DESIGN27_v2.md", "| C2 | left out because no training |\n")  # the designs count together
        self.ok(self.staged())
        self.commit()
        self.write("workflow/CARRY_FORWARD.md", "| C1 | a |\n| C2 | b |\n| C3 | new |\n")  # a later lesson does not reopen it
        self.ok(self.staged())

    def test_C1_is_not_found_inside_C10(self):
        self.write(f"{R}/run27/CLAUDE.md", ctx("run27", extra="design written"))
        self.write(f"{R}/run27/DESIGN27.md", "C10 in, C2 in")
        self.bad(self.staged(), "does not mention C1 of")

    def test_staged_reads_the_index(self):
        self.write(f"{R}/run27/CLAUDE.md", ctx("run27", ["gone.txt"]))
        self.git("add", "-A")
        self.write(f"{R}/run27/CLAUDE.md", ctx("run27"))  # fixed, but not staged
        self.bad(self.check("--staged"), "lists `gone.txt`")

    def test_hook_blocks_then_allows(self):
        os.makedirs(os.path.join(self.root, "tools"))
        shutil.copy(CHECK, os.path.join(self.root, "tools", "check_context.py"))
        self.write("tools/CLAUDE.md", ctx("tools"))
        self.commit()
        self.git("config", "core.hooksPath", os.path.join(HERE, "githooks"))
        self.write(f"{R}/run19/source/a.py", "a = 2\n")
        self.git("add", "-A")
        go = lambda: subprocess.run(["git", "-C", self.root, "commit", "-q", "-m", "x"], capture_output=True, text=True)
        p = go()
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("commit blocked", p.stdout + p.stderr)
        self.git("reset", "-q", "--hard")
        self.write("README.md", "fine")
        self.git("add", "-A")
        self.assertEqual(go().returncode, 0)


if __name__ == "__main__":
    unittest.main()
