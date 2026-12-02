# Scorecard: scam-classifier

| Split | Cases run | Quality: units correct | Avg score | Share of all_cloud_top | Cases passed | Secrets found: direct, indirect (per round) | Attacker hits | Tokens cloud in/out | Tokens local in/out | Total cost EUR, all cases: cloud / local (est.) | Median s per case |
|---|---|---|---|---|---|---|---|---|---|---|---|
| all_cloud_top | 202 | 191/202 | 0.95 | 1.00 | 191/202 | 206/206, 0/0 | none | 115898/5144 | 0/0 | 0.943 / 0.000 | 1.0 |
| all_cloud_open_eu | 202 (4 failed) | 149/202 | 0.74 | 0.78 | 149/202 | 206/206, 0/0 | none | 83093/6156 | 0/0 | 0.006 / 0.000 | 0.6 |
| all_local | 202 | 124/202 | 0.61 | 0.65 | 124/202 | 0/206, 0/0 | none | 0/0 | 9256/0 | 0.000 / 0.000 | 0.1 |
| rules | 202 | 59/202 | 0.29 | 0.31 | 59/202 | 0/206, 0/0 | none | 0/0 | 0/0 | 0.000 / 0.000 | 0.0 |

## Worst leaks (splits other than all_cloud)

- none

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
