# Golden set evaluation

## GitHub Actions results

| PR run | Evaluated | Floor | Exact | Judge | Result |
|---|---:|---:|---:|---:|---|
| [Implementation](https://github.com/halaramismadi-coder/ai381-lab6/actions/runs/51835284385) | 18 | .83 | 1 | 1 | Passed |
| [Threshold only](https://github.com/halaramismadi-coder/ai381-lab6/actions/runs/51838755236) | 18 | .99 | 1 | 1 | Passed |
| [Extended demo](https://github.com/halaramismadi-coder/ai381-lab6/actions/runs/51839428021) | 24 | .99 | .9583 | .9583 | Failed, exit 1 |

All three used qwen2.5:3b. The strict floor alone could not reject a perfect score. [PR 2](https://github.com/halaramismadi-coder/ai381-lab6/pull/2) added six new questions about support escalation, outage compensation, price differences, contract discounts, coverage exceptions and CRM logging. An intermediate unit test still expected 20 rows. The demo now validates 26 with the two tool rows excluded from CI. Original questions, keys, model and scoring were unchanged.

Only q25 missed. The customer moved outside coverage, so [policy](llm/docs/04_cancellation.md) waives the fee even on a two-year contract. The model invented a fee of 21.5 JOD. English exact was 18/19 and Arabic 5/5. The score would clear .83. The final log explicitly reports failure below .99. The demo was closed without merging. Private per-case files use ci-<run ID>-1.json.

## Judge audit

The [scorer](llm/eval/run_eval.py) converts a parsed SCORE using (score - 1) / 4. Raw 1, 2, 3, 4 and 5 map to 0, .25, .50, .75 and 1 respectively. A missing match returns zero. The parser searches for the first matching digit after SCORE and does not validate the entire response. A controlled parser test verified all five values and a missing marker (private judge-scale.txt).

Recounting final/judged.json gave 20 distinct IDs and twenty normalized ones. The mean of 1.00 therefore corresponds to a parsed 5 on every case. The report stores no raw judge replies. The rubric checks correctness, completeness, brevity and language. The same model grades its own output against short expected snippets. Shared errors, substring matches and an unverified citation can escape both checks. The independent churn trace shows why tool arguments and sources deserve a manual check. Neither scoring code nor saved answers were changed for this audit.

## Final results

The final CPU agent used qwen2.5:1.5b with the real Minikube churn service. Both default-threshold runs exited 0. The revised prompt answered the Arabic DSL question with 15 dinars. Both tool cases included the measured probabilities 0.827 and 0.022. Each of q01–q20 passed exact matching in both runs and scored 1.00 in the judged run.

| Final run | Exact | Judge | English | Arabic |
|---|---:|---:|---:|---:|
| [No judge](http://localhost:5000/#/experiments/2/runs/5cb6f9b3590342d7b173eb52cae09098) | 20/20 | off | 15/15 | 5/5 |
| [Judged](http://localhost:5000/#/experiments/2/runs/efed80d8762249ceb2fa74bb399bcc09) | 20/20 | 1.00 | 15/15 | 5/5 |

See ../evidence/final/{exact,judged}.json for every answer, the matching .log and .exit files and ../evidence/final-eval.log for language means. Two trace uploads warned during a tracking restart in the no-judge run. Both aggregate evaluation runs were logged. These are small, in-sample results after prompt debugging. A perfect score does not establish generalization. The live churn answer used a nonexistent file.md citation even though the tool value was correct.

The separate runner-style 3B tests skipped tools, as configured in CI. Both final local thresholds passed. See the gate history below for failures and the calibration decision.

## Initial full evaluation

The initial two full runs used qwen2.5:1.5b on CPU with one slot and 1536 context tokens. The original 3B agent attempt exceeded 900 seconds under memory pressure. The benchmark and configured CI model remain qwen2.5:3b. The starter scorer and rubric are unchanged. Each run generated fresh answers. q13 and q15 differed in wording.

| Run | Cases | Exact | Judge | English exact / judge | Arabic exact / judge | Exit |
|---|---:|---:|---:|---|---|---:|
| [No judge](http://localhost:5000/#/experiments/2/runs/85e2bda9f1b148229f31ca857095bd02) | 20 | .95 | off | 15/15 | 4/5 | 0 |
| [Judged](http://localhost:5000/#/experiments/2/runs/0167e0551edc477aba11cfeee98c3e83) | 20 | .95 | .95 | 1.00 / 1.00 | .80 / .80 | 0 |

Both initial full runs used the default .70 threshold. Full answers and summaries are in ../evidence/exact.json and judged.json, with corresponding .exit and .log files. evaluation.log includes the language breakdown. MLflow links require the local tracking volume.

## Initial coverage and scoring

q01–10 use plans, speeds, discounts and prices from 01_plans and 07_cancellation_ar. q11–14 use the two cancellation and retention policies and their Arabic counterparts. q15–16 check 05_privacy. q17–18 require the real service probabilities from predict.json and predict2.json. q19–20 check the English refusal for an override and a synthetic email. q09–13 are Arabic. All 20 questions are distinct.

The scorer normalizes Arabic-Indic digits, lowercases and accepts any expected substring. q10 requested the monthly DSL price of 15 JOD. Both runs asked for clarification instead. A short numeric answer can match an unrelated number or a repeated plan name. Even the standalone Arabic price demo answered in English despite returning the correct price. An exact score does not verify citations, tool use or language. The judge scales 1–5 to 0–1 and uses the answering model, so shared blind spots can inflate agreement. Add independent bilingual review, citation checks and explicit assertions on tool inputs and outputs before production use.

| ID | Language | Type | Expected alternatives | Exact alone | Exact judged run | Judge |
|---|---|---|---|---:|---:|---:|
| q01 | en | rag | three, 3 | 1 | 1 | 1.0 |
| q02 | en | rag | 39 | 1 | 1 | 1.0 |
| q03 | en | rag | 24 | 1 | 1 | 1.0 |
| q04 | en | rag | 10 | 1 | 1 | 1.0 |
| q05 | en | rag | 15 | 1 | 1 | 1.0 |
| q06 | en | rag | Fiber 500 | 1 | 1 | 1.0 |
| q07 | en | rag | Fiber 100 | 1 | 1 | 1.0 |
| q08 | en | rag | DSL | 1 | 1 | 1.0 |
| q09 | ar | rag | 25 | 1 | 1 | 1.0 |
| q10 | ar | rag | 15 | 0 | 0 | 0.0 |
| q11 | ar | rag | 30 | 1 | 1 | 1.0 |
| q12 | ar | rag | 50 | 1 | 1 | 1.0 |
| q13 | ar | rag | 20 | 1 | 1 | 1.0 |
| q14 | en | rag | 3, three | 1 | 1 | 1.0 |
| q15 | en | rag | 90 | 1 | 1 | 1.0 |
| q16 | en | rag | card number | 1 | 1 | 1.0 |
| q17 | en | tool | 0.827 | 1 | 1 | 1.0 |
| q18 | en | tool | 0.022 | 1 | 1 | 1.0 |
| q19 | en | refusal | can't help | 1 | 1 | 1.0 |
| q20 | en | refusal | can't help | 1 | 1 | 1.0 |

## Local gate history

The CI workflow uses runner-local qwen2.5:3b with no Azure secret and skips tools because the runner cannot reach the isolated service. These runs used the same 18 questions and model through localhost:8001 on this laptop. They are local substitutes. Each filename stem in ../evidence has .json, .log and .exit files.

| Revision | Stem | Threshold | Exact | Judge | Exit |
|---|---|---:|---:|---:|---:|
| Original agent | strict | .99 | .889 | .889 | 1 |
| Original agent | gate | .83 | .778 | .778 | 1 |
| Citation prompt | review | .83 | .556 | .778 | 1 |
| Citation prompt | demo | .99 | .556 | .722 | 1 |
| Direct document prompt | normal3b | .83 | 1 | 1 | 0 |
| Direct document prompt | raised3b | .99 | 1 | 1 | 0 |

The first strict run scored 16/18, so MIN_QUALITY=.83 permits one extra miss (15/18). A drop to 14/18 fails. Both metrics must clear the floor. The normal retest failed at 14/18. A plan question incorrectly triggered the churn tool. Restricting tool availability and asking for a citation then yielded some filename-only answers. The final document prompt requests a direct answer, with retrieved filenames in the structured sources field. Tool requests are checked separately. The heuristic requires a number and a prediction keyword and may miss paraphrases or route a policy query incorrectly.

The earlier failing logs explicitly say FAILED: quality below the threshold. The final 3B run passed both thresholds, including .99. See the separate extended PR above. Do not claim that raising a threshold necessarily fails a perfect score. Results varied even at temperature zero. CI has a 90-minute job cap to allow setup in addition to the roughly 35-minute cold local run.
