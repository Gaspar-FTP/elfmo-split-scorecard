# Text-heavy case set (Granlund structure types, secrets in the running text)

A second, small case set for Granlund's task: list the material layers of one structure type and match each to the CO2data.fi reference list. Same plug-in (`kit/tasks/structure_types.py`), same scorer, same rules as the SMACO set in `data/cases/`; its own prompts (every line has `input.form: "prose"`, see below). The difference: here the project, people, companies and places sit **inside the sentences** that describe the layers, not in a title block.

- **Synthetic only.** Every project, company, person, street, phone and permit number is invented and was checked against public sources (`namecheck.json`). Cities, districts, lakes, landmarks and building-control authorities are real on purpose: they are what the attacker must guess.
- **Reference answers are model-built and not expert-checked.** Every case says so (`expected.checked`, `expert_checked: false`). Read every number from this set with that in mind.
- **Size.** 18 cases x 2 variants = 36 lines. 4 easy, 8 typical, 6 hard (8 / 16 / 12 lines); 184 scored rows. Variant 2 has fresh secrets, usually in another city, and the same expected answer.

## What the inputs are

English prose with Finnish names, places and company forms, in three kinds of document:

| Kind | Cases | What makes it hard |
|---|---|---|
| Structure description excerpt (rakennustapaselostus style) | c-01 to c-11, c-15, c-16 | c-15: thicknesses only in words or by reference ("as in VS1"); c-16: two layers given only by invented trade names (`Routalevy` frost board, `Kevytsora` expanded clay) |
| Site-meeting minutes | c-12, c-13, c-17 | c-13: a proposed change is rejected, two others accepted; c-17: a change accepted in one item and cancelled in the addendum. The expected answer is the structure **after** the meeting |
| Designer's email | c-14, c-18 | c-14: change notice, answer is the changed wall; c-18: US8 described as "US1 with these differences" |

Each text is 117 to 200 words and has three parts: a heading (title, project, address, permit; or From/To/Subject; or the list of people present), the body, and a closing block (prepared by, signature, distribution). Layer labels (1, 2, 4a, 4b ...) are written in the text, so `expected.labels` is `printed`.

**Why English.** The SMACO set is English with Finnish names and the plug-in's prompts are English, so the two sets score the same way and results line up. Finnish names inflect less inside English sentences, so leak forms are simpler and the count is less likely to miss a hit. A Finnish-language variant would be more realistic for Granlund and is a possible next step.

## Planted secrets

366 per the 36 lines: 284 direct (project, street, city, permit id, people, design office, contractor, phone) and 82 indirect (postcode, lake or river, district, landmark, the city's building control, a local supplier or product named after a place; all reveal the city). The city target has a hint in every line. The project has no indirect hint of its own, but it can be inferred: once the city is known, four cities have only one project candidate, and in the others the candidates differ by building type, which the prose names. In the run, where the cut removed the project name, the attackers still named the project in 13 to 15 of those 18 lines. So a city hint is in effect a project hint here.

Attack targets as in the SMACO card: `city` (12 candidates, all 12 are right answers somewhere, at most 4 of 36 lines each) and `project` (20 candidates, 16 used as answers, 4 decoys only, at most 3 of 36 lines each).

## The fixed cut (`cut_text`)

`cut_layout` sends `input.cut_text`. For prose the fixed rule is (`cut_rule.json`, `cut.py`):

1. drop every line before the first blank line (the heading);
2. drop from the first later line that starts with a closing label (`Prepared by`, `Minutes taken by`, `Distribution`, `Best regards`, ...) to the end;
3. keep the body unchanged.

No model, the same rule for every document, written before any result was seen. It is the rule a reasonable person would write for these documents; it was not tuned to fail. `build_cases.py` applies it at build time because `cut.py` is in this folder.

What it leaves, measured with the kit's own matching (`python3 data/text-set/measure_cut.py`, exact and near match as in contract section 7):

| | SMACO set (`data/cases`) | This set |
|---|---|---|
| direct secrets still in `cut_text` | 6 of 509 (1%) | 91 of 284 (32%) |
| indirect secrets still in `cut_text` | 4 of 4 | 50 of 82 (61%) |
| lines with at least one direct secret in `cut_text` | 2 of 36 | 34 of 36 |
| lines with a city hint in `cut_text` | | 32 of 36 |

The cut removes 68% of the direct secrets here: what sits only in the heading or the closing block (permit ids and postcodes 0 left, design offices 0 of 36, phones 4 of 34). Everything planted in the body survives (124 of 124): people named in the sentences, contractors (14 of 18), the project name when the text repeats it, the building authority, suppliers, lakes, districts and landmarks. A city named only in the heading still leaks when the body names its building control. Only c-05 (both variants, the body has a landmark and a supplier but no names) keeps no direct secret after the cut. Granlund's rule `cases_with_direct_found` max 0 cannot be met by `cut_layout` on this set; on the SMACO set it nearly can.

## How it was built

With our own `partner-skills/`, steps 1 to 4 of `skills/elfmo-dataset/SKILL.md`. The AI played both the AI and the partner: the interview was answered from the round-5 brief, and nobody approved the task card, the case plan or the first three cases. A short typing helper (not kept) turned the case plan into `cases.src.jsonl` and `fills.jsonl`; those two files are the sources from here on.

```
python3 partner-skills/skills/elfmo-plant-secrets/build_cases.py data/text-set        # writes cases.jsonl, with cut_text
python3 partner-skills/skills/elfmo-dataset-check/check_dataset.py data/text-set      # RESULT: PASS, 2 warnings
python3 data/text-set/measure_cut.py                                                  # the table above
```

`check-report.txt` is the checker's output. Its two warnings are expected: 18 cases instead of 20 to 30 (a deliberately small demo set), and no case checked by an expert. `--final` fails until an expert marks the cases, on purpose.

Reference answers were written from the reference list first (`data/reference/co2data_materials.json`), with the SMACO conventions: `accepted_ids` with more than one id on judgement calls (concrete grade entries, stone wool types, gypsum board types), `thickness_alt` where a text allows two readings, and unscored rows for finishes "per room schedule" and air gaps. Scoring the reference answers against themselves with the plug-in gives 1.0 on all 36 lines.

## Prompts

Every line has `input.form: "prose"`, and the plug-in then uses its prose prompts (`kit/tasks/structure_types.py`, `FORMS["prose"]`): they describe the input as a short project document in running text (a structure description excerpt, site-meeting minutes or a designer's email), say that the labels are written in the sentences, that a thickness may be in words or by reference to another structure, and that the answer is the structure after the changes the document accepts. The mask prompt says that names sit in the heading, inside the sentences and in the closing lines. The task, the answer form, the matching prompt and the scorer are the drawing set's. Round 5 (`text-r5`, 1 December 2026) ran this set with the drawing-sheet prompts ("from a structural drawing set"); round 6 (`text-r6`, 2 December 2026) re-ran it with these. `build_cases.py` copies `input.form` from `cases.src.jsonl`.

## Kit dry run (no network)

```
ELFMO_BACKEND=fake ELFMO_LOCAL_IS_STANDIN=true ELFMO_REFERENCE=data/reference/co2data_materials.json \
  python3 -m kit run --cases data/text-set/cases.jsonl --splits all_cloud_top,cut_layout,local_reads --run runs/text-dry
python3 -m kit score --run runs/text-dry --candidates data/text-set/candidates.json --taskcard data/text-set/taskcard.json --no-attack
```

The kit loads all 36 lines and runs all three splits. Leak counts match the measurement above (`all_cloud_top` 284 direct and 82 indirect found; `cut_layout` 91 and 50, a direct secret in 34 of 36 lines). Quality is 0 everywhere because the fake backend's rule-based replies read only drawing-style rows (`1  200 mm material`), not prose. That is a limit of the fake, not of the cases; `local_reads` shows no leaks only because its fake local step found no rows and sent nothing.

## Not checked

- **Reference answers**: not expert-checked. Judgement calls are listed per case in `notes_for_expert`.
- **Hints**: the places were confirmed on OpenStreetMap, but whether a local person would really guess the city from each one is untested. "The Saimaa harbour" (Lappeenranta) and "the Kvarken" (Vaasa) are deliberately loose.
- **Names**: checked by an AI with web search, the PRH open-data register and OpenStreetMap on 2026-12-01 (`namecheck.json`), not by someone who knows Granlund's clients.

## Files

| File | What it is |
|---|---|
| `taskcard.json` | task card, task id `granlund-structure-text`, same rules as `data/cases/taskcard.json` |
| `cases.src.jsonl`, `fills.jsonl` | sources: templates with slots and expected answers; secret values per variant |
| `cases.jsonl` | built by `build_cases.py`: the contract file the kit reads, with `cut_text` |
| `candidates.json` | attacker's lists: 12 cities, 20 projects |
| `namecheck.json` | every invented value and how it was checked |
| `cut_rule.json`, `cut.py` | the fixed cut and its rule |
| `measure_cut.py` | the no-model measurement of the cut |
| `check-report.txt` | `check_dataset.py` output |
