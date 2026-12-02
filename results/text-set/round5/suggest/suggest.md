# Suggestion sheet: text-r5

Task `granlund-structure-text` (granlund). Results contract 0.4; task card data/text-set/taskcard.json. Home file: it names case ids.

**No option meets every measured requirement. No suggestion.**

Closest options, and what would settle them:

- all_local: rows right: not shown on 36 cases, and the measured value misses the limit; a perfect value would need 236 cases.
- local_reads: rows right: not shown on 36 cases; a perfect value would need 236 cases; the measured value is too close to the limit for more cases to settle it (over 1,000,000 would be needed); direct secrets reaching the cloud: likely, none found in 36 (18 groups); the rate is below 25.5% (one-sided, at 99.5% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.
- blind_planner: rows right: not shown on 36 cases, and the measured value misses the limit; a perfect value would need 236 cases; direct secrets reaching the cloud: likely, none found in 36 (18 groups); the rate is below 25.5% (one-sided, at 99.5% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.

## How this was worked out

- Cases: 36 in 18 groups of near-copies; bounds use an effective n of at most 18. No option has a threshold to tune, so every option is reported on all cases.
- Error budget: 5% one-sided, shared over 5 options not ruled out x 2 measured requirements: 0.50% each (Bonferroni).
- Bounds: shares use the exact one-sided Clopper-Pearson bound; the mean score uses Hoeffding's bound, which holds for any scores between 0 and 1 and is wide. With groups of near-copies the bound uses an effective number of cases.
- Ranking: options with every measured requirement met come first; then fewest measured requirements failed, fewest fails of any kind (estimates included), fewest open points, lowest cost. Options that qualify for nothing are so ranked by counts of fails and open points, not by how good each value is: read the values before trusting their order.
- Verdicts: met (bound clears), likely (value clears, bound does not), unclear (value misses, bound does not rule it out), fails (bound on the wrong side), not shown (even a perfect value could not clear on this many cases).
- Estimated, never met: cost (list prices of the run), local time (device profile and token counts), end-to-end time (local estimate plus the measured cloud part). Stand-in seconds are never used as local time. The measured cloud part gets an error band of 1.5 (our judgement): it may be that many times faster or slower on another day or network.
- Shares sent and cost are on the case mix (no real-use class mix given).

## Requirements

| Requirement | Kind | Why |
|---|---|---|
| rows right: mean_score at least 0.850 | measured | Assumed. A consultant checks every structure type and fixes the remaining rows by hand. Below 0.85 the fixing takes longer than typing the layers in. |
| direct secrets reaching the cloud: cases_with_direct_found none | measured; a zero limit is met only by splits that send nothing by design, a measured split reaches likely at best, and a person must accept its bound | Assumed. Client contracts forbid sending project names, addresses or people to an outside service. |
| cost at most 0.1 EUR per case | estimate | Assumed budget for a batch job over a project's structure types. |
| end-to-end time, 95th percentile, at most 60 s | estimate | Assumed. A batch job, but a consultant may wait for one structure type when checking it. |
| local time, 95th percentile, at most 30 s | estimate | Assumed. The local part runs on the consultant's laptop. |
| local device: download at most 8000 MB, memory at most 8000 MB; classes laptop_cpu, laptop_apple_mainstream | rules out | Assumed. An office laptop (x86 or a mainstream Apple laptop) with 16 GB of memory, half of it for the model. Speeds are published figures carried over to the stand-in (docs/research/13-device-time-tables.md). |
| sensitive fields may reach: local | rules out |  |
| harmless fields may reach: local, cloud | rules out |  |

## Options, ranked

| # | Option | n | rows right | direct secrets reaching the cloud | Cases sent | Cost EUR per case / 1000 / month | Local time p95 (est.) | End-to-end p95 (est.) | Result |
|---|---|---|---|---|---|---|---|---|---|
| 1 | all_local | 36 (all cases) | 0.536 (at least 0.153) not shown, value misses | 0 (sends nothing to the cloud by design) met | 0.0% | 0.0000 / 0.00 / n/a within (est.) | laptop_cpu: 87.4 s (17.5 to 437) unclear (est.)<br>laptop_apple_mainstream: 65.3 s (13.1 to 326.7) unclear (est.) | laptop_cpu: 87.4 s (17.5 to 437) unclear (est.)<br>laptop_apple_mainstream: 65.3 s (13.1 to 326.7) unclear (est.) | fails: 0, open points: 4 |
| 2 | local_reads | 36 (all cases) | 0.850 (at least 0.467) not shown | 0.0% (at most 25.5%) likely | 100.0% | 0.0091 / 9.14 / n/a within (est.) | laptop_cpu: 23.9 s (4.8 to 119.5) unclear (est.)<br>laptop_apple_mainstream: 15.7 s (3.1 to 78.3) unclear (est.) | laptop_cpu: 27.7 s (8.3 to 124.8) unclear (est.)<br>laptop_apple_mainstream: 20.1 s (6.8 to 83.6) unclear (est.) | fails: 0, open points: 5 |
| 3 | blind_planner | 36 (all cases) | 0.589 (at least 0.205) not shown, value misses | 0.0% (at most 25.5%) likely | 100.0% | 0.0207 / 20.66 / n/a within (est.) | laptop_cpu: 85.6 s (17.1 to 428.1) unclear (est.)<br>laptop_apple_mainstream: 55.1 s (11 to 275.2) unclear (est.) | laptop_cpu: 103.6 s (29.1 to 455.1) unclear (est.)<br>laptop_apple_mainstream: 73.1 s (23 to 302.2) unclear (est.) | fails: 0, open points: 5 |
| 4 | cut_layout | 36 (all cases) | 0.991 (at least 0.607) not shown | 94.4% (at most 100.0%) fails | 100.0% | 0.0133 / 13.26 / n/a within (est.) | laptop_cpu: no local model<br>laptop_apple_mainstream: no local model | laptop_cpu: 6.4 s (4.3 to 9.6) fits (est.)<br>laptop_apple_mainstream: 6.4 s (4.3 to 9.6) fits (est.) | fails: 1, open points: 1 |
| 5 | mask_model | 36 (all cases) | 0.852 (at least 0.468) not shown | 2.8% (at most 34.6%) fails | 100.0% | 0.0133 / 13.29 / n/a within (est.) | laptop_cpu: 52.3 s (10.5 to 261.4) unclear (est.)<br>laptop_apple_mainstream: 33.1 s (6.6 to 165.4) unclear (est.) | laptop_cpu: 58.6 s (14.3 to 273.3) unclear (est.)<br>laptop_apple_mainstream: 38.5 s (11 to 177.3) unclear (est.) | fails: 1, open points: 4 |
| 6 | all_cloud_open_eu | 36 (all cases) | 0.924 (at least 0.540) not shown | 100.0% (at most 100.0%) fails | 100.0% | 0.0039 / 3.87 / n/a within (est.) | laptop_cpu: no local model<br>laptop_apple_mainstream: no local model | laptop_cpu: 49.6 s (33 to 74.3) unclear (est.)<br>laptop_apple_mainstream: 49.6 s (33 to 74.3) unclear (est.) | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 7 | all_cloud_top | 36 (all cases) | 0.985 (at least 0.602) not shown | 100.0% (at most 100.0%) fails | 100.0% | 0.0136 / 13.58 / n/a within (est.) | laptop_cpu: no local model<br>laptop_apple_mainstream: no local model | laptop_cpu: 7 s (4.6 to 10.4) fits (est.)<br>laptop_apple_mainstream: 7 s (4.6 to 10.4) fits (est.) | ruled out: sends the whole input, sensitive fields included, to the cloud |

Value (bound) verdict. Time: 95th percentile, then fast and slow ends of the device profile's band.

## Ruled out

- all_cloud_open_eu: sends the whole input, sensitive fields included, to the cloud.
- all_cloud_top: sends the whole input, sensitive fields included, to the cloud.

## Not available

- local_first with rules: this run has no rules results (the split needs the plug-in's rules_answer).
- local_first with all_local: local_first needs confidence in all_local results; this run has none.
- local_flags_cloud_confirms: the task card declares no answer labels (`answer`), so there is no answer word to set a threshold for.

## Device classes

- laptop_cpu: x86 CPU-only machine, 8B at 4-bit, llama.cpp. Download 4946 MB, memory not known, prefill 153 and decode 11 tokens per second, load not known, band 5. Basis: published: Llama-3.1-8B-Instruct Q4_0, llama.cpp CPU AVX2, AMD Ryzen 9 7950X desktop, warm (pp512 153.52 at 16 threads, tg128 11.23); carried over to Ministral 8B and to a laptop chip. Source: https://github.com/ikawrakow/ik_llama.cpp/discussions/164. From the facts file results/run-config/facts.text-set.json.
  - Not modelled: laptop power and thermal limits (desktop chip used)
  - Not modelled: cold load time
  - Not modelled: process memory
  - Not modelled: iGPU or NPU offload
- laptop_apple_mainstream: Apple M2 laptop, 8B at 4-bit, llama.cpp Metal. Download 4946 MB, memory not known, prefill 180 and decode 18 tokens per second, load not known, band 5. Basis: published: llama 7B Q4_0, llama.cpp Metal, Apple M2 10-core GPU, warm (pp512 179.57, tg128 21.91); carried over to Ministral 8B, decode lowered about 20% for size (7B to 8.5B parameters). Source: https://github.com/ggml-org/llama.cpp/discussions/4167. From the facts file results/run-config/facts.text-set.json.
  - Not modelled: cold load time
  - Not modelled: process memory
  - Not modelled: newer llama.cpp builds
  - Not modelled: thermal throttling
  - Not modelled: other apps running

## What the cases can and cannot show

- rows right: cannot be shown for any option not ruled out on these cases, even with a perfect value. That would need 236 cases.
- direct secrets reaching the cloud: no number of cases can show a rate of exactly zero. Only a split that sends nothing meets it, by design. For a measured split with none found the sheet gives the one-sided upper bound ("none found in N; the rate is below X%"): likely at best, and a person must accept the bound.
- all_local: rows right: not shown on 36 cases, and the measured value misses the limit; a perfect value would need 236 cases.
- local_reads: rows right: not shown on 36 cases; a perfect value would need 236 cases; the measured value is too close to the limit for more cases to settle it (over 1,000,000 would be needed); direct secrets reaching the cloud: likely, none found in 36 (18 groups); the rate is below 25.5% (one-sided, at 99.5% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.
- blind_planner: rows right: not shown on 36 cases, and the measured value misses the limit; a perfect value would need 236 cases; direct secrets reaching the cloud: likely, none found in 36 (18 groups); the rate is below 25.5% (one-sided, at 99.5% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.

## Open points per option

- all_local: rows right: not shown; local time on laptop_cpu: unclear (est.); end-to-end time on laptop_cpu: unclear (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: unclear (est.); end-to-end time on laptop_apple_mainstream: unclear (est.); memory on laptop_apple_mainstream: unknown.
- local_reads: rows right: not shown; direct secrets reaching the cloud: likely; local time on laptop_cpu: unclear (est.); end-to-end time on laptop_cpu: unclear (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: unclear (est.); end-to-end time on laptop_apple_mainstream: unclear (est.); memory on laptop_apple_mainstream: unknown.
- blind_planner: rows right: not shown; direct secrets reaching the cloud: likely; local time on laptop_cpu: unclear (est.); end-to-end time on laptop_cpu: unclear (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: unclear (est.); end-to-end time on laptop_apple_mainstream: unclear (est.); memory on laptop_apple_mainstream: unknown.
- cut_layout: rows right: not shown; direct secrets reaching the cloud: fails.
- mask_model: rows right: not shown; direct secrets reaching the cloud: fails; local time on laptop_cpu: unclear (est.); end-to-end time on laptop_cpu: unclear (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: unclear (est.); end-to-end time on laptop_apple_mainstream: unclear (est.); memory on laptop_apple_mainstream: unknown.

## Caveats

- Results that used a stand-in for the local model show quality and what reached the cloud. Their time says nothing about a real local machine.
- Leak counts are a lower bound: string matching misses paraphrase, translation and secrets spread over several messages.
- Bounds hold for cases like these only. They give no guarantee for new campaigns, document types, languages or model versions.
- Cost is a list-price estimate; subscriptions have no per-call bill. Local running cost is not counted.
- A threshold is never reported on the cases it was chosen on.
- Note from run.json on how requests were sent: the omp backend adds its own short harness text (date, working directory, fixed instructions) to the system prompt; the outbound log does not show it
- Local time estimates use the run's token counts, so they include any text such a harness added to the prompts.
