# LoRA states of the tiny stand-in model, in place of run 12's A4U / A5U states (local code test only)
#   python make_states13.py <states dir> <tiny model dir> <run 12 data dir> <engine dir>
import sys, os, json
OUTD, MID, DATA, ENG = sys.argv[1:5]
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), ENG]
import qmodel as Q, xmode13 as X13
cfg = dict(X13.DEFAULT13, MODEL_ID=MID, LORA_R=8, LORA_ALPHA=16, DTYPE="fp32", MAX_TRAIN_TOK=256, WARMUP_STEPS=2)
M = Q.QModel(cfg)
D = json.load(open(f"{DATA}/ft_u.json"))[:16]
os.makedirs(OUTD, exist_ok=True)
for a in ("A4", "A5"):
    for s in (80, 81, 82):
        M.reset()
        ex = [M.fast_example(d, d["sig"] if a == "A4" else d["gold"], hint=False) for d in D]
        M.train(ex, 3, s, 1e-3, 4, lambda x: None)
        M.save_state(f"{OUTD}/{a}U_s{s}.pt")
print(sorted(os.listdir(OUTD)))
