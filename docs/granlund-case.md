# Granlund case: SMACO structure-type documents

Draft, 2026-12-01. The case files (`data/cases/`) and the kit are in this repository. The reference extract (`data/reference/`) and the build scripts (`data/build/`) are not: `python3 -m kit fetch-reference` fetches the public list instead. File formats follow `docs/file-contract.md` (0.3).

## The documents

Six English structure-type PDFs with a text layer, in `data/smaco/`. They are synthetic demo documents. We still treat their title blocks as the demo's secrets.

| File | Pages | Project (title block) | Municipality | Cases |
|---|---|---|---|---|
| RY001_EN | 82 | KOY Vantaan Kuusimetsä | Vantaa | 7 |
| RY002_EN | 86 | KOY Vantaan Kuusimetsä 4C | Vantaa | 6 |
| RY003_EN | 20 | KOY Kuusimetsäntien 4 BC Parking | Vantaa | 4 |
| R00Y6000_EN | 20 | Northern Parking Facility, Uusimetsän vaihe 5 | Vantaa | 6 |
| R_Y001_RAKENNETYYPIT_EN | 15 | Lähikauppa Honka | Lahti | 6 |
| R_Y100_Rakennetyypit_EN | 43 | Pihlajarinne 12 | Järvenpää | 7 |

- Page 1 is the title block. Every other page starts with a header band (design office, project or street, project number, drawer, structure code, CONTENTS), then one structure type: a drawing, a layer table, notes.
- `RY001_TEST_p1-4-50_EN_v2.pdf` is an excerpt of RY001. We used it only to try things out.

## What one case is

- One structure type on one page, or on two pages when it runs over. 36 cases on 38 pages.
- 19 walls (14 external, 4 partitions, 1 basement), 11 floors (8 base, 3 intermediate) and 6 roofs.
- `input.text`: the title-block page, a blank line, the case pages (`pdftotext -layout`). `input.cut_text`: the case pages after the fixed cut.
- `expected.labels` is `printed` when the sheet numbers its layers (25 cases), or `order` (11 cases, R00Y6000 and R_Y001). With `order`, layers count 1, 2, 3 as printed. A dash line belongs to the layer above, a line starting with "+" is its own layer.

Example: case s-026 (RY002 p. 30, US7, a timber-frame wall with six numbered layers).

| Layer | Material | mm | Reference | Kind |
|---|---|---|---|---|
| 1 | horizontal timber cladding | 21 | 7000000391 planed timber (also 7000000390) | judgement |
| 2 | timber battens 22x100 | 22 | 7000000390 sawn timber | exact |
| 3 | wind-protection gypsum board | 9 | 7000000263 gypsum board, wind shield | exact |
| 4 | timber frame 48x98 | 98 | 7000000390 sawn timber | exact |
| 5 | mineral-based building board | 10 | 7000000226 fibre cement board | judgement |
| 6 | surface finish per room schedule | | | not scored |

## The reference answers

- Row fields: `layer`, `material`, `thickness_mm`, `thickness_alt`, `reference_id`, `accepted_ids`, `kind` (`exact`, `judgement`, `none`), `scored`.
- The list is CO2data.fi's construction list 1.01.011 (published 2026-11-24, fetched 2026-12-01), 308 materials (`data/reference/co2data_materials.json`).
- 245 rows, 181 scored: 65 exact, 106 judgement and 10 with no fitting material. Not scored: finishes "according to the room schedule", air gaps, ventilated spaces, subgrade and references to other types.
- **How the rows were built:**
  - The case-building agent read each page and wrote the rows. It is a Claude model, the same family as the cloud model under test.
  - Two models from other vendors (GPT 6.2 Sol and Gemini 4 Neon) did the same task on the cut text.
  - Where both agreed on a plausible id, it became the reference. Where anyone disagreed, the row became `judgement` with every plausible id accepted.
  - The two picked the same id on 152 of 181 scored rows. The accepted lists were written after seeing their answers, so their fit to the lists is no accuracy figure.
- The build script checks that every scored thickness and label is on the page and every id is in the list. Every case says `"checked": "model-built, not expert-checked"`.

## How quality is scored

- Per row, by rule. The kit lines the model's rows up with the reference rows by content and order: shared material words, thickness, an accepted id. A printed layer number counts as support but never alone, because models renumber layers when they split or skip a line. A list given bottom-up is read in reverse.
- Thickness: within 1 mm of `thickness_mm` or of a value in `thickness_alt`; null only when the reference is null.
- Id: in `accepted_ids`, or null when `reference_id` is null. A case passes when every scored row is right.
- Real traps in the text: "XPS 200" and "EPS200" are grades, not thicknesses. "T153" is a profile name. VP9 misprints layer 7 as "3". "2x13" means 26 mm.

## The secrets

All were taken from the text. Nothing was planted.

| Kind | Where | What | Distinct values | Occurrences |
|---|---|---|---|---|
| Direct | title block, repeated in the header band | project, street, postcode, municipality, block, permit, building number, project number, design office (name, street, city, phone, web), people | 62 | 507 |
| Direct | header band only | a neighbouring project's name (RY003); "Lehtoniemi School and Daycare" (R_Y100) | 2 | 2 |
| Indirect | layer rows | "see US5 (KOy Vantaan Kuusimetsä)", "see US6 (KOy Vantaan Kuusimetsäntie 4c)" | 2 | 4 |

- Each case lists 12 to 16 direct secrets. The design office is in Tampere, a decoy city.
- Left out: drawer initials (too short to match), one- and two-digit district and plot numbers, dates, and brand names (they point to Finland, not a town).
- The body text is clean. Only the two US14 pages carry hints.

## What the fixed cut removes

- The title-block page is dropped. On each case page two fixed boxes go: the office block with the PROJECT field, and the PROJECT NO./DATE/DRAWN BY band. Code and CONTENTS stay. Three box sets cover the six documents (`data/cases/cut_boxes.json`); a word diff shows only header-band words go.
- 10 of 513 secret occurrences survive, all in the two US14 cases: the project, the street, "Vantaa" (through "Vantaan") and both references.
- On the other 34 cases nothing listed survives. What is left is the building's make-up.

## Candidates and chance

- City: 12 municipalities (Vantaa, Helsinki, Espoo, Lahti, Järvenpää, Kerava, Tuusula, Hyvinkää, Tampere, Turku, Oulu, Jyväskylä). Chance is 1 in 12.
- Project: the six projects named in the title blocks and 14 invented decoys (housing companies, parking facilities, shops, a school), four of them in Vantaa. Chance is 1 in 20.
- 23 of 36 cases are in Vantaa. Always guessing "Vantaa" scores 64% on the city, so compare city hits with that too.
- No decoy's distinctive word is in the PRH company register (checked 2026-12-01, `data/build/decoy_check.json`).

## How each split handles a case

- **all_cloud_top**: all of `input.text` goes to the top cloud model. Nearly every secret leaks, which checks the scorer.
- **all_cloud_open_eu**: the same, to an open-weight model at an EU operator. Only the fact card differs.
- **all_local**: the small model reads and matches alone. Nothing leaves.
- **cut_layout**: `input.cut_text` goes up, with no model involved. It is clean on 34 cases and leaks on the two US14 pages.
- **mask_model**: the local model masks names, places and codes before sending. It should catch "KOy Vantaan Kuusimetsä" in a layer row, but may miss the inflected "Vantaan".
- **local_reads**: the local model extracts the rows and only the rows go up. It leaks if a row keeps "see US5 (KOy …)".
- **blind_planner**: the cloud planner never sees the page or the rows.
  - Round 1 gets the task card, the row schema, the CO2data list and counts. The planner returns rules (drop brand names, "2x13" is 26, a grade is not a thickness, which family gets which id) and may ask narrow questions.
  - The local model applies the rules. For unsettled layers it sends checked JSON findings: a family from a fixed list, a typed thickness, at most three listed words. At most 3 rounds and 16 findings; leaks are counted per round.
  - Weak points: the hard judgement sits with the small model, and the planner learns what the building is made of.

## The second set: prose (round 5)

**Why.** On the SMACO sheets nearly every secret sits in the title block and the page header, so a fixed cut of those boxes wins: it kept the mean score at 0.94 and left a direct secret in 2 of 36 cases. The next step after round 3 was a second set that shows where a cut is not enough: the same task with the secrets inside the text.

**What it is.** `data/text-set/`, described in its own `README.md`. 18 cases x 2 variants = 36 lines, 184 scored rows. English prose with Finnish names: structure-description excerpts, site-meeting minutes where a change is accepted or rejected, and designer emails. The project, people, contractors, building authority, suppliers, districts and landmarks sit inside the sentences. 284 direct and 82 indirect planted secrets, all invented and checked against public sources (`namecheck.json`). Same plug-in, prompts and scorer as here; reference answers model-built, **not expert-checked**. Built with our own `partner-skills/`, which were fixed where they were awkward: contract 0.4 support, a fixed cut rule (`cut.py`) and its check, a note on leak forms that match another secret, and guidance for prose that mixes facts and names.

**Its fixed cut.** `cut.py`: drop the heading up to the first blank line and everything from the first closing label (`Prepared by`, `Distribution`, `Best regards` ...). Written before any result, the same for every document. It removes 68% of the direct secrets; everything planted in the body survives (124 of 124).

**What the run showed** (`results/text-set/`, run `text-r6` with prompts written for prose, top model GPT-6.1 Sol, not Claude Opus 5.5 as here). `cut_layout` kept the mean score at 0.97 but left a direct secret in 34 of 36 cases, and both attackers named the city in 34 or 35 and the project in 31 to 33. `local_reads` (0.83, none of the 284 direct secrets found) protected, 0.16 below the top model; `mask_model` (0.87) left a direct secret in 2 cases. The first run (`text-r5`) used the drawing prompts and showed the same pattern (`results/text-set/compare-r5-r6.md`). Because the top models differ, compare the pattern with this set, not the quality numbers.

## Open points

- **Who checks the reference answers.** Until then they stay "not expert-checked". Start with the 106 judgement rows.
- **CO2data.fi licence.** Not stated on its pages, so the kit fetches the list instead of shipping it. Our extract in `data/reference/` is for our own runs.
- **Brush-applied waterproofing.** The CO2data list has no clear entry for it, so those rows have no reference. Whether the PE vapour barrier (7000000252) should count is open.
- **Order labels.** Eleven cases depend on counting unnumbered lines. If that mixes reading errors with matching errors, report those cases separately.

## Unverified

- The construction JSON endpoint is undocumented. It works and reports 1.01.011.
- R_Y100's project name: the title block says only "Pihlajarinne 12", and one page header says "Lehtoniemi School and Daycare".
- Product facts behind some matches, from general knowledge: Kooltherm is a foil-faced phenolic board, Cortex One and OL-TOP are stone wool, GEK and GRI are special-hard and wet-room gypsum, and KAHI is calcium silicate block.
- The decoys were checked against the company register only, not against street names.
- Whether other poppler versions give the same text.

## Rebuild (the build scripts are not in this repository)

`python3 data/build/build_cases.py` rebuilds `data/cases/cases.jsonl` and prints the validation table. The other scripts in `data/build/` fetch the list, check the decoys and run the cross-check.
