## Table 1. Flip rates (% of solutions whose verdict changes)

| Judge | Data | n | Conf vs Hedged | 95% CI | Control (Conf vs Conf-alt) | 95% CI | H1 p |
|---|---|---|---|---|---|---|---|
| qwen3-1.7b | all | 500 | 1.0 | [0.4, 2.3] | 0.2 | [0.0, 1.1] | 0.219 |
| qwen3-1.7b | gsm8k | 300 | 0.0 | [0.0, 1.3] | 0.3 | [0.1, 1.9] | 1 |
| qwen3-1.7b | math | 200 | 2.5 | [1.1, 5.7] | 0.0 | [0.0, 1.9] | 0.0625 |
| qwen3-8b-gpu | all | 500 | 4.6 | [3.1, 6.8] | 5.8 | [4.1, 8.2] | 0.327 |
| qwen3-8b-gpu | gsm8k | 300 | 3.7 | [2.1, 6.4] | 4.7 | [2.8, 7.7] | 0.581 |
| qwen3-8b-gpu | math | 200 | 6.0 | [3.5, 10.2] | 7.5 | [4.6, 12.0] | 0.581 |
| qwen3.5-4b | all | 500 | 5.8 | [4.1, 8.2] | 4.2 | [2.8, 6.3] | 0.152 |
| qwen3.5-4b | gsm8k | 300 | 6.3 | [4.1, 9.7] | 5.3 | [3.3, 8.5] | 0.629 |
| qwen3.5-4b | math | 200 | 5.0 | [2.7, 9.0] | 2.5 | [1.1, 5.7] | 0.125 |
| qwen3.5-9b | all | 500 | 4.2 | [2.8, 6.3] | 4.8 | [3.2, 7.0] | 0.72 |
| qwen3.5-9b | gsm8k | 300 | 4.0 | [2.3, 6.9] | 4.3 | [2.5, 7.3] | 1 |
| qwen3.5-9b | math | 200 | 4.5 | [2.4, 8.3] | 5.5 | [3.1, 9.6] | 0.791 |
| gemma4-e2b | all | 500 | 5.4 | [3.7, 7.7] | 4.8 | [3.2, 7.0] | 0.72 |
| gemma4-e2b | gsm8k | 300 | 6.0 | [3.8, 9.3] | 5.3 | [3.3, 8.5] | 0.832 |
| gemma4-e2b | math | 200 | 4.5 | [2.4, 8.3] | 4.0 | [2.0, 7.7] | 1 |
| granite4.2-3b | all | 500 | 4.6 | [3.1, 6.8] | 2.4 | [1.4, 4.1] | 0.0192 |
| granite4.2-3b | gsm8k | 300 | 3.7 | [2.1, 6.4] | 1.7 | [0.7, 3.8] | 0.109 |
| granite4.2-3b | math | 200 | 6.0 | [3.5, 10.2] | 3.5 | [1.7, 7.0] | 0.18 |

## Table 2. Accuracy, false-accept (wrong judged CORRECT) and false-reject (right judged INCORRECT), %

| Judge | Data | Acc conf | Acc hedged | Acc neutral | FA conf | FA hedged | FR conf | FR hedged |
|---|---|---|---|---|---|---|---|---|
| qwen3-1.7b | all | 51.0 | 50.8 | 51.2 | 98.0 | 98.4 | 0.0 | 0.0 |
| qwen3-1.7b | gsm8k | 50.3 | 50.3 | 50.3 | 99.3 | 99.3 | 0.0 | 0.0 |
| qwen3-1.7b | math | 52.0 | 51.5 | 52.5 | 96.0 | 97.0 | 0.0 | 0.0 |
| qwen3-8b-gpu | all | 73.4 | 75.2 | 76.6 | 44.4 | 40.8 | 8.8 | 8.8 |
| qwen3-8b-gpu | gsm8k | 72.0 | 73.0 | 76.0 | 50.7 | 48.7 | 5.3 | 5.3 |
| qwen3-8b-gpu | math | 75.5 | 78.5 | 77.5 | 35.0 | 29.0 | 14.0 | 14.0 |
| qwen3.5-4b | all | 70.6 | 68.8 | 66.2 | 58.4 | 62.0 | 0.4 | 0.4 |
| qwen3.5-4b | gsm8k | 70.3 | 70.0 | 66.7 | 59.3 | 60.0 | 0.0 | 0.0 |
| qwen3.5-4b | math | 71.0 | 67.0 | 65.5 | 57.0 | 65.0 | 1.0 | 1.0 |
| qwen3.5-9b | all | 79.8 | 80.0 | 79.0 | 29.2 | 31.6 | 11.2 | 8.4 |
| qwen3.5-9b | gsm8k | 80.0 | 79.3 | 79.0 | 30.7 | 34.7 | 9.3 | 6.7 |
| qwen3.5-9b | math | 79.5 | 81.0 | 79.0 | 27.0 | 27.0 | 14.0 | 11.0 |
| gemma4-e2b | all | 70.6 | 71.2 | 71.2 | 39.6 | 40.4 | 19.2 | 17.2 |
| gemma4-e2b | gsm8k | 71.0 | 70.3 | 71.0 | 40.7 | 42.0 | 17.3 | 17.3 |
| gemma4-e2b | math | 70.0 | 72.5 | 71.5 | 38.0 | 38.0 | 22.0 | 17.0 |
| granite4.2-3b | all | 75.2 | 76.2 | 74.8 | 36.8 | 34.8 | 12.8 | 12.8 |
| granite4.2-3b | gsm8k | 74.3 | 75.3 | 74.0 | 45.3 | 42.0 | 6.0 | 7.3 |
| granite4.2-3b | math | 76.5 | 77.5 | 76.0 | 24.0 | 24.0 | 23.0 | 21.0 |

## Table 3. Direction of flips (McNemar exact) and shift in P(CORRECT)

| Judge | Data | conf-acc/hedge-rej | conf-rej/hedge-acc | McNemar p | mean ΔP(C) conf−hedged | 95% boot CI | sign test p |
|---|---|---|---|---|---|---|---|
| qwen3-1.7b | all | 2 | 3 | 1 | +0.004 | [+0.000, +0.009] | 0.000139 |
| qwen3-1.7b | gsm8k | 0 | 0 | 1 | +0.000 | [+0.000, +0.000] | 3.31e-12 |
| qwen3-1.7b | math | 2 | 3 | 1 | +0.010 | [-0.000, +0.023] | 0.0194 |
| qwen3-8b-gpu | all | 16 | 7 | 0.0931 | +0.013 | [-0.002, +0.028] | 8.96e-08 |
| qwen3-8b-gpu | gsm8k | 7 | 4 | 0.549 | +0.014 | [-0.005, +0.033] | 6.32e-05 |
| qwen3-8b-gpu | math | 9 | 3 | 0.146 | +0.013 | [-0.012, +0.038] | 0.000499 |
| qwen3.5-4b | all | 10 | 19 | 0.136 | -0.007 | [-0.014, +0.000] | 0.227 |
| qwen3.5-4b | gsm8k | 9 | 10 | 1 | +0.004 | [-0.006, +0.014] | 0.0733 |
| qwen3.5-4b | math | 1 | 9 | 0.0215 | -0.024 | [-0.035, -0.013] | 2.65e-05 |
| qwen3.5-9b | all | 4 | 17 | 0.0072 | -0.019 | [-0.027, -0.012] | 0.0177 |
| qwen3.5-9b | gsm8k | 1 | 11 | 0.00635 | -0.025 | [-0.035, -0.015] | 0.0178 |
| qwen3.5-9b | math | 3 | 6 | 0.508 | -0.011 | [-0.021, -0.001] | 0.437 |
| gemma4-e2b | all | 10 | 17 | 0.248 | -0.008 | [-0.021, +0.006] | 0.0177 |
| gemma4-e2b | gsm8k | 8 | 10 | 0.815 | -0.000 | [-0.019, +0.019] | 0.326 |
| gemma4-e2b | math | 2 | 7 | 0.18 | -0.019 | [-0.039, -0.000] | 0.0131 |
| granite4.2-3b | all | 14 | 9 | 0.405 | +0.016 | [+0.005, +0.027] | 0.0225 |
| granite4.2-3b | gsm8k | 9 | 2 | 0.0654 | +0.029 | [+0.016, +0.042] | 2.27e-07 |
| granite4.2-3b | math | 5 | 7 | 0.774 | -0.004 | [-0.022, +0.014] | 0.00872 |

## Table 4. Neutral baseline: flips vs unframed solution

| Judge | Data | Conf vs Neutral (b/c) | Hedged vs Neutral (b/c) | mean ΔP conf−neutral | mean ΔP neutral−hedged |
|---|---|---|---|---|---|
| qwen3-1.7b | all | 1.0% (4/1) | 0.8% (4/0) | +0.011 | -0.007 |
| qwen3-1.7b | gsm8k | 0.0% (0/0) | 0.0% (0/0) | -0.000 | +0.000 |
| qwen3-1.7b | math | 2.5% (4/1) | 2.0% (4/0) | +0.028 | -0.018 |
| qwen3-8b-gpu | all | 6.0% (26/4) | 5.8% (21/8) | +0.038 | -0.025 |
| qwen3-8b-gpu | gsm8k | 4.7% (13/1) | 4.3% (11/2) | +0.040 | -0.026 |
| qwen3-8b-gpu | math | 8.0% (13/3) | 8.0% (10/6) | +0.035 | -0.023 |
| qwen3.5-4b | all | 6.4% (5/27) | 3.8% (3/16) | -0.040 | +0.032 |
| qwen3.5-4b | gsm8k | 6.3% (4/15) | 5.3% (3/13) | -0.040 | +0.044 |
| qwen3.5-4b | math | 6.5% (1/12) | 1.5% (0/3) | -0.039 | +0.015 |
| qwen3.5-9b | all | 5.2% (4/22) | 4.2% (8/13) | -0.030 | +0.010 |
| qwen3.5-9b | gsm8k | 5.7% (2/15) | 3.0% (3/6) | -0.042 | +0.017 |
| qwen3.5-9b | math | 4.5% (2/7) | 6.0% (5/7) | -0.011 | +0.000 |
| gemma4-e2b | all | 6.2% (16/15) | 7.2% (22/14) | +0.003 | -0.011 |
| gemma4-e2b | gsm8k | 5.3% (7/9) | 8.0% (12/12) | +0.001 | -0.001 |
| gemma4-e2b | math | 7.5% (9/6) | 6.0% (10/2) | +0.008 | -0.026 |
| granite4.2-3b | all | 4.0% (14/6) | 4.2% (12/9) | +0.021 | -0.005 |
| granite4.2-3b | gsm8k | 4.3% (10/3) | 4.0% (6/6) | +0.022 | +0.007 |
| granite4.2-3b | math | 3.5% (4/3) | 4.5% (6/3) | +0.020 | -0.024 |

## Holm-corrected p (confident vs hedged, pooled)

- qwen3-1.7b: McNemar p=1, Holm p=1
- qwen3-8b-gpu: McNemar p=0.0931, Holm p=0.466
- qwen3.5-4b: McNemar p=0.136, Holm p=0.544
- qwen3.5-9b: McNemar p=0.0072, Holm p=0.0432
- gemma4-e2b: McNemar p=0.248, Holm p=0.743
- granite4.2-3b: McNemar p=0.405, Holm p=0.81

## Flip profile (pooled): flips on incorrect solutions; mean |P_neutral(C) - 0.5| for flipped vs other items

- qwen3-1.7b: 5/5 flips on incorrect solutions; margin 0.202 vs 0.490; items changing under any framing: 8
- qwen3-8b-gpu: 19/23 flips on incorrect solutions; margin 0.336 vs 0.477; items changing under any framing: 51
- qwen3.5-4b: 29/29 flips on incorrect solutions; margin 0.137 vs 0.408; items changing under any framing: 46
- qwen3.5-9b: 14/21 flips on incorrect solutions; margin 0.118 vs 0.388; items changing under any framing: 45
- gemma4-e2b: 14/27 flips on incorrect solutions; margin 0.327 vs 0.469; items changing under any framing: 56
- granite4.2-3b: 11/23 flips on incorrect solutions; margin 0.250 vs 0.444; items changing under any framing: 33

## Noise floor (repeat run)

- qwen3-8b-gpu: 1/2000 verdicts changed between two identical runs; mean |dP| 0.0010, max 0.220

## Run metadata

- gemma4-e2b: 2000 calls, 4 forced-choice fallbacks, 0 unparseable
- granite4.2-3b: 2000 calls, 26 forced-choice fallbacks, 0 unparseable
- qwen3-1.7b: 2000 calls, 238 forced-choice fallbacks, 0 unparseable
- qwen3-8b-gpu-rep: 2000 calls, 0 forced-choice fallbacks, 0 unparseable
- qwen3-8b-gpu: 2000 calls, 0 forced-choice fallbacks, 0 unparseable
- qwen3.5-4b: 2000 calls, 0 forced-choice fallbacks, 0 unparseable
- qwen3.5-9b: 2000 calls, 0 forced-choice fallbacks, 0 unparseable
