# make_record.py — build the project record PDFs and (optionally) the single bundle zip.
#   python make_record.py            -> record/00_project_record.pdf, record/runN_design_and_report.pdf, record/analyses_between_runs.pdf, record/prior_work_review.pdf
#   python make_record.py --only=20,20b -> the record and prior-work PDFs plus only these per-run PDFs
#   python make_record.py --zip      -> also ATML_project/CODI_cross_mode_bundle.zip (PDFs + every run's results zip, design and notebook)
# Needs: pip install weasyprint markdown
import os, sys, glob, html, zipfile, datetime
import markdown, weasyprint

HERE = os.path.dirname(os.path.abspath(__file__))
REC = os.path.dirname(HERE)                       # .../cross_mode_idea/record
ROOT = os.path.dirname(REC)                       # .../cross_mode_idea
TODAY = datetime.date.today().isoformat()

CSS = """
@page { size: A4; margin: 17mm 16mm 17mm 16mm; @bottom-center { content: counter(page); font: 8pt Inter, sans-serif; color: #777; } }
@page wide { size: A4 landscape; margin: 10mm; @bottom-center { content: counter(page); font: 7pt Inter, sans-serif; color: #777; } }
body { font: 9.6pt/1.42 Inter, "Noto Sans", "DejaVu Sans", sans-serif; color: #1c1c1c; }
h1 { font-size: 19pt; line-height: 1.2; margin: 0 0 4pt; }
h2 { font-size: 13.5pt; margin: 20pt 0 5pt; padding-top: 7pt; border-top: 1.2pt solid #1f4e79; color: #1f4e79; break-after: avoid; }
h3 { font-size: 10.6pt; margin: 12pt 0 4pt; break-after: avoid; }
p { margin: 0 0 6pt; } ul { margin: 0 0 6pt 15pt; padding: 0; } li { margin-bottom: 2pt; }
.sub, .meta, .note { color: #555; font-size: 8.4pt; } .meta { margin-bottom: 6pt; } .note { margin-top: -3pt; }
.box { background: #eef3f8; border-left: 3pt solid #1f4e79; padding: 7pt 9pt; margin: 8pt 0 4pt; break-inside: avoid; }
table { border-collapse: collapse; width: 100%; margin: 4pt 0 8pt; font-size: 8.3pt; line-height: 1.3; }
th, td { border: 0.5pt solid #b9c2cc; padding: 3pt 4.5pt; vertical-align: top; text-align: left; }
th { background: #dfe8f1; } tr { break-inside: avoid; }
code { font: 8.2pt "DejaVu Sans Mono", monospace; background: #f1f1f1; padding: 0 1.5pt; }
pre { font: 8pt/1.35 "DejaVu Sans Mono", monospace; background: #f6f6f6; padding: 6pt; white-space: pre-wrap; }
.wide { page: wide; }
.wide pre { font: 5.4pt/1.32 "DejaVu Sans Mono", monospace; white-space: pre-wrap; word-break: break-all; background: none; padding: 0; }
svg text { font-family: Inter, "Noto Sans", sans-serif; }
"""


def chart():
    """how much of the planted habit is left in the hidden mode after each fix"""
    panels = [("GPT-2 (run 4, four seeds)", [("Faulty model, no fix (placebo)", 57.4, "#8a8a8a"), ("Fix the written mode only (WC)", 40.4, "#c0504d"),
                                             ("Fix the hidden mode, calculator labels (SC)", 1.8, "#1f4e79"), ("Fix with the answer key (SG)", 0.2, "#7a9cc0"),
                                             ("Never faulty (control)", 0.1, "#b5b5b5")]),
              ("LLaMA-3.2-1B (runs 5 and 6, three seeds)", [("Faulty model, no fix (placebo)", 63.7, "#8a8a8a"), ("Fix the written mode only (WC)", 59.3, "#c0504d"),
                                                             ("Fix the hidden mode, run 5's labels (SC)", 33.3, "#6f93b8"),
                                                             ("Fix the hidden mode, calculator finishes (SCx)", 3.2, "#1f4e79"), ("Fix with the answer key (SG)", 0.0, "#7a9cc0"),
                                                             ("Never faulty (control)", 0.6, "#b5b5b5")]),
              ("LLaMA-3.2-1B, confirmation on new seeds with the method frozen (run 7, three seeds)",
               [("Faulty model, no fix (placebo)", 64.9, "#8a8a8a"), ("Fix the written mode only (WC)", 62.6, "#c0504d"),
                ("Fix the hidden mode, calculator finishes (SCx)", 2.5, "#1f4e79"), ("Never faulty (control)", 0.3, "#b5b5b5")]),
              ("LLaMA-3.2-1B, a second planted rule: x% read as x/1000 (run 7, three seeds)",
               [("Faulty model, no fix (placebo)", 62.3, "#8a8a8a"), ("Fix the written mode only (WC)", 53.6, "#c0504d"),
                ("Fix the hidden mode, calculator finishes (SCx)", 0.6, "#1f4e79"), ("Never faulty (control)", 0.1, "#b5b5b5")]),
              ("LLaMA-3.2-1B, a fault of a different kind: subtraction done as addition (run 8, three seeds)",
               [("Faulty model, no fix (placebo)", 60.9, "#8a8a8a"), ("Fix the written mode only (WC)", 59.5, "#c0504d"),
                ("Fix the hidden mode, calculator finishes (SCx)", 27.1, "#1f4e79"), ("Never faulty (control)", 0.6, "#b5b5b5")])]
    W, x0, bw, rh = 660, 262, 330, 17
    out, y = [], 0
    for title, rows in panels:
        out.append(f'<text x="0" y="{y + 12}" font-size="10" font-weight="600">{html.escape(title)}</text>'); y += 20
        for name, v, col in rows:
            w = max(1.5, bw * v / 70)
            out.append(f'<text x="{x0 - 6}" y="{y + 11.5}" font-size="8.6" text-anchor="end">{html.escape(name)}</text>'
                       f'<rect x="{x0}" y="{y + 2}" width="{w:.1f}" height="{rh - 5}" fill="{col}"/>'
                       f'<text x="{x0 + w + 5:.1f}" y="{y + 11.5}" font-size="8.6">{v:.1f}%</text>')
            y += rh
        y += 8
    return (f'<h3>How much of the planted habit is left in the hidden mode</h3>'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{y}" viewBox="0 0 {W} {y}">{"".join(out)}</svg>'
            f'<p class="note">Share of probe problems where the hidden mode still gives the planted wrong answer. Lower is better.</p>')


def pdf(body, path, title):
    doc = f"<!doctype html><html><head><meta charset='utf-8'><title>{html.escape(title)}</title><style>{CSS}</style></head><body>{body}</body></html>"
    weasyprint.HTML(string=doc, base_url=ROOT).write_pdf(path)
    print("wrote", os.path.relpath(path, ROOT), round(os.path.getsize(path) / 1e3), "KB")


def read(p):
    return open(p, encoding="utf-8", errors="replace").read()


def zip_text(zp, name):
    with zipfile.ZipFile(zp) as z:
        return z.read(name).decode("utf-8", "replace") if name in z.namelist() else None


def verbatim(title, text):
    return f'<div class="wide"><h3>{html.escape(title)}</h3><pre>{html.escape(text)}</pre></div>'


RUNS = {
    1: dict(title="Run 1: does a rule planted in one mode show up in the other?", when="2026-11-06, CODI-GPT2, seeds 0-2", design="DESIGN.md", zip="xmode_results.zip", report="report_x.txt"),
    2: dict(title="Run 2: confirmation, what drives transfer, a first look inside", when="2026-11-06, CODI-GPT2, seeds 10-12", design="DESIGN2.md", zip="xmode2_results.zip", report="report_x2.txt"),
    3: dict(title="Run 3: where is the rule computed?", when="2026-11-07, CODI-GPT2, seeds 20-23", design="DESIGN3.md", zip="xmode3_results.zip", report="report_x3.txt"),
    4: dict(title="Run 4: can the habit be removed without an answer key?", when="2026-11-10, CODI-GPT2, seeds 20-23", design="DESIGN4.md", zip="xmode4_results.zip", report="report_x4.txt",
            extra=["recheck_from_raw_files.txt"]),
    5: dict(title="Run 5: does it hold on a bigger model?", when="2026-11-11, CODI LLaMA-3.2-1B, seeds 30-32", design="DESIGN5.md", zip="xmode5_results.zip", report="report_x5.txt",
            extra=["recheck_and_label_quality.txt"]),
    6: dict(title="Run 6: a better label-free fix on the bigger model", when="2026-11-12, CODI LLaMA-3.2-1B, seeds 30-32", design="DESIGN6.md", zip="xmode6_results.zip", report="report_x6.txt",
            extra=["recheck_from_raw_files.txt"]),
    7: dict(title="Run 7: the confirmation run", when="2026-11-13, CODI LLaMA-3.2-1B, seeds 40-42", design="DESIGN7.md", zip="xmode7_results.zip", report="report_x7.txt", extra=["recheck_from_raw_files.txt"]),
    8: dict(title="Run 8: a fault of a different kind, and check against confidence", when="2026-11-14, CODI LLaMA-3.2-1B, seeds 50-52", design="DESIGN8.md", zip="xmode8_results.zip", report="report_x8.txt",
            extra=["recheck_from_raw_files.txt", "offline_where_repair_works.txt"]),
    9: dict(title="Run 9: repair on errors nobody planted", when="CODI LLaMA-3.2-1B (untouched), seeds 60-62", design="DESIGN9.md", zip="xmode9_results.zip", report="report_x9.txt",
            extra=["recheck_from_raw_files.txt"]),
    10: dict(title="Run 10: a mainstream hybrid thinking model (Qwen3-1.7B)", when="2026-11-29, Qwen3-1.7B, seeds 70-72", design="DESIGN10.md", zip="xmode10_results.zip", report="report_x10.txt",
             extra=["recheck_from_raw_files.txt"]),
    "10b": dict(title="Run 10b: the same questions with the thinking mode kept intact (Qwen3-1.7B)", when="2026-11-29/30 and 2026-12-05 (completion), Qwen3-1.7B, seeds 70-72, 39 of 39 jobs", design="DESIGN10b.md", zip="xmode10b_results.zip", report="report_x10b.txt",
             extra=["recheck_from_raw_files.txt", "offline_check_false_alarms.txt", "offline_fix_labels_by_seed.txt", "README_completion.txt"]),
    11: dict(title="Run 11: the fast-mode fix with checker-filtered labels (Qwen3-1.7B)", when="2026-12-05, Qwen3-1.7B, seeds 70-72, run 10b's models and labels, 18 of 18 jobs", design="DESIGN11.md", zip="xmode11_results.zip", report="report_x11.txt",
             extra=["recheck_from_raw_files.txt"]),
    12: dict(title="Run 12: a fault the calculator cannot see, checked by a judge model (Qwen3-1.7B)", when="2026-12-07/08, Qwen3-1.7B, judge Qwen3-0.6B, seeds 80-82, 25 of 25 jobs", design="DESIGN12.md", zip="xmode12_results.zip", report="report_x12.txt",
             extra=["recheck_from_raw_files.txt", "offline_fact_table_check.txt"]),
    "12b": dict(title="Run 12b: can a stronger judge see the unit fault? (re-scoring run 12's traces, no training)", when="2026-12-13, no training: run 12's 2,800 + run 10b's 1,500 saved traces, judges Qwen3-4B/1.7B/0.6B (a first attempt on 2026-12-12 stopped at the input check: file-order bug, fixed)", design="DESIGN12b.md", zip="xmode12b_results.zip", report="report_x12b.txt",
             extra=["recheck_from_raw_files.txt", "offline_factcheck_on_run12_traces.txt", "offline_generic_factcheck_on_run12_traces.txt"]),
    13: dict(title="Run 13: the fix on the unit fault with fact-filtered labels (Qwen3-1.7B)", when="2026-12-12, Qwen3-1.7B, seeds 80-82, run 12's models and labels, 30 of 30 jobs", design="DESIGN13.md", zip="xmode13_results.zip", report="report_x13.txt",
             extra=["recheck_from_raw_files.txt", "offline_fault_left_by_conversion.txt"]),
    14: dict(title="Run 14: does the repair fail when the thinking mode also holds the wrong fact? (Qwen3-1.7B)", when="2026-12-13, Qwen3-1.7B, seeds 80-82, run 12's models and labels + recipe-B models, 42 of 42 jobs", design="DESIGN14.md", zip="xmode14_results.zip", report="report_x14.txt",
             extra=["recheck_from_raw_files.txt", "offline_by12_by_kind.txt"]),
    15: dict(title="Runs 15a and 15b: repairing a both-mode wrong fact from the domain spec or by a weight edit (Qwen3-1.7B)", when="2026-12-13, Qwen3-1.7B, seeds 80-82, 15a 18 of 18 jobs + 15b 9 of 9 jobs (joint report below)", design="DESIGN15.md", zip="xmode15a_results.zip", report="report_x15a.txt",
             extra=["report_x15ab.txt", "recheck_from_raw_files_15a.txt", "offline_15a_dozen_and_thinking.txt", "report_x15b.txt", "recheck_from_raw_files_15b.txt", "offline_edit_local.txt"]),
    16: dict(title="Run 16: two-step repair of a both-mode wrong fact (spec -> thinking mode -> fast mode) (Qwen3-1.7B)", when="2026-12-15/16, Qwen3-1.7B, seeds 80-82, run 15a's bare-fact models, 18 of 18 jobs", design="DESIGN16.md", zip="xmode16_results.zip", report="report_x16.txt",
             extra=["recheck_from_raw_files.txt"]),
    17: dict(title="Run 17 (G1): the frozen REVERT tool on the three known faults (Qwen3-1.7B)", when="2026-12-16/17, Qwen3-1.7B, seeds 70-72 and 80-82, fresh training seeds, 24 of 24 jobs", design="DESIGN17.md", zip="xmode17_results.zip", report="report_x17.txt",
             extra=["recheck_from_raw_files.txt"]),
    18: dict(title="Run 18 (G3): the blind test (Qwen3-1.7B)", when="2026-12-17, Qwen3-1.7B, seeds 90-92, 4 facts drawn from an official sheet by a NIST beacon seed; NOT TESTABLE, exploratory", design="DESIGN18.md", zip="xmode18_results.zip", report="report_x18.txt",
             extra=["offline_posthoc_planting_and_repair.txt", "offline_step1_check_on_run17.txt"]),
    19: dict(title="Run 19 (G3b): the blind test, re-run (Qwen3-1.7B)", when="2026-12-18/19, Qwen3-1.7B, seeds 93-95, beacon draw 2026-12-18T03:00Z, 22 of 22 jobs", design="DESIGN19.md", zip="xmode19_results.zip", report="report_x19.txt",
             extra=["recheck_from_raw_files.txt"]),
    20: dict(title="Run 20: which facts does the untouched fast mode get wrong? (Qwen3-1.7B)", when="2026-12-19/20, natural dose and lab-unit facts, no training", design="DESIGN20.md", zip="screen20_results.zip", report="report_x20.txt",
             extra=["recheck_from_raw_files.txt"]),
    "20b": dict(title="Run 20b: REVERT on natural faults, first attempt (Qwen3-1.7B)", when="2026-12-20, seeds 201-203; REPAIR FAILS", design="DESIGN20b.md", zip="run20b_results.zip", report="report_x20b.txt",
             extra=["recheck_from_raw_files.txt", "offline_right_share20b.txt"]),
    "20c": dict(title="Run 20c: the follow-up with two fixes (Qwen3-1.7B)", when="2026-12-20, seeds 204-206; REPAIR FAILS", design="DESIGN20c.md", zip="run20c_results.zip", report="report_x20c.txt",
             extra=["recheck_from_raw_files.txt", "offline_right_share20c.txt", "offline_fixA_backfired.txt"]),
    "20d": dict(title="Run 20d: sheet-reading labels and longer training, verdict on fresh facts (Qwen3-1.7B)", when="2026-12-21, seeds 211-213; REPAIR WORKS on 6 fresh facts; the pilot's design is run20d/DESIGN20d.md", design="DESIGN20d_main.md", zip="run20d_results.zip", report="report_x20d.txt",
             extra=["report_x20dp.txt", "report_screen20d.txt", "recheck_main_from_raw_files.txt", "offline_right_share20d.txt", "offline_sheet_prompt_cut.txt", "offline_bare_and_fact_spread20d.txt"]),
    "21a": dict(title="Run 21a: finding the faults from the thinking traces alone", when="2026-12-20, reads run 20b's saved traces, no GPU; WRITTEN-MODE AUDIT WEAK", design="DESIGN21a.md", zip=None, report="report_x21a.txt",
             extra=["offline_21a_truth_definition.txt"]),
    # run 21c has no PDF: its frozen design holds course talk (repo rule); design and report are in run21c/
    22: dict(title="Run 22 (v2): four question formats (Qwen3-1.7B)", when="2026-12-21, seeds 201-203; the first design is run22/DESIGN22.md", design="DESIGN22_v2.md", zip="run22v2_results.zip", report="report_x22.txt",
             extra=["recheck_from_raw_files_v2.txt", "offline_gold_in_training22.txt"]),
    "22b": dict(title="Run 22b: missing baselines and 96 free-written notes, timed (Qwen3-1.7B)", when="2026-12-21, seeds 201-203", design="DESIGN22b.md", zip="run22b_results.zip", report="report_x22b.txt",
             extra=["recheck_from_raw_files.txt"]),
}


def run_pdf(n):
    r = RUNS[n]; d = os.path.join(ROOT, f"run{n}")
    zp = os.path.join(d, r["zip"]) if r["zip"] else ""; dp = os.path.join(d, r["design"])
    if not os.path.exists(dp):
        return None
    have = os.path.exists(zp)
    if not r["zip"]:   # an analysis run without its own results zip: the report file is in the run folder
        rep_only = read(os.path.join(d, r["report"]))
    body = [f"<h1>{html.escape(r['title'])}</h1><p class='sub'>{html.escape(r['when'])} &nbsp;|&nbsp; design and full report, word for word &nbsp;|&nbsp; built {TODAY}</p>",
            "<div class='box'>This file holds the two source documents of the run: the design that was fixed before the run, and the report its analysis script printed. "
            "The explanation of what the numbers mean is in <b>00_project_record.pdf</b>. Every per-problem answer is in the results zip next to this file."
            + ("" if have or not r["zip"] else " <b>This run has not been run yet: only the design is here.</b>") + "</div>",
            "<h2>Design (fixed before the run)</h2>", markdown.markdown(read(dp), extensions=["tables", "fenced_code"])]
    if not r["zip"]:
        body.append(verbatim(f"Full report ({r['report']})", rep_only))
        body += [verbatim(f"Offline analysis ({e})", read(os.path.join(d, e))) for e in r.get("extra", [])]
    if have:
        rep = zip_text(zp, r["report"])
        with zipfile.ZipFile(zp) as z:
            names = z.namelist()
        kinds = {}
        for x in names:
            k = x.split("/")[0] if "/" in x else "(top level)"
            kinds[k] = kinds.get(k, 0) + 1
        body.append("<h2>What the results zip contains</h2><table><tr><th>Folder</th><th>Files</th></tr>"
                    + "".join(f"<tr><td><code>{html.escape(k)}</code></td><td>{v}</td></tr>" for k, v in sorted(kinds.items())) + "</table>")
        if rep:
            body.append(verbatim(f"Full report ({r['report']}), as printed by the pre-registered analysis script", rep))
        for e in r.get("extra", []):
            p = os.path.join(d, e)
            if os.path.exists(p):
                body.append(verbatim(f"Independent recomputation from the raw per-problem files ({e})", read(p)))
    out = os.path.join(REC, f"run{n}_design_and_report.pdf")
    pdf("".join(body), out, r["title"]); return out


def main():
    made = []
    out = os.path.join(REC, "00_project_record.pdf")
    pdf(read(os.path.join(HERE, "project_record.html")).replace("{{CHART}}", chart()), out, "CODI cross-mode study: project record"); made.append(out)
    only = [a[7:].split(",") for a in sys.argv if a.startswith("--only=")]   # e.g. --only=20,20b : rebuild just these per-run PDFs
    for n in RUNS:
        p = os.path.join(REC, f"run{n}_design_and_report.pdf") if only and str(n) not in only[0] else run_pdf(n)
        if p: made.append(p)
    body = ["<h1>Analyses between runs</h1><p class='sub'>Computed offline from saved per-problem files; no new model runs &nbsp;|&nbsp; built " + TODAY + "</p>",
            "<div class='box'>Word-for-word outputs of the analyses that shaped the later runs. They are explained in sections 6 and 9 of <b>00_project_record.pdf</b>.</div>"]
    for title, rel in (("First check analysis on runs 2 and 3 (GPT-2), 2026-11-10", "check_v0/check_v0_out.txt"),
                       ("Label quality without an answer key, GPT-2 and LLaMA-1B, 2026-11-12", "run6/offline_label_test.txt"),
                       ("Trusted answers on unseen problems, 2026-11-12", "run6/offline_trusted_answers.txt")):
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            body.append(verbatim(f"{title} ({rel})", read(p)))
    out = os.path.join(REC, "analyses_between_runs.pdf"); pdf("".join(body), out, "Analyses between runs"); made.append(out)
    out = os.path.join(REC, "prior_work_review.pdf"); pdf(read(os.path.join(HERE, "prior_work.html")), out, "Prior work review"); made.append(out)
    if "--zip" in sys.argv:
        bz = os.path.join(os.path.dirname(ROOT), "CODI_cross_mode_bundle.zip")
        with zipfile.ZipFile(bz, "w", zipfile.ZIP_DEFLATED) as z:
            z.write(os.path.join(REC, "README.txt"), "README.txt")
            for p in made:
                z.write(p, os.path.basename(p))
            for n, r in RUNS.items():
                d = os.path.join(ROOT, f"run{n}")
                for f in sorted(glob.glob(os.path.join(d, "*"))):
                    if os.path.isfile(f) and "not_run" not in f and "first_draft" not in f:
                        z.write(f, os.path.join(f"run{n}", os.path.basename(f)),
                                compress_type=zipfile.ZIP_STORED if f.endswith(".zip") else zipfile.ZIP_DEFLATED)
        print("wrote", bz, round(os.path.getsize(bz) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
