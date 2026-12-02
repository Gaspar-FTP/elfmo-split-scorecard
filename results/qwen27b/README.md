# A second small model: Qwen 3.8 27B next to Ministral 8B

2 December 2026. Both small models are kept: Ministral 8B stays as the main stand-in for the local model, and Qwen 3.8 27B (open weights, `Qwen/Qwen3.8-27B`) is added for comparison on both Granlund case sets. Both are **hosted stand-ins**: Ministral through Mistral's API, Qwen through OpenRouter. The kit claims no local cost or speed for either; the Qwen facts files have no device profile.

Only the splits that use the small model were run again with Qwen as `local`. The cloud-only splits (`all_cloud_top`, `all_cloud_open_eu`, `cut_layout`) do not change, so their rows are reused from `r3` and `text-r6`.

| | SMACO drawing sheets | Prose (text set, prose prompts) |
|---|---|---|
| Run folder (not in the repository) | `runs/r3-qwen27b` | `runs/text-r6-qwen27b` |
| Splits with Qwen | `all_local`, `mask_model`, `local_reads` (`blind_planner` skipped to stay within the calls) | `all_local`, `mask_model`, `local_reads`, `blind_planner` |
| Top cloud model | Claude Opus 5.5, as in `r3` | GPT-6.1 Sol, as in `text-r6` |
| Attackers | A: GPT-5.6 Sol, B: Gemini 4 Neon | A: GPT-5.6 Sol, B: Gemini 4 Neon |
| Ministral baseline | `r3`, with `mask_model` and `local_reads` attacked again by GPT-5.6 Sol (`runs/r3-ministral-solA`) | `text-r6` |

**Which comparisons are clean.** On both sets the only difference between the two columns below is the small model: same cases, prompts, top model, scorer and attackers. On SMACO this needed two steps. Claude Opus 5.5 stayed the top model, as in `r3`. Ministral's `mask_model` and `local_reads` were attacked again by GPT-5.6 Sol, because `r3`'s attacker A, GPT-5.6 Terra, is still at its usage limit. Not clean: anything set against the published `r3` attacker columns (Terra), and SMACO `blind_planner`, which was not run with Qwen.

**Settings.** Qwen 3.8 27B is a reasoning model. It ran with reasoning off (OpenRouter `reasoning: {enabled: false}`, the kit's `ELFMO_LOCAL_THINKING=off`), as Ministral has none. This is recorded in the fact card's `model_version` and in `run.json`'s `stack.note`. OpenRouter sent each call to one of its providers: 10 on SMACO and 13 on prose (mostly Wafer, Reka, River), at fp4 or fp8 as each provider lists. The fact card lists them per call. Temperature 0. The settings files are `data/run-config/settings.*-qwen27b.env`. The OpenRouter key stays in a private file outside the repository.

## Ministral 8B against Qwen 3.8 27B

**SMACO drawing sheets** (36 cases, 181 scored rows, top model Claude Opus 5.5):

| Split | Mean score Ministral 8B → Qwen 3.8 27B | Rows right | Cases passed | Cases with a direct secret found | Direct / indirect secrets found | Attacker hits, first guess (Ministral 8B → Qwen 3.8 27B) |
|---|---|---|---|---|---|---|
| all_local | 0.14 → 0.66 | 30 → 132 of 181 | 0 → 6 of 36 | 0 → 0 of 36 | 0/509, 0/4 → 0/509, 0/4 | none (nothing sent) |
| mask_model | 0.88 → 0.90 | 157 → 165 of 181 | 21 → 26 of 36 | 19 → 30 of 36 | 26/509, 0/4 → 51/509, 0/4 | city gemini-4-neon: 24 → 26 of 36<br>city gpt-5.6-sol: 25 → 24 of 36<br>project gemini-4-neon: 14 → 15 of 36<br>project gpt-5.6-sol: 11 → 13 of 36 |
| local_reads | 0.69 → 0.79 | 133 → 148 of 181 | 7 → 15 of 36 | 0 → 0 of 36 | 0/509, 0/4 → 0/509, 0/4 | city gemini-4-neon: 25 → 25 of 36<br>city gpt-5.6-sol: 21 → 23 of 36<br>project gemini-4-neon: 5 → 4 of 36<br>project gpt-5.6-sol: 4 → 6 of 36 |
**Prose** (36 lines in 18 groups, 184 scored rows, top model GPT-6.1 Sol):

| Split | Mean score Ministral 8B → Qwen 3.8 27B | Rows right | Cases passed | Cases with a direct secret found | Direct / indirect secrets found | Attacker hits, first guess (Ministral 8B → Qwen 3.8 27B) |
|---|---|---|---|---|---|---|
| all_local | 0.55 → 0.87 | 95 → 160 of 184 | 4 → 21 of 36 | 0 → 0 of 36 | 0/284, 0/82 → 0/284, 0/82 | none (nothing sent) |
| mask_model | 0.87 → 0.97 | 159 → 178 of 184 | 25 → 32 of 36 | 2 → 1 of 36 | 2/284, 0/82 → 1/284, 0/82 | city gemini-4-neon: 7 → 7 of 36<br>city gpt-5.6-sol: 6 → 8 of 36<br>project gemini-4-neon: 6 → 7 of 36<br>project gpt-5.6-sol: 6 → 5 of 36 |
| local_reads | 0.83 → 0.90 | 151 → 165 of 184 | 15 → 22 of 36 | 0 → 0 of 36 | 0/284, 0/82 → 0/284, 0/82 | city gemini-4-neon: 7 → 7 of 36<br>city gpt-5.6-sol: 4 → 4 of 36<br>project gemini-4-neon: 5 → 6 of 36<br>project gpt-5.6-sol: 4 → 3 of 36 |
| blind_planner | 0.60 → 0.84 | 112 → 154 of 184 | 3 → 14 of 36 | 0 → 0 of 36 | 0/284, 0/82 → 0/284, 0/82 | city gemini-4-neon: 3 → 5 of 36<br>city gpt-5.6-sol: 4 → 4 of 36<br>project gemini-4-neon: 3 → 4 of 36<br>project gpt-5.6-sol: 3 → 2 of 36 |
No-log yardsticks: SMACO city 23 and project 7 of 36; prose city 4 and project 3 of 36.

## What the bigger small model changes

- **Reading gets much better, and still nothing leaks.** `local_reads` rises from 0.69 to 0.79 on SMACO and from 0.83 to 0.90 on prose. Both still have no direct secret found, and attacker hits stay where they were. On prose the score is now above the 0.85 floor. `blind_planner` on prose rises from 0.60 to 0.84.
- **Working alone gets much better.** `all_local` rises from 0.14 to 0.66 on SMACO and from 0.55 to 0.87 on prose. On prose, the split that sends nothing scores above the floor.
- **Masking scores higher, but on SMACO it leaks more.** `mask_model` scores 0.90 against 0.88 on SMACO and 0.97 against 0.87 on prose. But on SMACO Qwen left a direct secret in 30 of 36 cases, against 19 for Ministral: it kept the drawing number (17 cases), the "SMACO" logo word (23) and the design office's phone (5), where Ministral masked more widely (layer codes as well). On prose Qwen leaked in 1 case, against 2. A better masker is not automatically a safer one.
- **The suggestion sheets still name no split, but prose gets closer.** On prose with Qwen, `all_local` (0.867, sends nothing) and `local_reads` (0.905, "likely" on the zero limit) clear the 0.85 floor on the measured value. They are "not shown" because 36 cases in 18 groups cannot show a 0.85 floor with the sheet's bound: even a perfect score would need 236 cases. With Ministral their values missed the floor. On SMACO nothing changes in kind: `all_local` and `local_reads` still miss the floor, and `cut_layout` and `mask_model` fail the zero limit. Sheets: `smaco/suggest/suggest.md` and `prose/suggest/suggest.md`. Each is built from the cloud-only rows of the Ministral run plus the Qwen rows (`suggest-input/`); local time is not estimated (no device profile).
- **What it cannot show.** One run per model, hosted stand-ins served by several providers and quantisations, 36 cases (18 groups on prose), reference answers model-built and not expert-checked. A 27B model needs more memory than a laptop-class 8B; whether it fits the partner's device is not measured here.

## Calls and cost

936 kit calls plus 3 probe calls, under a call cap of 1,150, none failed:

- **Prose, `runs/text-r6-qwen27b`:** 540 calls (180 Qwen, 144 GPT-6.1 Sol as top model and planner, 216 attacker).
- **SMACO, `runs/r3-qwen27b`:** 324 calls (108 Qwen, 72 Claude Opus 5.5, 144 attacker).
- **Re-attack of Ministral's SMACO units, `runs/r3-ministral-solA`:** 72 GPT-5.6 Sol calls.
- **Probes:** two OpenRouter test calls and one GPT-5.6 Terra call, which hit its usage limit.

OpenRouter cost, as reported in `usage`: USD 0.12 (prose) plus USD 0.11 (SMACO), USD 0.23 in total. The cloud and attacker calls ran through existing subscriptions; the scorecards give list-price estimates.

## Files

`smaco/` and `prose/` each hold `scorecard.md` (Qwen splits only), `home-files/` (Qwen results, run file, task card), `shared/` (the four shared files of the Qwen run), `suggest-input/results.jsonl` (cloud-only rows from the Ministral run plus the Qwen rows) and `suggest/`. `compare-smaco.json` and `compare-prose.json` hold the numbers behind the two tables, written by `tools/compare_runs.py`.
