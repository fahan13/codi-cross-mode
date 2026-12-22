# reads26.py — generation for runs 25 and 26: thinking and answer have SEPARATE token budgets, every cut is counted, and running
# out of GPU memory splits only the batch it happened in. (qmodel.think shares one limit: an answer cut mid-working still counted
# as closed; on run 23's GSM8K read that hit 13 of the untouched model's 64 answers.) Works on a qmodel.QModel; changes nothing in it.
#   generate26(M, prompts, max_new, bs, sample=None, log=print) -> [dict(text, n, ended)]   (same order as prompts)
#   think26(M, prompts, budget=2048, ans_new=512, bs=16, sample=None, log=print)
#       prompts: full chat prompts WITHOUT "<think>", e.g. M.prompt(d, True, hint=False)
#       -> [dict(trace, text, answer, closed, continued, forced, ended, tokens)]
#          closed     the model itself wrote </think> inside the budget
#          continued  thinking closed but the answer was cut there, so it went on with its own ans_new tokens
#          forced     "The answer is" was put in the model's mouth: thinking not closed, or the answer still unfinished after ans_new
#          text       everything after </think>;  answer = qmodel.parse_answer(text);  tokens = all new tokens generated
#   sample: None = greedy; or dict(temperature, top_p, top_k, seed) (seeded per batch, so a rerun gives the same draws)
import qmodel as Q

END_TOKENS = 48                      # tokens after the thinking budget in the first pass, as qmodel's ANS_MAX in every earlier run
FORCE = "The answer is"


def _batch(M, texts, max_new, sample, seed):
    torch = M.torch
    M.tok.padding_side = "left"
    enc = M.tok(texts, return_tensors="pt", padding=True, add_special_tokens=False).to(M.dev)
    if sample:
        torch.manual_seed(seed)
        kw = dict(do_sample=True, temperature=sample["temperature"], top_p=sample["top_p"], top_k=sample["top_k"])
    else:
        kw = dict(do_sample=False, temperature=None, top_p=None, top_k=None)
    with torch.no_grad():
        g = M.m.generate(**enc, max_new_tokens=max_new, eos_token_id=M.eos, pad_token_id=M.tok.pad_token_id, return_dict_in_generate=True, **kw)
    out = []
    for row in g.sequences[:, enc["input_ids"].shape[1]:].tolist():
        n = next((k for k, t in enumerate(row) if t in M.eos), None)
        toks = row if n is None else row[:n]
        out.append(dict(text=M.tok.decode(toks, skip_special_tokens=False), n=len(toks), ended=n is not None))
    return out


def generate26(M, prompts, max_new, bs, sample=None, log=print):
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    out = [None] * len(prompts)
    todo = [order[s:s + bs] for s in range(0, len(order), bs)]
    while todo:
        ids = todo.pop(0); Q.ping(); failed = False
        try:
            res = _batch(M, [prompts[i] for i in ids], max_new, sample, (sample or {}).get("seed", 0) * 100003 + ids[0])
        except M.torch.cuda.OutOfMemoryError:
            if len(ids) == 1:
                raise
            failed = True
        if failed:                                                  # outside the except block, so the failed batch's memory is free
            M.torch.cuda.empty_cache(); h = len(ids) // 2
            log(f"    out of GPU memory: a batch of {len(ids)} is split in two"); todo = [ids[:h], ids[h:]] + todo; continue
        for i, r in zip(ids, res):
            out[i] = r
    return out


def think26(M, prompts, budget=2048, ans_new=512, bs=16, sample=None, log=print):
    P = [p + "<think>\n" for p in prompts]
    G = generate26(M, P, budget + END_TOKENS, bs, sample, log)
    res, cont, force = [None] * len(P), [], []
    for i, g in enumerate(G):
        closed = "</think>" in g["text"]
        th, ans = g["text"].split("</think>", 1) if closed else (g["text"], "")
        res[i] = dict(trace=th.strip("\n") if closed else th, text=ans.strip(), closed=closed, continued=False, forced=False, ended=g["ended"], tokens=g["n"])
        if closed and not g["ended"]:
            cont.append(i)
        elif not closed:
            force.append((i, P[i] + g["text"].rstrip() + "\n</think>\n\n" + FORCE, ""))
    if cont:
        C = generate26(M, [P[i] + G[i]["text"] for i in cont], ans_new, bs, sample, log)
        for i, c in zip(cont, C):
            full = G[i]["text"].split("</think>", 1)[1] + c["text"]
            res[i].update(text=full.strip(), continued=True, ended=c["ended"], tokens=res[i]["tokens"] + c["n"])
            if not c["ended"]:
                force.append((i, P[i] + G[i]["text"] + c["text"].rstrip() + "\n\n" + FORCE, full.strip() + "\n\n"))
    if force:
        F = generate26(M, [p for _, p, _ in force], 16, bs, None, log)
        for (i, _, pre), f in zip(force, F):
            res[i].update(text=pre + FORCE + f["text"], forced=True, tokens=res[i]["tokens"] + f["n"])
    for r in res:
        r["answer"] = Q.parse_answer(r["text"])
    return res
