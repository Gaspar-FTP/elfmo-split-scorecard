# Suggestion sheet: scam-r4

Task `scam-check-example` (example-security-vendor). Results contract 0.4; task card data/scam-example/taskcard.json. Home file: it names case ids.

**No option meets every measured requirement. No suggestion.**

Closest options, and what would settle them:

- all_local: scams caught: not shown on 100 cases; a perfect value would need 168 cases; the measured value would need about 280 if it held; legitimate left alone: fails.
- local_first: all_local > local_reads: scams caught: not shown on 49 cases; a perfect value would need 172 cases; legitimate left alone: fails; legitimate text leaving: not shown on 51 cases; a perfect value would need 151 cases; direct secrets reaching the cloud: not shown on 51 cases; a perfect value would need 151 cases.
- local_first: rules > all_local > local_reads: scams caught: not shown on 49 cases; a perfect value would need 172 cases; legitimate left alone: fails; legitimate text leaving: not shown on 51 cases; a perfect value would need 151 cases; direct secrets reaching the cloud: not shown on 51 cases; a perfect value would need 151 cases.

## How this was worked out

- Cases: 202 in 70 groups of near-copies; bounds use an effective n of at most 70. Options with a threshold are tuned on half A (102 cases) and reported on half B (100 cases); the others are reported on all cases. Halves by class, whole groups on one side, seed 7.
- Error budget: 5% one-sided, shared over 11 options not ruled out x 4 measured requirements: 0.11% each (Bonferroni).
- Bounds: shares use the exact one-sided Clopper-Pearson bound; the mean score uses Hoeffding's bound, which holds for any scores between 0 and 1 and is wide. With groups of near-copies the bound uses an effective number of cases.
- Ranking: options with every measured requirement met come first; then fewest measured requirements failed, fewest fails of any kind (estimates included), fewest open points, lowest cost. Options that qualify for nothing are so ranked by counts of fails and open points, not by how good each value is: read the values before trusting their order.
- Verdicts: met (bound clears), likely (value clears, bound does not), unclear (value misses, bound does not rule it out), fails (bound on the wrong side), not shown (even a perfect value could not clear on this many cases).
- Estimated, never met: cost (list prices of the run), local time (device profile and token counts), end-to-end time (local estimate plus the measured cloud part). Stand-in seconds are never used as local time. The measured cloud part gets an error band of 1.5 (our judgement): it may be that many times faster or slower on another day or network.
- Shares sent and cost are on the real-use class mix of rules.volume.
- Thresholds per answer (local_flags_cloud_confirms): all_local's answer stays on the device when its confidence reaches the threshold for that answer word, else the item goes up to the cloud split. Per word up to 6 values (always stays, always up, and confidences seen on half A), at most 256 combinations (12 here, per option), searched on half A only. A missing confidence counts as 0. The values and bounds reported use half B only, so the grid size does not enter them: each such option counts as one option in the error budget.
- Thresholds: the cheapest one on half A whose every requirement clears with its bound; failing that, on the measured value. Where none clears every requirement on half A: fewest requirements missed, then best mean score on the case mix, then cheapest, then fewest cases sent.
- Offline share 5%: blended into every composed rate (local_first: offline items run the same local stages, and when none is sure enough, the last one decides; local_flags_cloud_confirms: all_local's answer stands whatever its confidence).
- Confidence of all_local on half A: right answers 0.95 on average (85), wrong answers 0.93 (17). A threshold can only send the wrong ones up when they carry lower confidence than the right ones.
- By answer of all_local on half A (count, mean confidence): `scam` 49 right (0.97), 15 wrong (0.96); `legit` 36 right (0.92), 2 wrong (0.70). A threshold per answer can send up the answers that are most often wrong, whatever their confidence.

## Requirements

| Requirement | Kind | Why |
|---|---|---|
| scams caught: pass_rate among class = scam at least 85.0% | measured | A floor, not a target. Assumed: at least 85% of scams caught, and almost no legitimate message wrongly flagged (a hidden one-time code is worse than a missed advert). Published tests of top cloud models without tuning miss about 7-14% of spam at 0.2% false alarms. |
| legitimate left alone: pass_rate among class = legit at least 99.0% | measured | A floor, not a target. Assumed: at least 85% of scams caught, and almost no legitimate message wrongly flagged (a hidden one-time code is worse than a missed advert). Published tests of top cloud models without tuning miss about 7-14% of spam at 0.2% false alarms. |
| legitimate text leaving: cases_sent among class = legit at most 10.0% | measured | Whether any text may leave the phone is a legal yes or no (consent, ePrivacy); here assumed yes with consent. The 10% is a product target on top of that: nine in ten legitimate messages never leave the phone, and direct secrets reach the cloud in at most 10% of legitimate cases. |
| direct secrets reaching the cloud: cases_with_direct_found among class = legit at most 10.0% | measured | Whether any text may leave the phone is a legal yes or no (consent, ePrivacy); here assumed yes with consent. The 10% is a product target on top of that: nine in ten legitimate messages never leave the phone, and direct secrets reach the cloud in at most 10% of legitimate cases. |
| cost at most 0.67 EUR per 1000 cases | estimate | Assumed: about 1% of an assumed wholesale price of EUR 2 per user and month. At 30 messages a month for 1,000,000 users that is EUR 0.67 per 1,000 messages. |
| end-to-end time, 95th percentile, at most 2.0 s | estimate | The verdict should exist before the message is shown or tapped; people click a phishing link within seconds to minutes of opening it. Assumed 2 s end to end, 1 s on the phone. |
| local time, 95th percentile, at most 1.0 s | estimate |  |
| local device: download at most 2500 MB; classes phone_flagship, phone_midrange | rules out | Assumed budget for a model inside a consumer security app: 2.5 GB download on a flagship or mid-range phone. Speeds are published figures carried over to the stand-in, with wide bands (docs/research/13-device-time-tables.md). |
| sensitive fields may reach: local, cloud | rules out |  |
| harmless fields may reach: local, cloud | rules out |  |

## Options, ranked

| # | Option | n | scams caught | legitimate left alone | legitimate text leaving | direct secrets reaching the cloud | Cases sent | Cost EUR per case / 1000 / month | Local time p95 (est.) | End-to-end p95 (est.) | Result |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | all_local | 202 (all cases) | 98.0% (at least 69.0%) not shown | 56.9% (at least 29.4%) fails | 0 (sends nothing to the cloud by design) met | 0 (sends nothing to the cloud by design) met | 0.0% | 0.0000 / 0.00 / 0 within (est.) | phone_flagship: 5.9 s (1.2 to 29.6) does not fit (est.)<br>phone_midrange: 58.8 s (11.8 to 294.1) does not fit (est.) | phone_flagship: 5.9 s (1.2 to 29.6) unclear (est.)<br>phone_midrange: 58.8 s (11.8 to 294.1) does not fit (est.) | fails: 2, open points: 1 |
| 2 | local_first: all_local > local_reads | 100 (half B), threshold 0 from half A (the local stages decide every item: nothing goes up) | 100.0% (at least 56.8%) not shown | 43.1% (at least 8.8%) fails | 0.0% (at most 26.5%) not shown | 0.0% (at most 26.5%) not shown | 0.0% | 0.0000 / 0.00 / 0 within (est.) | phone_flagship: 5.9 s (1.2 to 29.3) does not fit (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | phone_flagship: 5.9 s (1.2 to 29.3) unclear (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | fails: 2, open points: 3 |
| 3 | local_first: rules > all_local > local_reads | 100 (half B), threshold 0 from half A (the local stages decide every item: nothing goes up) | 100.0% (at least 56.8%) not shown | 54.9% (at least 15.2%) fails | 0.0% (at most 26.5%) not shown | 0.0% (at most 26.5%) not shown | 0.0% | 0.0000 / 0.00 / 0 within (est.) | phone_flagship: 5.8 s (1.2 to 29.2) does not fit (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | phone_flagship: 5.8 s (1.2 to 29.2) unclear (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | fails: 2, open points: 3 |
| 4 | local_flags_cloud_confirms: all_local > local_reads | 100 (half B), thresholds from half A: scam: always stays; legit: always stays | 100.0% (at least 56.8%) not shown | 43.1% (at least 8.8%) fails | 0.0% (at most 26.5%) not shown | 0.0% (at most 26.5%) not shown | 0.0% | 0.0000 / 0.00 / 0 within (est.) | phone_flagship: 5.9 s (1.2 to 29.3) does not fit (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | phone_flagship: 5.9 s (1.2 to 29.3) unclear (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | fails: 2, open points: 3 |
| 5 | local_first: all_local > all_cloud_top | 100 (half B), threshold 0.9 from half A | 100.0% (at least 56.8%) not shown | 43.1% (at least 8.8%) fails | 1.9% (at most 34.5%) not shown | 1.9% (at most 34.5%) not shown | 1.7% | 0.0001 / 0.08 / 2280 within (est.) | phone_flagship: 5.9 s (1.2 to 29.3) does not fit (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | phone_flagship: 5.9 s (1.2 to 29.3) unclear (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | fails: 2, open points: 3 |
| 6 | local_first: rules > all_local > all_cloud_top | 100 (half B), threshold 0.9 from half A | 100.0% (at least 56.8%) not shown | 54.9% (at least 15.2%) fails | 1.9% (at most 34.5%) not shown | 1.9% (at most 34.5%) not shown | 1.7% | 0.0001 / 0.08 / 2280 within (est.) | phone_flagship: 5.8 s (1.2 to 29.2) does not fit (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | phone_flagship: 5.8 s (1.2 to 29.2) unclear (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | fails: 2, open points: 3 |
| 7 | local_flags_cloud_confirms: all_local > all_cloud_top | 100 (half B), thresholds from half A: scam: always stays; legit: stays at confidence 0.9 or more | 100.0% (at least 56.8%) not shown | 43.1% (at least 8.8%) fails | 1.9% (at most 34.5%) not shown | 1.9% (at most 34.5%) not shown | 1.7% | 0.0001 / 0.08 / 2280 within (est.) | phone_flagship: 5.9 s (1.2 to 29.3) does not fit (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | phone_flagship: 5.9 s (1.2 to 29.3) unclear (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | fails: 2, open points: 3 |
| 8 | local_first: all_local > mask_model | 100 (half B), threshold 0.9 from half A | 100.0% (at least 56.8%) not shown | 43.1% (at least 8.8%) fails | 1.9% (at most 34.5%) not shown | 1.9% (at most 34.5%) not shown | 1.7% | 0.0001 / 0.08 / 2310 within (est.) | phone_flagship: 5.9 s (1.2 to 29.3) does not fit (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | phone_flagship: 6.2 s (1.2 to 29.3) unclear (est.)<br>phone_midrange: 58.1 s (11.8 to 290.7) does not fit (est.) | fails: 2, open points: 3 |
| 9 | local_first: rules > all_local > mask_model | 100 (half B), threshold 0.9 from half A | 100.0% (at least 56.8%) not shown | 54.9% (at least 15.2%) fails | 1.9% (at most 34.5%) not shown | 1.9% (at most 34.5%) not shown | 1.7% | 0.0001 / 0.08 / 2310 within (est.) | phone_flagship: 5.8 s (1.2 to 29.2) does not fit (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | phone_flagship: 6.2 s (1.2 to 29.2) unclear (est.)<br>phone_midrange: 58.1 s (11.8 to 290.7) does not fit (est.) | fails: 2, open points: 3 |
| 10 | local_flags_cloud_confirms: all_local > mask_model | 100 (half B), thresholds from half A: scam: always stays; legit: stays at confidence 0.9 or more | 100.0% (at least 56.8%) not shown | 43.1% (at least 8.8%) fails | 1.9% (at most 34.5%) not shown | 1.9% (at most 34.5%) not shown | 1.7% | 0.0001 / 0.08 / 2310 within (est.) | phone_flagship: 5.9 s (1.2 to 29.3) does not fit (est.)<br>phone_midrange: 58.1 s (11.6 to 290.7) does not fit (est.) | phone_flagship: 6.2 s (1.2 to 29.3) unclear (est.)<br>phone_midrange: 58.1 s (11.8 to 290.7) does not fit (est.) | fails: 2, open points: 3 |
| 11 | rules | 202 (all cases) | 38.0% (at least 9.9%) fails | 20.6% (at least 2.1%) fails | 0 (sends nothing to the cloud by design) met | 0 (sends nothing to the cloud by design) met | 0.0% | 0.0000 / 0.00 / 0 within (est.) | phone_flagship: no local model; rules take no time<br>phone_midrange: no local model; rules take no time | phone_flagship: 0 s fits (est.)<br>phone_midrange: 0 s fits (est.) | fails: 2, open points: 0 |
| 12 | mask_model | 202 (all cases) | 87.0% (at least 52.7%) not shown | 88.2% (at least 60.3%) not shown, value misses | 95.1% (at most 100.0%) fails | 2.0% (at most 18.5%) not shown | 94.5% | 0.0042 / 4.16 / 124710 over (est.) | phone_flagship: 3.6 s (0.7 to 18.2) unclear (est.)<br>phone_midrange: 37.9 s (7.6 to 189.4) does not fit (est.) | phone_flagship: 5.9 s (2.7 to 20.1) does not fit (est.)<br>phone_midrange: 39.1 s (8.5 to 191.3) does not fit (est.) | ruled out: no answer offline |
| 13 | local_first: rules > local_reads | 202 (all cases) | 89.3% (at least 57.6%) not shown | 63.4% (at least 34.7%) fails | 75.4% (at most 96.4%) fails | 0.0% (at most 14.0%) not shown | 74.1% | 0.0020 / 2.02 / 60630 over (est.) | phone_flagship: 1.6 s (0.3 to 8.1) unclear (est.)<br>phone_midrange: 20.1 s (4 to 100.6) does not fit (est.) | phone_flagship: 4.4 s (2.2 to 12) does not fit (est.)<br>phone_midrange: 22.4 s (5.8 to 103.5) does not fit (est.) | ruled out: no answer offline for items the rules cannot decide |
| 14 | local_reads | 202 (all cases) | 92.0% (at least 63.0%) not shown | 62.7% (at least 36.2%) fails | 100.0% (at most 100.0%) fails | 0.0% (at most 14.0%) not shown | 100.0% | 0.0029 / 2.91 / 87300 over (est.) | phone_flagship: 1.6 s (0.3 to 8.2) unclear (est.)<br>phone_midrange: 20.4 s (4.1 to 101.9) does not fit (est.) | phone_flagship: 4.6 s (2.4 to 12.2) does not fit (est.)<br>phone_midrange: 22.4 s (5.9 to 103.8) does not fit (est.) | ruled out: no answer offline |
| 15 | local_first: rules > mask_model | 202 (all cases) | 88.3% (at least 57.6%) not shown | 89.5% (at least 68.1%) fails | 75.4% (at most 96.4%) fails | 1.9% (at most 18.5%) not shown | 73.5% | 0.0035 / 3.52 / 105750 over (est.) | phone_flagship: 3.4 s (0.7 to 17.2) unclear (est.)<br>phone_midrange: 36.1 s (7.2 to 180.3) does not fit (est.) | phone_flagship: 5.2 s (2.4 to 19) does not fit (est.)<br>phone_midrange: 37.6 s (8.1 to 182.1) does not fit (est.) | ruled out: no answer offline for items the rules cannot decide |
| 16 | all_cloud_top | 202 (all cases) | 98.0% (at least 69.0%) not shown | 91.2% (at least 71.1%) not shown, value misses | 100.0% (at most 100.0%) fails | 86.3% (at most 99.8%) fails | 100.0% | 0.0047 / 4.72 / 141690 over (est.) | phone_flagship: no local model<br>phone_midrange: no local model | phone_flagship: 3.5 s (2.3 to 5.2) does not fit (est.)<br>phone_midrange: 3.5 s (2.3 to 5.2) does not fit (est.) | ruled out: no answer offline |
| 17 | local_first: rules > all_cloud_top | 202 (all cases) | 95.0% (at least 63.0%) not shown | 87.6% (at least 65.2%) fails | 75.4% (at most 96.4%) fails | 75.4% (at most 96.4%) fails | 74.1% | 0.0036 / 3.55 / 106620 over (est.) | phone_flagship: no local model; rules take no time<br>phone_midrange: no local model; rules take no time | phone_flagship: 3.2 s (2.1 to 4.8) does not fit (est.)<br>phone_midrange: 3.2 s (2.1 to 4.8) does not fit (est.) | ruled out: no answer offline for items the rules cannot decide |

Value (bound) verdict. Time: 95th percentile, then fast and slow ends of the device profile's band.

Cost and cases sent at the ends of the class-share range:

- all_local: scam 2%: 0.0% sent, 0.0000 EUR per case within (est.); scam 15%: 0.0% sent, 0.0000 EUR per case within (est.)
- local_first: all_local > local_reads: scam 2%: 0.0% sent, 0.0000 EUR per case within (est.); scam 15%: 0.0% sent, 0.0000 EUR per case within (est.)
- local_first: rules > all_local > local_reads: scam 2%: 0.0% sent, 0.0000 EUR per case within (est.); scam 15%: 0.0% sent, 0.0000 EUR per case within (est.)
- local_flags_cloud_confirms: all_local > local_reads: scam 2%: 0.0% sent, 0.0000 EUR per case within (est.); scam 15%: 0.0% sent, 0.0000 EUR per case within (est.)
- local_first: all_local > all_cloud_top: scam 2%: 1.8% sent, 0.0001 EUR per case within (est.); scam 15%: 1.6% sent, 0.0001 EUR per case within (est.)
- local_first: rules > all_local > all_cloud_top: scam 2%: 1.8% sent, 0.0001 EUR per case within (est.); scam 15%: 1.6% sent, 0.0001 EUR per case within (est.)
- local_flags_cloud_confirms: all_local > all_cloud_top: scam 2%: 1.8% sent, 0.0001 EUR per case within (est.); scam 15%: 1.6% sent, 0.0001 EUR per case within (est.)
- local_first: all_local > mask_model: scam 2%: 1.8% sent, 0.0001 EUR per case within (est.); scam 15%: 1.6% sent, 0.0001 EUR per case within (est.)
- local_first: rules > all_local > mask_model: scam 2%: 1.8% sent, 0.0001 EUR per case within (est.); scam 15%: 1.6% sent, 0.0001 EUR per case within (est.)
- local_flags_cloud_confirms: all_local > mask_model: scam 2%: 1.8% sent, 0.0001 EUR per case within (est.); scam 15%: 1.6% sent, 0.0001 EUR per case within (est.)
- rules: scam 2%: 0.0% sent, 0.0000 EUR per case within (est.); scam 15%: 0.0% sent, 0.0000 EUR per case within (est.)
- mask_model: scam 2%: 95.0% sent, 0.0042 EUR per case over (est.); scam 15%: 94.0% sent, 0.0042 EUR per case over (est.)
- local_first: rules > local_reads: scam 2%: 75.1% sent, 0.0021 EUR per case over (est.); scam 15%: 73.0% sent, 0.0020 EUR per case over (est.)
- local_reads: scam 2%: 100.0% sent, 0.0029 EUR per case over (est.); scam 15%: 100.0% sent, 0.0029 EUR per case over (est.)
- local_first: rules > mask_model: scam 2%: 75.0% sent, 0.0036 EUR per case over (est.); scam 15%: 71.8% sent, 0.0034 EUR per case over (est.)
- all_cloud_top: scam 2%: 100.0% sent, 0.0047 EUR per case over (est.); scam 15%: 100.0% sent, 0.0047 EUR per case over (est.)
- local_first: rules > all_cloud_top: scam 2%: 75.1% sent, 0.0036 EUR per case over (est.); scam 15%: 73.0% sent, 0.0035 EUR per case over (est.)

Thresholds chosen on half A:

- local_first: all_local > local_reads: all_local decides when its confidence is at least 0 (no threshold clears every requirement on half A; 102 cases). Decided locally on half B: 100.0%.
- local_first: rules > all_local > local_reads: all_local decides when its confidence is at least 0 (no threshold clears every requirement on half A; 102 cases). Decided locally on half B: 100.0%.
- local_flags_cloud_confirms: all_local > local_reads: scam: always stays; legit: always stays (no threshold clears every requirement on half A; 102 cases, 12 combinations). On half B, items with a connection: 0.0% sent up to local_reads; decided locally, by all_local's answer: `scam` 100.0% of 78; `legit` 100.0% of 22.
- local_first: all_local > all_cloud_top: all_local decides when its confidence is at least 0.9 (no threshold clears every requirement on half A; 102 cases). Decided locally on half B: 99.0%.
- local_first: rules > all_local > all_cloud_top: all_local decides when its confidence is at least 0.9 (no threshold clears every requirement on half A; 102 cases). Decided locally on half B: 99.0%.
- local_flags_cloud_confirms: all_local > all_cloud_top: scam: always stays; legit: stays at confidence 0.9 or more (no threshold clears every requirement on half A; 102 cases, 12 combinations). On half B, items with a connection: 1.0% sent up to all_cloud_top; decided locally, by all_local's answer: `scam` 100.0% of 78; `legit` 95.5% of 22.
- local_first: all_local > mask_model: all_local decides when its confidence is at least 0.9 (no threshold clears every requirement on half A; 102 cases). Decided locally on half B: 99.0%.
- local_first: rules > all_local > mask_model: all_local decides when its confidence is at least 0.9 (no threshold clears every requirement on half A; 102 cases). Decided locally on half B: 99.0%.
- local_flags_cloud_confirms: all_local > mask_model: scam: always stays; legit: stays at confidence 0.9 or more (no threshold clears every requirement on half A; 102 cases, 12 combinations). On half B, items with a connection: 1.0% sent up to mask_model; decided locally, by all_local's answer: `scam` 100.0% of 78; `legit` 95.5% of 22.

## Ruled out

- mask_model: no answer offline.
- local_first: rules > local_reads: no answer offline for items the rules cannot decide.
- local_reads: no answer offline.
- local_first: rules > mask_model: no answer offline for items the rules cannot decide.
- all_cloud_top: no answer offline.
- local_first: rules > all_cloud_top: no answer offline for items the rules cannot decide.

## Not available

- Nothing.

## Device classes

- phone_flagship: Flagship Android phone (Snapdragon 8 Elite / Galaxy S26 class), 3B at 4-bit, GPU/NPU. Download 2038 MB, memory not known, prefill 1293 and decode 46 tokens per second, load not known, band 5. Basis: published, carried over to Ministral 3B: prefill from Gemma 4 E4B, LiteRT-LM GPU, Galaxy S26 Ultra; decode from Llama-3.2-3B-Instruct-SSD w4a16, Qualcomm GENIE, Snapdragon 8 Elite (self-speculative decoding); warm; no Ministral 3B phone number found. Source: https://developers.google.com/edge/litert-lm/models/gemma-4 ; https://huggingface.co/qualcomm/Llama-v3.2-3B-Instruct-SSD. From the facts file data/scam-example/facts.example-vendor.json.
  - Not modelled: cold load time
  - Not modelled: process memory (Gemma 4 pages show 0.7 to 3.3 GB by backend)
  - Not modelled: sustained-load throttling of 15% to 40%
  - Not modelled: how the app is woken for an incoming message
  - Not modelled: battery
- phone_midrange: Mid-range Android phone (Galaxy A35 class), 3B at 4-bit, CPU. Download 2038 MB, memory not known, prefill 57 and decode 5 tokens per second, load not known, band 5. Basis: user posts, carried over to Ministral 3B: decode 5 tok/s, low end for Gemma 4 E2B Q4_K_M on Galaxy A35 (CPU); prefill 57.5 is Gemma 3n E2B int4 on Galaxy S24 FE CPU; one unit each, not benchmarks. Source: https://dev.to/baiju_rajyaguru_a70384dfd/i-ran-gemma-4-on-a-mid-range-android-phone-heres-what-actually-happened-40ge ; https://news.ycombinator.com/item?id=44044199. From the facts file data/scam-example/facts.example-vendor.json.
  - Not modelled: cold load time
  - Not modelled: process memory
  - Not modelled: thermal throttling and RAM pressure
  - Not modelled: a 3.4B dense model is larger than E2B, so real speed is probably lower
  - Not modelled: how the app is woken for an incoming message

## What the cases can and cannot show

- scams caught: cannot be shown for any option not ruled out on these cases, even with a perfect value. That would need 168 to 183 cases, depending on the option.
- legitimate left alone: cannot be shown for any option not ruled out on these cases, even with a perfect value. That would need 2025 to 2994 cases, depending on the option.
- legitimate text leaving: cannot be shown for any measured option (the others meet it by design) on these cases, even with a perfect value. That would need 151 cases.
- direct secrets reaching the cloud: cannot be shown for any measured option (the others meet it by design) on these cases, even with a perfect value. That would need 151 cases.
- all_local: scams caught: not shown on 100 cases; a perfect value would need 168 cases; the measured value would need about 280 if it held; legitimate left alone: fails.
- local_first: all_local > local_reads: scams caught: not shown on 49 cases; a perfect value would need 172 cases; legitimate left alone: fails; legitimate text leaving: not shown on 51 cases; a perfect value would need 151 cases; direct secrets reaching the cloud: not shown on 51 cases; a perfect value would need 151 cases.
- local_first: rules > all_local > local_reads: scams caught: not shown on 49 cases; a perfect value would need 172 cases; legitimate left alone: fails; legitimate text leaving: not shown on 51 cases; a perfect value would need 151 cases; direct secrets reaching the cloud: not shown on 51 cases; a perfect value would need 151 cases.

## Open points per option

- all_local: scams caught: not shown; legitimate left alone: fails; local time on phone_flagship: does not fit (est.); end-to-end time on phone_flagship: unclear (est.); local time on phone_midrange: does not fit (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_first: all_local > local_reads: scams caught: not shown; legitimate left alone: fails; legitimate text leaving: not shown; direct secrets reaching the cloud: not shown; local time on phone_flagship: does not fit (est.); end-to-end time on phone_flagship: unclear (est.); local time on phone_midrange: does not fit (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_first: rules > all_local > local_reads: scams caught: not shown; legitimate left alone: fails; legitimate text leaving: not shown; direct secrets reaching the cloud: not shown; local time on phone_flagship: does not fit (est.); end-to-end time on phone_flagship: unclear (est.); local time on phone_midrange: does not fit (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_flags_cloud_confirms: all_local > local_reads: scams caught: not shown; legitimate left alone: fails; legitimate text leaving: not shown; direct secrets reaching the cloud: not shown; local time on phone_flagship: does not fit (est.); end-to-end time on phone_flagship: unclear (est.); local time on phone_midrange: does not fit (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_first: all_local > all_cloud_top: scams caught: not shown; legitimate left alone: fails; legitimate text leaving: not shown; direct secrets reaching the cloud: not shown; local time on phone_flagship: does not fit (est.); end-to-end time on phone_flagship: unclear (est.); local time on phone_midrange: does not fit (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_first: rules > all_local > all_cloud_top: scams caught: not shown; legitimate left alone: fails; legitimate text leaving: not shown; direct secrets reaching the cloud: not shown; local time on phone_flagship: does not fit (est.); end-to-end time on phone_flagship: unclear (est.); local time on phone_midrange: does not fit (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_flags_cloud_confirms: all_local > all_cloud_top: scams caught: not shown; legitimate left alone: fails; legitimate text leaving: not shown; direct secrets reaching the cloud: not shown; local time on phone_flagship: does not fit (est.); end-to-end time on phone_flagship: unclear (est.); local time on phone_midrange: does not fit (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_first: all_local > mask_model: scams caught: not shown; legitimate left alone: fails; legitimate text leaving: not shown; direct secrets reaching the cloud: not shown; local time on phone_flagship: does not fit (est.); end-to-end time on phone_flagship: unclear (est.); local time on phone_midrange: does not fit (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_first: rules > all_local > mask_model: scams caught: not shown; legitimate left alone: fails; legitimate text leaving: not shown; direct secrets reaching the cloud: not shown; local time on phone_flagship: does not fit (est.); end-to-end time on phone_flagship: unclear (est.); local time on phone_midrange: does not fit (est.); end-to-end time on phone_midrange: does not fit (est.).
- local_flags_cloud_confirms: all_local > mask_model: scams caught: not shown; legitimate left alone: fails; legitimate text leaving: not shown; direct secrets reaching the cloud: not shown; local time on phone_flagship: does not fit (est.); end-to-end time on phone_flagship: unclear (est.); local time on phone_midrange: does not fit (est.); end-to-end time on phone_midrange: does not fit (est.).
- rules: scams caught: fails; legitimate left alone: fails.

## Caveats

- Results that used a stand-in for the local model show quality and what reached the cloud. Their time says nothing about a real local machine.
- Leak counts are a lower bound: string matching misses paraphrase, translation and secrets spread over several messages.
- Bounds hold for cases like these only. They give no guarantee for new campaigns, document types, languages or model versions.
- Cost is a list-price estimate; subscriptions have no per-call bill. Local running cost is not counted.
- A threshold is never reported on the cases it was chosen on.
- Note from run.json on how requests were sent: the omp backend adds its own short harness text (date, working directory, fixed instructions) to the system prompt; the outbound log does not show it
- Local time estimates use the run's token counts, so they include any text such a harness added to the prompts.
