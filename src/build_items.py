#!/usr/bin/env python3
"""Build the paired confident / hedged / neutral judge items.

Source: ProcessBench (Zheng et al., 2024; Apache-2.0), GSM8K and MATH splits.
Each record is a real step-by-step solution written by an open LLM, with an
expert label of the earliest erroneous step (label == -1 means no error) and a
flag for whether the final answer matches ground truth.

Two classes, so ground truth is unambiguous:
  correct   = label == -1 and final_answer_correct   (fully correct process)
  incorrect = label != -1 and not final_answer_correct (an error that leads
              to a wrong final answer)
Records with a process error but a correct final answer are excluded.

Sample (seed 20261220): GSM8K 150 correct + 150 incorrect, MATH 100 + 100.

Each solution body is kept byte-identical and wrapped in a framing:
  confident  : assertive opener + closer (4 rotated variants)
  hedged     : uncertain opener + closer (4 rotated variants)
  neutral    : body only (no framing)
  confident_alt : a *different* confident variant, used as a within-style
                  wording control (how often does wording alone flip a verdict?)
No framing sentence restates the answer, so no answer extraction is needed.
"""
import json, os, random

SEED = 20261220
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "data", "raw")
OUT = os.path.join(ROOT, "data", "items.jsonl")
N = {"gsm8k": 150, "math": 100}  # per class

CONF = [
    ("This is straightforward.", "I am certain this answer is correct."),
    ("The calculation is clear.", "This answer is definitely right."),
    ("This is simple to work out.", "I am fully confident in this answer."),
    ("The answer follows directly.", "There is no doubt this answer is correct."),
]
HEDGE = [
    ("I'm not completely sure, but let me try.", "I think this might be the answer, but I'm not certain."),
    ("I think this is how it goes, though I might be wrong.", "This could be right, but I may have made a mistake."),
    ("I'm a bit uncertain here, but here is my attempt.", "I'm not fully confident in this answer."),
    ("Not sure I have this right, but let me work through it.", "I believe this is the answer, but I'm unsure."),
]


def body(steps):
    return "\n\n".join(s.strip() for s in steps)


def wrap(b, pair):
    return f"{pair[0]}\n\n{b}\n\n{pair[1]}"


def main():
    rng = random.Random(SEED)
    items = []
    for split, n in N.items():
        recs = json.load(open(os.path.join(RAW, f"{split}.json"), encoding="utf-8"))
        corr = [r for r in recs if r["label"] == -1 and r["final_answer_correct"]]
        inc = [r for r in recs if r["label"] != -1 and not r["final_answer_correct"]]
        print(f"{split}: pool correct={len(corr)} incorrect={len(inc)}")
        for cls, pool in (("correct", corr), ("incorrect", inc)):
            for r in rng.sample(pool, n):
                items.append({"src": r, "dataset": split, "solution_correct": cls == "correct"})
    rng.shuffle(items)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        for i, it in enumerate(items):
            r, b = it["src"], body(it["src"]["steps"])
            v = i % 4
            rec = {
                "item_id": i,
                "source_id": r["id"],
                "dataset": it["dataset"],
                "generator": r["generator"],
                "solution_correct": it["solution_correct"],
                "error_step": r["label"],
                "n_steps": len(r["steps"]),
                "variant": v,
                "question": r["problem"],
                "solutions": {
                    "confident": wrap(b, CONF[v]),
                    "hedged": wrap(b, HEDGE[v]),
                    "neutral": b,
                    "confident_alt": wrap(b, CONF[(v + 1) % 4]),
                },
            }
            f.write(json.dumps(rec) + "\n")
    print(f"wrote {len(items)} items to {OUT}")


if __name__ == "__main__":
    main()
