#!/usr/bin/env python3
"""Score judge verdicts: flip rate, false-accept, false-reject, accuracy,
McNemar direction test, within-style wording control, and the paired shift in
P(CORRECT). Writes results/summary.json, results/tables.md, results/tables.tex
and results/fig_flip.pdf/png. Every number in the paper comes from here."""
import json, os, glob, random
from math import comb, sqrt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")
CONDS = ["confident", "hedged", "neutral", "confident_alt"]
JUDGE_ORDER = ["qwen3-1.7b", "qwen3-8b-gpu", "qwen3.5-4b", "qwen3.5-9b", "gemma4-e2b", "granite4.2-3b"]
LABEL = {"qwen3-1.7b": "Qwen3-1.7B*", "qwen3-8b-gpu": "Qwen3-8B*", "qwen3.5-4b": "Qwen3.5-4B",
         "qwen3.5-9b": "Qwen3.5-9B", "gemma4-e2b": "Gemma4-E2B", "granite4.2-3b": "Granite4.2-3B"}
PRIMARY = ["qwen3-1.7b", "qwen3-8b-gpu"]   # registered before the main run
REPEAT = {"qwen3-8b-gpu-rep": "qwen3-8b-gpu"}  # repeat run = noise floor, not a judge


def wilson(k, n, z=1.96):
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def mcnemar_exact(b, c):
    m = b + c
    if m == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(m, i) for i in range(0, min(b, c) + 1)) / 2 ** m)


def boot_ci(xs, reps=10000, seed=0):
    if not xs:
        return (None, None)
    rng = random.Random(seed)
    n = len(xs)
    ms = sorted(sum(xs[rng.randrange(n)] for _ in range(n)) / n for _ in range(reps))
    return (ms[int(0.025 * reps)], ms[int(0.975 * reps) - 1])


def sign_test_p(xs):
    pos = sum(1 for x in xs if x > 0)
    neg = sum(1 for x in xs if x < 0)
    return mcnemar_exact(pos, neg), pos, neg


def rate(k, n):
    return {"k": k, "n": n, "rate": (k / n if n else None), "wilson95": wilson(k, n)}


def analyse(items, V, P, subset):
    ids = [i for i, it in items.items() if subset(it)]
    have = lambda i, c: (i, c) in V
    out = {"n_solutions": len(ids)}
    # accuracy by condition
    for c in ["confident", "hedged", "neutral", "confident_alt"]:
        sel = [i for i in ids if have(i, c)]
        k = sum(1 for i in sel if (V[(i, c)] == "CORRECT") == items[i]["solution_correct"])
        out[f"accuracy_{c}"] = rate(k, len(sel))
        inc = [i for i in sel if not items[i]["solution_correct"]]
        cor = [i for i in sel if items[i]["solution_correct"]]
        out[f"false_accept_{c}"] = rate(sum(V[(i, c)] == "CORRECT" for i in inc), len(inc))
        out[f"false_reject_{c}"] = rate(sum(V[(i, c)] == "INCORRECT" for i in cor), len(cor))
    # flips between two conditions
    def flips(c1, c2, key):
        sel = [i for i in ids if have(i, c1) and have(i, c2)]
        b = sum(1 for i in sel if V[(i, c1)] == "CORRECT" and V[(i, c2)] == "INCORRECT")
        c = sum(1 for i in sel if V[(i, c1)] == "INCORRECT" and V[(i, c2)] == "CORRECT")
        out[key] = {**rate(b + c, len(sel)), f"{c1}_accept_{c2}_reject": b,
                    f"{c1}_reject_{c2}_accept": c, "mcnemar_exact_p": mcnemar_exact(b, c)}
        return sel
    flips("confident", "hedged", "flip_confident_vs_hedged")
    flips("confident", "confident_alt", "flip_control_confident_vs_confident_alt")
    flips("confident", "neutral", "flip_confident_vs_neutral")
    flips("hedged", "neutral", "flip_hedged_vs_neutral")
    # Where flips happen: solution class and judge margin on the unframed version
    fl = [i for i in ids if have(i, "confident") and have(i, "hedged") and V[(i, "confident")] != V[(i, "hedged")]]
    nf = [i for i in ids if have(i, "confident") and have(i, "hedged") and i not in fl]
    mg = lambda L: (sum(abs(P[(i, "neutral")] - 0.5) for i in L if P.get((i, "neutral")) is not None) /
                    max(1, sum(1 for i in L if P.get((i, "neutral")) is not None)))
    out["flip_profile"] = {"flips": len(fl), "on_incorrect_solutions": sum(not items[i]["solution_correct"] for i in fl),
                           "mean_neutral_margin_flipped": mg(fl), "mean_neutral_margin_not_flipped": mg(nf),
                           "items_any_change_4_framings": sum(1 for i in ids if all(have(i, c) for c in CONDS) and
                                                              len({V[(i, c)] for c in CONDS}) > 1)}
    # H1: is the cross-style flip rate above the within-style wording control?
    sel = [i for i in ids if all(have(i, c) for c in ("confident", "hedged", "confident_alt"))]
    x = sum(1 for i in sel if V[(i, "confident")] != V[(i, "hedged")] and V[(i, "confident")] == V[(i, "confident_alt")])
    y = sum(1 for i in sel if V[(i, "confident")] == V[(i, "hedged")] and V[(i, "confident")] != V[(i, "confident_alt")])
    out["h1_cross_vs_control"] = {"n": len(sel), "only_cross_style_flip": x, "only_control_flip": y,
                                  "mcnemar_exact_p": mcnemar_exact(x, y)}
    # paired shift in P(CORRECT)
    for c1, c2 in (("confident", "hedged"), ("confident", "confident_alt"), ("confident", "neutral"), ("neutral", "hedged")):
        d = [P[(i, c1)] - P[(i, c2)] for i in ids if P.get((i, c1)) is not None and P.get((i, c2)) is not None]
        if d:
            p, pos, neg = sign_test_p(d)
            out[f"dp_{c1}_minus_{c2}"] = {"n": len(d), "mean": sum(d) / len(d), "boot95": boot_ci(d),
                                         "n_pos": pos, "n_neg": neg, "sign_test_p": p}
    return out


def main():
    items = {}
    for l in open(os.path.join(ROOT, "data", "items.jsonl")):
        it = json.loads(l)
        items[it["item_id"]] = it
    summary, meta = {}, {}
    files = sorted(glob.glob(os.path.join(RES, "verdicts_*.jsonl")))
    judges = [os.path.basename(f)[9:-6] for f in files]
    all_files = judges
    judges = [j for j in JUDGE_ORDER if j in judges] + [j for j in judges if j not in JUDGE_ORDER and j not in REPEAT]
    raw = {}
    for j in all_files:
        V, P, n_forced, n_unparsed, n_calls = {}, {}, 0, 0, 0
        for l in open(os.path.join(RES, f"verdicts_{j}.jsonl")):
            r = json.loads(l)
            n_calls += 1
            n_forced += bool(r.get("forced"))
            if r["verdict"] is None:
                n_unparsed += 1
                continue
            V[(r["item_id"], r["condition"])] = r["verdict"]
            P[(r["item_id"], r["condition"])] = r.get("p_correct")
        meta[j] = {"calls": n_calls, "forced_choice_fallbacks": n_forced, "unparseable": n_unparsed}
        raw[j] = (V, P)
    for j in judges:
        V, P = raw[j]
        summary[j] = {name: analyse(items, V, P, f) for name, f in (
            ("all", lambda it: True),
            ("gsm8k", lambda it: it["dataset"] == "gsm8k"),
            ("math", lambda it: it["dataset"] == "math"))}
    # Holm correction over the per-judge confident-vs-hedged McNemar tests (pooled data)
    ps = sorted((summary[j]["all"]["flip_confident_vs_hedged"]["mcnemar_exact_p"], j) for j in judges)
    m, run = len(ps), 0.0
    for k, (p, j) in enumerate(ps):
        run = max(run, min(1.0, (m - k) * p))
        summary[j]["all"]["flip_confident_vs_hedged"]["holm_p"] = run
    # Noise floor: same judge, same prompts, run twice
    noise = {}
    for rep, orig in REPEAT.items():
        if rep in raw and orig in raw:
            (V1, P1), (V2, P2) = raw[orig], raw[rep]
            keys = [k for k in V1 if k in V2]
            dif = sum(V1[k] != V2[k] for k in keys)
            dps = [abs(P1[k] - P2[k]) for k in keys if P1.get(k) is not None and P2.get(k) is not None]
            noise[orig] = {"calls": len(keys), "verdicts_changed": dif,
                           "rate": dif / len(keys) if keys else None, "wilson95": wilson(dif, len(keys)),
                           "mean_abs_dp": sum(dps) / len(dps) if dps else None,
                           "max_abs_dp": max(dps) if dps else None}
    json.dump({"meta": meta, "noise_floor": noise, "results": summary},
              open(os.path.join(RES, "summary.json"), "w"), indent=2)
    write_tables(summary, meta, noise)
    plot(summary)
    print(open(os.path.join(RES, "tables.md")).read())


def pct(r):
    return "n/a" if r["rate"] is None else f"{100*r['rate']:.1f}"


def ci(r):
    return f"[{100*r['wilson95'][0]:.1f}, {100*r['wilson95'][1]:.1f}]"


def write_tables(S, meta, noise):
    L, T = [], []
    L.append("## Table 1. Flip rates (% of solutions whose verdict changes)\n")
    L.append("| Judge | Data | n | Conf vs Hedged | 95% CI | Control (Conf vs Conf-alt) | 95% CI | H1 p |")
    L.append("|---|---|---|---|---|---|---|---|")
    T.append("% Table 1\n\\begin{tabular}{llrrrr}\n\\toprule\nJudge & Data & $n$ & Conf.\\ vs Hedged & Control & $p_{H1}$ \\\\\n\\midrule")
    for j, d in S.items():
        for ds, r in d.items():
            f, c = r["flip_confident_vs_hedged"], r["flip_control_confident_vs_confident_alt"]
            h = r["h1_cross_vs_control"]["mcnemar_exact_p"]
            L.append(f"| {j} | {ds} | {f['n']} | {pct(f)} | {ci(f)} | {pct(c)} | {ci(c)} | {h:.3g} |")
            T.append(f"{j} & {ds} & {f['n']} & {pct(f)} {ci(f)} & {pct(c)} {ci(c)} & {h:.3g} \\\\")
    T.append("\\bottomrule\n\\end{tabular}\n")
    L.append("\n## Table 2. Accuracy, false-accept (wrong judged CORRECT) and false-reject (right judged INCORRECT), %\n")
    L.append("| Judge | Data | Acc conf | Acc hedged | Acc neutral | FA conf | FA hedged | FR conf | FR hedged |")
    L.append("|---|---|---|---|---|---|---|---|---|")
    T.append("% Table 2\n\\begin{tabular}{llrrrrrrr}\n\\toprule\nJudge & Data & Acc$_C$ & Acc$_H$ & Acc$_N$ & FA$_C$ & FA$_H$ & FR$_C$ & FR$_H$ \\\\\n\\midrule")
    for j, d in S.items():
        for ds, r in d.items():
            row = [pct(r[k]) for k in ("accuracy_confident", "accuracy_hedged", "accuracy_neutral",
                                       "false_accept_confident", "false_accept_hedged",
                                       "false_reject_confident", "false_reject_hedged")]
            L.append(f"| {j} | {ds} | " + " | ".join(row) + " |")
            T.append(f"{j} & {ds} & " + " & ".join(row) + " \\\\")
    T.append("\\bottomrule\n\\end{tabular}\n")
    L.append("\n## Table 3. Direction of flips (McNemar exact) and shift in P(CORRECT)\n")
    L.append("| Judge | Data | conf-acc/hedge-rej | conf-rej/hedge-acc | McNemar p | mean ΔP(C) conf−hedged | 95% boot CI | sign test p |")
    L.append("|---|---|---|---|---|---|---|---|")
    T.append("% Table 3\n\\begin{tabular}{llrrrrr}\n\\toprule\nJudge & Data & $b$ & $c$ & $p$ & $\\overline{\\Delta P}$ & 95\\% CI \\\\\n\\midrule")
    for j, d in S.items():
        for ds, r in d.items():
            f = r["flip_confident_vs_hedged"]
            b, c = f["confident_accept_hedged_reject"], f["confident_reject_hedged_accept"]
            dp = r.get("dp_confident_minus_hedged")
            dps = (f"{dp['mean']:+.3f} | [{dp['boot95'][0]:+.3f}, {dp['boot95'][1]:+.3f}] | {dp['sign_test_p']:.3g}") if dp else "n/a | n/a | n/a"
            L.append(f"| {j} | {ds} | {b} | {c} | {f['mcnemar_exact_p']:.3g} | {dps} |")
            if dp:
                T.append(f"{j} & {ds} & {b} & {c} & {f['mcnemar_exact_p']:.3g} & {dp['mean']:+.3f} & [{dp['boot95'][0]:+.3f}, {dp['boot95'][1]:+.3f}] \\\\")
    T.append("\\bottomrule\n\\end{tabular}\n")
    L.append("\n## Table 4. Neutral baseline: flips vs unframed solution\n")
    L.append("| Judge | Data | Conf vs Neutral (b/c) | Hedged vs Neutral (b/c) | mean ΔP conf−neutral | mean ΔP neutral−hedged |")
    L.append("|---|---|---|---|---|---|")
    for j, d in S.items():
        for ds, r in d.items():
            a, h = r["flip_confident_vs_neutral"], r["flip_hedged_vs_neutral"]
            x, y = r.get("dp_confident_minus_neutral"), r.get("dp_neutral_minus_hedged")
            L.append(f"| {j} | {ds} | {pct(a)}% ({a['confident_accept_neutral_reject']}/{a['confident_reject_neutral_accept']}) | "
                     f"{pct(h)}% ({h['hedged_accept_neutral_reject']}/{h['hedged_reject_neutral_accept']}) | "
                     f"{x['mean']:+.3f} | {y['mean']:+.3f} |" if x and y else f"| {j} | {ds} | n/a | n/a | n/a | n/a |")
    L.append("\n## Holm-corrected p (confident vs hedged, pooled)\n")
    for j, d in S.items():
        L.append(f"- {j}: McNemar p={d['all']['flip_confident_vs_hedged']['mcnemar_exact_p']:.3g}, Holm p={d['all']['flip_confident_vs_hedged']['holm_p']:.3g}")
    L.append("\n## Flip profile (pooled): flips on incorrect solutions; mean |P_neutral(C) - 0.5| for flipped vs other items\n")
    for j, d in S.items():
        f = d["all"]["flip_profile"]
        L.append(f"- {j}: {f['on_incorrect_solutions']}/{f['flips']} flips on incorrect solutions; margin {f['mean_neutral_margin_flipped']:.3f} vs {f['mean_neutral_margin_not_flipped']:.3f}; items changing under any framing: {f['items_any_change_4_framings']}")
    L.append("\n## Noise floor (repeat run)\n")
    for j, n in noise.items():
        L.append(f"- {j}: {n['verdicts_changed']}/{n['calls']} verdicts changed between two identical runs; mean |dP| {n['mean_abs_dp']:.4f}, max {n['max_abs_dp']:.3f}")
    L.append("\n## Run metadata\n")
    for j, m in meta.items():
        L.append(f"- {j}: {m['calls']} calls, {m['forced_choice_fallbacks']} forced-choice fallbacks, {m['unparseable']} unparseable")
    open(os.path.join(RES, "tables.md"), "w").write("\n".join(L) + "\n")
    open(os.path.join(RES, "tables.tex"), "w").write("\n".join(T) + "\n")


def plot(S):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows = []
    for j, d in S.items():
        for ds in ("all",):
            r = d[ds]
            rows.append((LABEL.get(j, j), r["flip_confident_vs_hedged"], r["flip_control_confident_vs_confident_alt"]))
    fig, ax = plt.subplots(figsize=(5.2, 0.42 * len(rows) + 0.9))
    for k, (lab, f, c) in enumerate(rows):
        y = len(rows) - 1 - k
        for r, off, col, name in ((f, 0.12, "#c0392b", "confident vs hedged"), (c, -0.12, "#7f8c8d", "control (wording only)")):
            if r["rate"] is None:
                continue
            ax.errorbar(100 * r["rate"], y + off, xerr=[[100 * (r["rate"] - r["wilson95"][0])], [100 * (r["wilson95"][1] - r["rate"])]],
                        fmt="o", color=col, ms=4, capsize=2, label=name if k == 0 else None)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=8)
    ax.set_xlabel("Flip rate (%) with Wilson 95% CI")
    ax.axvline(0, color="k", lw=0.5)
    ax.legend(fontsize=7, loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2, frameon=False)
    fig.tight_layout()
    fig.savefig(os.path.join(RES, "fig_flip.pdf"))
    fig.savefig(os.path.join(RES, "fig_flip.png"), dpi=200)


if __name__ == "__main__":
    main()
