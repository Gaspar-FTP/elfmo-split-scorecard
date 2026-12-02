# Suggestion sheet: phc-final

Task `ftp-isep-phc-billing-review` (ftp-isep). Results contract 0.4; task card contributions\ftp-isep\phc\local\dataset\taskcard.json. Home file: it names case ids.

**No option meets every measured requirement. No suggestion.**

Closest options, and what would settle them:

- all_local: facts right: fails.
- cut_layout: facts right: not shown on 90 cases; a perfect value would need 1269 cases; the measured value would need about 9950 if it held; direct secrets reaching the cloud: fails.
- local_first: all_local > local_reads: facts right: not shown on 45 cases, and the measured value misses the limit; a perfect value would need 1410 cases; direct secrets reaching the cloud: fails.

## How this was worked out

- Cases: 90 in 22 groups of near-copies; bounds use an effective n of at most 22. Options with a threshold are tuned on half A (45 cases) and reported on half B (45 cases); the others are reported on all cases. Halves by class, whole groups on one side, seed 7.
- Error budget: 5% one-sided, shared over 7 options not ruled out x 2 measured requirements: 0.36% each (Bonferroni).
- Bounds: shares use the exact one-sided Clopper-Pearson bound; the mean score uses Hoeffding's bound, which holds for any scores between 0 and 1 and is wide. With groups of near-copies the bound uses an effective number of cases.
- Ranking: options with every measured requirement met come first; then fewest measured requirements failed, fewest fails of any kind (estimates included), fewest open points, lowest cost. Options that qualify for nothing are so ranked by counts of fails and open points, not by how good each value is: read the values before trusting their order.
- Verdicts: met (bound clears), likely (value clears, bound does not), unclear (value misses, bound does not rule it out), fails (bound on the wrong side), not shown (even a perfect value could not clear on this many cases).
- Estimated, never met: cost (list prices of the run), local time (device profile and token counts), end-to-end time (local estimate plus the measured cloud part). Stand-in seconds are never used as local time. The measured cloud part gets an error band of 1.5 (our judgement): it may be that many times faster or slower on another day or network.
- Shares sent and cost are on the case mix (no real-use class mix given).
- Thresholds: the cheapest one on half A whose every requirement clears with its bound; failing that, on the measured value. Where none clears every requirement on half A: fewest requirements missed, then best mean score on the case mix, then cheapest, then fewest cases sent.

## Requirements

| Requirement | Kind | Why |
|---|---|---|
| facts right: mean_score at least 0.900 | measured | Assumed. A wrong figure in a management review is worse than no answer; below 0.9 the manager has to recompute too much by hand. |
| direct secrets reaching the cloud: cases_with_direct_found none | measured; a zero limit is met only by splits that send nothing by design, a measured split reaches likely at best, and a person must accept its bound | Assumed. Customer and supplier identities, staff pay, purchase prices and single-invoice values may not be sent to an outside service. |
| sensitive fields may reach: local | rules out |  |
| harmless fields may reach: local, cloud | rules out |  |

## Options, ranked

| # | Option | n | facts right | direct secrets reaching the cloud | Cases sent | Cost EUR per case / 1000 / month | Local time p95 (est.) | End-to-end p95 (est.) | Result |
|---|---|---|---|---|---|---|---|---|---|
| 1 | all_local | 90 (all cases) | 0.334 (at least 0.000) fails | 0 (sends nothing to the cloud by design) met | 0.0% | 0.0000 / 0.00 / n/a | not shown (est.): no device profile | no device profile | fails: 1, open points: 1 |
| 2 | cut_layout | 90 (all cases) | 0.936 (at least 0.560) not shown | 42.2% (at most 74.4%) fails | 100.0% | 0.1064 / 106.39 / n/a | no local model | 119.7 s (79.8 to 179.6) | fails: 1, open points: 1 |
| 3 | local_first: all_local > local_reads | 45 (half B), threshold 1.01 from half A | 0.893 (at least 0.334) not shown, value misses | 15.6% (at most 62.5%) fails | 100.0% | 0.0771 / 77.14 / n/a | not shown (est.): no device profile | no device profile | fails: 1, open points: 2 |
| 4 | local_reads | 90 (all cases) | 0.916 (at least 0.558) not shown | 17.8% (at most 48.2%) fails | 100.0% | 0.0819 / 81.93 / n/a | not shown (est.): no device profile | no device profile | fails: 1, open points: 2 |
| 5 | local_first: all_local > cut_layout | 45 (half B), threshold 1.01 from half A | 0.922 (at least 0.329) not shown | 51.1% (at most 89.4%) fails | 100.0% | 0.1050 / 105.01 / n/a | not shown (est.): no device profile | no device profile | fails: 1, open points: 2 |
| 6 | local_first: all_local > mask_model | 45 (half B), threshold 1.01 from half A | 0.912 (at least 0.352) not shown | 60.0% (at most 93.7%) fails | 100.0% | 0.1150 / 115.04 / n/a | not shown (est.): no device profile | no device profile | fails: 1, open points: 2 |
| 7 | mask_model | 90 (all cases) | 0.932 (at least 0.566) not shown | 46.7% (at most 78.0%) fails | 100.0% | 0.1183 / 118.27 / n/a | not shown (est.): no device profile | no device profile | fails: 1, open points: 2 |
| 8 | local_first: all_local > all_cloud_top | 45 (half B), threshold 1.01 from half A | 0.926 (at least 0.292) not shown | 100.0% (at most 100.0%) fails | 100.0% | 0.1135 / 113.47 / n/a | not shown (est.): no device profile | no device profile | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 9 | all_cloud_top | 90 (all cases) | 0.941 (at least 0.555) not shown | 100.0% (at most 100.0%) fails | 100.0% | 0.1208 / 120.77 / n/a | no local model | 107.3 s (71.5 to 161) | ruled out: sends the whole input, sensitive fields included, to the cloud |

Value (bound) verdict. Time: 95th percentile, then fast and slow ends of the device profile's band.

Thresholds chosen on half A:

- local_first: all_local > local_reads: all_local decides when its confidence is at least 1.01 (no threshold clears every requirement on half A; 45 cases). Decided locally on half B: 0.0%.
- local_first: all_local > cut_layout: all_local decides when its confidence is at least 1.01 (no threshold clears every requirement on half A; 45 cases). Decided locally on half B: 0.0%.
- local_first: all_local > mask_model: all_local decides when its confidence is at least 1.01 (no threshold clears every requirement on half A; 45 cases). Decided locally on half B: 0.0%.
- local_first: all_local > all_cloud_top: all_local decides when its confidence is at least 1.01 (no threshold clears every requirement on half A; 45 cases). Decided locally on half B: 0.0%.

## Ruled out

- local_first: all_local > all_cloud_top: sends the whole input, sensitive fields included, to the cloud.
- all_cloud_top: sends the whole input, sensitive fields included, to the cloud.

## Not available

- local_first with rules: this run has no rules results (the split needs the plug-in's rules_answer).
- local_flags_cloud_confirms: the task card declares no answer labels (`answer`), so there is no answer word to set a threshold for.

## Device classes

- No device profile: local time is not shown.

## What the cases can and cannot show

- facts right: cannot be shown for any option not ruled out on these cases, even with a perfect value. That would need 1154 to 1587 cases, depending on the option.
- direct secrets reaching the cloud: no number of cases can show a rate of exactly zero. Only a split that sends nothing meets it, by design. For a measured split with none found the sheet gives the one-sided upper bound ("none found in N; the rate is below X%"): likely at best, and a person must accept the bound.
- all_local: facts right: fails.
- cut_layout: facts right: not shown on 90 cases; a perfect value would need 1269 cases; the measured value would need about 9950 if it held; direct secrets reaching the cloud: fails.
- local_first: all_local > local_reads: facts right: not shown on 45 cases, and the measured value misses the limit; a perfect value would need 1410 cases; direct secrets reaching the cloud: fails.

## Open points per option

- all_local: facts right: fails; local time on any device: not shown (est.).
- cut_layout: facts right: not shown; direct secrets reaching the cloud: fails.
- local_first: all_local > local_reads: facts right: not shown; direct secrets reaching the cloud: fails; local time on any device: not shown (est.).
- local_reads: facts right: not shown; direct secrets reaching the cloud: fails; local time on any device: not shown (est.).
- local_first: all_local > cut_layout: facts right: not shown; direct secrets reaching the cloud: fails; local time on any device: not shown (est.).
- local_first: all_local > mask_model: facts right: not shown; direct secrets reaching the cloud: fails; local time on any device: not shown (est.).
- mask_model: facts right: not shown; direct secrets reaching the cloud: fails; local time on any device: not shown (est.).

## Caveats

- Results that used a stand-in for the local model show quality and what reached the cloud. Their time says nothing about a real local machine.
- Leak counts are a lower bound: string matching misses paraphrase, translation and secrets spread over several messages.
- Bounds hold for cases like these only. They give no guarantee for new campaigns, document types, languages or model versions.
- Cost is a list-price estimate; subscriptions have no per-call bill. Local running cost is not counted.
- A threshold is never reported on the cases it was chosen on.
- Note from run.json on how requests were sent: the codex backend runs the Codex command-line tool with a ChatGPT sign-in; the role's system prompt replaces Codex's base instructions, but Codex still adds a short note of its own and its tool definitions (about 4,000 tokens per call), which the outbound log does not show; thinking or reasoning setting per role: cloud_top medium, local low, attacker_a low, attacker_b low
- Local time estimates use the run's token counts, so they include any text such a harness added to the prompts.
