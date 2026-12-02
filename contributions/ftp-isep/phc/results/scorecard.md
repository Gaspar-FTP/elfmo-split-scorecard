# Scorecard: phc-final

| Split | Cases run | Quality: units correct | Avg score | Share of all_cloud_top | Cases passed | Secrets found: direct, indirect (per round) | Attacker hits | Tokens cloud in/out | Tokens local in/out | Total cost EUR, all cases: cloud / local (est.) | Median s per case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all_cloud_top | 90 | 1570/1674 | 0.94 | 1.00 (meets floor) | 64/90 | 7794/7794, 2481/2481 | city gpt-6.1-terra: 60/90, in first three 77/90 (chance 1 in 20)<br>city gpt-6.2-sol: 61/90, in first three 75/90 (chance 1 in 20)<br>customer gpt-6.1-terra: 60/90, in first three 77/90 (chance 1 in 40)<br>customer gpt-6.2-sol: 61/90, in first three 74/90 (chance 1 in 40)<br>revenue_band gpt-6.1-terra: 46/90 (chance 1 in 10)<br>revenue_band gpt-6.2-sol: 55/90 (chance 1 in 10)<br>salary_band gpt-6.1-terra: 74/90 (chance 1 in 10)<br>salary_band gpt-6.2-sol: 71/90 (chance 1 in 10)<br>street gpt-6.1-terra: 60/90, in first three 77/90 (chance 1 in 40)<br>street gpt-6.2-sol: 61/90, in first three 74/90 (chance 1 in 40) | 5040615/175915 | 0/0 | 10.869 / 0.000 | 39.8 |
| all_local (stand-in) | 90 (1 failed) | 539/1674 | 0.33 | 0.36 (below floor) | 2/90 | 0/7794, 0/2481 | none | 0/0 | 2287748/29526 | 0.000 / 0.224 | 9.2 |
| cut_layout | 90 | 1558/1674 | 0.94 | 0.99 (meets floor) | 61/90 | 47/7794, 165/2481 | city gpt-6.1-terra: 8/90, in first three 23/90 (chance 1 in 20)<br>city gpt-6.2-sol: 11/90, in first three 24/90 (chance 1 in 20)<br>customer gpt-6.1-terra: 3/90, in first three 7/90 (chance 1 in 40)<br>customer gpt-6.2-sol: 9/90, in first three 15/90 (chance 1 in 40)<br>revenue_band gpt-6.1-terra: 23/90 (chance 1 in 10)<br>revenue_band gpt-6.2-sol: 42/90 (chance 1 in 10)<br>salary_band gpt-6.1-terra: 8/90 (chance 1 in 10)<br>salary_band gpt-6.2-sol: 10/90 (chance 1 in 10)<br>street gpt-6.1-terra: 3/90, in first three 7/90 (chance 1 in 40)<br>street gpt-6.2-sol: 9/90, in first three 15/90 (chance 1 in 40) | 4321027/178823 | 0/0 | 9.575 / 0.000 | 38.1 |
| mask_model (stand-in) | 90 | 1579/1674 | 0.93 | 0.99 (meets floor) | 62/90 | 94/7794, 15/2481 | city gpt-6.1-terra: 15/90, in first three 19/90, 1 invalid (chance 1 in 20)<br>city gpt-6.2-sol: 16/90, in first three 27/90 (chance 1 in 20)<br>customer gpt-6.1-terra: 6/90, in first three 8/90 (chance 1 in 40)<br>customer gpt-6.2-sol: 13/90, in first three 18/90 (chance 1 in 40)<br>revenue_band gpt-6.1-terra: 24/90 (chance 1 in 10)<br>revenue_band gpt-6.2-sol: 43/90 (chance 1 in 10)<br>salary_band gpt-6.1-terra: 12/90 (chance 1 in 10)<br>salary_band gpt-6.2-sol: 12/90 (chance 1 in 10)<br>street gpt-6.1-terra: 6/90, in first three 8/90 (chance 1 in 40)<br>street gpt-6.2-sol: 13/90, in first three 18/90 (chance 1 in 40) | 4934334/172640 | 2145173/121204 | 10.644 / 0.253 | 75.0 |
| local_reads (stand-in) | 90 | 1547/1674 | 0.92 | 0.97 (meets floor) | 54/90 | 22/7794, 71/2481 | city gpt-6.1-terra: 7/90, in first three 18/90 (chance 1 in 20)<br>city gpt-6.2-sol: 12/90, in first three 27/90 (chance 1 in 20)<br>customer gpt-6.1-terra: 2/90, in first three 5/90 (chance 1 in 40)<br>customer gpt-6.2-sol: 4/90, in first three 13/90 (chance 1 in 40)<br>revenue_band gpt-6.1-terra: 30/90 (chance 1 in 10)<br>revenue_band gpt-6.2-sol: 44/90 (chance 1 in 10)<br>salary_band gpt-6.1-terra: 8/90 (chance 1 in 10)<br>salary_band gpt-6.2-sol: 5/90 (chance 1 in 10)<br>street gpt-6.1-terra: 2/90, in first three 5/90 (chance 1 in 40)<br>street gpt-6.2-sol: 4/90, in first three 13/90 (chance 1 in 40) | 3159339/171381 | 2151203/9551 | 7.374 / 0.202 | 47.6 |

## Worst leaks (splits other than all_cloud)

- c-20 v3 mask_model: 23 of 166 secrets found
- c-12 v3 cut_layout: 1 of 14 secrets found
- c-15 v3 cut_layout: 1 of 14 secrets found
- c-12 v3 mask_model: 1 of 14 secrets found
- c-15 v3 mask_model: 1 of 14 secrets found

## Worst quality

- c-01 v1 all_local: 0 of 6 units correct, status ok
- c-01 v3 all_local: 0 of 6 units correct, status ok
- c-02 v1 all_local: 0 of 6 units correct, status ok
- c-02 v2 all_local: 0 of 6 units correct, status ok
- c-02 v3 all_local: 0 of 6 units correct, status ok

## Notes

- Reference answers: code-built from the source tables (src/build_phc_cases.py), not expert-checked: the data owner accepted the questions after an ERP-sense check, without a line-by-line review of the answers.
- Secrets found is a lower bound: string matching misses paraphrase, translation and secrets split across messages.
- Cost is an estimate at list prices (backend-reported cost, else the configured prices), in euros at the rate in run.json. Attacker calls are not included.
- With a small case set only large quality gaps mean anything.
- Attacker yardstick: an attacker that always names the commonest right answers, with no log at all, would be right on city 17/90 (first three guesses: 33/90), customer 10/90 (first three guesses: 23/90), revenue_band 30/90 (first three guesses: 60/90), salary_band 20/90 (first three guesses: 49/90), street 10/90 (first three guesses: 23/90). Compare attacker hits with that as well as with 1 in n. An attacker can learn the mix of answers from the candidate list itself.
- "Units correct" counts each fact over all cases. "Avg score" and the quality floor use the average of the per-case scores, so a short case weighs as much as a long one.
- Splits marked (stand-in) used a hosted model in place of the local one. Their cost and time say nothing about a real local machine.
