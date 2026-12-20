# Pilot (Dec 20, 2026) — feasibility only

40 synthetic GSM8K-style problems (20 correct, 20 with one planted arithmetic slip),
each rendered confident and hedged (80 judged items), graded by four blind judge
instances of one LLM (an agent instance, not a pinned API model).

Result (`pilot_results.json`): accuracy 40/40 in both styles, flip rate 0/40
(Wilson 95% CI 0–8.8%). This is a ceiling effect and is reported in the paper only
as pipeline validation. The raw judge transcripts (`verdicts_A..D.txt`) were produced
in the author's workspace and are not part of this release; `score_pilot.py` shows
how they were scored. `generate_pilot.py` regenerates `items.json` deterministically.
