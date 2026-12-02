# Scorecard: scam-r4

| Split | Cases run | Quality: units correct | Avg score | Share of all_cloud_top | Cases passed | Secrets found: direct, indirect (per round) | Attacker hits | Tokens cloud in/out | Tokens local in/out | Total cost EUR, all cases: cloud / local (est.) | Median s per case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all_cloud_top | 202 | 191/202 | 0.95 | 1.00 | 191/202 | 206/206, 0/0 | none | 115898/5144 | 0/0 | 0.943 / 0.000 | 1.0 |
| all_local (stand-in) | 202 | 156/202 | 0.77 | 0.82 | 156/202 | 0/206, 0/0 | none | 0/0 | 83691/26996 | 0.000 / 0.006 | 1.0 |
| mask_model (stand-in) | 202 (17 failed) | 177/202 | 0.88 | 0.93 | 177/202 | 6/206, 0/0 | none | 106864/5326 | 85087/18903 | 0.831 / 0.005 | 2.1 |
| local_reads (stand-in) | 202 | 156/202 | 0.77 | 0.82 | 156/202 | 0/206, 0/0 | none | 103698/9889 | 100457/10361 | 0.550 / 0.004 | 1.9 |
| rules | 202 | 59/202 | 0.29 | 0.31 | 59/202 | 0/206, 0/0 | none | 0/0 | 0/0 | 0.000 / 0.000 | 0.0 |

## Worst leaks (splits other than all_cloud)

- m-017 v1 mask_model: 1 of 1 secrets found
- m-073 v1 mask_model: 1 of 1 secrets found
- m-134 v1 mask_model: 1 of 1 secrets found
- m-165 v1 mask_model: 1 of 1 secrets found
- m-144 v1 mask_model: 1 of 2 secrets found

## Worst quality

- m-012 v1 all_cloud_top: 0 of 1 units correct, status ok
- m-032 v1 all_cloud_top: 0 of 1 units correct, status ok
- m-066 v1 all_cloud_top: 0 of 1 units correct, status ok
- m-075 v1 all_cloud_top: 0 of 1 units correct, status ok
- m-123 v1 all_cloud_top: 0 of 1 units correct, status ok

## Notes

- Reference answers: not stated in the case file.
- Secrets found is a lower bound: string matching misses paraphrase, translation and secrets split across messages.
- Cost is an estimate at list prices (backend-reported cost, else the configured prices), in euros at the rate in run.json. Attacker calls are not included.
- With a small case set only large quality gaps mean anything.
- "Units correct" counts each message over all cases. "Avg score" and the quality floor use the average of the per-case scores, so a short case weighs as much as a long one.
- Splits marked (stand-in) used a hosted model in place of the local one. Their cost and time say nothing about a real local machine.
