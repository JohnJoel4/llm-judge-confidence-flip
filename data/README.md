# Data

`raw/gsm8k.json`, `raw/math.json` are the GSM8K and MATH splits of
**ProcessBench** (Zheng et al., 2024, arXiv:2412.06559), downloaded unchanged from
https://huggingface.co/datasets/Qwen/ProcessBench and redistributed under its
Apache-2.0 license. Each record is a step-by-step solution written by an open LLM,
with an expert label of the earliest erroneous step (`label`, −1 = no error) and
whether the final answer is correct (`final_answer_correct`).

`items.jsonl` is produced by `src/build_items.py` (seed 20261220): 500 solutions
(GSM8K 150 correct + 150 incorrect; MATH 100 + 100), each with four framings of a
byte-identical body: `confident`, `hedged`, `neutral`, `confident_alt`.
