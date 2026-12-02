# Suggestion sheet: scam-classifier

Task `scam-check-example` (example-security-vendor). Results contract 0.4; task card data/scam-example/taskcard-no-text-target.json. Home file: it names case ids.

**No option meets every measured requirement. No suggestion.**

Closest options, and what would settle them:

- local_first: rules > all_local > all_cloud_top: scams caught: not shown on 49 cases; a perfect value would need 147 cases; the measured value would need about 425 if it held; legitimate left alone: not shown on 51 cases, and the measured value misses the limit; a perfect value would need 1331 cases.
- local_first: all_local > all_cloud_top: scams caught: not shown on 49 cases; a perfect value would need 147 cases; the measured value would need about 425 if it held; legitimate left alone: not shown on 51 cases, and the measured value misses the limit; a perfect value would need 1331 cases.
- local_flags_cloud_confirms: all_local > all_cloud_top: scams caught: not shown on 49 cases; a perfect value would need 147 cases; the measured value would need about 425 if it held; legitimate left alone: not shown on 51 cases, and the measured value misses the limit; a perfect value would need 1331 cases.

## How this was worked out

- Cases: 202 in 70 groups of near-copies; bounds use an effective n of at most 70. Options with a threshold are tuned on half A (102 cases) and reported on half B (100 cases); the others are reported on all cases. Halves by class, whole groups on one side, seed 7.
- Error budget: 5% one-sided, shared over 8 options not ruled out x 2 measured requirements: 0.31% each (Bonferroni).
- Bounds: shares use the exact one-sided Clopper-Pearson bound; the mean score uses Hoeffding's bound, which holds for any scores between 0 and 1 and is wide. With groups of near-copies the bound uses an effective number of cases.
- Ranking: options with every measured requirement met come first; then fewest measured requirements failed, fewest fails of any kind (estimates included), fewest open points, lowest cost. Options that qualify for nothing are so ranked by counts of fails and open points, not by how good each value is: read the values before trusting their order.
- Verdicts: met (bound clears), likely (value clears, bound does not), unclear (value misses, bound does not rule it out), fails (bound on the wrong side), not shown (even a perfect value could not clear on this many cases).
- Estimated, never met: cost (list prices of the run), local time (device profile and token counts), end-to-end time (local estimate plus the measured cloud part). Stand-in seconds are never used as local time. The measured cloud part gets an error band of 1.5 (our judgement): it may be that many times faster or slower on another day or network.
- Shares sent and cost are on the real-use class mix of rules.volume.
- Thresholds per answer (local_flags_cloud_confirms): all_local's answer stays on the device when its confidence reaches the threshold for that answer word, else the item goes up to the cloud split. Per word up to 6 values (always stays, always up, and confidences seen on half A), at most 256 combinations (36 here, per option), searched on half A only. A missing confidence counts as 0. The values and bounds reported use half B only, so the grid size does not enter them: each such option counts as one option in the error budget.
- Thresholds: the cheapest one on half A whose every requirement clears with its bound; failing that, on the measured value. Where none clears every requirement on half A: fewest requirements missed, then best mean score on the case mix, then cheapest, then fewest cases sent.
- Offline share 5%: blended into every composed rate (local_first: offline items run the same local stages, and when none is sure enough, the last one decides; local_flags_cloud_confirms: all_local's answer stands whatever its confidence).
- Confidence of all_local on half A: right answers 0.93 on average (63), wrong answers 0.94 (39). A threshold can only send the wrong ones up when they carry lower confidence than the right ones.
- By answer of all_local on half A (count, mean confidence): `scam` 45 right (0.95), 33 wrong (0.95); `legit` 18 right (0.86), 6 wrong (0.88). A threshold per answer can send up the answers that are most often wrong, whatever their confidence.

## Requirements

| Requirement | Kind | Why |
|---|---|---|
| scams caught: pass_rate among class = scam at least 85.0% | measured | A floor, not a target. Assumed: at least 85% of scams caught, and almost no legitimate message wrongly flagged (a hidden one-time code is worse than a missed advert). Published tests of top cloud models without tuning miss about 7-14% of spam at 0.2% false alarms. |
| legitimate left alone: pass_rate among class = legit at least 99.0% | measured | A floor, not a target. Assumed: at least 85% of scams caught, and almost no legitimate message wrongly flagged (a hidden one-time code is worse than a missed advert). Published tests of top cloud models without tuning miss about 7-14% of spam at 0.2% false alarms. |
| cost at most 0.67 EUR per 1000 cases | estimate | Assumed: about 1% of an assumed wholesale price of EUR 2 per user and month. At 30 messages a month for 1,000,000 users that is EUR 0.67 per 1,000 messages. |
| end-to-end time, 95th percentile, at most 2.0 s | estimate | The verdict should exist before the message is shown or tapped; people click a phishing link within seconds to minutes of opening it. Assumed 2 s end to end, 1 s on the phone. |
| local time, 95th percentile, at most 1.0 s | estimate |  |
| local device: download at most 2500 MB; classes phone_flagship, phone_midrange | rules out | Assumed budget for a model inside a consumer security app: 2.5 GB download on a flagship or mid-range phone. Speeds are published figures carried over to the stand-in, with wide bands (docs/research/13-device-time-tables.md). |
| sensitive fields may reach: local, cloud | rules out |  |
| harmless fields may reach: local, cloud | rules out |  |

## Options, ranked

| # | Option | n | scams caught | legitimate left alone | Cases sent | Cost EUR per case / 1000 / month | Local time p95 (est.) | End-to-end p95 (est.) | Result |
|---|---|---|---|---|---|---|---|---|---|
| 1 | local_first: rules > all_local > all_cloud_top | 100 (half B), threshold 1.01 from half A | 94.7% (at least 49.9%) not shown | 90.2% (at least 56.6%) not shown, value misses | 68.7% | 0.0033 / 3.35 / 100350 over (est.) | phone_flagship: 0.1 s (0 to 0.2) fits warm (est.), cold start not known<br>phone_midrange: 0.2 s (0 to 1.1) unclear (est.) | phone_flagship: 3.9 s (2.6 to 5.9) does not fit (est.)<br>phone_midrange: 3.9 s (2.6 to 6.2) does not fit (est.) | fails: 2, open points: 3 |
| 2 | local_first: all_local > all_cloud_top | 100 (half B), threshold 1.01 from half A | 94.6% (at least 49.9%) not shown | 90.2% (at least 56.6%) not shown, value misses | 95.0% | 0.0045 / 4.53 / 135900 over (est.) | phone_flagship: 0.1 s (0 to 0.2) fits warm (est.), cold start not known<br>phone_midrange: 0.2 s (0 to 1.1) unclear (est.) | phone_flagship: 5.4 s (3.6 to 8.1) does not fit (est.)<br>phone_midrange: 5.4 s (3.6 to 8.5) does not fit (est.) | fails: 2, open points: 3 |
| 3 | local_flags_cloud_confirms: all_local > all_cloud_top | 100 (half B), thresholds from half A: scam: always up; legit: always up | 94.6% (at least 49.9%) not shown | 90.2% (at least 56.6%) not shown, value misses | 95.0% | 0.0045 / 4.53 / 135900 over (est.) | phone_flagship: 0.1 s (0 to 0.2) fits warm (est.), cold start not known<br>phone_midrange: 0.2 s (0 to 1.1) unclear (est.) | phone_flagship: 5.4 s (3.6 to 8.1) does not fit (est.)<br>phone_midrange: 5.4 s (3.6 to 8.5) does not fit (est.) | fails: 2, open points: 3 |
| 4 | all_local | 202 (all cases) | 79.0% (at least 47.0%) not shown, value misses | 44.1% (at least 20.2%) fails | 0.0% | 0.0000 / 0.00 / 0 within (est.) | phone_flagship: 0.1 s (0 to 0.2) fits warm (est.), cold start not known<br>phone_midrange: 0.2 s (0 to 1.1) unclear (est.) | phone_flagship: 0.1 s (0 to 0.2) fits warm (est.), cold start not known<br>phone_midrange: 0.2 s (0 to 1.1) fits warm (est.), cold start not known | fails: 1, open points: 3 |
| 5 | local_first: rules > all_local > all_cloud_open_eu | 100 (half B), threshold 1.01 from half A | 94.7% (at least 49.9%) not shown | 45.5% (at least 11.6%) fails | 68.7% | 0.0000 / 0.02 / 630 within (est.) | phone_flagship: 0.1 s (0 to 0.2) fits warm (est.), cold start not known<br>phone_midrange: 0.2 s (0 to 1.1) unclear (est.) | phone_flagship: 1 s (0.7 to 1.6) fits warm (est.), cold start not known<br>phone_midrange: 1.1 s (0.7 to 2.3) unclear (est.) | fails: 1, open points: 3 |
| 6 | local_first: all_local > all_cloud_open_eu | 100 (half B), threshold 1.01 from half A | 94.6% (at least 49.9%) not shown | 41.8% (at least 7.8%) fails | 95.0% | 0.0000 / 0.03 / 870 within (est.) | phone_flagship: 0.1 s (0 to 0.2) fits warm (est.), cold start not known<br>phone_midrange: 0.2 s (0 to 1.1) unclear (est.) | phone_flagship: 1 s (0.7 to 1.6) fits warm (est.), cold start not known<br>phone_midrange: 1.1 s (0.7 to 2.3) unclear (est.) | fails: 1, open points: 3 |
| 7 | local_flags_cloud_confirms: all_local > all_cloud_open_eu | 100 (half B), thresholds from half A: scam: always up; legit: always up | 94.6% (at least 49.9%) not shown | 41.8% (at least 7.8%) fails | 95.0% | 0.0000 / 0.03 / 870 within (est.) | phone_flagship: 0.1 s (0 to 0.2) fits warm (est.), cold start not known<br>phone_midrange: 0.2 s (0 to 1.1) unclear (est.) | phone_flagship: 1 s (0.7 to 1.6) fits warm (est.), cold start not known<br>phone_midrange: 1.1 s (0.7 to 2.3) unclear (est.) | fails: 1, open points: 3 |
| 8 | rules | 202 (all cases) | 38.0% (at least 11.6%) fails | 20.6% (at least 2.7%) fails | 0.0% | 0.0000 / 0.00 / 0 within (est.) | phone_flagship: no local model; rules take no time<br>phone_midrange: no local model; rules take no time | phone_flagship: 0 s fits (est.)<br>phone_midrange: 0 s fits (est.) | fails: 2, open points: 0 |
| 9 | all_cloud_top | 202 (all cases) | 98.0% (at least 72.2%) not shown | 91.2% (at least 73.4%) not shown, value misses | 100.0% | 0.0047 / 4.72 / 141690 over (est.) | phone_flagship: no local model<br>phone_midrange: no local model | phone_flagship: 3.5 s (2.3 to 5.2) does not fit (est.)<br>phone_midrange: 3.5 s (2.3 to 5.2) does not fit (est.) | ruled out: no answer offline |
| 10 | local_first: rules > all_cloud_open_eu | 202 (all cases) | 94.0% (at least 66.3%) not shown | 52.2% (at least 28.2%) fails | 74.1% | 0.0000 / 0.02 / 690 within (est.) | phone_flagship: no local model; rules take no time<br>phone_midrange: no local model; rules take no time | phone_flagship: 0.9 s (0.6 to 1.4) fits (est.)<br>phone_midrange: 0.9 s (0.6 to 1.4) fits (est.) | ruled out: no answer offline for items the rules cannot decide |
| 11 | all_cloud_open_eu | 202 (all cases) | 96.0% (at least 72.2%) not shown | 52.0% (at least 28.7%) fails | 100.0% | 0.0000 / 0.03 / 900 within (est.) | phone_flagship: no local model<br>phone_midrange: no local model | phone_flagship: 0.9 s (0.6 to 1.4) fits (est.)<br>phone_midrange: 0.9 s (0.6 to 1.4) fits (est.) | ruled out: no answer offline |
| 12 | local_first: rules > all_cloud_top | 202 (all cases) | 95.0% (at least 66.3%) not shown | 87.6% (at least 67.6%) fails | 74.1% | 0.0036 / 3.55 / 106620 over (est.) | phone_flagship: no local model; rules take no time<br>phone_midrange: no local model; rules take no time | phone_flagship: 3.2 s (2.1 to 4.8) does not fit (est.)<br>phone_midrange: 3.2 s (2.1 to 4.8) does not fit (est.) | ruled out: no answer offline for items the rules cannot decide |

Value (bound) verdict. Time: 95th percentile, then fast and slow ends of the device profile's band.

Cost and cases sent at the ends of the class-share range:

- local_first: rules > all_local > all_cloud_top: scam 2%: 68.9% sent, 0.0034 EUR per case over (est.); scam 15%: 68.5% sent, 0.0033 EUR per case over (est.)
- local_first: all_local > all_cloud_top: scam 2%: 95.0% sent, 0.0045 EUR per case over (est.); scam 15%: 95.0% sent, 0.0045 EUR per case over (est.)
- local_flags_cloud_confirms: all_local > all_cloud_top: scam 2%: 95.0% sent, 0.0045 EUR per case over (est.); scam 15%: 95.0% sent, 0.0045 EUR per case over (est.)
- all_local: scam 2%: 0.0% sent, 0.0000 EUR per case within (est.); scam 15%: 0.0% sent, 0.0000 EUR per case within (est.)
- local_first: rules > all_local > all_cloud_open_eu: scam 2%: 68.9% sent, 0.0000 EUR per case within (est.); scam 15%: 68.5% sent, 0.0000 EUR per case within (est.)
- local_first: all_local > all_cloud_open_eu: scam 2%: 95.0% sent, 0.0000 EUR per case within (est.); scam 15%: 95.0% sent, 0.0000 EUR per case within (est.)
- local_flags_cloud_confirms: all_local > all_cloud_open_eu: scam 2%: 95.0% sent, 0.0000 EUR per case within (est.); scam 15%: 95.0% sent, 0.0000 EUR per case within (est.)
- rules: scam 2%: 0.0% sent, 0.0000 EUR per case within (est.); scam 15%: 0.0% sent, 0.0000 EUR per case within (est.)
- all_cloud_top: scam 2%: 100.0% sent, 0.0047 EUR per case over (est.); scam 15%: 100.0% sent, 0.0047 EUR per case over (est.)
- local_first: rules > all_cloud_open_eu: scam 2%: 75.1% sent, 0.0000 EUR per case within (est.); scam 15%: 73.0% sent, 0.0000 EUR per case within (est.)
- all_cloud_open_eu: scam 2%: 100.0% sent, 0.0000 EUR per case within (est.); scam 15%: 100.0% sent, 0.0000 EUR per case within (est.)
- local_first: rules > all_cloud_top: scam 2%: 75.1% sent, 0.0036 EUR per case over (est.); scam 15%: 73.0% sent, 0.0035 EUR per case over (est.)

Thresholds chosen on half A:

- local_first: rules > all_local > all_cloud_top: all_local decides when its confidence is at least 1.01 (no threshold clears every requirement on half A; 102 cases). Decided locally on half B: 29.0%.
- local_first: all_local > all_cloud_top: all_local decides when its confidence is at least 1.01 (no threshold clears every requirement on half A; 102 cases). Decided locally on half B: 0.0%.
- local_flags_cloud_confirms: all_local > all_cloud_top: scam: always up; legit: always up (no threshold clears every requirement on half A; 102 cases, 36 combinations). On half B, items with a connection: 100.0% sent up to all_cloud_top; decided locally, by all_local's answer: `scam` 0.0% of 58; `legit` 0.0% of 42.
- local_first: rules > all_local > all_cloud_open_eu: all_local decides when its confidence is at least 1.01 (no threshold clears every requirement on half A; 102 cases). Decided locally on half B: 29.0%.
- local_first: all_local > all_cloud_open_eu: all_local decides when its confidence is at least 1.01 (no threshold clears every requirement on half A; 102 cases). Decided locally on half B: 0.0%.
- local_flags_cloud_confirms: all_local > all_cloud_open_eu: scam: always up; legit: always up (no threshold clears every requirement on half A; 102 cases, 36 combinations). On half B, items with a connection: 100.0% sent up to all_cloud_open_eu; decided locally, by all_local's answer: `scam` 0.0% of 58; `legit` 0.0% of 42.

## Ruled out

- all_cloud_top: no answer offline.
- local_first: rules > all_cloud_open_eu: no answer offline for items the rules cannot decide.
- all_cloud_open_eu: no answer offline.
- local_first: rules > all_cloud_top: no answer offline for items the rules cannot decide.

## Not available

- Nothing.

## Device classes

- phone_flagship: Flagship Android phone (Snapdragon 865 / Galaxy S20 class), DistilBERT, CPU 8 threads. Download 268 MB, memory not known, prefill 883 and decode none (the model writes no tokens) tokens per second, load not known, band 3. Basis: published estimate: stock DistilBERT 145 ms on CPU at a fixed 128 tokens, Samsung Galaxy S20 (Snapdragon 865), with the authors' layer-fusion compiler, which they report runs faster than TFLite (Niu et al. 2020, Table 1); 128 / 0.145 s = 883 tokens per second, scaled linearly to shorter messages; a classifier writes no tokens. Band 3: a different framework from a stock app runtime, and a phone five years older than current flagships. Source: https://arxiv.org/abs/2009.06823. From the facts file data/scam-example/facts.classifier.json.
  - Not modelled: cold load time
  - Not modelled: process memory
  - Not modelled: tokenisation time
  - Not modelled: int8 quantisation (would cut size about 4x)
  - Not modelled: how the app is woken for an incoming message
- phone_midrange: Mid-range Android phone (Galaxy A35 class), DistilBERT, CPU. Download 268 MB, memory not known, prefill 294 and decode none (the model writes no tokens) tokens per second, load not known, band 5. Basis: carried over, our judgement: the Galaxy S20 figure above slowed by a factor of 3 for a mid-range CPU; no published mid-range DistilBERT number found. Source: https://arxiv.org/abs/2009.06823. From the facts file data/scam-example/facts.classifier.json.
  - Not modelled: cold load time
  - Not modelled: process memory
  - Not modelled: tokenisation time
  - Not modelled: thermal throttling
  - Not modelled: how the app is woken for an incoming message

## What the cases can and cannot show

- scams caught: cannot be shown for any option not ruled out on these cases, even with a perfect value. That would need 144 to 157 cases, depending on the option.
- legitimate left alone: cannot be shown for any option not ruled out on these cases, even with a perfect value. That would need 1331 to 2546 cases, depending on the option.
- local_first: rules > all_local > all_cloud_top: scams caught: not shown on 49 cases; a perfect value would need 147 cases; the measured value would need about 425 if it held; legitimate left alone: not shown on 51 cases, and the measured value misses the limit; a perfect value would need 1331 cases.
- local_first: all_local > all_cloud_top: scams caught: not shown on 49 cases; a perfect value would need 147 cases; the measured value would need about 425 if it held; legitimate left alone: not shown on 51 cases, and the measured value misses the limit; a perfect value would need 1331 cases.
- local_flags_cloud_confirms: all_local > all_cloud_top: scams caught: not shown on 49 cases; a perfect value would need 147 cases; the measured value would need about 425 if it held; legitimate left alone: not shown on 51 cases, and the measured value misses the limit; a perfect value would need 1331 cases.

## Open points per option

- local_first: rules > all_local > all_cloud_top: scams caught: not shown; legitimate left alone: not shown; cost: over (est.); local time on phone_flagship: fits warm (est.), cold start not known; end-to-end time on phone_flagship: does not fit (est.); local time on phone_midrange: unclear (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_first: all_local > all_cloud_top: scams caught: not shown; legitimate left alone: not shown; cost: over (est.); local time on phone_flagship: fits warm (est.), cold start not known; end-to-end time on phone_flagship: does not fit (est.); local time on phone_midrange: unclear (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_flags_cloud_confirms: all_local > all_cloud_top: scams caught: not shown; legitimate left alone: not shown; cost: over (est.); local time on phone_flagship: fits warm (est.), cold start not known; end-to-end time on phone_flagship: does not fit (est.); local time on phone_midrange: unclear (est.); end-to-end time on phone_midrange: does not fit (est.).
- all_local: scams caught: not shown; legitimate left alone: fails; local time on phone_flagship: fits warm (est.), cold start not known; end-to-end time on phone_flagship: fits warm (est.), cold start not known; local time on phone_midrange: unclear (est.); end-to-end time on phone_midrange: fits warm (est.), cold start not known.
- local_first: rules > all_local > all_cloud_open_eu: scams caught: not shown; legitimate left alone: fails; local time on phone_flagship: fits warm (est.), cold start not known; end-to-end time on phone_flagship: fits warm (est.), cold start not known; local time on phone_midrange: unclear (est.); end-to-end time on phone_midrange: unclear (est.).
- local_first: all_local > all_cloud_open_eu: scams caught: not shown; legitimate left alone: fails; local time on phone_flagship: fits warm (est.), cold start not known; end-to-end time on phone_flagship: fits warm (est.), cold start not known; local time on phone_midrange: unclear (est.); end-to-end time on phone_midrange: unclear (est.).
- local_flags_cloud_confirms: all_local > all_cloud_open_eu: scams caught: not shown; legitimate left alone: fails; local time on phone_flagship: fits warm (est.), cold start not known; end-to-end time on phone_flagship: fits warm (est.), cold start not known; local time on phone_midrange: unclear (est.); end-to-end time on phone_midrange: unclear (est.).
- rules: scams caught: fails; legitimate left alone: fails.

## Caveats

- Results that used a stand-in for the local model show quality and what reached the cloud. Their time says nothing about a real local machine.
- Leak counts are a lower bound: string matching misses paraphrase, translation and secrets spread over several messages.
- Bounds hold for cases like these only. They give no guarantee for new campaigns, document types, languages or model versions.
- Cost is a list-price estimate; subscriptions have no per-call bill. Local running cost is not counted.
- A threshold is never reported on the cases it was chosen on.
- Note from run.json on how requests were sent: the omp backend adds its own short harness text (date, working directory, fixed instructions) to the system prompt; the outbound log does not show it; thinking or reasoning setting per role: cloud_open_eu off, attacker_a low, attacker_b low
- Local time estimates use the run's token counts, so they include any text such a harness added to the prompts.
