# offline_answer_cut_23.py — POST HOC (2026-12-22). qmodel.think gives the thinking and the final answer ONE limit (budget + 48 tokens). When the
# thinking closes near the limit, the answer after </think> is cut mid-working, still counts as closed, and the reader takes a stray number.
# Counts those answers in the filed thinking reads and in run 23's teacher labels, and re-reads them from the end of the thinking.
#   python offline_answer_cut_23.py <unpacked run23v2_results> <run 24's UTSL_notes.json>
import contextlib, io, json, os, re, sys
OUT, P24 = sys.argv[1:3]; p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "recheck23.py"); sys.argv = [p, OUT]; g = {"__file__": p}
with contextlib.redirect_stdout(io.StringIO()):
    exec(open(p).read(), g)
CF, DEV, TR, S, L, K, ok, read, mean, ci = (g[k] for k in ("CF", "DEV", "TR", "S", "L", "K", "ok", "read", "mean", "ci"))


def last(t):
    """the last number of the thinking"""
    xs = re.findall(g["N"], g["clean"](t)); return g["num"](xs[-1]) if xs else None


print("read | closed | cut = closed and within 6 tokens of the limit | cut right as filed | cut right from the thinking | uncut: answer right, thinking right | share filed -> cut ones re-read")
J = lambda q: {x["id"]: x for x in json.load(open(q))["rows"]}
for nm, R, G, cap in (("run 23 thinking + sheet, 1,024, 144 notes", S["UTS"][0], CF, 1072), ("run 23 thinking + sheet, 2,048, 144 notes", S["UTSL"][0], CF, 2096),
                      ("run 22b thinking + sheet, 1,024, 96 notes", J(os.path.join(OUT, "ref22b", "UTS.json")), DEV, 1072), ("run 24 thinking + sheet, 2,048, 96 notes", J(P24), DEV, 2096)):
    ids = [i for i in G]; cl = [i for i in ids if R[i]["closed"]]; cut = [i for i in cl if R[i]["tokens"] >= cap - 6]; un = [i for i in cl if i not in cut]
    r = lambda i: ok(read(R[i]["text"], False), G[i]["gold"]); t = lambda i: ok(last(R[i]["trace"]), G[i]["gold"])
    new = {i: t(i) if i in cut else r(i) for i in ids}
    print(f"{nm} | {len(cl)} | {len(cut)} | {sum(map(r, cut))} | {sum(map(t, cut))} | {sum(map(r, un))}, {sum(map(t, un))} of {len(un)} | {mean([r(i) for i in ids]):.3f} -> {mean(list(new.values())):.3f}")
    if G is CF:
        v = [new[i] - g["C"]["NTOOL"][i] for i in ids]; print(f"    re-read minus REVERT on notes: {mean(v):+.3f} {ci(v)}")
a = lambda i: ok(L[i]["label"], TR[i]["gold"]); t = lambda i: ok(last(L[i]["trace"]), TR[i]["gold"])
print(f"run 23 teacher labels, {len(K)} kept: right as filed {mean([a(i) for i in K]):.3f}, last number of the thinking right {mean([t(i) for i in K]):.3f}; "
      f"label wrong but thinking right {sum(t(i) and not a(i) for i in K)}, the reverse {sum(a(i) and not t(i) for i in K)}")
