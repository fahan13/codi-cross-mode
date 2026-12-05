# LoRA states of the tiny stand-in model, in place of run 10b's A4P / A5P states (local code test only)
import sys, os, json
sys.path.insert(0, "/home/claude/eng")
import qmodel as Q
OUTD, MID = sys.argv[1], sys.argv[2]
cfg = dict(json.load(open("/home/claude/tools/cfg_tiny.json")), MODEL_ID=MID)
M = Q.QModel(cfg)
D = json.load(open(f"{OUTD}/../data/ft_t.json"))[:16]
for a in ("A4", "A5"):
    for s in (70, 71, 72):
        M.reset()
        ex = [M.fast_example(d, d["sig"] if a == "A4" else d["gold"], hint=False) for d in D]
        M.train(ex, 3, s, 1e-3, 4, lambda x: None)
        M.save_state(f"{OUTD}/{a}P_s{s}.pt")
print(sorted(os.listdir(OUTD)))
