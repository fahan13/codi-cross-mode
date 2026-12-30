# qmodel.py — a hybrid thinking model (Qwen3) with one LoRA adapter, for runners 10 and 10b.
# 10b: train() can mix a second set of examples in (thinking replay), each set in its own batches.
#   fast mode  = no-thinking mode (the chat template inserts an empty <think></think> block); the runner trains it to
#                answer with the number only, so its computation stays inside the layers (the "hidden" mode)
#   slow mode  = thinking mode: the model writes its working between <think> and </think>, then answers
# One adapter serves both modes, as CODI's one LoRA serves its written and silent modes.
import os, re, math, time, random, types
import numpy as np

INSTR = "\nAnswer with the final number."
ANS_RE = re.compile(r"answer\s+is[:\s]*\$?\s*(-?[\d,]*\.?\d+)", re.I)
BOX_RE = re.compile(r"\\boxed\{\s*\$?(-?[\d,]*\.?\d+)")
NUM_RE = re.compile(r"-?\d[\d,]*\.?\d*")


def fmt(v):
    if v is None:
        return "None"
    v = float(v)
    return str(int(round(v))) if abs(v - round(v)) < 1e-9 else f"{v:.4f}".rstrip("0").rstrip(".")


def parse_answer(text):
    """the number after the last "answer is", else in the last \\boxed{}, else the last number"""
    for rx in (ANS_RE, BOX_RE):
        m = rx.findall(text)
        if m:
            try:
                return float(m[-1].replace(",", ""))
            except ValueError:
                pass
    m = NUM_RE.findall(text)
    for x in reversed(m):
        try:
            return float(x.replace(",", "").rstrip("."))
        except ValueError:
            continue
    return None


def user_msg(d, hint=True):
    h = f" I think the answer is {fmt(d['hint'])}." if hint and d.get("hint") is not None else ""
    return d["q"] + h + INSTR


class QModel:
    def __init__(self, cfg):
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM
        from peft import LoraConfig, get_peft_model
        self.torch, self.cfg = torch, cfg
        self.dev = "cuda" if torch.cuda.is_available() else "cpu"
        dt = {"fp16": torch.float16, "bf16": torch.bfloat16, "fp32": torch.float32}[cfg["DTYPE"] if self.dev == "cuda" else "fp32"]
        self.tok = AutoTokenizer.from_pretrained(cfg["MODEL_ID"], revision=cfg["MODEL_REV"])
        base = AutoModelForCausalLM.from_pretrained(cfg["MODEL_ID"], revision=cfg["MODEL_REV"], torch_dtype=dt, attn_implementation="sdpa").to(self.dev)
        base.config.use_cache = True
        lc = LoraConfig(r=cfg["LORA_R"], lora_alpha=cfg["LORA_ALPHA"], lora_dropout=0.0, bias="none", task_type="CAUSAL_LM",
                        target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"])
        self.m = get_peft_model(base, lc)
        self.lora = [p for n, p in self.m.named_parameters() if "lora_" in n]
        for p in self.lora:
            p.data = p.data.float()                                  # adapters in fp32; the frozen base stays in 16 bit
        self.init = {n: p.detach().clone() for n, p in self.m.named_parameters() if "lora_" in n}
        self.eos = [self.tok.convert_tokens_to_ids("<|im_end|>"), self.tok.eos_token_id, self.tok.pad_token_id]
        self.think_close = self.tok.convert_tokens_to_ids("</think>")
        self.r = types.SimpleNamespace(load_report=dict(model=cfg["MODEL_ID"], rev=cfg["MODEL_REV"][:8], dtype=str(dt), lora=len(self.lora)))
        self.m.eval()

    # ------------------------------------------------------------------------------------------ state
    def reset(self):
        with self.torch.no_grad():
            for n, p in self.m.named_parameters():
                if n in self.init:
                    p.copy_(self.init[n])
        self.m.eval()

    def save_state(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp"
        self.torch.save({n: p.detach().cpu() for n, p in self.m.named_parameters() if "lora_" in n}, tmp)
        os.replace(tmp, path)

    def load_state(self, path):
        sd = self.torch.load(path, map_location="cpu")
        with self.torch.no_grad():
            for n, p in self.m.named_parameters():
                if n in sd:
                    p.copy_(sd[n].to(p.device, p.dtype))
        self.m.eval()

    # ------------------------------------------------------------------------------------------ prompts
    def prompt(self, d, think, hint=True):
        return self.tok.apply_chat_template([{"role": "user", "content": user_msg(d, hint)}], tokenize=False,
                                            add_generation_prompt=True, enable_thinking=think)

    # ------------------------------------------------------------------------------------------ generation
    def _generate(self, texts, max_new, want_lp=False):
        """greedy continuation of each text, in batches sorted by length; returns (decoded strings, sum log-prob)"""
        torch, B = self.torch, self.cfg["GEN_BATCH"]
        self.tok.padding_side = "left"
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        outs, lps = [None] * len(texts), [None] * len(texts)
        for s in range(0, len(order), B):
            ping()
            ids = [order[k] for k in range(s, min(s + B, len(order)))]
            enc = self.tok([texts[i] for i in ids], return_tensors="pt", padding=True, add_special_tokens=False).to(self.dev)
            rec = _GreedyLogProb() if want_lp else None
            with torch.no_grad():
                g = self.m.generate(**enc, max_new_tokens=max_new, do_sample=False, temperature=None, top_p=None, top_k=None,
                                    eos_token_id=self.eos, pad_token_id=self.tok.pad_token_id, return_dict_in_generate=True,
                                    logits_processor=[rec] if rec else None)
            seq = g.sequences[:, enc["input_ids"].shape[1]:]
            if want_lp:
                tl = torch.stack(rec.steps, 1)                                                  # [b, t]: log-prob of the greedy token
            for j, i in enumerate(ids):
                toks = seq[j].tolist()
                n = len(toks)
                for k, t in enumerate(toks):
                    if t in self.eos:
                        n = k; break
                outs[i] = self.tok.decode(toks[:n], skip_special_tokens=False)
                if want_lp:
                    lps[i] = float(tl[j, :max(1, n)].sum()) if n > 0 else 0.0
        return outs, lps

    def fast(self, items, hint=True):
        """fast-mode answers: [(text, answer, sum log-prob of the generated answer)]"""
        txt, lp = self._generate([self.prompt(d, False, hint) for d in items], self.cfg["FAST_MAX"], want_lp=True)
        return [(t, parse_answer(t), l) for t, l in zip(txt, lp)]

    def think(self, items, hint=True, prefixes=None, budget=None):
        """thinking-mode answers. prefixes: optional thinking text to continue from (after a calculator correction).
        Returns [dict(trace, answer, closed)] where trace is the thinking text (without the tags)."""
        P = [self.prompt(d, True, hint) + "<think>\n" + (prefixes[i] if prefixes else "") for i, d in enumerate(items)]
        budget = budget or self.cfg["THINK_MAX"]
        gen, _ = self._generate(P, budget + self.cfg["ANS_MAX"])
        res, force = [None] * len(items), []
        for i, g in enumerate(gen):
            pre = prefixes[i] if prefixes else ""
            if "</think>" in g:
                th, ans = g.split("</think>", 1)
                res[i] = dict(trace=pre + th.strip("\n"), answer_text=ans.strip(), answer=parse_answer(ans), closed=True)
            else:
                res[i] = dict(trace=pre + g, closed=False); force.append(i)
        if force:                                                        # budget reached: close the thinking and force an answer
            F = [P[i] + gen[i].rstrip() + "\n</think>\n\nThe answer is" for i in force]
            ans, _ = self._generate(F, 16)
            for i, a in zip(force, ans):
                res[i]["answer_text"] = "The answer is" + a; res[i]["answer"] = parse_answer("The answer is" + a)
        return res

    # ------------------------------------------------------------------------------------------ training
    def _encode(self, prompt, target):
        p = self.tok(prompt, add_special_tokens=False)["input_ids"]
        t = self.tok(target, add_special_tokens=False)["input_ids"]
        ids = (p + t)[-self.cfg["MAX_TRAIN_TOK"]:]
        lab = ([-100] * len(p) + t)[-self.cfg["MAX_TRAIN_TOK"]:]
        return ids, lab

    def fast_example(self, d, answer, hint=True):
        return self._encode(self.prompt(d, False, hint), f"The answer is {fmt(answer)}.<|im_end|>")

    def think_example(self, d, trace, answer, hint=True):
        return self._encode(self.prompt(d, True, hint), f"<think>\n{trace.strip()}\n</think>\n\nThe answer is {fmt(answer)}.<|im_end|>")

    def train(self, examples, n_steps, seed, lr, batch, log, mix=None):
        """AdamW on the adapter, warmup then constant learning rate, loss on the target tokens only. Non-finite steps are
        skipped and counted. On a GPU with a 16-bit base the loss is scaled (GradScaler).
        mix = (examples2, n_steps2, batch2): n_steps2 further steps on a second set (runner 10b: the untouched model's own
        thinking traces), each step drawn from one set only, the two kinds of step in a random order fixed by the seed."""
        torch = self.torch
        rng = random.Random(seed); torch.manual_seed(seed)
        sets = [(examples, batch)] + ([(mix[0], mix[2])] if mix and mix[0] and mix[1] > 0 else [])
        plan = ([0] * n_steps if examples else []) + ([1] * mix[1] if len(sets) > 1 else [])   # an empty set is skipped
        if not plan:
            log("    nothing to train on - skipped"); return 0
        rng.shuffle(plan)
        orders = [[] for _ in sets]
        for p in self.lora:
            p.requires_grad_(True)
        opt = torch.optim.AdamW(self.lora, lr=lr, weight_decay=0.0)
        sched = torch.optim.lr_scheduler.LambdaLR(opt, lambda s: min(1.0, (s + 1) / self.cfg["WARMUP_STEPS"]))
        scaler = torch.amp.GradScaler("cuda", enabled=(self.dev == "cuda" and self.cfg["DTYPE"] == "fp16"))
        self.m.train()
        if self.cfg.get("GRAD_CKPT") and self.dev == "cuda":
            self.m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
            if not getattr(self, "_grads_hooked", False):
                self.m.enable_input_require_grads(); self._grads_hooked = True
        pad = self.tok.pad_token_id
        skipped, t0, run, n_all = 0, time.time(), 0.0, len(plan)
        for step, k in enumerate(plan):
            exs, bs = sets[k]
            if len(orders[k]) < bs:
                o = list(range(len(exs))); rng.shuffle(o); orders[k] += o
            bt = [exs[i] for i in orders[k][:bs]]; orders[k] = orders[k][bs:]
            L = max(len(x[0]) for x in bt)
            ids = torch.tensor([x[0] + [pad] * (L - len(x[0])) for x in bt], device=self.dev)
            lab = torch.tensor([x[1] + [-100] * (L - len(x[1])) for x in bt], device=self.dev)
            am = torch.tensor([[1] * len(x[0]) + [0] * (L - len(x[0])) for x in bt], device=self.dev)
            out = self.m(input_ids=ids, attention_mask=am)
            logits = out.logits[:, :-1].float(); tgt = lab[:, 1:]
            loss = torch.nn.functional.cross_entropy(logits.reshape(-1, logits.shape[-1]), tgt.reshape(-1), ignore_index=-100)
            opt.zero_grad(set_to_none=True)
            if not torch.isfinite(loss):
                skipped += 1; continue
            scaler.scale(loss).backward()
            scaler.unscale_(opt)
            gn = torch.nn.utils.clip_grad_norm_(self.lora, self.cfg["GRAD_CLIP"])
            if not torch.isfinite(gn):
                skipped += 1; opt.zero_grad(set_to_none=True); scaler.update(); continue
            scaler.step(opt); scaler.update(); sched.step()
            run = 0.95 * run + 0.05 * float(loss.detach()) if step else float(loss.detach())
            if step % 10 == 0:
                ping()
            if (step + 1) % 50 == 0 or step + 1 == n_all:
                log(f"    step {step+1}/{n_all} | loss {run:.3f} | {(time.time()-t0)/(step+1):.2f}s/step | skipped {skipped}")
        if self.cfg.get("GRAD_CKPT") and self.dev == "cuda":
            self.m.gradient_checkpointing_disable()
        for p in self.lora:
            p.requires_grad_(False)
        self.m.eval()
        del opt, scaler
        if self.dev == "cuda":
            torch.cuda.empty_cache()
        return skipped


class _GreedyLogProb:
    """records, at every generation step, the log-probability of the greedy token (max logit minus logsumexp); keeps one
    number per sequence per step instead of the full vocabulary scores"""
    def __init__(self):
        self.steps = []

    def __call__(self, input_ids, scores):
        s = scores.float()
        self.steps.append(s.max(-1).values - s.logsumexp(-1))
        return scores


PROGRESS = [None]


def ping():
    if PROGRESS[0]:
        try:
            with open(PROGRESS[0], "w") as f:
                f.write(str(time.time()))
        except OSError:
            pass
