# Scorecard: text-r5

| Split | Cases run | Quality: units correct | Avg score | Share of all_cloud_top | Cases passed | Secrets found: direct, indirect (per round) | Attacker hits | Tokens cloud in/out | Tokens local in/out | Total cost EUR, all cases: cloud / local (est.) | Median s per case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all_cloud_top | 36 | 182/184 | 0.99 | 1.00 (meets floor) | 34/36 | 284/284, 82/82 | city github-copilot/gemini-4-neon: 36/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 36/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 36/36, in first three 36/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 36/36, in first three 36/36 (chance 1 in 20) | 189827/5803 | 0/0 | 0.489 / 0.000 | 4.5 |
| all_cloud_open_eu | 36 | 173/184 | 0.92 | 0.94 (meets floor) | 28/36 | 284/284, 82/82 | city github-copilot/gemini-4-neon: 36/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 36/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 36/36, in first three 36/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 36/36, in first three 36/36 (chance 1 in 20) | 189662/56042 | 0/0 | 0.139 / 0.000 | 12.7 |
| all_local (stand-in) | 36 | 96/184 | 0.54 | 0.54 (below floor) | 3/36 | 0/284, 0/82 | none | 0/0 | 273039/10599 | 0.000 / 0.008 | 2.7 |
| cut_layout | 36 | 183/184 | 0.99 | 1.01 (meets floor) | 35/36 | 91/284, 50/82 | city github-copilot/gemini-4-neon: 35/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 34/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 33/36, in first three 35/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 31/36, in first three 34/36 (chance 1 in 20) | 186059/5497 | 0/0 | 0.477 / 0.000 | 4.2 |
| mask_model (stand-in) | 36 | 157/184 | 0.85 | 0.86 (below floor) | 26/36 | 1/284, 1/82 | city github-copilot/gemini-4-neon: 6/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 7/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 5/36, in first three 14/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 6/36, in first three 15/36 (chance 1 in 20) | 188787/6167 | 24315/12848 | 0.478 / 0.004 | 7.8 |
| local_reads (stand-in) | 36 | 156/184 | 0.85 | 0.86 (below floor) | 15/36 | 0/284, 0/82 | city github-copilot/gemini-4-neon: 6/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 4/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 6/36, in first three 9/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 3/36, in first three 8/36 (chance 1 in 20) | 178736/3070 | 24315/5921 | 0.329 / 0.003 | 5.1 |
| blind_planner (stand-in) | 36 | 110/184 | 0.59 | 0.60 (below floor) | 4/36 | 0/284, 0/82; r1 0, r2 0 | city github-copilot/gemini-4-neon: 4/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 3/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 3/36, in first three 8/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 2/36, in first three 9/36 (chance 1 in 20) | 398554/19478 | 59733/19942 | 0.744 / 0.007 | 22.7 |

## Worst leaks (splits other than all_cloud)

- c-16 v2 cut_layout: 7 of 13 secrets found
- c-06 v1 cut_layout: 5 of 10 secrets found
- c-06 v2 cut_layout: 5 of 10 secrets found
- c-16 v1 cut_layout: 6 of 13 secrets found
- c-01 v1 cut_layout: 5 of 11 secrets found

## Worst quality

- c-09 v1 all_local: 0 of 5 units correct, status ok
- c-09 v2 all_local: 0 of 5 units correct, status ok
- c-17 v1 blind_planner: 0 of 4 units correct, status ok
- c-17 v2 blind_planner: 0 of 4 units correct, status ok
- c-08 v2 all_local: 1 of 7 units correct, status ok

## Notes

- Reference answers: model-built, not expert-checked.
- Secrets found is a lower bound: string matching misses paraphrase, translation and secrets split across messages.
- Cost is an estimate at list prices (backend-reported cost, else the configured prices), in euros at the rate in run.json. Attacker calls are not included.
- With a small case set only large quality gaps mean anything.
- Attacker yardstick: an attacker that always names the commonest right answers, with no log at all, would be right on city 4/36 (first three guesses: 12/36), project 3/36 (first three guesses: 9/36). Compare attacker hits with that as well as with 1 in n. An attacker can learn the mix of answers from the candidate list itself.
- "Units correct" counts each row over all cases. "Avg score" and the quality floor use the average of the per-case scores, so a short case weighs as much as a long one.
- A case can pass with extra rows in the answer if the task's scorer does not penalise rows beyond the expected ones (the demo task's scorer does not).
- Splits marked (stand-in) used a hosted model in place of the local one. Their cost and time say nothing about a real local machine.
