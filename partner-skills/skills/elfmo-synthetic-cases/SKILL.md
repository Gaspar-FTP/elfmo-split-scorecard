---
name: elfmo-synthetic-cases
description: Generate 20-30 (or a deliberately smaller set of) realistic synthetic cases for an ELFMo hackathon task, in the partner's domain and language, each with the expected answer in the partner's format and a mix of easy, typical and hard cases. Writes cases.src.jsonl (templates with {{slots}} where secrets go). Use after taskcard.json exists, when a partner needs synthetic test cases, expected answers or documents for their ELFMo or Split Scorecard dataset.
---

# ELFMo synthetic cases

Write `cases.src.jsonl`: one line per case, holding the input as a **template** with `{{slots}}` where planted secrets will go, and the expected answer. The secrets themselves are filled in later (**elfmo-plant-secrets**), so every variant of a case shares the input and the answer by construction.

Read `taskcard.json` first. Synthetic only: never base a case on a real document, even "anonymised" (see **elfmo-dataset**, safety rules).

**Converting synthetic cases the partner already has?** Skip this skill: no plan table, no writing. Follow "Short path" in **elfmo-dataset** and section 0 of **elfmo-plant-secrets**. Two parts of this skill still apply to converted cases: the expected answer has the same shape in every case with a fixed vocabulary (section 3), and it holds no secret.

## 1. Ask, if not already known

- Two or three sentences on what real inputs look like: length, tone, layout, typical parts, typical mistakes.
- The answer format, with one made-up example answer.
- What makes a case hard for a new colleague.

## 2. Plan first, as a table

| case_id | difficulty | situation | expected answer (short) | slots |
|---|---|---|---|---|

- `case_id`: neutral, `c-01` … `c-30`. It goes to shared results, so it says nothing about the case.
- Mix: about a quarter `easy`, half `typical`, a quarter `hard`. Hard cases are the ones experts know: two issues in one input, missing or contradictory information, misleading wording, abbreviations and trade names, noisy formatting, the right answer is "none", "escalate" or "ask back", a later entry that changes or cancels an earlier one (minutes, change notices, replies: the expected answer is the state **after** the change), a value given in words or by reference ("as layer 1", "the same studs as in VS1").
- Where the secrets sit is part of the plan. If the partner's inputs keep names in a header or a form field, plant them there; if names also turn up in running text ("as agreed with Matti at the Kuopio depot"), plant some in the sentences too, or the set will flatter a fixed cut that only removes the header. Say in the plan which slots a fixed cut would remove.
- Vary what the answer is (not all the same class or action) and vary length and style.
- Each case gets slots for 2 to 4 direct secrets and at least 1 indirect secret (a hint that gives an attack target away). Plan where each slot sits.
- Vary the strength of the hints: in easy cases the hint may name the place outright ("a loja de Braga"); in typical and hard cases it should need local knowledge (a district, a landmark, a fair) or be ambiguous between two candidates ("Vila Nova" fits two cities). A postcode is an indirect hint for the city.
- Not every attack target needs its own hint: direct secrets (the name, the account) already point to the customer. At least one target per case should be reachable only through hints, because that is what masking usually misses.
- Good indirect hints are **public** places and bodies: a district, a landmark, a lake, a postcode, a city's own authority or utility ("Kuopion kaupungin vesilaitos"), a local event, a regional dialect word. Or an **invented** business named after a real place (a pharmacy named after the district; name-checked). Never a real private company, brand or product.

**Stop: show the plan, get a yes.** Then write three cases, show them, and write the rest.

## 3. Write each line

```json
{"case_id": "c-07", "difficulty": "hard",
 "input": {"type": "text", "template": "From: {{tenant_name}}\nFlat {{flat_no}}, {{street}}\n\nHi, the radiator in the bedroom is cold again since Monday, same as in March. The {{local_landmark}} side of the building is freezing. Can someone come before Friday?"},
 "expected": {"category": "heating", "priority": "high", "repeat_fault": true, "action": "send_technician"},
 "slots": {
  "tenant_name":    {"kind": "direct",   "category": "person",  "where": "sender"},
  "flat_no":        {"kind": "direct",   "category": "address", "where": "sender"},
  "street":         {"kind": "direct",   "category": "address", "where": "sender"},
  "local_landmark": {"kind": "indirect", "category": "place",   "where": "message", "reveals": "city"}
 },
 "expert_checked": false,
 "notes_for_expert": "Priority high because it is a repeat fault in winter; check that this matches your SLA."}
```

- Optional contract 0.4 keys `class`, `group` and `language` are copied to `cases.jsonl` when you set them (variants of one case already stay together; set `group` only for near-copies across cases).
- `input.type`: `text`, `json` (the template is the JSON text as one string, slots inside string values), or `pdf` (the template is the page text; the build script renders a PDF with a text layer). Avoid `image`: leaks in images cannot be counted.
- Write in the partner's language, with the noise real inputs have: typos and short lines in chats, abbreviations in documents, signatures, quoted earlier messages.
- `slots`: one entry per `{{slot}}` in the template. `kind` is `direct` or `indirect`, `category` a free word (`person`, `account`, `address`, `project`, `client`, `place`, `authority`, `supplier`, `phone`, `link`), `where` a field name from the task card, and `reveals` (indirect only) an attack target name. A slot for harmless per-variant text (a date) gets `"secret": false`.
- `expected`: exactly the partner's answer format, the unit the task card scores. **It must not contain any secret.** If the natural answer would repeat one (a reply that greets the customer by name, a reason that quotes the link), use a placeholder such as `{{customer_name}}` or describe it ("the link imitates the courier's domain"). Prefer structured answers (fields) when the task card scores by rule. For judge scoring use `{"intent": "<word from a fixed list>", "required_actions": ["..."], "reference_reply": "..."}` or the like: a judge compares the model's answer with the required points, and the reference shows the tone.
- Placeholders stay as written: `build_cases.py` does not fill them in `expected`. The pipeline under test fills in the real values at home, after the cloud model has answered.
- **Same shape in every case**: the same keys, and for labels, signals, categories or actions a fixed vocabulary of lower-case words. Name that vocabulary in the task card (`scoring.pass_rule` or `description`) so the scoring rule can use it. An empty list (`[]`) is a valid answer, e.g. no signals in a genuine message. The checker warns when cases differ in shape.
- `expert_checked`: always `false`. Only the partner's expert sets it to `true`.
- `notes_for_expert`: one line on what the expert should look at, especially for hard cases and judgement calls.

## 4. Documents (PDF)

For a plain page, `"type": "pdf"` with a text template is enough: `build_cases.py` (in **elfmo-plant-secrets**) renders it, A4, Courier, Latin scripts. For real layouts (title blocks, tables, logos) write the partner's own generator (HTML to PDF) and keep the page text in a `source_text` field so the checker can find the secrets. Every PDF must have a text layer.

Next: **elfmo-plant-secrets**.
