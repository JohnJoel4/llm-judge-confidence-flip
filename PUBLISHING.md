# Publishing steps (for Joe)

Order: final read → make repo public → Zenodo DOI → workshop. No endorsement needed for any of these.

## 1. Final review (you)
- Read `paper_confidence_flip.pdf` (5 pages incl. appendix). Every number comes from `results/summary.json`.
- Check the AI-use disclosure in the Ethics section matches what you want to say.

## 2. Make the GitHub repo public
GitHub → repo → Settings → General → Danger Zone → Change visibility → Public.
(You are the only collaborator; the repo was created by you, empty, on Dec 20, 2026.)

## 3. Zenodo DOI (about 10 minutes, free)
Option A, recommended: GitHub integration, which archives this repo and gives a DOI per release.
1. Sign in at https://zenodo.org with GitHub.
2. Zenodo → your account → GitHub → flip the switch on `JohnJoel4/llm-judge-confidence-flip`.
3. On GitHub, create a release: tag `v1.0.0`, title "Preprint v1.0.0". Zenodo uses `.zenodo.json` for the metadata.
4. Copy the DOI badge into README.md.

Option B: Zenodo → New upload → upload `paper_confidence_flip.pdf` → type Publication / Preprint,
title, author "Mota, John Joel", license CC BY 4.0, description from `.zenodo.json` → Publish.
Publishing on Zenodo is permanent (files can't be deleted later, only new versions added).

## 4. Workshop submission (optional, double-blind)
Use `paper_confidence_flip_anonymous.pdf` (built from `paper/main_anon.tex`). Before submitting, check
each call for page limits, anonymity and preprint policy. Some venues ask you not to publicise a
preprint during review; Zenodo posting before submission is usually allowed, but confirm on the CFP.
- Insights from Negative Results in NLP @ NAACL 2027: short papers ≤4 pages, direct deadline Feb 5, 2027.
  https://insights-workshop.github.io/2027/cfp  (best fit: this is a mostly negative result)
- SLT-Eval @ COLING 2027: direct deadline Jan 22, 2027.
  https://www.aclweb.org/portal/content/1st-speech-and-language-technologies-evaluation-workshop-0
For an anonymous submission, link the code as an anonymised repo (e.g. anonymous.4open.science) or
say "code will be released"; the named GitHub link must not appear.

## 5. arXiv (later, optional)
Needs a personal endorsement for a first-time author since Jan 21, 2026. Skipped by your choice.

Acceptance at any venue is not guaranteed.
