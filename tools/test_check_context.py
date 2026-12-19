"""Tests of tools/check_context.py on throw-away git repos (python3 -m unittest tools/test_check_context.py -v)."""
import os, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
CHECK = os.path.join(HERE, "check_context.py")


def ctx(title, files, extra=""):
    lines = "\n".join(f"- `{f}`: x" for f in files)
    return f"# {title}\n\nLast updated: 2026-12-19\n\n## Purpose\nx\n\n## Files\n{lines}\n{extra}"


class Repo:
    alive = []

    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        Repo.alive.append(self.tmp)  # cleaned at exit
        self.root = self.tmp.name
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.email", "t@example.com")
        self.git("config", "user.name", "t")

    def git(self, *a, env=None):
        return subprocess.run(["git", "-C", self.root, *a], check=True, capture_output=True, text=True, env=env).stdout

    def write(self, rel, text):
        p = os.path.join(self.root, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as fh:
            fh.write(text)

    def commit(self, msg="c"):
        self.git("add", "-A")
        self.git("commit", "-q", "--no-verify", "-m", msg)

    def check(self, *args, env=None):
        e = dict(os.environ)
        e.pop("CONTEXT_SKIP", None)
        e.update(env or {})
        r = subprocess.run([sys.executable, CHECK, "--root", self.root, *args], capture_output=True, text=True, env=e)
        return r.returncode, r.stdout


def good_repo():
    r = Repo()
    r.write("CLAUDE.md", ctx("root", ["a/", "README.md"]))
    r.write("README.md", "hi")
    r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"]))
    r.write("a/x.py", "# x\n")
    r.write("a/b/CLAUDE.md", ctx("a/b", ["y.txt"]))
    r.write("a/b/y.txt", "y")
    r.commit()
    return r


class StaticRules(unittest.TestCase):
    def test_good_repo_passes(self):
        code, out = good_repo().check()
        self.assertEqual(code, 0, out)
        self.assertIn("OK (3 folders", out)

    def test_R1_missing_context(self):
        r = good_repo()
        r.write("c/z.py", "z")
        r.write("CLAUDE.md", ctx("root", ["a/", "c/", "README.md"]))
        r.commit()
        code, out = r.check()
        self.assertEqual(code, 1)
        self.assertIn("R1 c: no CLAUDE.md", out)

    def test_R2_format(self):
        r = good_repo()
        r.write("a/b/CLAUDE.md", "no title\n## Files\n- `y.txt`\n")
        r.commit()
        code, out = r.check()
        self.assertIn("R2 a/b/CLAUDE.md: first line", out)
        self.assertIn("missing 'Last updated", out)
        self.assertIn("missing section '## Purpose'", out)

    def test_R2_future_date(self):
        r = good_repo()
        r.write("a/b/CLAUDE.md", ctx("a/b", ["y.txt"]).replace("2026-12-19", "2999-01-01"))
        r.commit()
        self.assertIn("is in the future", r.check()[1])

    def test_R3_size(self):
        r = good_repo()
        r.write("a/b/CLAUDE.md", ctx("a/b", ["y.txt"], "\n" * 100))
        r.commit()
        self.assertIn("R3 a/b/CLAUDE.md", r.check()[1])

    def test_R4_unlisted_file_and_folder(self):
        r = good_repo()
        r.write("a/new.py", "n")
        r.write("a/sub/CLAUDE.md", ctx("a/sub", ["q.txt"]))
        r.write("a/sub/q.txt", "q")
        r.commit()
        out = r.check()[1]
        self.assertIn("R4 a/CLAUDE.md: file `new.py` is not listed", out)
        self.assertIn("R4 a/CLAUDE.md: folder `sub/` is not listed", out)

    def test_R5_stale_entry(self):
        r = good_repo()
        r.git("rm", "-q", "a/x.py")
        r.commit()
        code, out = r.check()
        self.assertEqual(code, 1)
        self.assertIn("R5 a/CLAUDE.md: lists file `x.py` that is not there", out)

    def test_owned_folders_need_no_context(self):
        r = good_repo()
        r.write(".claude/agents/tester.md", "---\nname: tester\n---\n")
        r.write(".github/workflows/ci.yml", "on: push\n")
        r.write("CLAUDE.md", ctx("root", ["a/", "README.md", ".claude/", ".github/"]))
        r.commit()
        code, out = r.check()
        self.assertEqual(code, 0, out)


class ChangeRule(unittest.TestCase):
    def test_R6_staged_change_without_context_update_blocked(self):
        r = good_repo()
        r.write("a/x.py", "# changed\n")
        r.git("add", "-A")
        code, out = r.check("--staged")
        self.assertEqual(code, 1)
        self.assertIn("R6 a/CLAUDE.md: not updated (or whitespace only), but these changed: a/x.py", out)

    def test_R6_staged_change_with_context_update_passes(self):
        r = good_repo()
        r.write("a/x.py", "# changed\n")
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"], "\n## Status\nx.py changed\n"))
        r.git("add", "-A")
        code, out = r.check("--staged")
        self.assertEqual(code, 0, out)

    def test_R6_env_skip(self):
        r = good_repo()
        r.write("a/x.py", "# typo\n")
        r.git("add", "-A")
        self.assertEqual(r.check("--staged", env={"CONTEXT_SKIP": "a"})[0], 0)

    def test_R6_new_file_staged_must_be_listed(self):
        r = good_repo()
        r.write("a/b/new.txt", "n")
        r.git("add", "-A")
        out = r.check("--staged")[1]
        self.assertIn("R4 a/b/CLAUDE.md: file `new.txt` is not listed", out)
        self.assertIn("R6 a/b/CLAUDE.md: not updated", out)

    def test_R6_owned_folder_maps_to_owner(self):
        r = good_repo()
        r.write("workflow/CLAUDE.md", ctx("workflow", ["W.md"]))
        r.write("workflow/W.md", "w")
        r.write("CLAUDE.md", ctx("root", ["a/", "README.md", "workflow/", ".claude/"]))
        r.write(".claude/agents/tester.md", "v1")
        r.commit()
        r.write(".claude/agents/tester.md", "v2")
        r.git("add", "-A")
        self.assertIn("R6 workflow/CLAUDE.md: not updated", r.check("--staged")[1])

    def test_R6_diff_mode_with_commit_trailer(self):
        r = good_repo()
        r.git("checkout", "-q", "-b", "feature")
        r.write("a/b/y.txt", "y2")
        r.commit("touch y")
        code, out = r.check("--diff", "main")
        self.assertEqual(code, 1)
        self.assertIn("R6 a/b/CLAUDE.md", out)
        r.write("a/x.py", "# x\n# more\n")
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"], "\nchanged\n"))
        r.commit("fix\n\nContext-Skip: a/b")  # no reason: ignored
        self.assertEqual(r.check("--diff", "main")[0], 1)
        r.write("a/x.py", "# x\n# more\n# again\n")
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"], "\nchanged again\n"))
        r.commit("fix\n\nContext-Skip: a/b regenerated file, no content change")
        code, out = r.check("--diff", "main")
        self.assertEqual(code, 0, out)


class PreCommitHook(unittest.TestCase):
    def test_hook_blocks_then_allows(self):
        r = good_repo()
        hooks = os.path.join(HERE, "githooks")
        os.makedirs(os.path.join(r.root, "tools"), exist_ok=True)
        # the hook calls tools/check_context.py inside the repo it runs in
        subprocess.run(["cp", CHECK, os.path.join(r.root, "tools", "check_context.py")], check=True)
        r.write("tools/CLAUDE.md", ctx("tools", ["check_context.py"]))
        r.write("CLAUDE.md", ctx("root", ["a/", "README.md", "tools/"]))
        r.commit()
        r.git("config", "core.hooksPath", hooks)
        r.write("a/x.py", "# changed\n")
        r.git("add", "-A")
        p = subprocess.run(["git", "-C", r.root, "commit", "-q", "-m", "no context"], capture_output=True, text=True)
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("commit blocked", p.stdout + p.stderr)
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"], "\nx.py changed\n"))
        r.git("add", "-A")
        p = subprocess.run(["git", "-C", r.root, "commit", "-q", "-m", "with context"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)


class NewRules(unittest.TestCase):
    def test_staged_reads_index_not_working_tree(self):
        # critic F1: a file listed only in the unstaged CLAUDE.md must not pass the staged check
        r = good_repo()
        r.write("a/new.py", "n")
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"], "\n## Status\nchanged\n"))
        r.git("add", "a/CLAUDE.md", "a/new.py")
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/", "new.py"], "\n## Status\nchanged\n"))  # not staged
        code, out = r.check("--staged")
        self.assertEqual(code, 1)
        self.assertIn("R4 a/CLAUDE.md: file `new.py` is not listed", out)

    def test_R6_whitespace_only_change_does_not_count(self):
        r = good_repo()
        r.write("a/x.py", "# changed\n")
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"]) + "\n\n   \n")
        r.git("add", "-A")
        self.assertIn("R6 a/CLAUDE.md: not updated (or whitespace only)", r.check("--staged")[1])

    def test_R6_task_folder_files_exempt(self):
        r = good_repo()
        r.write("workflow/CLAUDE.md", ctx("workflow", ["tasks/"]))
        r.write("workflow/tasks/CLAUDE.md", ctx("workflow/tasks", ["t1/"]))
        r.write("workflow/tasks/t1/brief.md", "b")
        r.write("CLAUDE.md", ctx("root", ["a/", "README.md", "workflow/"]))
        r.commit()
        r.write("workflow/tasks/t1/tester-1.md", "report")
        r.git("add", "-A")
        code, out = r.check("--staged")
        self.assertEqual(code, 0, out)

    def protected_repo(self, value="read-only"):
        r = good_repo()
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"]).replace("Last updated: 2026-12-19\n", f"Last updated: 2026-12-19\nProtect: {value}\n"))
        r.commit()
        return r

    def test_R7_edit_in_protected_subfolder_blocked(self):
        r = self.protected_repo()
        r.write("a/b/y.txt", "edited")
        r.write("a/b/CLAUDE.md", ctx("a/b", ["y.txt"], "\nedited y\n"))
        r.git("add", "-A")
        code, out = r.check("--staged")
        self.assertEqual(code, 1)
        self.assertIn("R7 a/b/y.txt: changed, but a/CLAUDE.md says 'Protect: read-only'", out)

    def test_R7_delete_blocked_new_file_allowed(self):
        r = self.protected_repo("frozen")
        r.git("rm", "-q", "a/x.py")
        r.write("a/offline_new.txt", "post hoc")
        r.write("a/CLAUDE.md", ctx("a", ["offline_new.txt", "b/"]).replace("Last updated: 2026-12-19\n", "Last updated: 2026-12-19\nProtect: frozen\n"))
        r.git("add", "-A")
        out = r.check("--staged")[1]
        self.assertIn("R7 a/x.py: deleted", out)
        self.assertNotIn("offline_new.txt: changed", out)

    def test_R7_new_file_only_passes(self):
        r = self.protected_repo()
        r.write("a/offline_new.txt", "post hoc")
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/", "offline_new.txt"]).replace("Last updated: 2026-12-19\n", "Last updated: 2026-12-19\nProtect: read-only\n"))
        r.git("add", "-A")
        code, out = r.check("--staged")
        self.assertEqual(code, 0, out)

    def test_R7_removing_protect_line_does_not_lift_it(self):
        r = self.protected_repo()
        r.write("a/x.py", "# edited\n")
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"], "\nno longer protected\n"))
        r.git("add", "-A")
        self.assertIn("R7 a/x.py: changed", r.check("--staged")[1])

    def test_R7_allow_edit(self):
        r = self.protected_repo()
        r.write("a/x.py", "# edited\n")
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"], "\nx fixed\n").replace("Last updated: 2026-12-19\n", "Last updated: 2026-12-19\nProtect: read-only\n"))
        r.git("add", "-A")
        self.assertEqual(r.check("--staged", env={"ALLOW_EDIT": "a"})[0], 0)
        r.commit("fix\n\nContext-Allow-Edit: a Fahan approved the fix")
        r.git("branch", "-f", "base", "HEAD~1")
        self.assertEqual(r.check("--diff", "base")[0], 0)

    def test_R2_bad_protect_value(self):
        r = good_repo()
        r.write("a/CLAUDE.md", ctx("a", ["x.py", "b/"]).replace("Last updated: 2026-12-19\n", "Last updated: 2026-12-19\nProtect: maybe\n"))
        r.commit()
        self.assertIn("'Protect: maybe' must be one of", r.check()[1])

    def test_protected_query_and_edit_guard(self):
        r = self.protected_repo()
        code, out = r.check("--protected", os.path.join(r.root, "a/b/y.txt"))
        self.assertEqual(code, 1)
        self.assertIn("protected folder", out)
        self.assertEqual(r.check("--protected", os.path.join(r.root, "a/new_file.txt"))[0], 0)  # new file: allowed
        self.assertEqual(r.check("--protected", os.path.join(r.root, "a/CLAUDE.md"))[0], 0)
        # the PreToolUse hook script, run from a copy of tools/ inside the throw-away repo
        os.makedirs(os.path.join(r.root, "tools"), exist_ok=True)
        for f in ("check_context.py", "guard_protected.py"):
            subprocess.run(["cp", os.path.join(HERE, f), os.path.join(r.root, "tools", f)], check=True)
        guard = os.path.join(r.root, "tools", "guard_protected.py")
        def hook(payload):
            return subprocess.run([sys.executable, guard], input=payload, capture_output=True, text=True)
        p = hook('{"tool_name": "Edit", "cwd": "%s", "tool_input": {"file_path": "a/x.py"}}' % r.root)
        self.assertEqual(p.returncode, 2)
        self.assertIn("Blocked by tools/guard_protected.py", p.stderr)
        p = hook('{"tool_name": "Write", "tool_input": {"file_path": "%s/a/offline_q.txt"}}' % r.root)
        self.assertEqual(p.returncode, 0)
        self.assertEqual(hook("not json").returncode, 0)


def tearDownModule():
    for t in Repo.alive:
        t.cleanup()


if __name__ == "__main__":
    unittest.main()
