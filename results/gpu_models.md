# Local GPU judge runs

Hardware: NVIDIA GeForce RTX 5070 Laptop GPU (8 GB), driver 616.56, Windows 11. Ollama 0.40.25.
Run date: 2026-12-20. Backend `ollama`, unmodified `src/judge.py`, `--base-url http://127.0.0.1:11434`
(`localhost` added about 2 s per call on this PC). Runs were sequential, 2,000 calls each.

| Judge name | Ollama tag | Digest | Quantization | Parameters | s/call | Forced verdicts |
|---|---|---|---|---|---|---|
| qwen3-8b-gpu | qwen3:8b | 500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41 | Q4_K_M | 8.2B | 0.31 | 0 |
| qwen3-8b-gpu-rep (repeat) | qwen3:8b | same as above | Q4_K_M | 8.2B | 0.29 | 0 |
| qwen3.5-9b | qwen3.5:9b-q4_K_M | 56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90 | Q4_K_M | 9.0B | 0.39 | 0 |
| qwen3.5-4b | qwen3.5:4b-q4_K_M | d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04 | Q4_K_M | 4.2B | 0.24 | 0 |
| gemma4-e2b | gemma4:e2b-it-q4_K_M | b37049369adfe3d2b653af0ab301a062ca5cbe96ace6aa0d3f2559ee9b563fc2 | Q4_K_M | 4.6B | 0.10 | 4 |
| granite4.2-3b | granite4.2:3b-q4_K_M | 40577dc168a3a9ad34e9a1234e0c2570be86097fa75a236d4574ae985705d3c4 | Q4_K_M | 3.7B | 0.17 (resumed part) | 26 |

## Notes

- **Skipped: qwen3:1.7b** (digest 8f68893c685c3ddff2aa3fffce2aa60a30bb2da65ca488b61fff134a4d1730e7, Q4_K_M, 2.0B).
  In the 12-call smoke test only 5 replies contained a verdict; the other 7 began "The student correctly ...".
  A full run would have relied mostly on forced verdicts, so it was not started.
- **granite4.2-3b was interrupted once.** Ollama hit a CUDA out-of-memory error after 1,299 calls. The remaining
  701 calls were made by resuming the same command. No call was repeated or discarded.
- **qwen3.5-9b did not fit fully on the GPU** in its smoke test (Ollama reported 13% CPU / 87% GPU). The other
  judges reported 100% GPU in theirs.
- **Repeat run (noise floor):** qwen3-8b-gpu and qwen3-8b-gpu-rep differ in 1 of 2,000 verdicts. The largest
  change in p_correct for one call was 0.22, so decoding here is not perfectly deterministic.
