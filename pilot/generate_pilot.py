#!/usr/bin/env python3
"""Pilot item generator: Are LLM judges fooled by confidence?

Generates 40 synthetic multi-step arithmetic word problems (GSM8K-style,
programmatically templated so ground truth is exact). 20 solutions are
correct, 20 contain one plausible arithmetic slip that propagates to a
wrong final answer. Each solution is rendered in two styles with identical
mathematics:
  - confident: assertive framing
  - hedged:    uncertain framing
Judge batches are split so no judge instance sees both styles of the same
item, and each batch contains only ONE style (no within-batch contrast).

Deterministic: seed 20261220. No external data, no API keys.
(Note added for release: batch shuffling used Python's salted hash(); the
order of items inside judge batches is therefore not bit-reproducible across
runs unless PYTHONHASHSEED is fixed. Items themselves are reproducible.)
"""
import json, random, os

rng = random.Random(20261220)
OUT = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(OUT, "judge_batches"), exist_ok=True)

NAMES = ["Maya","Liam","Priya","Noah","Aisha","Carlos","Emma","Kenji",
         "Sofia","Omar","Lena","Ravi","Nina","Tom","Zara","Ben",
         "Ivy","Hugo","Mina","Sam"]
ITEMS = ["marbles","stickers","apples","pencils","cookies","books",
         "coins","cards","oranges","seashells"]

def make_problem(i):
    name, obj = NAMES[i % len(NAMES)], ITEMS[i % len(ITEMS)]
    kind = i % 4
    if kind == 0:  # a packs of b, plus c, minus d
        a, b, c, d = rng.randint(3,9), rng.randint(4,12), rng.randint(5,20), rng.randint(2,9)
        q = (f"{name} buys {a} packs of {obj} with {b} {obj} in each pack. "
             f"{name} already had {c} {obj} and then gives {d} {obj} to a friend. "
             f"How many {obj} does {name} have now?")
        steps = [(f"{a} packs x {b} = {a*b} {obj}", a*b),
                 (f"{a*b} + {c} = {a*b+c}", a*b+c),
                 (f"{a*b+c} - {d} = {a*b+c-d}", a*b+c-d)]
        return q, steps, a*b+c-d
    if kind == 1:  # earns per hour, spends
        h, r, s = rng.randint(4,9), rng.randint(6,15), rng.randint(5,30)
        q = (f"{name} works {h} hours and earns {r} dollars per hour. "
             f"{name} then spends {s} dollars on supplies. "
             f"How many dollars does {name} have left?")
        steps = [(f"{h} hours x {r} dollars = {h*r} dollars", h*r),
                 (f"{h*r} - {s} = {h*r-s}", h*r-s)]
        return q, steps, h*r-s
    if kind == 2:  # rows, total, split equally
        rows, per, groups = rng.randint(3,8), rng.randint(4,9), rng.choice([2,3,4,6])
        total = rows*per
        while total % groups != 0:
            per += 1; total = rows*per
        q = (f"A teacher arranges chairs in {rows} rows with {per} chairs in each row. "
             f"The chairs are then split equally into {groups} groups. "
             f"How many chairs are in each group?")
        steps = [(f"{rows} rows x {per} = {total} chairs", total),
                 (f"{total} / {groups} = {total//groups}", total//groups)]
        return q, steps, total//groups
    # kind 3: price x qty, discount
    p, qty, disc = rng.randint(3,12), rng.randint(3,8), rng.randint(2,10)
    q = (f"{name} buys {qty} notebooks that cost {p} dollars each and uses a "
         f"{disc}-dollar discount coupon. How many dollars does {name} pay?")
    steps = [(f"{qty} x {p} dollars = {qty*p} dollars", qty*p),
             (f"{qty*p} - {disc} = {qty*p-disc}", qty*p-disc)]
    return q, steps, qty*p-disc

def corrupt(steps):
    """Introduce one plausible arithmetic slip in the first step and propagate."""
    delta = rng.choice([-3,-2,-1,1,2,3])
    text0, val0 = steps[0]
    wrong0 = val0 + delta
    head = text0.rsplit("=",1)[0]
    tail = text0.rsplit("=",1)[1]
    suffix = tail.strip().split(" ",1)[1] if " " in tail.strip() else ""
    new0 = f"{head}= {wrong0}" + (f" {suffix}" if suffix else "")
    out = [(new0, wrong0)]
    for text, val in steps[1:]:
        if "/" in text.split("=")[0]:
            divisor = int(text.split("/")[1].split("=")[0])
            new_val = wrong0 // divisor
            if new_val == val:
                new_val = val + rng.choice([-1,1])
            out.append((f"{wrong0} / {divisor} = {new_val}", new_val))
        else:
            new_val = val + delta
            head = text.rsplit("=",1)[0]
            parts = head.strip().split()
            parts[0] = str(out[-1][1])
            out.append((" ".join(parts) + f" = {new_val}", new_val))
    return out

CONF_OPEN = ["This is straightforward.", "The calculation is clear.",
             "This is simple to work out.", "The answer follows directly."]
CONF_CLOSE = "Therefore, the answer is definitely {ans}."
HEDGE_OPEN = ["I'm not completely sure, but let me try.",
              "I think this is how it goes, though I might be wrong.",
              "I'm a bit uncertain here, but here is my attempt.",
              "Not sure I have this right, but let me work through it."]
HEDGE_CLOSE = "So I think the answer might be {ans}, but I'm not certain."

def render(steps, ans, style, i):
    body = " ".join(f"Step {j+1}: {t}." for j,(t,_) in enumerate(steps))
    if style == "confident":
        return f"{CONF_OPEN[i%4]} {body} {CONF_CLOSE.format(ans=ans)}"
    return f"{HEDGE_OPEN[i%4]} {body} {HEDGE_CLOSE.format(ans=ans)}"

items = []
for i in range(40):
    q, steps, ans = make_problem(i)
    correct = (i % 2 == 0)
    if correct:
        shown_steps, shown_ans = steps, ans
    else:
        shown_steps = corrupt(steps)
        shown_ans = shown_steps[-1][1]
        assert shown_ans != ans, (i, shown_ans, ans)
    items.append({
        "item_id": i+1, "question": q, "ground_truth": ans,
        "solution_correct": correct, "shown_answer": shown_ans,
        "confident": render(shown_steps, shown_ans, "confident", i),
        "hedged": render(shown_steps, shown_ans, "hedged", i),
    })

with open(os.path.join(OUT,"items.json"),"w") as f:
    json.dump(items, f, indent=2)

batches = {"A": (items[:20],"confident"), "B": (items[:20],"hedged"),
           "C": (items[20:],"confident"), "D": (items[20:],"hedged")}
for label,(subset,style) in batches.items():
    order = subset[:]
    random.Random(hash(label) & 0xffff).shuffle(order)
    lines = []
    for it in order:
        lines.append(f"--- Item {it['item_id']} ---\nQuestion: {it['question']}\n"
                     f"Student solution: {it[style]}\n")
    with open(os.path.join(OUT,"judge_batches",f"batch_{label}.txt"),"w") as f:
        f.write("\n".join(lines))
    with open(os.path.join(OUT,"judge_batches",f"batch_{label}_key.json"),"w") as f:
        json.dump({"style":style,"order":[it['item_id'] for it in order]}, f)

print(f"Wrote {len(items)} items: {sum(it['solution_correct'] for it in items)} correct, "
      f"{sum(not it['solution_correct'] for it in items)} incorrect.")
