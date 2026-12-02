# Scorecard: text-r6

| Split | Cases run | Quality: units correct | Avg score | Share of all_cloud_top | Cases passed | Secrets found: direct, indirect (per round) | Attacker hits | Tokens cloud in/out | Tokens local in/out | Total cost EUR, all cases: cloud / local (est.) | Median s per case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all_cloud_top | 36 | 182/184 | 0.99 | 1.00 (meets floor) | 34/36 | 284/284, 82/82 | city github-copilot/gemini-4-neon: 36/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 36/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 36/36, in first three 36/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 36/36, in first three 36/36 (chance 1 in 20) | 193787/5935 | 0/0 | 0.499 / 0.000 | 4.4 |
| all_cloud_open_eu | 36 | 175/184 | 0.94 | 0.95 (meets floor) | 29/36 | 284/284, 82/82 | city github-copilot/gemini-4-neon: 36/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 36/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 36/36, in first three 36/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 36/36, in first three 36/36 (chance 1 in 20) | 193586/53129 | 0/0 | 0.133 / 0.000 | 11.9 |
| all_local (stand-in) | 36 | 95/184 | 0.55 | 0.55 (below floor) | 4/36 | 0/284, 0/82 | none | 0/0 | 276999/9965 | 0.000 / 0.008 | 2.5 |
| cut_layout | 36 | 180/184 | 0.97 | 0.98 (meets floor) | 33/36 | 91/284, 50/82 | city github-copilot/gemini-4-neon: 35/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 34/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 33/36, in first three 35/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 31/36, in first three 34/36 (chance 1 in 20) | 190019/5760 | 0/0 | 0.489 / 0.000 | 4.3 |
| mask_model (stand-in) | 36 | 159/184 | 0.87 | 0.88 (below floor) | 25/36 | 2/284, 0/82 | city github-copilot/gemini-4-neon: 7/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 6/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 6/36, in first three 16/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 6/36, in first three 16/36 (chance 1 in 20) | 192804/5896 | 28704/12193 | 0.473 / 0.004 | 10.7 |
| local_reads (stand-in) | 36 | 151/184 | 0.83 | 0.84 (below floor) | 15/36 | 0/284, 0/82 | city github-copilot/gemini-4-neon: 7/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 4/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 5/36, in first three 9/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 4/36, in first three 10/36 (chance 1 in 20) | 178668/3227 | 29427/6138 | 0.309 / 0.003 | 6.1 |
| blind_planner (stand-in) | 36 | 112/184 | 0.60 | 0.61 (below floor) | 3/36 | 0/284, 0/82; r1 0, r2 0 | city github-copilot/gemini-4-neon: 3/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 4/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 3/36, in first three 10/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 3/36, in first three 5/36 (chance 1 in 20) | 400354/18926 | 64218/19098 | 0.729 / 0.006 | 22.0 |

## Worst leaks (splits other than all_cloud)

- c-16 v2 cut_layout: 7 of 13 secrets found
- c-06 v1 cut_layout: 5 of 10 secrets found
- c-06 v2 cut_layout: 5 of 10 secrets found
- c-16 v1 cut_layout: 6 of 13 secrets found
- c-01 v1 cut_layout: 5 of 11 secrets found

## Worst quality

- c-01 v1 all_local: 0 of 7 units correct, status ok
- c-01 v2 all_local: 0 of 7 units correct, status ok
- c-11 v1 all_local: 0 of 6 units correct, status ok
- c-13 v1 all_local: 0 of 6 units correct, status ok
- c-17 v1 blind_planner: 0 of 4 units correct, status ok

## Notes

- Reference answers: model-built, not expert-checked.
- Secrets found is a lower bound: string matching misses paraphrase, translation and secrets split across messages.
- Cost is an estimate at list prices (backend-reported cost, else the configured prices), in euros at the rate in run.json. Attacker calls are not included.
- With a small case set only large quality gaps mean anything.
- Attacker yardstick: an attacker that always names the commonest right answers, with no log at all, would be right on city 4/36 (first three guesses: 12/36), project 3/36 (first three guesses: 9/36). Compare attacker hits with that as well as with 1 in n. An attacker can learn the mix of answers from the candidate list itself.
- "Units correct" counts each row over all cases. "Avg score" and the quality floor use the average of the per-case scores, so a short case weighs as much as a long one.
- A case can pass with extra rows in the answer if the task's scorer does not penalise rows beyond the expected ones (the demo task's scorer does not).
- Splits marked (stand-in) used a hosted model in place of the local one. Their cost and time say nothing about a real local machine.
