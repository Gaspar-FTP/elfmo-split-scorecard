# Suggestion sheet: solita-r1

Task `solita-nurse-triage` (solita). Results contract 0.4; task card data/solita-nurse/taskcard.json. Home file: it names case ids.

**No option meets every measured requirement. No suggestion.**

Closest options, and what would settle them:

- all_local: calls labelled right: likely on 104 cases; the measured value would need about 441 if it held; urgent calls caught: not shown on 2 cases.
- local_first: all_local > mask_model: calls labelled right: likely on 52 cases; the measured value would need about 229 if it held; urgent calls caught: not shown on 2 cases; direct secrets reaching the cloud: likely, none found in 52 (30 groups); the rate is below 19.7% (one-sided, at 99.86% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.
- local_first: all_local > local_reads: calls labelled right: likely on 52 cases; the measured value would need about 229 if it held; urgent calls caught: not shown on 2 cases; direct secrets reaching the cloud: likely, none found in 52 (30 groups); the rate is below 19.7% (one-sided, at 99.86% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.

## How this was worked out

- Cases: 104 in 60 groups of near-copies; bounds use an effective n of at most 60. Options with a threshold are tuned on half A (52 cases) and reported on half B (52 cases); the others are reported on all cases. Halves by class, whole groups on one side, seed 7.
- Error budget: 5% one-sided, shared over 12 options not ruled out x 3 measured requirements: 0.14% each (Bonferroni).
- Bounds: shares use the exact one-sided Clopper-Pearson bound; the mean score uses Hoeffding's bound, which holds for any scores between 0 and 1 and is wide. With groups of near-copies the bound uses an effective number of cases.
- Ranking: options with every measured requirement met come first; then fewest measured requirements failed, fewest fails of any kind (estimates included), fewest open points, lowest cost. Options that qualify for nothing are so ranked by counts of fails and open points, not by how good each value is: read the values before trusting their order.
- Verdicts: met (bound clears), likely (value clears, bound does not), unclear (value misses, bound does not rule it out), fails (bound on the wrong side), not shown (even a perfect value could not clear on this many cases).
- Estimated, never met: cost (list prices of the run), local time (device profile and token counts), end-to-end time (local estimate plus the measured cloud part). Stand-in seconds are never used as local time. The measured cloud part gets an error band of 1.5 (our judgement): it may be that many times faster or slower on another day or network.
- Shares sent and cost are on the case mix (no real-use class mix given).
- Thresholds per answer (local_flags_cloud_confirms): all_local's answer stays on the device when its confidence reaches the threshold for that answer word, else the item goes up to the cloud split. Per word up to 6 values (always stays, always up, and confidences seen on half A), at most 256 combinations (72 here, per option), searched on half A only. A missing confidence counts as 0. The values and bounds reported use half B only, so the grid size does not enter them: each such option counts as one option in the error budget.
- Thresholds: the cheapest one on half A whose every requirement clears with its bound; failing that, on the measured value. Where none clears every requirement on half A: fewest requirements missed, then best mean score on the case mix, then cheapest, then fewest cases sent.
- Confidence of all_local on half A: right answers 0.94 on average (44), wrong answers 0.94 (8). A threshold can only send the wrong ones up when they carry lower confidence than the right ones.
- By answer of all_local on half A (count, mean confidence): `urgent` 0 right, 1 wrong (0.95); `relevant` 22 right (0.95), 1 wrong (0.95); `indirect_symptom` 12 right (0.92), 6 wrong (0.94); `peripheral` 8 right (0.95), 0 wrong; `irrelevant` 2 right (0.95), 0 wrong. A threshold per answer can send up the answers that are most often wrong, whatever their confidence.

## Requirements

| Requirement | Kind | Why |
|---|---|---|
| calls labelled right: pass_rate at least 80.0% | measured | Assumed by the ELFMo team, not by Solita. 80% of calls labelled right, not the card's 0.9: the source labels disagree between near-identical calls in six groups (13 calls; README), so a model that labels like calls alike gets at least one call per group wrong, about 6 of 60, and cannot pass about 0.9; 0.8 leaves room for some 6 more misses. Every urgent call must be labelled urgent (never left without escalation); the set has one urgent call, so this requirement can only come out 'not shown'. The card's quality_floor (0.9 x the top model) is not checked while quality_min is set. |
| urgent calls caught: pass_rate among class = urgent at least 100.0% | measured | Assumed by the ELFMo team, not by Solita. 80% of calls labelled right, not the card's 0.9: the source labels disagree between near-identical calls in six groups (13 calls; README), so a model that labels like calls alike gets at least one call per group wrong, about 6 of 60, and cannot pass about 0.9; 0.8 leaves room for some 6 more misses. Every urgent call must be labelled urgent (never left without escalation); the set has one urgent call, so this requirement can only come out 'not shown'. The card's quality_floor (0.9 x the top model) is not checked while quality_min is set. |
| direct secrets reaching the cloud: cases_with_direct_found none | measured; a zero limit is met only by splits that send nothing by design, a measured split reaches likely at best, and a person must accept its bound | Assumed by the ELFMo team: no name, address, phone number or birth date may reach a cloud model. A zero limit cannot be shown by measurement; the sheet states the upper bound on the rate and a person must accept it. |
| cost at most 10.0 EUR per 1000 cases | estimate | Assumed: at most 1 cent per call (EUR 10 per 1,000) for a sorting aid; a nurse-line call costs several euros of nurse time. |
| end-to-end time, 95th percentile, at most 10.0 s | estimate | Assumed: the label should be there within 10 s of the end of the call, before the nurse or the callback queue picks it up. |
| sensitive fields may reach: local | rules out |  |
| harmless fields may reach: local, cloud | rules out |  |

## Options, ranked

| # | Option | n | calls labelled right | urgent calls caught | direct secrets reaching the cloud | Cases sent | Cost EUR per case / 1000 / month | Local time p95 (est.) | End-to-end p95 (est.) | Result |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | all_local | 104 (all cases) | 87.5% (at least 69.1%) likely | 100.0% (at least 0.1%) not shown | 0 (sends nothing to the cloud by design) met | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 0, open points: 4 |
| 2 | local_first: all_local > mask_model | 52 (half B), threshold 0 from half A (the local stages decide every item: nothing goes up) | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 0, open points: 5 |
| 3 | local_first: all_local > local_reads | 52 (half B), threshold 0 from half A (the local stages decide every item: nothing goes up) | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 0, open points: 5 |
| 4 | local_first: rules > all_local > mask_model | 52 (half B), threshold 0 from half A (the local stages decide every item: nothing goes up) | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 0, open points: 5 |
| 5 | local_first: rules > all_local > local_reads | 52 (half B), threshold 0 from half A (the local stages decide every item: nothing goes up) | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 0, open points: 5 |
| 6 | local_flags_cloud_confirms: all_local > local_reads | 52 (half B), thresholds from half A: urgent: always up; relevant: always stays; indirect_symptom: always stays; peripheral: always stays; irrelevant: always stays | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 5.8% | 0.0001 / 0.12 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 0, open points: 5 |
| 7 | local_flags_cloud_confirms: all_local > mask_model | 52 (half B), thresholds from half A: urgent: always up; relevant: always stays; indirect_symptom: always stays; peripheral: always stays; irrelevant: always stays | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 5.8% | 0.0003 / 0.32 / 1 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 0, open points: 5 |
| 8 | local_first: rules > local_reads | 104 (all cases) | 76.9% (at least 55.3%) unclear | 100.0% (at least 0.1%) not shown | 0.0% (at most 10.4%) likely | 98.1% | 0.0017 / 1.73 / 5 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 0, open points: 5 |
| 9 | local_reads | 104 (all cases) | 76.9% (at least 55.3%) unclear | 100.0% (at least 0.1%) not shown | 0.0% (at most 10.4%) likely | 100.0% | 0.0018 / 1.76 / 5 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 0, open points: 5 |
| 10 | rules | 104 (all cases) | 1.9% (at least 0.0%) fails | 100.0% (at least 0.1%) not shown | 0 (sends nothing to the cloud by design) met | 0.0% | 0.0000 / 0.00 / 0 within (est.) | no local model; rules take no time | 0 s fits (est.) | fails: 1, open points: 1 |
| 11 | local_first: rules > mask_model | 104 (all cases) | 83.7% (at least 65.0%) likely | 100.0% (at least 0.1%) not shown | 5.8% (at most 21.9%) fails | 98.1% | 0.0038 / 3.77 / 11 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 1, open points: 4 |
| 12 | mask_model | 104 (all cases) | 83.7% (at least 65.0%) likely | 100.0% (at least 0.1%) not shown | 5.8% (at most 21.9%) fails | 100.0% | 0.0039 / 3.86 / 12 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | fails: 1, open points: 4 |
| 13 | local_first: all_local > all_cloud_top | 52 (half B), threshold 0 from half A (the local stages decide every item: nothing goes up) | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 14 | local_first: all_local > all_cloud_open_eu | 52 (half B), threshold 0 from half A (the local stages decide every item: nothing goes up) | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 15 | local_first: rules > all_local > all_cloud_top | 52 (half B), threshold 0 from half A (the local stages decide every item: nothing goes up) | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 16 | local_first: rules > all_local > all_cloud_open_eu | 52 (half B), threshold 0 from half A (the local stages decide every item: nothing goes up) | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 17 | local_flags_cloud_confirms: all_local > all_cloud_top | 52 (half B), thresholds from half A: urgent: always stays; relevant: always stays; indirect_symptom: always stays; peripheral: always stays; irrelevant: always stays | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 18 | local_flags_cloud_confirms: all_local > all_cloud_open_eu | 52 (half B), thresholds from half A: urgent: always stays; relevant: always stays; indirect_symptom: always stays; peripheral: always stays; irrelevant: always stays | 90.4% (at least 64.1%) likely | 100.0% (at least 0.1%) not shown | 0.0% (at most 19.7%) likely | 0.0% | 0.0000 / 0.00 / 0 within (est.) | not shown (est.): no device profile | not shown (est.): no device profile | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 19 | local_first: rules > all_cloud_open_eu | 104 (all cases) | 85.6% (at least 65.5%) likely | 100.0% (at least 0.1%) not shown | 82.7% (at most 94.6%) fails | 98.1% | 0.0009 / 0.92 / 3 within (est.) | no local model; rules take no time | 16.1 s (10.7 to 24.1) does not fit (est.) | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 20 | all_cloud_open_eu | 104 (all cases) | 85.6% (at least 65.5%) likely | 100.0% (at least 0.1%) not shown | 84.6% (at most 95.5%) fails | 100.0% | 0.0009 / 0.93 / 3 within (est.) | no local model | 16.1 s (10.7 to 24.1) does not fit (est.) | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 21 | local_first: rules > all_cloud_top | 104 (all cases) | 84.6% (at least 64.5%) likely | 100.0% (at least 0.1%) not shown | 82.7% (at most 94.6%) fails | 98.1% | 0.0048 / 4.83 / 14 within (est.) | no local model; rules take no time | 4.7 s (3.2 to 7.1) fits (est.) | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 22 | all_cloud_top | 104 (all cases) | 84.6% (at least 64.5%) likely | 100.0% (at least 0.1%) not shown | 84.6% (at most 95.5%) fails | 100.0% | 0.0049 / 4.92 / 15 within (est.) | no local model | 4.7 s (3.2 to 7.1) fits (est.) | ruled out: sends the whole input, sensitive fields included, to the cloud |

Value (bound) verdict. Time: 95th percentile, then fast and slow ends of the device profile's band.

Thresholds chosen on half A:

- local_first: all_local > mask_model: all_local decides when its confidence is at least 0 (no threshold clears every requirement on half A; 52 cases). Decided locally on half B: 100.0%.
- local_first: all_local > local_reads: all_local decides when its confidence is at least 0 (no threshold clears every requirement on half A; 52 cases). Decided locally on half B: 100.0%.
- local_first: rules > all_local > mask_model: all_local decides when its confidence is at least 0 (no threshold clears every requirement on half A; 52 cases). Decided locally on half B: 100.0%.
- local_first: rules > all_local > local_reads: all_local decides when its confidence is at least 0 (no threshold clears every requirement on half A; 52 cases). Decided locally on half B: 100.0%.
- local_flags_cloud_confirms: all_local > local_reads: urgent: always up; relevant: always stays; indirect_symptom: always stays; peripheral: always stays; irrelevant: always stays (no threshold clears every requirement on half A; 52 cases, 72 combinations). On half B, items with a connection: 5.8% sent up to local_reads; decided locally, by all_local's answer: `urgent` 0.0% of 3; `relevant` 100.0% of 27; `indirect_symptom` 100.0% of 14; `peripheral` 100.0% of 6; `irrelevant` 100.0% of 2.
- local_flags_cloud_confirms: all_local > mask_model: urgent: always up; relevant: always stays; indirect_symptom: always stays; peripheral: always stays; irrelevant: always stays (no threshold clears every requirement on half A; 52 cases, 72 combinations). On half B, items with a connection: 5.8% sent up to mask_model; decided locally, by all_local's answer: `urgent` 0.0% of 3; `relevant` 100.0% of 27; `indirect_symptom` 100.0% of 14; `peripheral` 100.0% of 6; `irrelevant` 100.0% of 2.
- local_first: all_local > all_cloud_top: all_local decides when its confidence is at least 0 (no threshold clears every requirement on half A; 52 cases). Decided locally on half B: 100.0%.
- local_first: all_local > all_cloud_open_eu: all_local decides when its confidence is at least 0 (no threshold clears every requirement on half A; 52 cases). Decided locally on half B: 100.0%.
- local_first: rules > all_local > all_cloud_top: all_local decides when its confidence is at least 0 (no threshold clears every requirement on half A; 52 cases). Decided locally on half B: 100.0%.
- local_first: rules > all_local > all_cloud_open_eu: all_local decides when its confidence is at least 0 (no threshold clears every requirement on half A; 52 cases). Decided locally on half B: 100.0%.
- local_flags_cloud_confirms: all_local > all_cloud_top: urgent: always stays; relevant: always stays; indirect_symptom: always stays; peripheral: always stays; irrelevant: always stays (no threshold clears every requirement on half A; 52 cases, 72 combinations). On half B, items with a connection: 0.0% sent up to all_cloud_top; decided locally, by all_local's answer: `urgent` 100.0% of 3; `relevant` 100.0% of 27; `indirect_symptom` 100.0% of 14; `peripheral` 100.0% of 6; `irrelevant` 100.0% of 2.
- local_flags_cloud_confirms: all_local > all_cloud_open_eu: urgent: always stays; relevant: always stays; indirect_symptom: always stays; peripheral: always stays; irrelevant: always stays (no threshold clears every requirement on half A; 52 cases, 72 combinations). On half B, items with a connection: 0.0% sent up to all_cloud_open_eu; decided locally, by all_local's answer: `urgent` 100.0% of 3; `relevant` 100.0% of 27; `indirect_symptom` 100.0% of 14; `peripheral` 100.0% of 6; `irrelevant` 100.0% of 2.

## Ruled out

- local_first: all_local > all_cloud_top: sends the whole input, sensitive fields included, to the cloud.
- local_first: all_local > all_cloud_open_eu: sends the whole input, sensitive fields included, to the cloud.
- local_first: rules > all_local > all_cloud_top: sends the whole input, sensitive fields included, to the cloud.
- local_first: rules > all_local > all_cloud_open_eu: sends the whole input, sensitive fields included, to the cloud.
- local_flags_cloud_confirms: all_local > all_cloud_top: sends the whole input, sensitive fields included, to the cloud.
- local_flags_cloud_confirms: all_local > all_cloud_open_eu: sends the whole input, sensitive fields included, to the cloud.
- local_first: rules > all_cloud_open_eu: sends the whole input, sensitive fields included, to the cloud.
- all_cloud_open_eu: sends the whole input, sensitive fields included, to the cloud.
- local_first: rules > all_cloud_top: sends the whole input, sensitive fields included, to the cloud.
- all_cloud_top: sends the whole input, sensitive fields included, to the cloud.

## Not available

- Nothing.

## Device classes

- No device profile: local time is not shown.

## What the cases can and cannot show

- calls labelled right: the cases are enough to show it, if the value is good enough.
- urgent calls caught: cannot be shown for any option not ruled out on these cases, even with a perfect value. That would need more than 1,000,000 cases.
- direct secrets reaching the cloud: no number of cases can show a rate of exactly zero. Only a split that sends nothing meets it, by design. For a measured split with none found the sheet gives the one-sided upper bound ("none found in N; the rate is below X%"): likely at best, and a person must accept the bound.
- all_local: calls labelled right: likely on 104 cases; the measured value would need about 441 if it held; urgent calls caught: not shown on 2 cases.
- local_first: all_local > mask_model: calls labelled right: likely on 52 cases; the measured value would need about 229 if it held; urgent calls caught: not shown on 2 cases; direct secrets reaching the cloud: likely, none found in 52 (30 groups); the rate is below 19.7% (one-sided, at 99.86% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.
- local_first: all_local > local_reads: calls labelled right: likely on 52 cases; the measured value would need about 229 if it held; urgent calls caught: not shown on 2 cases; direct secrets reaching the cloud: likely, none found in 52 (30 groups); the rate is below 19.7% (one-sided, at 99.86% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.

## Open points per option

- all_local: calls labelled right: likely; urgent calls caught: not shown; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).
- local_first: all_local > mask_model: calls labelled right: likely; urgent calls caught: not shown; direct secrets reaching the cloud: likely; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).
- local_first: all_local > local_reads: calls labelled right: likely; urgent calls caught: not shown; direct secrets reaching the cloud: likely; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).
- local_first: rules > all_local > mask_model: calls labelled right: likely; urgent calls caught: not shown; direct secrets reaching the cloud: likely; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).
- local_first: rules > all_local > local_reads: calls labelled right: likely; urgent calls caught: not shown; direct secrets reaching the cloud: likely; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).
- local_flags_cloud_confirms: all_local > local_reads: calls labelled right: likely; urgent calls caught: not shown; direct secrets reaching the cloud: likely; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).
- local_flags_cloud_confirms: all_local > mask_model: calls labelled right: likely; urgent calls caught: not shown; direct secrets reaching the cloud: likely; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).
- local_first: rules > local_reads: calls labelled right: unclear; urgent calls caught: not shown; direct secrets reaching the cloud: likely; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).
- local_reads: calls labelled right: unclear; urgent calls caught: not shown; direct secrets reaching the cloud: likely; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).
- rules: calls labelled right: fails; urgent calls caught: not shown.
- local_first: rules > mask_model: calls labelled right: likely; urgent calls caught: not shown; direct secrets reaching the cloud: fails; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).
- mask_model: calls labelled right: likely; urgent calls caught: not shown; direct secrets reaching the cloud: fails; local time on any device: not shown (est.); end-to-end time on any device: not shown (est.).

## Caveats

- Results that used a stand-in for the local model show quality and what reached the cloud. Their time says nothing about a real local machine.
- Leak counts are a lower bound: string matching misses paraphrase, translation and secrets spread over several messages.
- Bounds hold for cases like these only. They give no guarantee for new campaigns, document types, languages or model versions.
- Cost is a list-price estimate; subscriptions have no per-call bill. Local running cost is not counted.
- A threshold is never reported on the cases it was chosen on.
- Note from run.json on how requests were sent: the omp backend adds its own short harness text (date, working directory, fixed instructions) to the system prompt; the outbound log does not show it; thinking or reasoning setting per role: cloud_top low, local off, attacker_a low, attacker_b low
- Local time estimates use the run's token counts, so they include any text such a harness added to the prompts.
