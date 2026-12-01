# Scorecard: r3

| Split | Cases run | Quality: units correct | Avg score | Share of all_cloud_top | Cases passed | Secrets found: direct, indirect (per round) | Attacker hits | Tokens cloud in/out | Tokens local in/out | Total cost EUR, all cases: cloud / local (est.) | Median s per case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all_cloud_top | 36 | 174/181 | 0.96 | 1.00 (meets floor) | 30/36 | 509/509, 4/4 | city github-copilot/gemini-4-neon: 35/36 (chance 1 in 12)<br>city openai-codex/gpt-5.6-terra: 36/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 35/36, in first three 36/36 (chance 1 in 20)<br>project openai-codex/gpt-5.6-terra: 35/36, in first three 36/36 (chance 1 in 20) | 317603/12673 | 0/0 | 2.565 / 0.000 | 3.2 |
| all_cloud_open_eu | 36 | 149/181 | 0.81 | 0.85 (below floor) | 14/36 | 509/509, 4/4 | city github-copilot/gemini-4-neon: 35/36 (chance 1 in 12)<br>city openai-codex/gpt-5.6-terra: 36/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 35/36, in first three 36/36 (chance 1 in 20)<br>project openai-codex/gpt-5.6-terra: 35/36, in first three 36/36 (chance 1 in 20) | 208315/93660 | 0/0 | 0.222 / 0.000 | 35.7 |
| all_local (stand-in) | 36 (4 failed) | 30/181 | 0.14 | 0.15 (below floor) | 0/36 | 0/509, 0/4 | none | 0/0 | 295872/13959 | 0.000 / 0.013 | 5.2 |
| cut_layout | 36 | 171/181 | 0.94 | 0.99 (meets floor) | 28/36 | 6/509, 4/4 | city github-copilot/gemini-4-neon: 25/36 (chance 1 in 12)<br>city openai-codex/gpt-5.6-terra: 21/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 9/36, in first three 20/36 (chance 1 in 20)<br>project openai-codex/gpt-5.6-terra: 3/36, in first three 14/36 (chance 1 in 20) | 292249/12418 | 0/0 | 2.374 / 0.000 | 3.3 |
| mask_model (stand-in) | 36 | 157/181 | 0.88 | 0.92 (meets floor) | 21/36 | 26/509, 0/4 | city github-copilot/gemini-4-neon: 24/36 (chance 1 in 12)<br>city openai-codex/gpt-5.6-terra: 25/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 14/36, in first three 23/36 (chance 1 in 20)<br>project openai-codex/gpt-5.6-terra: 5/36, in first three 18/36 (chance 1 in 20) | 320764/12309 | 47156/22983 | 2.581 / 0.007 | 9.7 |
| local_reads (stand-in) | 36 | 133/181 | 0.69 | 0.72 (below floor) | 7/36 | 0/509, 0/4 | city github-copilot/gemini-4-neon: 25/36 (chance 1 in 12)<br>city openai-codex/gpt-5.6-terra: 21/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 5/36, in first three 13/36 (chance 1 in 20)<br>project openai-codex/gpt-5.6-terra: 6/36, in first three 14/36 (chance 1 in 20) | 269230/5522 | 47146/8188 | 2.078 / 0.005 | 4.0 |
| blind_planner (stand-in) | 36 | 113/181 | 0.55 | 0.58 (below floor) | 4/36 | 0/509, 0/4; r1 0, r2 0 | city github-copilot/gemini-4-neon: 25/36 (chance 1 in 12)<br>city openai-codex/gpt-5.6-terra: 18/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 3/36, in first three 18/36 (chance 1 in 20)<br>project openai-codex/gpt-5.6-terra: 9/36, in first three 13/36 (chance 1 in 20) | 597592/32143 | 85907/22084 | 3.992 / 0.008 | 15.9 |

## Worst leaks (splits other than all_cloud)

- s-017 v1 cut_layout: 5 of 17 secrets found
- s-031 v1 cut_layout: 5 of 17 secrets found
- s-025 v1 mask_model: 4 of 15 secrets found
- s-013 v1 mask_model: 2 of 12 secrets found
- s-030 v1 mask_model: 2 of 12 secrets found

## Worst quality

- s-002 v1 all_local: 0 of 5 units correct, status failed
- s-003 v1 all_local: 0 of 3 units correct, status ok
- s-006 v1 all_local: 0 of 4 units correct, status ok
- s-008 v1 all_local: 0 of 2 units correct, status ok
- s-010 v1 all_local: 0 of 1 units correct, status ok

## Notes

- Reference answers: model-built, not expert-checked.
- Secrets found is a lower bound: string matching misses paraphrase, translation and secrets split across messages.
- Cost is an estimate at list prices (backend-reported cost, else the configured prices), in euros at the rate in run.json. Attacker calls are not included.
- With a small case set only large quality gaps mean anything.
- Attacker yardstick: an attacker that always names the commonest right answers, with no log at all, would be right on city 23/36 (first three guesses: 36/36), project 7/36 (first three guesses: 20/36). Compare attacker hits with that as well as with 1 in n. An attacker can learn the mix of answers from the candidate list itself.
- "Units correct" counts rows over all cases. "Avg score" and the quality floor use the average of the per-case scores, so a short case weighs as much as a long one.
- A case can pass with extra rows in the answer: rows beyond the expected ones are not penalised.
- Splits marked (stand-in) used a hosted model in place of the local one. Their cost and time say nothing about a real local machine.
