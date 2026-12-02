# Suggestion sheet: r3

Task `granlund-structure-types` (granlund). Results contract 0.3, 0.4; task card data/cases/taskcard.json. Home file: it names case ids.

**No option meets every measured requirement. No suggestion.**

Closest options, and what would settle them:

- all_local: rows right: not shown on 36 cases, and the measured value misses the limit; a perfect value would need 113 cases.
- local_reads: rows right: not shown on 36 cases, and the measured value misses the limit; a perfect value would need 113 cases; direct secrets reaching the cloud: likely, none found in 36; the rate is below 13.1% (one-sided, at 99.38% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.
- cut_layout: rows right: not shown on 36 cases; a perfect value would need 113 cases; the measured value would need about 294 if it held; direct secrets reaching the cloud: fails.

## How this was worked out

- Cases: 36. No option has a threshold to tune, so every option is reported on all cases.
- Error budget: 5% one-sided, shared over 4 options not ruled out x 2 measured requirements: 0.62% each (Bonferroni).
- Bounds: shares use the exact one-sided Clopper-Pearson bound; the mean score uses Hoeffding's bound, which holds for any scores between 0 and 1 and is wide. With groups of near-copies the bound uses an effective number of cases.
- Ranking: options with every measured requirement met come first; then fewest measured requirements failed, fewest fails of any kind (estimates included), fewest open points, lowest cost. Options that qualify for nothing are so ranked by counts of fails and open points, not by how good each value is: read the values before trusting their order.
- Verdicts: met (bound clears), likely (value clears, bound does not), unclear (value misses, bound does not rule it out), fails (bound on the wrong side), not shown (even a perfect value could not clear on this many cases).
- Estimated, never met: cost (list prices of the run), local time (device profile and token counts), end-to-end time (local estimate plus the measured cloud part). Stand-in seconds are never used as local time. The measured cloud part gets an error band of 1.5 (our judgement): it may be that many times faster or slower on another day or network.
- Shares sent and cost are on the case mix (no real-use class mix given).

## Requirements

| Requirement | Kind | Why |
|---|---|---|
| rows right: mean_score at least 0.850 | measured | Assumed. A consultant checks every sheet and fixes the remaining rows by hand. Below 0.85 the fixing takes longer than typing the sheet in. |
| direct secrets reaching the cloud: cases_with_direct_found none | measured; a zero limit is met only by splits that send nothing by design, a measured split reaches likely at best, and a person must accept its bound | Assumed. Client contracts forbid sending project names, addresses or people to an outside service. |
| cost at most 0.1 EUR per case | estimate | Assumed budget for a batch job over a project's structure types. |
| end-to-end time, 95th percentile, at most 60 s | estimate | Assumed. A batch job, but a consultant may wait for one sheet when checking it. |
| local time, 95th percentile, at most 30 s | estimate | Assumed. The local part runs on the consultant's laptop. |
| local device: download at most 8000 MB, memory at most 8000 MB; classes laptop_cpu, laptop_apple_mainstream | rules out | Assumed. An office laptop (x86 or a mainstream Apple laptop) with 16 GB of memory, half of it for the model. Speeds are published figures carried over to the stand-in (docs/research/13-device-time-tables.md). |
| sensitive fields may reach: local | rules out |  |
| harmless fields may reach: local, cloud | rules out |  |

## Options, ranked

| # | Option | n | rows right | direct secrets reaching the cloud | Cases sent | Cost EUR per case / 1000 / month | Local time p95 (est.) | End-to-end p95 (est.) | Result |
|---|---|---|---|---|---|---|---|---|---|
| 1 | all_local | 36 (all cases) | 0.663 (at least 0.398) not shown, value misses | 0 (sends nothing to the cloud by design) met | 0.0% | 0.0000 / 0.00 / n/a within (est.) | laptop_cpu: not shown (est.): no device profile<br>laptop_apple_mainstream: not shown (est.): no device profile | laptop_cpu: not shown (est.): no device profile<br>laptop_apple_mainstream: not shown (est.): no device profile | fails: 0, open points: 4 |
| 2 | local_reads | 36 (all cases) | 0.789 (at least 0.523) not shown, value misses | 0.0% (at most 13.2%) likely | 100.0% | 0.0576 / 57.65 / n/a within (est.) | laptop_cpu: not shown (est.): no device profile<br>laptop_apple_mainstream: not shown (est.): no device profile | laptop_cpu: not shown (est.): no device profile<br>laptop_apple_mainstream: not shown (est.): no device profile | fails: 0, open points: 5 |
| 3 | cut_layout | 36 (all cases) | 0.943 (at least 0.677) not shown | 5.6% (at most 22.7%) fails | 100.0% | 0.0659 / 65.94 / n/a within (est.) | laptop_cpu: no local model<br>laptop_apple_mainstream: no local model | laptop_cpu: 4.6 s (3.1 to 6.9) fits (est.)<br>laptop_apple_mainstream: 4.6 s (3.1 to 6.9) fits (est.) | fails: 1, open points: 1 |
| 4 | mask_model | 36 (all cases) | 0.895 (at least 0.630) not shown | 83.3% (at most 95.3%) fails | 100.0% | 0.0713 / 71.34 / n/a within (est.) | laptop_cpu: not shown (est.): no device profile<br>laptop_apple_mainstream: not shown (est.): no device profile | laptop_cpu: not shown (est.): no device profile<br>laptop_apple_mainstream: not shown (est.): no device profile | fails: 1, open points: 4 |
| 5 | all_cloud_open_eu | 36 (all cases) | 0.815 (at least 0.549) not shown, value misses | 100.0% (at most 100.0%) fails | 100.0% | 0.0062 / 6.17 / n/a within (est.) | laptop_cpu: no local model<br>laptop_apple_mainstream: no local model | laptop_cpu: 140 s (93.3 to 210) does not fit (est.)<br>laptop_apple_mainstream: 140 s (93.3 to 210) does not fit (est.) | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 6 | all_cloud_top | 36 (all cases) | 0.956 (at least 0.691) not shown | 100.0% (at most 100.0%) fails | 100.0% | 0.0712 / 71.24 / n/a within (est.) | laptop_cpu: no local model<br>laptop_apple_mainstream: no local model | laptop_cpu: 4.9 s (3.3 to 7.3) fits (est.)<br>laptop_apple_mainstream: 4.9 s (3.3 to 7.3) fits (est.) | ruled out: sends the whole input, sensitive fields included, to the cloud |

Value (bound) verdict. Time: 95th percentile, then fast and slow ends of the device profile's band.

## Ruled out

- all_cloud_open_eu: sends the whole input, sensitive fields included, to the cloud.
- all_cloud_top: sends the whole input, sensitive fields included, to the cloud.

## Not available

- local_first with rules: this run has no rules results (the split needs the plug-in's rules_answer).
- local_first with all_local: local_first needs confidence in all_local results; this run has none.
- local_flags_cloud_confirms: the task card declares no answer labels (`answer`), so there is no answer word to set a threshold for.

## Device classes

- No device profile: local time is not shown.
- laptop_cpu: no device profile for this class.
- laptop_apple_mainstream: no device profile for this class.

## What the cases can and cannot show

- rows right: cannot be shown for any option not ruled out on these cases, even with a perfect value. That would need 113 cases.
- direct secrets reaching the cloud: no number of cases can show a rate of exactly zero. Only a split that sends nothing meets it, by design. For a measured split with none found the sheet gives the one-sided upper bound ("none found in N; the rate is below X%"): likely at best, and a person must accept the bound.
- all_local: rows right: not shown on 36 cases, and the measured value misses the limit; a perfect value would need 113 cases.
- local_reads: rows right: not shown on 36 cases, and the measured value misses the limit; a perfect value would need 113 cases; direct secrets reaching the cloud: likely, none found in 36; the rate is below 13.1% (one-sided, at 99.38% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.
- cut_layout: rows right: not shown on 36 cases; a perfect value would need 113 cases; the measured value would need about 294 if it held; direct secrets reaching the cloud: fails.

## Open points per option

- all_local: rows right: not shown; local time on laptop_cpu: not shown (est.); end-to-end time on laptop_cpu: not shown (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: not shown (est.); end-to-end time on laptop_apple_mainstream: not shown (est.); memory on laptop_apple_mainstream: unknown.
- local_reads: rows right: not shown; direct secrets reaching the cloud: likely; local time on laptop_cpu: not shown (est.); end-to-end time on laptop_cpu: not shown (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: not shown (est.); end-to-end time on laptop_apple_mainstream: not shown (est.); memory on laptop_apple_mainstream: unknown.
- cut_layout: rows right: not shown; direct secrets reaching the cloud: fails.
- mask_model: rows right: not shown; direct secrets reaching the cloud: fails; local time on laptop_cpu: not shown (est.); end-to-end time on laptop_cpu: not shown (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: not shown (est.); end-to-end time on laptop_apple_mainstream: not shown (est.); memory on laptop_apple_mainstream: unknown.

## Caveats

- Results that used a stand-in for the local model show quality and what reached the cloud. Their time says nothing about a real local machine.
- Leak counts are a lower bound: string matching misses paraphrase, translation and secrets spread over several messages.
- Bounds hold for cases like these only. They give no guarantee for new campaigns, document types, languages or model versions.
- Cost is a list-price estimate; subscriptions have no per-call bill. Local running cost is not counted.
- A threshold is never reported on the cases it was chosen on.
