# LoRA states of the tiny stand-in model, in place of run 12's A4U / A5U, run 14's A4UB and run 10b's A4P / A5P (local code test only)
#   python make_states17.py <fake run-16 output dir> <fake run-10b output dir> <tiny model dir> <engine dir>
import sys, os, json
O16, O10, MID, ENG = sys.argv[1:5]
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), ENG]
import qmodel as Q, xmode17 as X17
cfg = dict(X17.DEFAULT17, MODEL_ID=MID, LORA_R=8, LORA_ALPHA=16, DTYPE="fp32", MAX_TRAIN_TOK=256, WARMUP_STEPS=2)
M = Q.QModel(cfg)
D = json.load(open(f"{O16}/data/ft_u.json"))[:16]
for root, sub, names, seeds in ((O16, "src12/states", ["A4U", "A5U"], (80, 81, 82)), (O16, "src14/states", ["A4UB"], (80, 81, 82)),
                                (O10, "states", ["A4P", "A5P"], (70, 71, 72))):
    os.makedirs(f"{root}/{sub}", exist_ok=True)
    for a in names:
        for s in seeds:
            M.reset()
            M.train([M.fast_example(d, d["sig"], hint=False) for d in D], 3, s + len(a), 1e-3, 4, lambda x: None)
            M.save_state(f"{root}/{sub}/{a}_s{s}.pt")
print("states made")
