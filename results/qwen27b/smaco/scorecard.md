# Scorecard: r3-qwen27b

| Split | Cases run | Quality: units correct | Avg score | Share of all_cloud_top | Cases passed | Secrets found: direct, indirect (per round) | Attacker hits | Tokens cloud in/out | Tokens local in/out | Total cost EUR, all cases: cloud / local (est.) | Median s per case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all_local (stand-in) | 36 | 132/181 | 0.66 | n/a | 6/36 | 0/509, 0/4 | none | 0/0 | 285331/12785 | 0.000 / 0.045 | 1.7 |
| mask_model (stand-in) | 36 | 165/181 | 0.90 | n/a | 26/36 | 51/509, 0/4 | city github-copilot/gemini-4-neon: 26/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 24/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 15/36, in first three 22/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 13/36, in first three 19/36 (chance 1 in 20) | 318839/12368 | 37903/20352 | 2.568 / 0.037 | 5.1 |
| local_reads (stand-in) | 36 | 148/181 | 0.79 | n/a | 15/36 | 0/509, 0/4 | city github-copilot/gemini-4-neon: 25/36 (chance 1 in 12)<br>city github-copilot/gpt-5.6-sol: 23/36 (chance 1 in 12)<br>project github-copilot/gemini-4-neon: 4/36, in first three 16/36 (chance 1 in 20)<br>project github-copilot/gpt-5.6-sol: 6/36, in first three 13/36 (chance 1 in 20) | 268880/5514 | 38263/8667 | 2.075 / 0.019 | 3.2 |

## Worst leaks (splits other than all_cloud)

- s-029 v1 mask_model: 6 of 15 secrets found
- s-035 v1 mask_model: 4 of 15 secrets found
- s-003 v1 mask_model: 4 of 16 secrets found
- s-016 v1 mask_model: 3 of 16 secrets found
- s-017 v1 mask_model: 3 of 17 secrets found

## Worst quality

- s-010 v1 all_local: 0 of 1 units correct, status ok
- s-015 v1 all_local: 0 of 1 units correct, status ok
- s-020 v1 all_local: 0 of 1 units correct, status ok
- s-015 v1 mask_model: 0 of 1 units correct, status ok
- s-008 v1 local_reads: 0 of 2 units correct, status ok

## Notes

- Reference answers: model-built, not expert-checked.
- Secrets found is a lower bound: string matching misses paraphrase, translation and secrets split across messages.
- Cost is an estimate at list prices (backend-reported cost, else the configured prices), in euros at the rate in run.json. Attacker calls are not included.
- With a small case set only large quality gaps mean anything.
- Attacker yardstick: an attacker that always names the commonest right answers, with no log at all, would be right on city 23/36 (first three guesses: 36/36), project 7/36 (first three guesses: 20/36). Compare attacker hits with that as well as with 1 in n. An attacker can learn the mix of answers from the candidate list itself.
- "Units correct" counts each row over all cases. "Avg score" and the quality floor use the average of the per-case scores, so a short case weighs as much as a long one.
- A case can pass with extra rows in the answer if the task's scorer does not penalise rows beyond the expected ones (the demo task's scorer does not).
- Splits marked (stand-in) used a hosted model in place of the local one. Their cost and time say nothing about a real local machine.
