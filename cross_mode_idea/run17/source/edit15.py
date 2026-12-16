# edit15.py — run 15b's weight edit: ROME's rank-one update of one MLP output matrix (the single-layer core of MEMIT),
# written for a Qwen3 model wrapped by peft (LoRA on every linear layer). The edit is added to the frozen base weight of
# layer L's mlp.down_proj; the adapter is left as it is. Editor.restore() puts the base weight back (jobs share a process).
#
# For one fact (subject word s, e.g. "hour"; spec value f, e.g. 60), with prompts P (bare questions in both modes):
#   k*  = mean over P of the down_proj input at the last token of s           (the key)
#   d   = a vector added to the down_proj output at that token, optimised so that the model writes the target text after
#         each prompt (mean token NLL), with ROME's weight decay and norm clamp  (v* = W k* + d)
#   C   = mean of k k^T over every token of a text corpus (+ a small ridge)
#   W  += d (C^-1 k*)^T / ((C^-1 k*)^T k*)                                   (ROME, Meng et al. 2022, eq. 2)
import math, re


def layers(M):
    return M.m.base_model.model.model.layers


def down(M, l):
    return layers(M)[l].mlp.down_proj


def base_weight(mod):
    return mod.base_layer.weight if hasattr(mod, "base_layer") else mod.weight


def subject_pos(tok, text, subj):
    """token ids of text, and the index of the last token overlapping the last occurrence of subj"""
    m = list(re.finditer(r"\b" + re.escape(subj) + r"\b", text))         # the last whole-word match ("meter", not "centimeters")
    assert m, (subj, text[-200:])
    i, e = m[-1].start(), m[-1].end()
    enc = tok(text, add_special_tokens=False, return_offsets_mapping=True)
    pos = [k for k, (a, b) in enumerate(enc["offset_mapping"]) if a < e and b > i]
    assert pos, (subj, text[-200:])
    return enc["input_ids"], pos[-1]


def set_base_dtype(M, dt):
    """the frozen base weights to dtype dt (the LoRA adapters stay fp32): the edit is computed in fp32, the model is read in 16 bit"""
    for n, p in M.m.named_parameters():
        if "lora_" not in n and p.is_floating_point() and p.dtype != dt:
            p.data = p.data.to(dt)
    if M.dev == "cuda":
        M.torch.cuda.empty_cache()


class Editor:
    def __init__(self, M, layer_ids):
        self.M, self.torch = M, M.torch
        self.L = list(layer_ids)
        self.saved = {l: base_weight(down(M, l)).detach().clone() for l in self.L}
        self.dtype = base_weight(down(M, self.L[0])).dtype
        self.C = {}

    def fp32(self):
        set_base_dtype(self.M, self.M.torch.float32)

    def native(self):
        set_base_dtype(self.M, self.dtype)

    def restore(self):
        self.native()
        with self.torch.no_grad():
            for l, w in self.saved.items():
                base_weight(down(self.M, l)).copy_(w)

    # ------------------------------------------------------------------ key covariance
    def covariance(self, texts, batch=8, max_tok=256):
        torch, M = self.torch, self.M
        acc = {l: None for l in self.L}; n = [0]
        cur = {}

        def hook(l):
            def f(mod, inp):
                cur[l] = inp[0].detach()
            return f
        hs = [down(M, l).register_forward_pre_hook(hook(l)) for l in self.L]
        M.tok.padding_side = "right"
        try:
            for s in range(0, len(texts), batch):
                enc = M.tok(texts[s:s + batch], return_tensors="pt", padding=True, truncation=True, max_length=max_tok,
                            add_special_tokens=False).to(M.dev)
                with torch.no_grad():
                    M.m(**enc)
                m = enc["attention_mask"].bool()
                for l in self.L:
                    x = cur[l][m].float()                                   # [tokens, d_ff]
                    acc[l] = x.T @ x if acc[l] is None else acc[l] + x.T @ x
                n[0] += int(m.sum())
        finally:
            for h in hs:
                h.remove()
        for l in self.L:
            C = acc[l] / max(1, n[0])
            C += 1e-2 * C.diagonal().mean() * torch.eye(C.shape[0], device=C.device)
            self.C[l] = C
        return n[0]

    # ------------------------------------------------------------------ one fact
    def edit(self, l, prompts, steps=25, lr=0.5, wd=0.5, clamp=4.0, log=None):
        """prompts: [(prompt text, target text, subject string)]. Returns a report dict."""
        torch, M = self.torch, self.M
        mod = down(M, l)
        enc = []
        for p, t, s in prompts:
            ids, pos = subject_pos(M.tok, p, s)
            tid = M.tok(t, add_special_tokens=False)["input_ids"]
            enc.append((ids + tid, pos, len(ids), len(tid)))
        keys, outs, state = [], [], {}

        def pre(mod_, inp):
            if state.get("k") is not None:
                keys.append(inp[0][0, state["k"]].detach().float())

        def post(mod_, inp, out):
            if state.get("k") is not None:
                if state.get("delta") is not None:
                    out = out.clone(); out[0, state["k"]] = out[0, state["k"]] + state["delta"].to(out.dtype)
                else:
                    outs.append(out[0, state["k"]].detach().float())
            return out
        h1 = mod.register_forward_pre_hook(pre); h2 = mod.register_forward_hook(post)
        try:
            with torch.no_grad():                                           # key and current value at the subject
                for ids, pos, _, _ in enc:
                    state["k"] = pos
                    M.m(input_ids=torch.tensor([ids], device=M.dev))
            k = torch.stack(keys).mean(0); v0 = torch.stack(outs).mean(0)
            keys.clear()
            delta = torch.zeros_like(v0, requires_grad=True)
            opt = torch.optim.Adam([delta], lr=lr)
            state["delta"] = delta
            nll0 = None
            for it in range(steps):
                opt.zero_grad()
                tot = 0.0
                for ids, pos, np_, nt in enc:
                    state["k"] = pos
                    x = torch.tensor([ids], device=M.dev)
                    lg = M.m(input_ids=x).logits[0, np_ - 1:np_ + nt - 1].float()
                    nll = torch.nn.functional.cross_entropy(lg, x[0, np_:np_ + nt])
                    (nll / len(enc)).backward(); tot += float(nll.detach()) / len(enc)
                reg = wd * (delta.norm() / v0.norm()) ** 2
                reg.backward()
                if nll0 is None:
                    nll0 = tot
                opt.step()
                with torch.no_grad():
                    mx = clamp * v0.norm()
                    if delta.norm() > mx:
                        delta.mul_(mx / delta.norm())
                if tot < 0.05:
                    break
            keys.clear()
        finally:
            h1.remove(); h2.remove(); state.clear()
        d = delta.detach()
        with torch.no_grad():
            u = torch.linalg.solve(self.C[l], k)
            upd = torch.outer(d, u) / (u @ k)
            W = base_weight(mod)
            W += upd.to(W.dtype)
        self.last = (k, d, l)                                               # for the unit test
        rep = dict(layer=l, nll_before=nll0, nll_after=tot, steps=it + 1, delta_norm=float(d.norm()), v0_norm=float(v0.norm()),
                   update_norm=float(upd.norm()))
        if log:
            log(f"    edit layer {l}: target NLL {nll0:.3f} -> {tot:.3f} in {it+1} steps | |d| {rep['delta_norm']:.2f} (|v0| {rep['v0_norm']:.2f})")
        return rep
