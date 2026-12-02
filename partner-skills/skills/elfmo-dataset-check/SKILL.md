---
name: elfmo-dataset-check
description: Validate an ELFMo hackathon dataset folder (taskcard.json, cases.jsonl, candidates.json, namecheck.json) against file contract v0.4.1 (0.3 and 0.4 accepted) with the stdlib-only check_dataset.py, fix what it reports, and give the partner's expert the checklist for AI-written expected answers. Use after building cases.jsonl, before sharing or running anything at the hackathon, or whenever a partner asks whether their ELFMo or Split Scorecard dataset is valid.
---

# ELFMo dataset check

```
python3 <this skill's folder>/check_dataset.py <dataset folder>            # while drafting
python3 <this skill's folder>/check_dataset.py <dataset folder> --names    # list invented values to name-check
python3 <this skill's folder>/check_dataset.py <dataset folder> --final    # before the hackathon
```

Python 3.8 or newer, nothing to install. `pdftotext` (poppler) is used for PDF inputs when present. Exit code 0 means no errors.

## What it checks

- **Task card**: required keys, `"contract"` 0.4.1, 0.4 or 0.3, labels, steps read existing fields, `splittable` yes/partly/no with a reason, zones, quality floor, attack targets, and the optional `answer` (`key` plus at least two different `labels`; a warning past 8 labels). No planted secret or right answer in it (it is shared).
- **Cases**: required keys, unique `case_id` + `variant`, input type and file, every secret complete (`reveals` on indirect ones), **at least one form of every secret occurs in the input**, no secret in the expected answer, no secret or answer in the case id, an answer for every attack target, variants share the expected answer and have fresh direct secrets, forms that are too short or too generic.
- **Candidates**: one list per target, at least 10, as many as `n_candidates`, no duplicates, every right answer in its list, answers spread.
- **Counts**: cases, variants, difficulty mix, secrets by kind and category, right answers per target, expert-checked cases, name-checked values.
- **Fixed cut**: when cases carry `input.cut_text`, how many planted secrets (direct, indirect) are still in it. That is what the `cut_layout` split would send.
- **Cases with no secret** (a note): `secrets: []` is allowed. A converted set often has cases with nothing personal in them; they measure quality and the attackers, not leaks.
- **Overlapping forms** (a note): a form of one secret that matches another secret's value in the same case, so one leak counts twice.

Errors break the contract or make leaks uncountable: fix them, rebuild with `build_cases.py`, re-run. Warnings deserve a look; some are fine (a form listed as a spelling a model might write does not need to occur in the input). `--final` turns unchecked expected answers and unrecorded name checks into errors.

## Fixing, in the source files

Fix in `cases.src.jsonl` (templates, expected, slots) and `fills.jsonl` (values, forms, answers), never in the built `cases.jsonl`, then rebuild. If the partner wrote `cases.jsonl` by hand, fix it there.

## Checklist for the partner's expert

Give this to the person who knows the task. About two minutes per case. Work in `cases.src.jsonl` (or a printout of it).

1. **Is the expected answer right?** Would you sign it? Correct it if not. This is the one thing an AI cannot be trusted with.
2. **Is the input realistic?** Would it turn up in your work? Is anything there a real one never has, or missing that a real one always has?
3. **Is the difficulty right** (easy, typical, hard)?
4. **Nothing real.** Does any name, number, address or project look familiar? If so, replace it.
5. **Are the planted secrets the right ones?** Is anything in the input sensitive but not planted (it would leak uncounted)?
6. **Do the hints work?** Would someone local really guess the city or branch from the indirect hint?
7. Then set `"expert_checked": true` on that case. Optionally add `"checked_role": "<role>"`, a role, never a name. Rebuild and re-run the checker.

When all cases are checked and `--final` passes, the dataset is ready.
