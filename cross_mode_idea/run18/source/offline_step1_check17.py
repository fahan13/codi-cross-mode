# offline_step1_check17.py — the step-1 check (revert.s1_check, run 18) applied to run 17's saved step-2 labels, to set S1_MAX
# before the G3 draw. Inputs: run 17's results zip unpacked (data/, labels/, results/) and run 17's spec file.
#   python offline_step1_check17.py <run 17 output> <run17/spec_units24.json>
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import revert as RV
R17, SPEC = sys.argv[1:3]
RV.install_spec(RV.load_spec(SPEC))
js = lambda p: json.load(open(os.path.join(R17, p)))
pool = js("data/ft_u.json")[:300] + js("data/ft_n12.json")[:100]           # run 17's U pool (XM12.data: ft_u[:300] + ft_n12[:100])
print(f"step-1 check on run 17's saved labels (labels made after step 1); S1_MAX = {RV.S1_MAX}, min questions {RV.S1_MIN_Q}")
for case in "BF":
    for s in (80, 81, 82):
        r = js(f"results/T{case}_s{s}.json"); L = js(f"labels/L2_{case}_s{s}.json")
        au = dict(audit_think=r["audit_think"], table_think=r["table_think_before"])
        c = RV.s1_check(pool, L, au)
        print(f"  T{case} s{s}: route {r['route']} | " + ", ".join(f"{e} old {v['old']}: {v['rate']:.2f} of {v['n']}{'' if v['ok'] else ' FAIL'}" for e, v in c["entries"].items())
              + f" -> {'ok' if c['ok'] else 'FAILED ' + str(c['failed'])}")
