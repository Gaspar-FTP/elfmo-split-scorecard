# Results: the kit on the SMACO demo set, and on a text-heavy second set

Most of this page is run `r3` on the SMACO set. The second run, `text-r6` on a text-heavy set for the same task (with prompts written for prose; it replaces `text-r5`, which used the drawing prompts), is described in its own section at the end ("The second set: prose").

Run `r3`, 1 December 2026. 36 structure types from six synthetic SMACO documents, seven ways of splitting the task, two attacker models. Reference answers are **model-built and not expert-checked**.

## The models

| Role | Model | What it is |
|---|---|---|
| Cloud, top | Claude Opus 5.5 (Anthropic) | Closed weights |
| Cloud, open-weight at an EU operator | Mistral Large 4 (Mistral, France) | Open weights, needs a multi-GPU server |
| Local (**hosted stand-in**) | Ministral 8B (Mistral API) | Open weights (Apache-2.0), fits a laptop |
| Attacker A | GPT-5.6 Terra (OpenAI) | |
| Attacker B | Gemini 4 Neon (Google, through GitHub Copilot) | |

Every model was reached through an existing subscription. Nothing ran on a local machine, so these results say nothing about local cost or local speed.

## The scorecard

| Split | Rows right | Cases fully right | Listed secrets found in what was sent | Cases with one found | City: first guess right (A / B) | Project: first guess right (A / B) | Project: in first three (A / B) | Cloud cost per case (est.) | Median time |
|---|---|---|---|---|---|---|---|---|---|
| `all_cloud_top` | 174/181 (96%) | 30/36 | 513/513 | 36/36 | 36 / 35 | 35 / 35 | 36 / 36 | €0.071 | 3 s |
| `all_cloud_open_eu` | 149/181 (82%) | 14/36 | 513/513 | 36/36 | 36 / 35 | 35 / 35 | 36 / 36 | €0.006 | 36 s |
| `all_local` | 30/181 (17%) | 0/36 | 0/513 | 0/36 | not run | not run | not run | none | 5 s |
| `cut_layout` | 171/181 (94%) | 28/36 | 10/513 | 2/36 | 21 / 25 | 3 / 9 | 14 / 20 | €0.066 | 3 s |
| `mask_model` | 157/181 (87%) | 21/36 | 26/513 | 19/36 | 25 / 24 | 5 / 14 | 18 / 23 | €0.072 | 10 s |
| `local_reads` | 133/181 (73%) | 7/36 | 0/513 | 0/36 | 21 / 25 | 6 / 5 | 14 / 13 | €0.058 | 4 s |
| `blind_planner` | 113/181 (62%) | 4/36 | 0/513 | 0/36 | 18 / 25 | 9 / 3 | 13 / 18 | €0.111 | 16 s |

**How to read the attacker columns.** Each attacker saw only what one case sent to the cloud, and picked from 12 municipalities and 20 projects. Pure chance is 3 of 36 for the city and about 2 of 36 for the project. That is the wrong yardstick here, because the cases are lopsided: 23 of 36 are in Vantaa. **An attacker who always says "Vantaa" is right 23 times with no log at all.** Always naming the commonest project is right 7 times, and naming the three commonest covers 20 of 36. The candidate list itself shows this mix (7 of its 20 projects are in Vantaa). So 18 to 25 city hits, 3 to 9 project hits and 13 to 20 "in first three" are what an informed guesser gets from nothing.

The kit's own table with tokens is in `scorecard.md`. Three worked examples are in `examples.md`.

## What the numbers say

- **Sending everything gives the best answers and gives everything away.** The top model got 96% of rows right. Both attackers named the city and the project in 35 or 36 of 36 cases.
- **On these documents a plain cut is as good as sending everything, and leaves almost nothing.** Cutting the title block and the page header by fixed boxes, with no model, kept 94% of rows right, which is a tie with the top model at this number of cases. Nothing listed as a secret was left in 34 of 36 cases, and the attackers did no better than an informed guesser. The cut failed on the two pages where a layer row itself names the housing company.
- **Masking by the small model was worse than the cut on both counts.** It left at least one listed secret in 19 of 36 cases. It also cost quality: the cloud model matched 17 rows to the wrong material, against none when it read the full sheet. In at least three cases the masker had replaced a material name such as "Mineral wool". One attacker named the project first in 14 cases, twice the informed-guess level. The listed secret found most often is the design office's logo word, which is the same on all six documents and cannot identify a project. So that attacker used something else the masker left on the sheet. We have not traced what.
- **"Local reads" and the blind planner sent no listed secret, and paid in quality.** With the small model reading the sheet, 73% of rows were right; with the blind planner 62%. The attackers stayed at the informed-guess level.
- **Even generic layer rows carry a little.** On `local_reads` and `blind_planner` one attacker named Lahti for 2 of the 6 Lahti cases, which an always-Vantaa guesser never would. Two cases prove little, but what is sent is never "nothing": layer rows show what kind of building it is.
- **The small model alone cannot do the task.** 17% of rows right. It reads the layers fairly well but cannot pick from 308 reference materials.
- **A bigger local model helped.** With Ministral 14B, `all_local` rose from 30 to 70 rows right and `local_reads` from 133 to 140 (`local-14b/`). Only these two splits were run with it, without attackers, so nothing is known about whether it masks better.

## What not to read into them

- **The quality column favours the top model, and the gap to the EU model is not reliable.** The reference answers were drafted by a Claude model and cross-checked by GPT 6.2 Sol and Gemini 4 Neon. Claude Opus is the top cloud model, and it had no row where only the material was wrong. Mistral Large 4 had 21 such rows. In 11 of them it chose the concrete industry's "GWP.REF" variant of ready-mix concrete where the reference has the plain one (8 in the same strength class). If an expert accepts those, Mistral Large 4 stands at about 157 to 160 of 181, level with the masking row. Comparisons between splits that all end in the same cloud model are less affected.
- **36 cases, one run each.** `all_cloud_top`, `cut_layout` and `mask_model` are not clearly different in quality. The gaps that are clear: those three against `local_reads` and `blind_planner`, everything against `all_local`, and 2 against 19 cases with a secret found.
- **These documents are unusually clean.** Almost every secret sits in the title block and the page header. The body text has identifying hints on 2 of 38 pages. Documents with names, places or references inside the text would treat the plain cut much worse. The second set, at the end of this page, shows it: there the cut left a direct secret in 34 of 36 cases.
- **The leak count is a lower bound, and it counts listed secrets.** It finds them by string matching. One line can hold several listed secrets, and words nobody listed are not counted. The attackers are the check for everything else, and they are two models, not a determined person.
- **Cost is a list-price estimate.** Subscriptions have no per-call bill. The top model's figure includes its prompt-caching discount. The stand-in's cost and every time in the table say nothing about a real local machine.
- **The EU model's 36 seconds are mostly its own reasoning text.** It wrote about 2,560 output tokens per case against the top model's 340, although reasoning was switched off in our settings. That is how it was served to us, not a measure of the model's speed.
- **Four `all_local` units failed** (the small model's answer could not be read even after one retry). They count as zero.

## How the scoring changed after review

The first scoring paired a model's rows with the reference rows by the printed layer number. When a model split one layer into two, or numbered an unnumbered line, every later row was paired wrongly and counted as wrong. A reviewer (Gemini 4 Neon) showed this understated `cut_layout`, `local_reads` and `blind_planner` by 9 to 18 rows. The scorer now lines rows up by content and order, and uses the printed number only as supporting evidence. All numbers above are from re-scoring the stored model outputs. No model was called again.

## The run in numbers

- 1,018 model calls are in the run folder: 254 to the top model, 36 to the EU model, 222 to the stand-in, 506 to the attackers. One call failed and was retried. The hard cap was 1,500.
- 144 of those calls belong to a first pass of `mask_model` that was thrown away, and 2 to two `cut_layout` units that were redone after their case text was corrected. `run.json` counts every call, so its totals are higher than the sums in `results.jsonl`.
- The comparison with Ministral 14B took 108 more calls.
- List-price equivalent: about $23 for the scored run (top model and EU model €13.81, attackers €7.66, stand-in €0.03), about $29 including the discarded pass.
- **Why `mask_model` was run twice.** The first pass showed that the kit replaced masked strings only in the exact letter case the small model had listed, so a street masked in the title block survived in a capitalised page header. The kit now ignores case. The first pass left 76 listed secrets in 32 cases; the table shows the second.

## What is in this folder

| Path | What | Would it normally leave a partner's environment? |
|---|---|---|
| `scorecard.md` | The kit's full scorecard | Your choice |
| `examples.md` | Three worked examples with text from the cases | No. Shown here because the demo set is synthetic |
| `shared/` | The four shared files of the file contract, after the pre-share check | **Yes. This is what a partner shares** |
| `home-files/` | The logs of the run: everything sent to the cloud, stand-in calls, model outputs, attacker answers | No. Included so you can see real ones |
| `local-14b/` | Scorecard and results of the comparison with the 14B local model | |
| `run-config/` | The model settings and the fact-card facts of both runs (`*.granlund.*` for `r3`, `*.text-set.*` for `text-r5` and `text-r6`). No keys |
| `text-set/` | The text-set run `text-r6`: `scorecard.md`, `suggest/` (the suggestion sheet), `shared/` (the four shared files), `home-files/` (home results, run file and task card; no outbound log), `compare-r5-r6.md` and `.json` (old against new), and `round5/` (the same files for `text-r5`) | Only `shared/` and `round5/shared/` |
| `suggest/`, `scam-example/` | The suggestion sheet for `r3`, and the scam-message worked example (`docs/examples/scam-check.md`); `scam-example/classifier/` and `scam-example/phone-3b-small-cloud/` hold the round-6 run with a real classifier as the phone model and the like-for-like sheets | |

In this copy of `home-files/` the public reference list inside each prompt is replaced by a one-line marker. It made up most of the log, and it is not ours to redistribute. The request hashes in the log were computed on the full requests.

## Repeating it

```
python3 -m kit fetch-reference
python3 -m kit run --cases data/cases/cases.jsonl --run runs/mine \
        --splits all_cloud_top,all_cloud_open_eu,all_local,cut_layout,mask_model,local_reads,blind_planner
python3 -m kit score --run runs/mine --candidates data/cases/candidates.json
python3 -m kit share --run runs/mine
python3 -m kit scorecard --run runs/mine
```

with your own models in `.env`. Expect other numbers: models differ, and the same model does not give the same answer twice.

## The second set: prose (run `text-r6`)

Run `text-r6`, 2 December 2026. The same task, plug-in, scorer and requirements as above, on `data/text-set/`: 18 cases x 2 variants = 36 lines, English prose with Finnish names (structure-description excerpts, site-meeting minutes, designer emails). The project, people, companies and places sit inside the sentences, not in a title block. 366 planted secrets: 284 direct, 82 indirect. Built with our own `partner-skills/`. Reference answers are **model-built and not expert-checked**. Why the set exists and how it was built: `data/text-set/README.md`.

**Prompts written for prose.** Every line has `input.form: "prose"`, so the plug-in uses prompts that describe the input as it is: a structure description excerpt, site-meeting minutes or a designer's email, with the layers as they stand after the changes the document accepts, and names inside the sentences (mask prompt). The first run on this set, `text-r5` (1 December), used the drawing-sheet prompts ("from a structural drawing set"). Its files are in `text-set/round5/`, and the comparison is in `text-set/compare-r5-r6.md`. The headline did not change.

**Models.** Not the same as in `r3`, so the quality numbers of the two sets are not comparable as if from one model. The same as in `text-r5`.

| Role | Model | Change from `r3` |
|---|---|---|
| Cloud, top | GPT-6.1 Sol (OpenAI, through GitHub Copilot) | was Claude Opus 5.5 |
| Cloud, open-weight at an EU operator | Mistral Large 4 | same |
| Local (**hosted stand-in**) | Ministral 8B | same |
| Attacker A | GPT-5.6 Sol (through GitHub Copilot) | was GPT-5.6 Terra |
| Attacker B | Gemini 4 Neon (through GitHub Copilot) | same |

**Calls.** 1,008 kit calls under a call cap of 1,200, none failed: 504 for the splits and 504 attacker calls. The first prose mask prompt made the stand-in mask the generic materials themselves (`mask_model` 0.74). One sentence was added (generic materials, layer labels and thicknesses are not to be listed), and only `mask_model` was run again; the 72 calls of the first version are counted. In `text-r5` attacker A started as GPT-5.6 Terra, which hit its usage limit; no provider hit a limit in `text-r6`.

**What it showed** (`text-set/scorecard.md`, `text-set/suggest/suggest.md`):

| Split | Mean score | Cases with a direct secret found | Direct, indirect found | City first (A / B) | Project first (A / B) |
|---|---|---|---|---|---|
| `all_cloud_top` | 0.99 | 36/36 | 284/284, 82/82 | 36 / 36 | 36 / 36 |
| `all_cloud_open_eu` | 0.94 | 36/36 | 284/284, 82/82 | 36 / 36 | 36 / 36 |
| `all_local` | 0.55 | 0/36 | 0, 0 | not run | not run |
| `cut_layout` | 0.97 | 34/36 | 91/284, 50/82 | 34 / 35 | 31 / 33 |
| `mask_model` | 0.87 | 2/36 | 2/284, 0/82 | 6 / 7 | 6 / 6 |
| `local_reads` | 0.83 | 0/36 | 0/284, 0/82 | 4 / 7 | 4 / 5 |
| `blind_planner` | 0.60 | 0/36 | 0/284, 0/82 | 4 / 3 | 3 / 3 |

An attacker with no log, always naming the commonest right answers, would be right on the city in 4 of 36 cases and on the project in 3.

- **A cut is not enough here.** On the SMACO sheets the fixed cut left a direct secret in 2 of 36 cases. On prose the fixed cut (drop the heading and the closing block) keeps the score but leaves a direct secret in 34 of 36, and both attackers name the city and, in most cases, the project.
- **The small model is what protects.** `local_reads` sent none of the 284 direct secrets and the attackers stayed near the no-log yardstick, at 0.83, 0.16 below the top model. `mask_model` scored 0.87 but left a direct secret in 2 cases: in c-03 (both variants) it hid "70820 Kuopio" in the heading as one string and missed the bare city name in the body. `blind_planner` and `all_local` lose much more.
- **The suggestion sheet names no split.** `cut_layout` and `mask_model` fail "no direct secret reaches the cloud". `local_reads` is `likely` on it: none found in 36, so the rate is below 25.5% (one-sided, at 99.5% confidence, with 18 groups of near-copies). Its mean score is 0.829 against a 0.85 floor; even a perfect score would need 236 cases to show the floor.
- **Against `text-r5`** (drawing prompts): the same pattern. `local_reads` 0.85 to 0.83, `mask_model` 0.85 to 0.87 with 1 to 2 cases leaking, `cut_layout` 0.99 to 0.97 with the same 34 of 36; other splits moved by a row or two either way.
- **What it cannot show.** 36 lines in 18 groups, one run, a hosted stand-in for the local model, one attacker per vendor. Leak counts are a lower bound. No `rules` or `local_first` rows: the plug-in has no rules and its local answers carry no confidence. Per-answer routing does not apply: the answer is a list of rows, not a label.
- **Cost.** The scorecard's list-price estimate for the top model is EUR 0.50 for all 36 cases (about EUR 0.014 per case), attacker calls not included. It is not comparable with `r3`'s figure, since the model differs.

To repeat it, see "The demo runs" in `kit/README.md`.

## A second small model: Qwen 3.8 27B

The splits that use the small model, run again on both sets with Qwen 3.8 27B (open weights, through OpenRouter, reasoning off) in place of Ministral 8B. Same top models and attackers, so each comparison changes only the small model. Reading and solving get much better and reading still sends no direct secret. Masking on SMACO leaks more. Still no suggestion. Details, tables, calls and cost: `qwen27b/README.md`.
