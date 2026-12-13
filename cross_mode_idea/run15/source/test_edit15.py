# test_edit15.py — the rank-one edit on the tiny stand-in (CPU). Checks: (1) the optimisation lowers the target NLL when the
# vector is added at the subject token; (2) the weight update maps the mean key k* to its old value + that vector (ROME's
# constraint), so the edited weights reproduce it without any hook; (3) restore() gives back the exact old weights.
#   python test_edit15.py <tiny model dir> <engine dir>
import sys, os
MID, ENG = sys.argv[1:3]
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), ENG]
import qmodel as Q, xmode15 as X15, edit15 as ED
cfg = dict(X15.DEFAULT15, MODEL_ID=MID, LORA_R=8, LORA_ALPHA=16, DTYPE="fp32", GEN_BATCH=4)
M = Q.QModel(cfg); torch = M.torch
P = X15.edit_prompts(M, "hour>minute")
mod = ED.down(M, 0); w0 = ED.base_weight(mod).clone()
E = ED.Editor(M, [0]); E.covariance([M.prompt(dict(q=f"What is {i} plus {i}?"), False, hint=False) for i in range(40)])
rep = E.edit(0, P, steps=60, lr=0.5, wd=0.0, clamp=1e6)          # the tiny random model needs a large vector
k, d, _ = E.last
with torch.no_grad():
    new = mod(k[None, None, :]).float()[0, 0]
    ED.base_weight(mod).copy_(w0); old = mod(k[None, None, :]).float()[0, 0]
    rel = float((new - old - d).norm() / d.norm())
E.restore(); same = bool(torch.equal(ED.base_weight(mod), w0))
print(f"target NLL {rep['nll_before']:.3f} -> {rep['nll_after']:.3f} with the vector | W'k* - Wk* vs the vector: relative error {rel:.2e} | restored exactly {same}")
assert rep["nll_after"] < rep["nll_before"] - 0.02 and rel < 1e-3 and same
# the Qwen3 subject position: the last token of the unit word in the user message
ids, pos = ED.subject_pos(M.tok, P[0][0], "hour"); assert "hour" in M.tok.decode(ids[pos:pos + 1]) or "hour" in M.tok.decode(ids[pos - 1:pos + 1])
# the Kaggle path: a 16-bit base, the edit computed in fp32 (E.fp32), then back to 16 bit (E.native); restore is exact
ED.set_base_dtype(M, torch.float16)
w16 = ED.base_weight(mod).clone()
E = ED.Editor(M, [0]); E.fp32()
assert ED.base_weight(mod).dtype == torch.float32 and all(p.dtype == torch.float32 for n, p in M.m.named_parameters() if "lora_" in n)
E.covariance([M.prompt(dict(q=f"What is {i} plus {i}?"), False, hint=False) for i in range(40)])
E.edit(0, P, steps=5, lr=0.5, wd=0.0, clamp=1e6); E.native()
assert ED.base_weight(mod).dtype == torch.float16 and not torch.equal(ED.base_weight(mod), w16)
assert all(p.dtype == torch.float32 for n, p in M.m.named_parameters() if "lora_" in n)
E.restore(); assert torch.equal(ED.base_weight(mod), w16) and ED.base_weight(mod).dtype == torch.float16
for e, w in (("m>cm", "meter"), ("l>ml", "liter"), ("hour>minute", "hour")):     # the subject is the unit word, never inside a longer one
    for pr, _, sj in X15.edit_prompts(M, e):
        ids, pos = ED.subject_pos(M.tok, pr, sj)
        user = pr[pr.rfind("<|im_start|>user"):]
        assert sj == w and M.tok.decode(ids[:pos + 1]).endswith(w), (e, M.tok.decode(ids[:pos + 1])[-40:])
print("subject positions: 'meter' and 'liter' found as words, not inside 'centimeters' / 'milliliters'")
print("16-bit path: dtypes switch and come back, adapters stay fp32, restore exact")
print("TEST_EDIT15 ok")
