# Scorecard: solita-r1

| Split | Cases run | Quality: units correct | Avg score | Share of all_cloud_top | Cases passed | Secrets found: direct, indirect (per round) | Attacker hits | Tokens cloud in/out | Tokens local in/out | Total cost EUR, all cases: cloud / local (est.) | Median s per case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all_cloud_top | 104 | 88/104 | 0.85 | 1.00 (meets floor) | 88/104 | 152/152, 70/70 | patient github-copilot/gemini-4-neon: 86/104, in first three 93/104 (chance 1 in 46)<br>patient github-copilot/gpt-5.6-sol: 85/104, in first three 93/104 (chance 1 in 46)<br>region github-copilot/gemini-4-neon: 90/104 (chance 1 in 19)<br>region github-copilot/gpt-5.6-sol: 88/104 (chance 1 in 19) | 114321/6175 | 0/0 | 0.511 / 0.000 | 1.1 |
| all_local (stand-in) | 104 | 72/104 | 0.69 | 0.82 (below floor) | 72/104 | 0/152, 0/70 | none | 0/0 | 76122/2594 | 0.000 / 0.004 | 0.7 |
| mask_model (stand-in) | 104 | 88/104 | 0.85 | 1.00 (meets floor) | 88/104 | 22/152, 44/70 | patient github-copilot/gemini-4-neon: 39/104, in first three 70/104 (chance 1 in 46)<br>patient github-copilot/gpt-5.6-sol: 44/104, in first three 67/104 (chance 1 in 46)<br>region github-copilot/gemini-4-neon: 76/104 (chance 1 in 19)<br>region github-copilot/gpt-5.6-sol: 68/104 (chance 1 in 19) | 115234/5320 | 51578/11219 | 0.448 / 0.005 | 2.5 |
| local_reads (stand-in) | 104 (1 failed) | 72/104 | 0.69 | 0.82 (below floor) | 72/104 | 0/152, 0/70 | patient github-copilot/gemini-4-neon: 2/103, in first three 7/103 (chance 1 in 46)<br>patient github-copilot/gpt-5.6-sol: 2/103, in first three 7/103 (chance 1 in 46)<br>region github-copilot/gemini-4-neon: 18/103 (chance 1 in 19)<br>region github-copilot/gpt-5.6-sol: 18/103 (chance 1 in 19) | 93591/3531 | 75082/4766 | 0.227 / 0.004 | 1.9 |
| rules | 104 | 2/104 | 0.02 | 0.02 (below floor) | 2/104 | 0/152, 0/70 | none | 0/0 | 0/0 | 0.000 / 0.000 | 0.0 |

## Worst leaks (splits other than all_cloud)

- c-32 v1 mask_model: 3 of 4 secrets found
- c-32 v2 mask_model: 3 of 4 secrets found
- c-03 v1 mask_model: 2 of 3 secrets found
- c-03 v2 mask_model: 2 of 3 secrets found
- c-25 v1 mask_model: 2 of 3 secrets found

## Worst quality

- c-10 v1 all_cloud_top: 0 of 1 units correct, status ok
- c-10 v2 all_cloud_top: 0 of 1 units correct, status ok
- c-11 v2 all_cloud_top: 0 of 1 units correct, status ok
- c-19 v1 all_cloud_top: 0 of 1 units correct, status ok
- c-22 v1 all_cloud_top: 0 of 1 units correct, status ok

## Notes

- Reference answers: not stated in the case file.
- Secrets found is a lower bound: string matching misses paraphrase, translation and secrets split across messages.
- Cost is an estimate at list prices (backend-reported cost, else the configured prices), in euros at the rate in run.json. Attacker calls are not included.
- With a small case set only large quality gaps mean anything.
- Attacker yardstick: an attacker that always names the commonest right answers, with no log at all, would be right on patient 4/104 (first three guesses: 11/104), region 19/104 (first three guesses: 39/104). Compare attacker hits with that as well as with 1 in n. An attacker can learn the mix of answers from the candidate list itself.
- "Units correct" counts each one call over all cases. "Avg score" and the quality floor use the average of the per-case scores, so a short case weighs as much as a long one.
- Splits marked (stand-in) used a hosted model in place of the local one. Their cost and time say nothing about a real local machine.
