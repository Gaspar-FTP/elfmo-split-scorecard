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

## Short path: the partner already has synthetic data

Some partners arrive with synthetic cases they made earlier (generated chats, mock documents) with the personal values already written into the text. Then you convert instead of writing:

1. **Make sure it is synthetic.** The partner says so in writing (a file name or a note is not enough on its own). If any doubt is left, stop and ask; if it may be real, do not read it (safety rule 1).
2. **Task card** as in step 1, with three extra questions, answered from the data where you can: which part of each case is the input, which part is the answer, and is there anything in the input that gives the answer away (a model reply, a label line, a resolution note)? Leave that out of the input; keep it aside, it may become a second task.
3. **Expected answers from the data.** Map the data's own labels to a fixed list of lower-case words, one to one, and write the mapping into the folder's README. Do not relabel cases you disagree with: write the disagreement into `notes_for_expert`. The partner's labels are not expert-checked either unless the partner says so: `expert_checked` stays `false`.
4. **Skip the case plan and the case writing** (step 2). Instead write `existing.jsonl`: each case as it is, with its personal values listed as `marks` (which text is a secret, its kind, its forms). Then `templatize.py` (in **elfmo-plant-secrets**, section 0) writes `cases.src.jsonl` and `fills.jsonl`, and steps 3 and 4 run as usual.
5. **Keep the cases with no personal value.** A case with nothing to hide is realistic; it gets `secrets: []` and measures quality and the attackers' guesses, not leaks. Say in the README how many there are.
6. **The partner's own values get the name check too.** On a hit (a real public person, a real street with a house number in the right town, a phone number in use), do not replace it silently: list it for the partner, who decides. A fresh variant (variant 2) with invented values gives a clean set either way.
7. Write a small script that reads the partner's file and writes `existing.jsonl`, and keep your annotation (the marks) in a file of its own, so the conversion can be run again when the partner sends a new version.

Keep the partner's source file outside any repository that may be published.

## Safety rules (every step)

1. **Synthetic only.** Never use real cases, customers, projects, employees or documents. If the partner offers a real document "so you can make it synthetic", do not read it: you are most likely a cloud model, so anything pasted here has already left their walls. Ask for a description of its layout and fields in their own words, a blank template, or a public sample instead.
2. **Invented values must not be real.** Names, companies, addresses, account and phone numbers, domains: check each against public sources and replace it on a hit (how: `elfmo-plant-secrets`). Record the check in `namecheck.json`. Never record a check you did not do.
3. **Reserved formats first.** Emails at `example.com`/`example.org`, links on `.test`/`.example`/`.invalid` domains, phone numbers from ranges reserved for fiction where they exist, account or id numbers with a deliberately wrong check digit.
4. **AI-written answers are drafts.** Every case carries `"expert_checked": false` until a person has checked its expected answer. Only the person sets it to `true`.
5. **The task card is shared.** No planted value and no right answer may appear in it. The checker tests this.
6. **Real public places and authorities are fine** when they are what the attacker must guess (a city, a municipality, a regional authority). Real private companies, products and people are not.

## Time a person should expect

About two to three hours in all: 20 minutes for the interview, 30 to 60 minutes reading the case plan and the first cases, one to two minutes per case for the expert check at the end.
