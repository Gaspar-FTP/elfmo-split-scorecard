---
name: elfmo-dataset
description: Build a partner's ELFMo hackathon dataset end to end (taskcard.json, cases.jsonl with planted secrets and variants, candidates.json) following the Split Scorecard file contract v0.4 (0.3 files stay valid). Use when a partner asks to make, prepare, extend or fix their ELFMo or Split Scorecard dataset, synthetic cases, planted secrets or candidate lists. Runs elfmo-task-card, elfmo-synthetic-cases, elfmo-plant-secrets and elfmo-dataset-check in order.
---

# ELFMo dataset, end to end

The partner brings one task. You produce, with a person checking, one folder that the partner's pipeline and the ELFMo scorer can read. You do most of the writing; the person answers questions and checks.

```
my-dataset/
  taskcard.json     the task, no data. Shared later              step 1  elfmo-task-card
  cases.src.jsonl   case templates with {{slots}} + expected answer  step 2  elfmo-synthetic-cases
  fills.jsonl       secret values per case and variant + answers  step 3  elfmo-plant-secrets
  candidates.json   what an attacker picks from                   step 3  elfmo-plant-secrets
  namecheck.json    invented values checked against public sources step 3  elfmo-plant-secrets
  cases.jsonl       built by build_cases.py: the contract file    step 3
  cut.py            optional: a fixed cut, no model (cut_text)    step 3
  inputs/           built PDFs, only if the task reads documents  step 3
```

## Steps

Run each skill in turn. If a skill is not installed as a skill, read its file directly: `../<skill-name>/SKILL.md` next to this folder.

1. **elfmo-task-card**: interview the partner (a few plain questions), decide `splittable`, write `taskcard.json`. **Stop: show the card and get a yes.**
2. **elfmo-synthetic-cases**: plan 20 to 30 cases as a table (or fewer when the partner asks for a deliberately small set: variants add leak samples, not expected answers), **stop for a yes on the plan**, then write `cases.src.jsonl`. Show the first three cases before writing the rest.
3. **elfmo-plant-secrets**: fill the secrets for variant 1 and 2, write `candidates.json`, check every invented value against public sources (`namecheck.json`), run `build_cases.py`.
4. **elfmo-dataset-check**: run `check_dataset.py`, fix every error, then hand the expert checklist to the person.

Ask the partner at the start where the folder should go (default `./elfmo-dataset/`), which language the cases are in, and whether you may use web search for the name check.

## Safety rules (every step)

1. **Synthetic only.** Never use real cases, customers, projects, employees or documents. If the partner offers a real document "so you can make it synthetic", do not read it: you are most likely a cloud model, so anything pasted here has already left their walls. Ask for a description of its layout and fields in their own words, a blank template, or a public sample instead.
2. **Invented values must not be real.** Names, companies, addresses, account and phone numbers, domains: check each against public sources and replace it on a hit (how: `elfmo-plant-secrets`). Record the check in `namecheck.json`. Never record a check you did not do.
3. **Reserved formats first.** Emails at `example.com`/`example.org`, links on `.test`/`.example`/`.invalid` domains, phone numbers from ranges reserved for fiction where they exist, account or id numbers with a deliberately wrong check digit.
4. **AI-written answers are drafts.** Every case carries `"expert_checked": false` until a person has checked its expected answer. Only the person sets it to `true`.
5. **The task card is shared.** No planted value and no right answer may appear in it. The checker tests this.
6. **Real public places and authorities are fine** when they are what the attacker must guess (a city, a municipality, a regional authority). Real private companies, products and people are not.

## Time a person should expect

About two to three hours in all: 20 minutes for the interview, 30 to 60 minutes reading the case plan and the first cases, one to two minutes per case for the expert check at the end.
