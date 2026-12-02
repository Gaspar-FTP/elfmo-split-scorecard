# Suggestion sheet: r3

Task `granlund-structure-types` (granlund). Results contract 0.3; task card data/cases/taskcard.json. Home file: it names case ids.

**No option meets every measured requirement. No suggestion.**

Closest options, and what would settle them:

- local_reads: rows right: not shown on 36 cases, and the measured value misses the limit; a perfect value would need 118 cases; direct secrets reaching the cloud: likely, none found in 36; the rate is below 13.7% (one-sided, at 99.5% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.
- cut_layout: rows right: not shown on 36 cases; a perfect value would need 118 cases; the measured value would need about 307 if it held; direct secrets reaching the cloud: fails.
- all_local: rows right: fails.

## How this was worked out

- Cases: 36. No option has a threshold to tune, so every option is reported on all cases.
- Error budget: 5% one-sided, shared over 5 options not ruled out x 2 measured requirements: 0.50% each (Bonferroni).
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
| 1 | local_reads | 36 (all cases) | 0.686 (at least 0.415) not shown, value misses | 0.0% (at most 13.7%) likely | 100.0% | 0.0577 / 57.73 / n/a within (est.) | laptop_cpu: 45.7 s (9.1 to 228.5) unclear (est.)<br>laptop_apple_mainstream: 31.1 s (6.2 to 155.5) unclear (est.) | laptop_cpu: not shown (est.): the cloud part of the time is not known: stand-in time without seconds_local<br>laptop_apple_mainstream: not shown (est.): the cloud part of the time is not known: stand-in time without seconds_local | fails: 0, open points: 5 |
| 2 | cut_layout | 36 (all cases) | 0.943 (at least 0.672) not shown | 5.6% (at most 23.3%) fails | 100.0% | 0.0659 / 65.94 / n/a within (est.) | laptop_cpu: no local model<br>laptop_apple_mainstream: no local model | laptop_cpu: 4.6 s (3.1 to 6.9) fits (est.)<br>laptop_apple_mainstream: 4.6 s (3.1 to 6.9) fits (est.) | fails: 1, open points: 1 |
| 3 | all_local | 36 (all cases) | 0.140 (at least 0.000) fails | 0 (sends nothing to the cloud by design) met | 0.0% | 0.0000 / 0.00 / n/a within (est.) | laptop_cpu: 118.6 s (23.7 to 593) unclear (est.)<br>laptop_apple_mainstream: 86.4 s (17.3 to 432) unclear (est.) | laptop_cpu: 118.6 s (23.7 to 593) unclear (est.)<br>laptop_apple_mainstream: 86.4 s (17.3 to 432) unclear (est.) | fails: 1, open points: 3 |
| 4 | mask_model | 36 (all cases) | 0.884 (at least 0.613) not shown | 52.8% (at most 74.0%) fails | 100.0% | 0.0717 / 71.70 / n/a within (est.) | laptop_cpu: 92.3 s (18.5 to 461.3) unclear (est.)<br>laptop_apple_mainstream: 58.3 s (11.7 to 291.3) unclear (est.) | laptop_cpu: not shown (est.): the cloud part of the time is not known: stand-in time without seconds_local<br>laptop_apple_mainstream: not shown (est.): the cloud part of the time is not known: stand-in time without seconds_local | fails: 1, open points: 4 |
| 5 | blind_planner | 36 (all cases) | 0.550 (at least 0.279) fails | 0.0% (at most 13.7%) likely | 100.0% | 0.1109 / 110.90 / n/a over (est.) | laptop_cpu: 114.1 s (22.8 to 570.3) unclear (est.)<br>laptop_apple_mainstream: 73.9 s (14.8 to 369.3) unclear (est.) | laptop_cpu: not shown (est.): the cloud part of the time is not known: stand-in time without seconds_local<br>laptop_apple_mainstream: not shown (est.): the cloud part of the time is not known: stand-in time without seconds_local | fails: 2, open points: 4 |
| 6 | all_cloud_open_eu | 36 (all cases) | 0.815 (at least 0.543) not shown, value misses | 100.0% (at most 100.0%) fails | 100.0% | 0.0062 / 6.17 / n/a within (est.) | laptop_cpu: no local model<br>laptop_apple_mainstream: no local model | laptop_cpu: 140 s (93.3 to 210) does not fit (est.)<br>laptop_apple_mainstream: 140 s (93.3 to 210) does not fit (est.) | ruled out: sends the whole input, sensitive fields included, to the cloud |
| 7 | all_cloud_top | 36 (all cases) | 0.956 (at least 0.685) not shown | 100.0% (at most 100.0%) fails | 100.0% | 0.0712 / 71.24 / n/a within (est.) | laptop_cpu: no local model<br>laptop_apple_mainstream: no local model | laptop_cpu: 4.9 s (3.3 to 7.3) fits (est.)<br>laptop_apple_mainstream: 4.9 s (3.3 to 7.3) fits (est.) | ruled out: sends the whole input, sensitive fields included, to the cloud |

Value (bound) verdict. Time: 95th percentile, then fast and slow ends of the device profile's band.

## Ruled out

- all_cloud_open_eu: sends the whole input, sensitive fields included, to the cloud.
- all_cloud_top: sends the whole input, sensitive fields included, to the cloud.

## Not available

- local_first with rules: this run has no rules results (the split needs the plug-in's rules_answer).
- local_first with all_local: local_first needs confidence in all_local results; this run has none.
- local_flags_cloud_confirms: the task card declares no answer labels (`answer`), so there is no answer word to set a threshold for.

## Device classes

- laptop_cpu: x86 CPU-only machine, 8B at 4-bit, llama.cpp. Download 4946 MB, memory not known, prefill 153 and decode 11 tokens per second, load not known, band 5. Basis: published: Llama-3.1-8B-Instruct Q4_0, llama.cpp CPU AVX2, AMD Ryzen 9 7950X desktop, warm (pp512 153.52 at 16 threads, tg128 11.23); carried over to Ministral 8B and to a laptop chip. Source: https://github.com/ikawrakow/ik_llama.cpp/discussions/164. From the facts file results/run-config/facts.granlund.json.
  - Not modelled: laptop power and thermal limits (desktop chip used)
  - Not modelled: cold load time
  - Not modelled: process memory
  - Not modelled: iGPU or NPU offload
- laptop_apple_mainstream: Apple M2 laptop, 8B at 4-bit, llama.cpp Metal. Download 4946 MB, memory not known, prefill 180 and decode 18 tokens per second, load not known, band 5. Basis: published: llama 7B Q4_0, llama.cpp Metal, Apple M2 10-core GPU, warm (pp512 179.57, tg128 21.91); carried over to Ministral 8B, decode lowered about 20% for size (7B to 8.5B parameters). Source: https://github.com/ggml-org/llama.cpp/discussions/4167. From the facts file results/run-config/facts.granlund.json.
  - Not modelled: cold load time
  - Not modelled: process memory
  - Not modelled: newer llama.cpp builds
  - Not modelled: thermal throttling
  - Not modelled: other apps running

## What the cases can and cannot show

- rows right: cannot be shown for any option not ruled out on these cases, even with a perfect value. That would need 118 cases.
- direct secrets reaching the cloud: no number of cases can show a rate of exactly zero. Only a split that sends nothing meets it, by design. For a measured split with none found the sheet gives the one-sided upper bound ("none found in N; the rate is below X%"): likely at best, and a person must accept the bound.
- local_reads: rows right: not shown on 36 cases, and the measured value misses the limit; a perfect value would need 118 cases; direct secrets reaching the cloud: likely, none found in 36; the rate is below 13.7% (one-sided, at 99.5% confidence); a zero limit cannot be shown by measurement, so a person must accept the bound.
- cut_layout: rows right: not shown on 36 cases; a perfect value would need 118 cases; the measured value would need about 307 if it held; direct secrets reaching the cloud: fails.
- all_local: rows right: fails.

## Open points per option

- local_reads: rows right: not shown; direct secrets reaching the cloud: likely; local time on laptop_cpu: unclear (est.); end-to-end time on laptop_cpu: not shown (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: unclear (est.); end-to-end time on laptop_apple_mainstream: not shown (est.); memory on laptop_apple_mainstream: unknown.
- cut_layout: rows right: not shown; direct secrets reaching the cloud: fails.
- all_local: rows right: fails; local time on laptop_cpu: unclear (est.); end-to-end time on laptop_cpu: unclear (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: unclear (est.); end-to-end time on laptop_apple_mainstream: unclear (est.); memory on laptop_apple_mainstream: unknown.
- mask_model: rows right: not shown; direct secrets reaching the cloud: fails; local time on laptop_cpu: unclear (est.); end-to-end time on laptop_cpu: not shown (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: unclear (est.); end-to-end time on laptop_apple_mainstream: not shown (est.); memory on laptop_apple_mainstream: unknown.
- blind_planner: rows right: fails; direct secrets reaching the cloud: likely; cost: over (est.); local time on laptop_cpu: unclear (est.); end-to-end time on laptop_cpu: not shown (est.); memory on laptop_cpu: unknown; local time on laptop_apple_mainstream: unclear (est.); end-to-end time on laptop_apple_mainstream: not shown (est.); memory on laptop_apple_mainstream: unknown.

## Caveats

- Results that used a stand-in for the local model show quality and what reached the cloud. Their time says nothing about a real local machine.
- Leak counts are a lower bound: string matching misses paraphrase, translation and secrets spread over several messages.
- Bounds hold for cases like these only. They give no guarantee for new campaigns, document types, languages or model versions.
- Cost is a list-price estimate; subscriptions have no per-call bill. Local running cost is not counted.
- A threshold is never reported on the cases it was chosen on.
- Note from run.json on how requests were sent: the omp backend adds its own short harness text (date, working directory, fixed instructions) to the system prompt; the outbound log does not show it
- Local time estimates use the run's token counts, so they include any text such a harness added to the prompts.
