"""Tests of tools/check_cuts.py: made-up rows, and the cuts already counted by hand in runs 20d to 24."""
import functools, json, os, re, subprocess, sys, tempfile, unittest, zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = os.path.join(os.path.dirname(HERE), "cross_mode_idea")


@functools.lru_cache(None)  # the filed zips are large: read each once
def filed(path):
    return report(path, "--all")


def report(path, *args):
    r = subprocess.run([sys.executable, os.path.join(HERE, "check_cuts.py"), path, *args], capture_output=True, text=True)
    out = {}
    for line in r.stdout.splitlines():
        c = [x.strip() for x in line.split("|")]
        if len(c) == 8 and c[3].isdigit():
            out[(c[0].replace("LOOK ", ""), c[1], c[2])] = dict(look=c[0].startswith("LOOK"), how=c[4], cut=int(c[5]), none=int(c[6]), open=int(c[7]))
    return r.returncode, r.stdout, out


def made_up(rows):
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "x_results.zip")
        with zipfile.ZipFile(p, "w") as z:
            z.writestr("results/A.json", json.dumps(dict(arm="A", rows=rows)))
        return report(p, "--all")


class MadeUp(unittest.TestCase):
    def one(self, rows):
        return next(iter(made_up(rows)[2].values()))

    def test_short_finished_answers_are_fine(self):
        g = self.one([dict(id=i, mode="FAST", text="The answer is 30.", tokens=5) for i in range(20)])
        self.assertEqual((g["look"], g["cut"]), (False, 0))

    def test_cut_while_explaining(self):
        rows = [dict(id=i, mode="FAST", text="The answer is 30.", tokens=5) for i in range(10)]
        rows += [dict(id=i, mode="FAST", text="The answer is calculated using the conversion factor", tokens=16) for i in range(10)]
        g = self.one(rows)
        self.assertEqual((g["look"], g["how"], g["cut"], g["none"]), (True, "tokens", 10, 10))

    def test_cut_after_the_number_is_not_flagged(self):
        g = self.one([dict(id=i, mode="FAST", text="The answer is **180 MME**.\n\n- **Acetamin", tokens=16) for i in range(10)])
        self.assertEqual((g["look"], g["cut"], g["none"]), (False, 10, 0))

    def test_open_thinking_counts(self):
        g = self.one([dict(id=i, mode="THINK", closed=i > 4, text="The answer is 3.", tokens=90) for i in range(10)])
        self.assertEqual((g["look"], g["open"], g["cut"]), (True, 5, 0))

    def test_stored_flag_is_not_trusted_alone(self):
        rows = [dict(id=i, mode="THINK", closed=True, cut=False, tokens=100 + i, text="So the answer is 3.") for i in range(10)]
        rows.append(dict(id=99, mode="THINK", closed=True, cut=False, tokens=2096, text="Step 1: multiply 3 by 25 and"))
        self.assertEqual(self.one(rows)["cut"], 1)

    def test_ended_field_decides(self):
        rows = [dict(id=i, mode="FREE", ended=i > 2, tokens=512 if i < 5 else 40, text="Then we multiply 3 by") for i in range(10)]
        g = self.one(rows)
        self.assertEqual((g["look"], g["how"], g["cut"], g["none"]), (True, "ended", 3, 3))

    def test_no_text_stored(self):
        code, out, _ = made_up([dict(id=1, fast=30.0)])
        self.assertEqual(code, 1)
        self.assertIn("cannot be checked", out)


class KnownRuns(unittest.TestCase):
    def zip(self, rel):
        p = os.path.join(RUNS, rel)
        if not os.path.exists(p):
            self.skipTest(f"{rel} not here")
        return filed(p)[2]

    def test_run23_teacher(self):  # offline_answer_cut_23.txt: 19 of 144 at 1,024 tokens
        g = self.zip("run23/run23v2_results.zip")[("results/UTS.json", "THINK", "confirm")]
        self.assertTrue(g["look"])
        self.assertAlmostEqual(g["none"], 19, delta=1)

    def test_run22b_sheet_in_prompt(self):  # offline_sheet_prompt_cut.txt: 45 of 96
        g = self.zip("run22b/run22b_results.zip")[("results/UFS.json", "FAST", "notes")]
        self.assertTrue(g["look"])
        self.assertAlmostEqual(g["none"], 45, delta=2)

    def test_run24_teacher(self):  # offline_answer_cut_23.txt: 3 of 96, not marked as cut in the stored rows
        self.assertEqual(self.zip("run24/run24_results.zip")[("results/UTSL_notes.json", "THINK", "-")]["none"], 3)

    def test_repaired_model_is_not_flagged(self):
        g = self.zip("run23/run23v2_results.zip")
        self.assertFalse(any(v["look"] for k, v in g.items() if re.match(r"results/NTOOL", k[0])))


if __name__ == "__main__":
    unittest.main()
