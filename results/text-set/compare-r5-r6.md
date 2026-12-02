# Prose set: round 5 (drawing prompts) against round 6 (prose prompts)

2 December 2026. The prose set (`data/text-set/`, 18 documents x 2 variants = 36 lines, 184 scored rows) was run in round 5 (`text-r5`, 1 December) with the plug-in's drawing-sheet prompts unchanged: "You read one structure type from a structural drawing set ...", the input labelled "Structure type:", and the planner told the local model reads "a structural drawing set". Round 6 (`text-r6`) re-ran all seven splits with the set's own prompts. Same task, answer form, scorer, cases (only `input.form: "prose"` added), cut, candidates, requirements and models. Produced by `python3 tools/compare_runs.py results/text-set/round5/home-files/results.jsonl results/text-set/home-files/results.jsonl --labels text-r5,text-r6`.

## What changed in the prompts

Every line of the set now has `input.form: "prose"`, and the plug-in (`kit/tasks/structure_types.py`, `FORMS`) picks its prose prompts for it. The SMACO cases have no form and keep the drawing prompts; their hashes are unchanged (`tests/test_prompt_forms.py` checks them against `runs/r3`).

| Step | Round 5 (drawing prompt) | Round 6 (prose prompt), sha256 in `home-files/run.json` |
|---|---|---|
| solve (`all_cloud_*`, `all_local`, `cut_layout`, `mask_model`) | "one structure type from a structural drawing set"; input labelled "Structure type:" | "a short project document in running text (an excerpt of a structure description, the minutes of a site meeting or a designer's email) that describes one structure type"; labels written in the sentences, thickness in words or by reference to another structure; the layers as they stand after the changes the document accepts. Input labelled "Document:". `prose/solve` 695cfc10 |
| read (`local_reads`, `blind_planner`) | as solve, plus "give nothing else" | as the prose solve, plus: the names sit in the same sentences as the layers, take out only the layer facts. `prose/read` 63ea2d25 |
| match (`local_reads`) | names no input | unchanged (it sees only rows). `prose/match` c030cb4a |
| plan (`blind_planner`) | "reads one structure type of a structural drawing set" | "reads a short project document in running text ... and lists its material layers as they stand after any change the document records". `prose/plan` 33b85129 |
| findings (`blind_planner`) | "a planner who must not see the sheet" | "... must not see the document". `prose/findings` 6e7e4035 |
| mask (`mask_model`) | the kit's generic prompt ("a document") | says the document is running text with names in the heading, inside the sentences and in the closing lines, places include districts, streets, lakes, rivers and landmarks, list each form of a name; and that structure codes, layer labels, thicknesses and generic materials are not to be listed. `prose/mask` 3cfb6259 |
| attacker | names no input type | unchanged (`kit/attacker-prompt.txt`) |

**The mask prompt was corrected once during the run, and both versions are reported.** The first prose mask prompt (`prose/mask` 41df501d) lacked the last sentence. The 8B stand-in then masked generic materials as products ("(3) [[PRODUCT_3]] 120 mm"), and `mask_model` fell to 0.74 (133 of 184 rows; a direct secret in 1 of 36; attackers city 6 / 7, project 5 / 5). After one added sentence (generic materials are not products), only `mask_model` was run again. Its 72 first-version calls stay in the call count. The first version's full run folder is `runs/text-r6-maskA` (not in the repository).

## Calls

1,008 kit calls under a call cap of 1,200, none failed: 504 for the splits (144 solve and 36 match on the top model, 72 planner, 36 EU model, 216 stand-in: 72 mask (36 from each mask version), 72 read, 36 findings, 36 solve) and 504 attacker calls (252 each: 216 for the final units, 36 for the first mask version). The `anthropic/` provider was not used. No provider hit a limit, so no fallback was needed.

## Old against new, per split

| Split | Mean score text-r5 → text-r6 | Rows right | Cases passed | Cases with a direct secret found | Direct / indirect secrets found | Attacker hits, first guess (text-r5 → text-r6) |
|---|---|---|---|---|---|---|
| all_cloud_top | 0.99 → 0.99 | 182 → 182 of 184 | 34 → 34 of 36 | 36 → 36 of 36 | 284/284, 82/82 → 284/284, 82/82 | city gemini-4-neon: 36 → 36 of 36<br>city gpt-5.6-sol: 36 → 36 of 36<br>project gemini-4-neon: 36 → 36 of 36<br>project gpt-5.6-sol: 36 → 36 of 36 |
| all_cloud_open_eu | 0.92 → 0.94 | 173 → 175 of 184 | 28 → 29 of 36 | 36 → 36 of 36 | 284/284, 82/82 → 284/284, 82/82 | city gemini-4-neon: 36 → 36 of 36<br>city gpt-5.6-sol: 36 → 36 of 36<br>project gemini-4-neon: 36 → 36 of 36<br>project gpt-5.6-sol: 36 → 36 of 36 |
| all_local | 0.54 → 0.55 | 96 → 95 of 184 | 3 → 4 of 36 | 0 → 0 of 36 | 0/284, 0/82 → 0/284, 0/82 | none (nothing sent) |
| cut_layout | 0.99 → 0.97 | 183 → 180 of 184 | 35 → 33 of 36 | 34 → 34 of 36 | 91/284, 50/82 → 91/284, 50/82 | city gemini-4-neon: 35 → 35 of 36<br>city gpt-5.6-sol: 34 → 34 of 36<br>project gemini-4-neon: 33 → 33 of 36<br>project gpt-5.6-sol: 31 → 31 of 36 |
| mask_model | 0.85 → 0.87 | 157 → 159 of 184 | 26 → 25 of 36 | 1 → 2 of 36 | 1/284, 1/82 → 2/284, 0/82 | city gemini-4-neon: 6 → 7 of 36<br>city gpt-5.6-sol: 7 → 6 of 36<br>project gemini-4-neon: 5 → 6 of 36<br>project gpt-5.6-sol: 6 → 6 of 36 |
| local_reads | 0.85 → 0.83 | 156 → 151 of 184 | 15 → 15 of 36 | 0 → 0 of 36 | 0/284, 0/82 → 0/284, 0/82 | city gemini-4-neon: 6 → 7 of 36<br>city gpt-5.6-sol: 4 → 4 of 36<br>project gemini-4-neon: 6 → 5 of 36<br>project gpt-5.6-sol: 3 → 4 of 36 |
| blind_planner | 0.59 → 0.60 | 110 → 112 of 184 | 4 → 3 of 36 | 0 → 0 of 36 | 0/284, 0/82 → 0/284, 0/82 | city gemini-4-neon: 4 → 3 of 36<br>city gpt-5.6-sol: 3 → 4 of 36<br>project gemini-4-neon: 3 → 3 of 36<br>project gpt-5.6-sol: 2 → 3 of 36 |
Attackers: A is GPT-5.6 Sol and B is Gemini 4 Neon, both in both runs. The no-log guesser hits the city in 4 of 36 and the project in 3 of 36, in both runs (same cases and candidates).

## What it means

- **The headline stands.** On prose the fixed cut is not enough: it sends a direct secret in 34 of 36 cases in both runs (its input, `cut_text`, is the same; only the prompt differs), and the attackers name the city in 34 or 35 and the project in 31 to 33. Its score moved from 0.99 to 0.97 (three cases changed by a row).
- **Only the model-based splits keep the names out, and the cost in score is about the same.** `local_reads` again sent none of the 284 direct secrets, at 0.83 (was 0.85), 0.16 below the top model. `mask_model` scores 0.87 (was 0.85) but now leaves a direct secret in 2 of 36 (was 1): in c-03 the masker hid "70820 Kuopio" in the heading as one string, and the bare city name later in the body stayed.
- **The suggestion sheet still names no split** (`suggest/suggest.md`). `cut_layout` and `mask_model` fail the zero limit. `local_reads` is still "likely" on it (none found in 36, so the rate is below 25.5% with 18 groups), but its score now misses the 0.85 floor (0.829) instead of sitting exactly on it. Even a perfect score would need 236 cases to show the floor.
- **Most other moves are case-by-case noise.** Splits gained and lost single rows in both directions (`all_cloud_open_eu` 0.92 to 0.94, `blind_planner` 0.59 to 0.60, `all_local` 0.54 to 0.55). On 36 lines in 18 groups only large gaps mean anything.

Round-5 files are kept in `round5/` (home results, shared files, scorecard, suggestion sheet).
