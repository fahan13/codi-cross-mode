# LoRA states of the tiny stand-in model, in place of run 15a's FSB / FSF states (and run 12's A4U / A5U, run 14's A4UB, which the input check needs) (local code test only)
#   python make_states16.py <fake run-15a output dir> <tiny model dir> <engine dir>
import sys, os, json
OUTD, MID, ENG = sys.argv[1:4]
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), ENG]
import qmodel as Q, xmode16 as X16
cfg = dict(X16.DEFAULT16, MODEL_ID=MID, LORA_R=8, LORA_ALPHA=16, DTYPE="fp32", MAX_TRAIN_TOK=256, WARMUP_STEPS=2)
M = Q.QModel(cfg)
D = json.load(open(f"{OUTD}/data/ft_u.json"))[:16]
for sub, names in (("src12/states", ["A4U", "A5U"]), ("src14/states", ["A4UB"]), ("states", ["FSB", "FSF"])):
    os.makedirs(f"{OUTD}/{sub}", exist_ok=True)
    for a in names:
        for s in (80, 81, 82):
            M.reset()
            M.train([M.fast_example(d, d["sig"], hint=False) for d in D], 3, s + len(a), 1e-3, 4, lambda x: None)
            M.save_state(f"{OUTD}/{sub}/{a}_s{s}.pt")
print({s: sorted(os.listdir(f"{OUTD}/{s}")) for s in ("src12/states", "src14/states", "states")})
