# ELFMo partner skills (instructions for AI agents)

When the user asks you to build, extend, fix or check an ELFMo hackathon (Split Scorecard) dataset, follow the skills in `skills/`. Each is a folder with a `SKILL.md` (instructions) and, for some, a Python script next to it.

Start with `skills/elfmo-dataset/SKILL.md`. It runs these in order:

1. `skills/elfmo-task-card/SKILL.md`: interview, `taskcard.json`
2. `skills/elfmo-synthetic-cases/SKILL.md`: `cases.src.jsonl`
3. `skills/elfmo-plant-secrets/SKILL.md`: `fills.jsonl`, `candidates.json`, `namecheck.json`, then `python3 skills/elfmo-plant-secrets/build_cases.py <folder>`
4. `skills/elfmo-dataset-check/SKILL.md`: `python3 skills/elfmo-dataset-check/check_dataset.py <folder>`

If the partner already has synthetic cases with the values in the text, follow "Short path" in `skills/elfmo-dataset/SKILL.md` instead of step 2: write `existing.jsonl` with the secrets marked, then `python3 skills/elfmo-plant-secrets/templatize.py <folder>`, then steps 3 and 4.

Read each `SKILL.md` in full before that step. Paths inside a `SKILL.md` such as "this skill's folder" mean the folder that file is in.

Hard rules: synthetic data only, never read a real customer document; check invented names against public sources and record only checks you actually did; every AI-written expected answer stays `"expert_checked": false` until a person checks it; no secret or right answer in `taskcard.json`.
