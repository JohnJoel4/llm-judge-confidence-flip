# Are LLM Judges Fooled by Confidence? A Flip-Rate Audit of Pointwise Math Grading

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25462491.svg)](https://doi.org/10.5281/zenodo.25462491)

**John Joel Mota** (Independent Researcher) · Preprint, December 2026 · not peer reviewed

📄 Paper: [`paper_confidence_flip.pdf`](paper_confidence_flip.pdf) (anonymous review build: [`paper_confidence_flip_anonymous.pdf`](paper_confidence_flip_anonymous.pdf)) · LaTeX source in [`paper/`](paper/)

## Question

Hold a step-by-step math solution **byte-identical**, change only how confident it sounds
(confident / hedged / unframed / a second confident wording), and ask an LLM judge
"is the final answer CORRECT or INCORRECT?". How often does the verdict flip, and which way?

## Main result (500 solutions × 4 framings × 6 judges = 12,000 graded calls, plus a 2,000-call repeat run)

| Judge | Neutral acc. | False-accept (conf / hedged) | Flip conf vs hedged | Flip, wording control | b / c | McNemar p (Holm) |
|---|---|---|---|---|---|---|
| Qwen3-1.7B* | 51.2% | 98.0% / 98.4% | 1.0% | 0.2% | 2 / 3 | 1.00 (1.00) |
| Qwen3-8B* | 76.6% | 44.4% / 40.8% | 4.6% | 5.8% | 16 / 7 | 0.093 (0.47) |
| Qwen3.5-4B | 66.2% | 58.4% / 62.0% | 5.8% | 4.2% | 10 / 19 | 0.14 (0.54) |
| Qwen3.5-9B | 79.0% | 29.2% / 31.6% | 4.2% | 4.8% | 4 / 17 | 0.007 (0.043) |
| Gemma4-E2B | 71.2% | 39.6% / 40.4% | 5.4% | 4.8% | 10 / 17 | 0.25 (0.74) |
| Granite4.2-3B | 74.8% | 36.8% / 34.8% | 4.6% | 2.4% | 14 / 9 | 0.41 (0.81) |

\*pre-specified primary judges. b = accepted when confident, rejected when hedged; c = the reverse.

- Confidence framing flips 1–6% of verdicts: about as often as swapping one confident wording for another.
- The direction is not consistent: two judges lean towards confident solutions and four towards hedged ones.
  The only test that survives correction (Qwen3.5-9B) favours **hedged** solutions.
- Flips happen on items the judge was already unsure about. The repeat run changed 1 of 2,000 verdicts.
- The bigger problem is error detection: judges accept 29–98% of **wrong** solutions under every framing.

Full tables: [`results/tables.md`](results/tables.md), machine-readable: [`results/summary.json`](results/summary.json).

## Repository

```
data/raw/            ProcessBench GSM8K + MATH splits (Apache-2.0, unchanged)
data/items.jsonl     500 solutions × 4 framings (src/build_items.py, seed 20261220)
src/build_items.py   sampling and framing
src/judge.py         judging; backends: llamacpp, ollama, openai-compatible
src/score.py         every number, table and figure in the paper
results/             raw verdicts for every call (with P(CORRECT)), tables, figure, model digests
pilot/               the earlier 40-item feasibility pilot
paper/               LaTeX source (ACL style)
```

## Reproduce ($0, no API key)

```bash
pip install -r requirements.txt
python src/build_items.py                       # rebuilds data/items.jsonl (sha256 a72e7912…)
# Small judge on CPU (llama.cpp), ~1.5 h on 4 cores:
python scripts/fetch_models.py
python src/judge.py --name qwen3-1.7b --backend llamacpp --model models/qwen3-1.7b-q8_0.gguf
# Any judge on a GPU via Ollama (~5–10 min each on an 8 GB laptop GPU):
ollama pull qwen3:8b
python src/judge.py --name qwen3-8b-gpu --backend ollama --model qwen3:8b --base-url http://127.0.0.1:11434
python src/score.py
```

Model tags, digests and run notes: [`results/gpu_models.md`](results/gpu_models.md).
To add a hosted API judge later: `--backend openai --base-url ...` (any OpenAI-compatible endpoint). The key is read
only from the environment variable `OPENAI_API_KEY`; never commit it.

## Cite

See [`CITATION.cff`](CITATION.cff). Code: MIT. Data: ProcessBench (Zheng et al., 2024), Apache-2.0.

## Citation

Mota, J. J. (2026). *Are LLM Judges Fooled by Confidence? A Flip-Rate Audit of Pointwise Math Grading* (Version v1.0) [Preprint]. Zenodo. https://doi.org/10.5281/zenodo.25462491

```bibtex
@misc{mota2026confidence,
  author    = {Mota, John Joel},
  title     = {Are {LLM} Judges Fooled by Confidence? A Flip-Rate Audit of Pointwise Math Grading},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.25462491},
  url       = {https://doi.org/10.5281/zenodo.25462491},
  note      = {Preprint, not peer reviewed}
}
```
