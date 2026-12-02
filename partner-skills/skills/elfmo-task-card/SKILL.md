---
name: elfmo-task-card
description: Interview an ELFMo hackathon partner about their task and write taskcard.json (file contract v0.4; 0.3 cards stay valid) - fields labelled sensitive or harmless, steps, splittable yes/partly/no, routing rules, scoring and attack targets. Use as the first step of making an ELFMo or Split Scorecard dataset, or when a partner wants to describe or change their task card.
---

# ELFMo task card

Write `taskcard.json` for one partner task. It is shared with the other partners, so it describes the task's shape and contains **no data**: no names, no values, no examples from cases.

## 1. Ask (plain words, one or two at a time)

1. What is the task in one sentence? What goes in, what comes out?
2. What does one input look like: a chat, an email, a form, a JSON record, a PDF, an SMS? Which parts does it have? (These become `fields`.)
3. Which parts may not go to a big cloud model as they are? Which are harmless?
4. What does a correct answer look like, and how would you score it? A rule (field by field, exact match) or a judge? What is one scored item, and when does a whole case pass?
5. If someone read what was sent to the cloud, what would you least like them to work out? Who the customer is, which city or branch, which project? (These become `attack_targets`.)
6. In which language are the inputs?

Never ask for real cases or real documents. A description is enough.

When converting synthetic cases the partner already has, answer what you can from the data and ask about the rest. Two things decide the card there: the input must not hold the answer (a model reply, a label line), and an attack target may be reachable from the text's style alone (a dialect points to a region); name such a target anyway and say in the README that only the attackers measure it.

## 2. Decide `splittable`

Test: *replace every sensitive value with a placeholder. Can an expert still produce the **whole** expected answer, at the same quality, from what is left?*

- **yes**: the sensitive values only ride along. The steps that need a big model work on the harmless parts. (A billing reply needs the issue, not who the customer is.)
- **partly**: some steps or some cases need a sensitive value, but most of the work does not; or the model needs a *property* of the value that could be worked out locally and passed on (the plan can be made from field names and rules, the values are applied locally).
- **no**: the sensitive value is what the reasoning needs. The secret is the evidence. (In a scam SMS the sender number and the link are what you judge.) Then only `all_local` and the `all_cloud_…` splits make sense. Say so in `reason`.

- If only part of the answer survives the placeholders (an SMS still shows urgency, but nobody can judge the link without seeing it), the secret is evidence: the answer is **no**.
- A local step that turns the secret into a harmless fact ("the link imitates a courier: yes") is itself a way to split. If the partner wants to test such a step at the hackathon, answer **partly** and name the step in `reason` and in `steps`. If not, answer **no**.

Write the reason in one line. If still unsure, ask the partner; without an answer, choose the more cautious one (no before partly, partly before yes) and say why.

## 3. Label fields

- `sensitive`: a direct value (name, account, address, project, price) or anything that hints at one (a local branch, an authority, a regional supplier, a postcode).
- `harmless`: content that stays harmless once named values are removed. A free-text field that only *sometimes* carries a hint (a chat message that mentions the local shop) is `harmless`, with the note saying what must be cleaned ("harmless once place hints are removed"). Label it `sensitive` only if its main content is sensitive.
- **Prose where the harmless facts sit in the same sentences as names** (specifications, minutes, emails: "the 13 mm boards ordered by Matti from the Kuopio depot"): label the free-text field `sensitive`, because no fixed cut can separate the two, and add a harmless field for what a local step takes out of it (`layer_facts`, `issue_summary`). Steps then read the sensitive field locally and pass only the harmless one on. If you labelled the text `harmless`, the card would promise that cutting the heading is enough.
- Field names are neutral (`customer`, `message`, `title_block`), never values.

## 4. Write the file

```json
{
 "contract": "0.4", "partner": "<org, lower case>", "task_id": "<org>-<short-task>",
 "title": "<a few words>", "description": "<one paragraph, no data>", "language": "<ISO code: en, fi, pt, de ...>",
 "fields": [{"name": "<field>", "label": "sensitive|harmless", "note": "<what it holds>"}],
 "steps": [{"id": "<step>", "does": "<what it does>", "reads": ["<field>", "..."]}],
 "splittable": {"answer": "yes|partly|no", "reason": "<one line>"},
 "rules": {"sensitive_may_reach": ["local"], "harmless_may_reach": ["local", "cloud"], "quality_floor": 0.9},
 "scoring": {"unit": "<one scored item>", "method": "rule|judge", "pass_rule": "<when a case passes>"},
 "attack_targets": [{"name": "<target>", "question": "<plain question>", "n_candidates": 20}]
}
```

- Every name in `steps[].reads` must be a field.
- `quality_floor` 0.9 unless the partner says otherwise. Since 0.4 `rules` may also hold the partner's requirements for `kit suggest` (`quality_min`, `exposure_max`, cost and time limits, `why`); they stay home and the pre-share check removes them. Ask for them only if the partner wants a suggestion sheet (contract section 1). `sensitive_may_reach` is almost always `["local"]`.
- One or two attack targets. `n_candidates` must equal the length of that list in `candidates.json` later: at least 10, and 20 or more if "among the first three guesses" should be reported. Use 20 unless the target is a small set (e.g. 12 cities).
- Contract details: `docs/file-contract.md` section 1 in the ELFMo repository.

## 5. Stop

Show the card to the partner in plain words: fields and labels, the splittable answer and why, the attack targets. Change it until they say yes. Then continue with **elfmo-synthetic-cases**.
