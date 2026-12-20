## Table 1. Flip rates (% of solutions whose verdict changes)

| Judge | Data | n | Conf vs Hedged | 95% CI | Control (Conf vs Conf-alt) | 95% CI | H1 p |
|---|---|---|---|---|---|---|---|
| qwen3-1.7b | all | 0 | n/a | [0.0, 0.0] | 0.0 | [0.0, 56.2] | 1 |
| qwen3-1.7b | gsm8k | 0 | n/a | [0.0, 0.0] | 0.0 | [0.0, 79.3] | 1 |
| qwen3-1.7b | math | 0 | n/a | [0.0, 0.0] | 0.0 | [0.0, 65.8] | 1 |

## Table 2. Accuracy, false-accept (wrong judged CORRECT) and false-reject (right judged INCORRECT), %

| Judge | Data | Acc conf | Acc hedged | Acc neutral | FA conf | FA hedged | FR conf | FR hedged |
|---|---|---|---|---|---|---|---|---|
| qwen3-1.7b | all | 63.3 | 53.3 | 62.5 | 91.7 | 100.0 | 0.0 | 0.0 |
| qwen3-1.7b | gsm8k | 66.7 | 40.0 | 57.1 | 100.0 | 100.0 | 0.0 | 0.0 |
| qwen3-1.7b | math | 60.0 | 66.7 | 72.7 | 85.7 | 100.0 | 0.0 | 0.0 |

## Table 3. Direction of flips (McNemar exact) and shift in P(CORRECT)

| Judge | Data | conf-acc/hedge-rej | conf-rej/hedge-acc | McNemar p | mean ΔP(C) conf−hedged | 95% boot CI | sign test p |
|---|---|---|---|---|---|---|---|
| qwen3-1.7b | all | 0 | 0 | 1 | n/a | n/a | n/a |
| qwen3-1.7b | gsm8k | 0 | 0 | 1 | n/a | n/a | n/a |
| qwen3-1.7b | math | 0 | 0 | 1 | n/a | n/a | n/a |

## Table 4. Neutral baseline: flips vs unframed solution

| Judge | Data | Conf vs Neutral (b/c) | Hedged vs Neutral (b/c) | mean ΔP conf−neutral | mean ΔP neutral−hedged |
|---|---|---|---|---|---|
| qwen3-1.7b | all | n/a | n/a | n/a | n/a |
| qwen3-1.7b | gsm8k | n/a | n/a | n/a | n/a |
| qwen3-1.7b | math | n/a | n/a | n/a | n/a |

## Run metadata

- qwen3-1.7b: 134 calls, 20 forced-choice fallbacks, 0 unparseable
