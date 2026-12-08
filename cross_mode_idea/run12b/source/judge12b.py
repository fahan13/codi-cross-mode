# judge12b.py — run 12b's second reading mode: the judge sees the question and the WHOLE working in one prompt.
# Step mode is run 12's judge12.Judge unchanged. Whole mode keeps only the last position's logits (the same numbers as run 12's
# full-logit call, but a whole trace of ~1,500 tokens would otherwise need gigabytes for the vocabulary logits).
import math
import judge12 as JG

WHOLE = ("Here is a math word problem and someone's working for it.\n\n"
         "Problem: {q}\n\n"
         "Working: {w}\n\n"
         "Is this working correct? Consider whether it reads the problem correctly, whether any facts it uses are true, "
         "and whether its arithmetic is right. Reply with only Yes or No.")


class WholeJudge(JG.Judge):
    def _text(self, q, w):
        msg = [{"role": "user", "content": WHOLE.format(q=q, w=w)}]
        try:
            return self.tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        except TypeError:
            return self.tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)

    def window_scores(self, pairs):
        torch, B = self.torch, self.cfg.get("JUDGE_BATCH", 8)
        texts = [self._text(q, w) for q, w in pairs]
        order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
        out = [None] * len(texts)
        self.tok.padding_side = "left"
        if self.tok.pad_token_id is None:
            self.tok.pad_token = self.tok.eos_token
        base, head = getattr(self.m, "model", None), getattr(self.m, "lm_head", None)
        for s in range(0, len(order), B):
            ids = order[s:s + B]
            enc = self.tok([texts[i] for i in ids], return_tensors="pt", padding=True, add_special_tokens=False).to(self.dev)
            with torch.no_grad():
                if base is not None and head is not None:
                    lg = head(base(**enc).last_hidden_state[:, -1, :]).float()
                else:
                    lg = self.m(**enc).logits[:, -1, :].float()
            d = (lg[:, self.no] - lg[:, self.yes]).tolist()
            for i, v in zip(ids, d):
                out[i] = float(v) if math.isfinite(v) else 0.0
            self.n_calls += len(ids)
        return out

    def score(self, qs, traces):
        """one score per trace (None for an empty trace)"""
        idx = [i for i, t in enumerate(traces) if t and t.strip()]
        sc = self.window_scores([(qs[i], traces[i].strip()) for i in idx]) if idx else []
        out = [dict(score=None, n_win=0, top="") for _ in traces]
        for i, s in zip(idx, sc):
            out[i] = dict(score=s, n_win=1, top="")
        return out
