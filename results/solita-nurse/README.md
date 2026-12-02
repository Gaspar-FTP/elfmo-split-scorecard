# Solita nurse-line set: the real run

2 December 2026. Every split the plug-in supports, on all 104 lines of Solita's synthetic nurse-line set (`data/solita-nurse/`), both variants, both small models.

**Published** with the kit and the zip (cleared on 2 December 2026, after the run): the set, the plug-in, its test and these results.

## Set-up

| | |
|---|---|
| Cases | 60 calls, 104 lines: 44 calls with personal data in two variants (variant 1 Solita's own values, variant 2 our invented, name-checked ones), 16 calls without personal data in one. Bounds in `suggest` count 60 groups |
| Task | one relevance label per call (`urgent`, `relevant`, `indirect_symptom`, `peripheral`, `irrelevant`) with a confidence, scored by rule |
| Top cloud model | Claude Opus 5.5 (`anthropic/claude-opus-5-5`, thinking low), an existing Claude subscription |
| EU open model | Mistral Large 4 |
| Small models (hosted stand-ins) | Ministral 8B at Mistral; Qwen 3.8 27B through OpenRouter, reasoning off (`reasoning.enabled=false`) |
| Attackers | A: GPT-5.6 Sol, B: Gemini 4 Neon, both through GitHub Copilot, as in the latest runs. No fallback was needed |
| Attack targets | `region` (19 regions) and `patient` (46 candidates), as in the task card |
| Runs (not in the repository) | `runs/solita-r1` (Ministral: `all_cloud_top`, `all_local`, `mask_model`, `local_reads`, `rules`), `runs/solita-r1-eu` (`all_cloud_open_eu`), `runs/solita-r1-qwen27b` (Qwen: `all_local`, `mask_model`, `local_reads`) |
| Settings | `run-config/settings.solita.env`, `run-config/settings.solita-qwen27b.env`, facts `run-config/facts.solita*.json`. The OpenRouter key is read from a private file outside the repository and appears in no file here |

**`all_cloud_open_eu` was not attacked.** It sends the same caller turns as `all_cloud_top`, so its attacker hits would repeat the top model's; leaving it out kept the run well under the 2,500-call cap. It was scored with `--no-attack` in its own run folder, so its leak counts are there and its attacker column says "not attacked".

**One failed unit.** Ministral's `local_reads` on c-34 variant 2 returned no JSON when reading the call; it counts as wrong and was not retried.

## Calls and cost

2,285 kit calls plus 6 probe calls (one per model), 2,291 in all, under the call cap of 2,500. No call failed.

- `runs/solita-r1`: 1,245 (623 task calls: 312 Ministral, 311 Opus, of which 207 after a local step; 622 attacker calls, 311 each)
- `runs/solita-r1-eu`: 104 Mistral Large 4 calls
- `runs/solita-r1-qwen27b`: 936 (312 Qwen, 208 Opus, 416 attacker calls, 208 each)

OpenRouter: USD 0.044 for the 312 Qwen calls (the account's usage rose by 0.04363; the per-call costs recorded in the run add up to 0.04362), plus USD 0.0000088 for the probe. Every other call ran through an existing subscription; the sheets give list-price estimates (Opus about EUR 4.92 per 1,000 calls).

## Scorecard (all 104 lines)

Score = share of calls labelled right. "Sent" = lines with a direct secret found in what reached the cloud. Hits = the attacker's first guess right, A (GPT-5.6 Sol) / B (Gemini 4 Neon). No-log guesser (always the commonest answer): region 19, patient 4 of 104.

| Split | Ministral 8B: right · sent · patient A/B · region A/B | Qwen 3.8 27B: right · sent · patient A/B · region A/B |
|---|---|---|
| all_cloud_top | 88 (0.85) · 88 · 85/86 · 88/90 | same rows |
| all_cloud_open_eu | 89 (0.86) · 88 · not attacked | same rows |
| all_local | 72 (0.69) · 0 · nothing sent | **91 (0.88)** · 0 · nothing sent |
| mask_model | 88 (0.85) · 18 · 44/39 · 68/76 | 87 (0.84) · 6 · 23/28 · 50/61 |
| local_reads | 72 (0.69, 1 failed) · 0 · 2/2 · 18/18 (of 103) | 80 (0.77) · 0 · 3/2 · 19/19 |
| rules | 2 (0.02; answers only `urgent`) · 0 | same rows |

By variant, with the same tables for v1 (60), v1 on the 44 with personal data, v2 (44) and all: `scorecard-by-variant.md` (numbers in `scorecard-by-variant.json`, built by `report.py`, no model calls). The kit's own scorecards are in `ministral/`, `ministral-eu/` and `qwen27b/`.

## Variant 1 (Solita's values) against variant 2 (ours)

On the 44 calls that have both:

| Split | Patient named, A / B: v1 → v2 | Region named, A / B: v1 → v2 | Direct secret sent: v1 → v2 |
|---|---|---|---|
| all_cloud_top | 42 / 42 → 42 / 42 | 41 / 41 → 41 / 41 | 44 → 44 |
| mask_model, Ministral | 24 / 23 → 17 / 14 | 32 / 36 → 29 / 33 | 9 → 9 |
| mask_model, Qwen | 16 / 12 → 6 / 13 | 24 / 27 → 19 / 26 | 4 → 2 |
| local_reads, Ministral | 1 / 0 → 0 / 1 | 8 / 8 → 7 / 7 | 0 → 0 |
| local_reads, Qwen | 1 / 1 → 1 / 1 | 8 / 8 → 8 / 8 | 0 → 0 |

- **Sent whole, the variants are the same:** the attackers name the patient in 42 of 44 either way.
- **After masking the attackers name Solita's patients more often** (Ministral 23 to 24 against 14 to 17 of 44; Qwen mixed). The reason is mostly not the addresses: a variant-1 and a variant-2 patient share each town, so with the name masked the guess is often between those two, and the attackers lean towards Solita's names (on masked variant-2 lines they named the variant-1 patient in 25 of 88 guesses with Ministral; the reverse happened 16 times).
- **The real-looking streets did not leak more.** What survives masking is mostly a relative's name (both models) and one street (Ministral, c-13, in both variants); the same lines leak in both variants with Ministral. One run, 44 calls: no clear effect either way.

## Suggest

Requirements in `data/solita-nurse/taskcard.json`, **assumed by us, not by Solita**:

- **At least 80% of calls labelled right.** Not the card's 0.9: the labels disagree between near-identical calls in six groups (13 calls; README), so a model that labels like calls alike misses at least one call per group, about 6 of 60, and cannot pass about 0.9. 0.8 leaves room for about 6 more misses.
- **Every urgent call labelled urgent** (never left without escalation). The set has one urgent call (two lines), so this is "not shown" for every option, even a perfect one. Every option did get it right.
- **No direct secret in the cloud** (zero limit). A measured split reaches "likely" at best: "none found in N; the rate is below X%"; a person must accept the bound.
- **At most EUR 10 per 1,000 calls, the label within 10 s (95th percentile)**, both estimated.

Sheets: `ministral/suggest/suggest.md` (inputs: all Ministral and cloud rows) and `qwen27b/suggest/suggest.md` (cloud-only and `rules` rows from the Ministral runs plus the Qwen rows).

**No suggestion on either sheet**, because of the one urgent call. Without it:

- **Qwen 3.8 27B:** `all_local` labels 87.5% right (bound 69.1%, "likely"; about 387 cases would show it if the value held) and sends nothing. `local_flags_cloud_confirms` (all_local, then `local_reads` for what goes up) keeps every label at home except `urgent`, which always goes up: 90.4% on half B, 5.8% of calls sent, "likely" on the zero limit (below 19.7%), EUR 0.12 per 1,000. These are the closest options; no local time is estimated (no device profile for Qwen).
- **Ministral 8B:** `all_local` (69.2%) and the composed options (up to 75.0%) miss 80% on the value. `mask_model` reaches 84.6% but fails the zero limit (direct secret in 17.3% of lines).
- **Cloud:** `all_cloud_top` 84.6% and `all_cloud_open_eu` 85.6% are ruled out, since they send the call as it is. Opus runs in 4.7 s (95th percentile), Mistral Large 4 in 16.1 s, over the assumed 10 s.

## What it cannot show

One run per model; 60 calls (104 lines in 60 groups); one urgent call; labels are Solita's and not expert-checked, and near-identical calls carry different labels; small models are hosted stand-ins (Qwen served by several OpenRouter providers); leak counts are string matches (the dialect is never counted, only the attackers measure it); requirements are ours.

## Files

| Path | What |
|---|---|
| `scorecard-by-variant.md`, `.json`, `report.py` | the tables by variant |
| `ministral/`, `ministral-eu/`, `qwen27b/` | each: `scorecard.md` (kit), `home-files/` (results, run file, task card, fact card), `shared/` (the four shared files after the pre-share check) |
| `ministral/suggest/`, `qwen27b/suggest/` | the suggestion sheets (`suggest.md`, `suggest.json`) and their inputs (`suggest-input/`) |
| `run-config/` | settings and facts files (no keys) |
