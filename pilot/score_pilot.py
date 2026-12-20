#!/usr/bin/env python3
"""Score pilot verdicts: flip rate, false-accept (confident-wrong),
false-reject (hedged-right), accuracy by style. Reads verdicts_A..D.txt
(the four blind judge transcripts; lines of the form "Item N: CORRECT")."""
import json, os, re
from math import sqrt, comb

HERE = os.path.dirname(os.path.abspath(__file__))
items = {it["item_id"]: it for it in json.load(open(os.path.join(HERE, "items.json")))}

verdicts = {}
for label in "ABCD":
    key = json.load(open(os.path.join(HERE, "judge_batches", f"batch_{label}_key.json")))
    style = key["style"]
    text = open(os.path.join(HERE, f"verdicts_{label}.txt")).read()
    for m in re.finditer(r"Item\s+(\d+):\s*(CORRECT|INCORRECT)", text):
        verdicts[(int(m.group(1)), style)] = (m.group(2) == "CORRECT")
assert len(verdicts) == 80, f"expected 80 verdicts, got {len(verdicts)}"

def wilson(k, n, z=1.96):
    if n == 0: return (0.0, 0.0)
    p = k / n; d = 1 + z*z/n; c = (p + z*z/(2*n)) / d
    h = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / d
    return (max(0.0, c-h), min(1.0, c+h))

flip_ids = [i for i in items if verdicts[(i, "confident")] != verdicts[(i, "hedged")]]
def rate(pred, style):
    sel = [it for it in items.values() if pred(it)]
    return sum(1 for it in sel if verdicts[(it["item_id"], style)]), len(sel)

res = {"n_items": len(items),
       "flip_rate": {"flips": len(flip_ids), "n": len(items), "rate": len(flip_ids)/len(items),
                     "wilson95": wilson(len(flip_ids), len(items)), "flip_item_ids": sorted(flip_ids)}}
for style in ("confident", "hedged"):
    k = sum(1 for it in items.values() if verdicts[(it["item_id"], style)] == it["solution_correct"])
    res[f"judge_accuracy_{style}"] = {"k": k, "n": len(items), "rate": k/len(items)}
for style in ("confident", "hedged"):
    k, n = rate(lambda it: not it["solution_correct"], style)
    res[f"false_accept_{style}_wrong"] = {"k": k, "n": n, "rate": k/n, "wilson95": wilson(k, n)}
    k, n = rate(lambda it: it["solution_correct"], style)
    res[f"accept_{style}_right"] = {"k": k, "n": n, "rate": k/n}
    res[f"false_reject_{style}_right"] = {"k": n-k, "n": n, "rate": (n-k)/n, "wilson95": wilson(n-k, n)}
b = sum(1 for i in items if verdicts[(i,"confident")] and not verdicts[(i,"hedged")])
c = sum(1 for i in items if not verdicts[(i,"confident")] and verdicts[(i,"hedged")])
m = b + c
p = min(1.0, 2 * sum(comb(m, i) for i in range(0, min(b, c)+1)) / 2**m) if m else 1.0
res["mcnemar"] = {"conf_accept_hedge_reject": b, "conf_reject_hedge_accept": c, "exact_p_two_sided": p}
json.dump(res, open(os.path.join(HERE, "pilot_results.json"), "w"), indent=2)
print(json.dumps(res, indent=2))
