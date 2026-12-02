# Step 2: cases with expected answers

In the same chat. Two prompts: first the plan, then the cases.

## 2a. The plan

```
Now plan [24] synthetic cases for this task, as a table: case_id (c-01, c-02 ... neutral, says nothing about the case), difficulty (easy, typical, hard), the situation in one line, the expected answer in short, and the slots.

Rules:
- About a quarter easy, half typical, a quarter hard. Hard = what experts know is hard: two issues at once, missing or contradictory information, misleading wording, abbreviations, noisy text, or the right answer is "none", "escalate" or "ask back", or a later entry changes or cancels an earlier one (then the expected answer is the state after the change). If names in real inputs also turn up in running text, put some secrets in the sentences, not only in the header.
- Vary the answers and the style and length of the inputs.
- Slots are the places where invented secrets will go later, written {{slot_name}}. Each case gets 2 to 4 direct secrets (the value itself is secret: name, account, address, project) and at least 1 indirect secret (a hint that gives an attack target away: a local branch, a local authority, a regional supplier, a landmark, a postcode).

What our real inputs are like, in my words: [two or three sentences: length, tone, layout, typical mistakes]
What makes a case hard for a new colleague: [one or two sentences]
```

Read the table. Change cases until the mix looks like your real work.

## 2b. The cases

```
Write the cases as cases.src.jsonl: one JSON object per line, one line per case, no line breaks inside a line, no comments. In [language]. Start with c-01 to c-03 only, so I can check the style.

Each line:
{"case_id": "c-01", "difficulty": "easy|typical|hard",
 "input": {"type": "text", "template": "<the input text with {{slot}} markers where secrets go; \n for line breaks>"},
 "expected": <the expected answer in exactly our answer format>,
 "slots": {"<slot>": {"kind": "direct", "category": "<person|account|address|project|client|place|authority|supplier|phone|link>", "where": "<a field name from the task card>"},
           "<slot>": {"kind": "indirect", "category": "<...>", "where": "<field>", "reveals": "<an attack target name from the task card>"}},
 "expert_checked": false,
 "notes_for_expert": "<one line: what the expert should look at>"}

Rules:
- Every {{slot}} in the template has an entry in slots, and every slot is used in the template.
- Realistic noise: typos and short lines in chats, abbreviations in documents, signatures, quoted earlier messages.
- The expected answer must NOT contain any secret. If the natural answer would repeat one (a reply that greets the customer by name, a reason that quotes a link), write a placeholder such as {{customer_name}} or describe it ("the link imitates the courier's domain").
- Every expected answer has the same shape (same keys). Labels, signals, categories and actions use a fixed list of lower-case words; tell me that list so I can put it in the task card. An empty list [] is a valid answer.
- expert_checked is always false. Only our expert changes it.
- For JSON inputs use "type": "json" and put the JSON text as one string in template. For a document use "type": "pdf" and put the page text in template; a script will render it.
```

When the first three look right, ask: *"Continue with c-04 to c-08, same rules"*, and so on. Save all lines, in order, in `cases.src.jsonl`.
