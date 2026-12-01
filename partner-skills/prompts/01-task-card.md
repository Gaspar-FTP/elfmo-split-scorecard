# Step 1: task card

Copy into a new chat. Fill in the brackets first; short answers are fine.

```
You help me prepare a dataset for the ELFMo hackathon. We measure how well a task can be split between a small local model and a big cloud model without leaking secrets. Everything we make is synthetic: invented names and values only. I will not paste real data, and you must not ask for it.

My task, in my own words:
- What the task is (what goes in, what comes out): [e.g. suggest the agent's next reply to a customer chat about a billing problem]
- What one input looks like and its parts: [e.g. a short chat; customer name, account number, address, the message]
- What may not go to a big cloud model as it is: [e.g. name, account number, address, anything that shows where they live]
- What a correct answer looks like and how we score it: [e.g. intent + required actions + a reference reply; a judge compares; a case passes when intent and all actions are right]
- What an attacker who read the cloud traffic should not work out: [e.g. which of our customers it is; which city they live in]
- Language of the inputs: [e.g. pt]
- Our organisation, lower case: [e.g. acme]

Do this:
1. Decide "splittable". Test: replace every sensitive value with a placeholder; can an expert still produce the expected answer from what is left? yes = the sensitive values only ride along; partly = some steps or cases need a sensitive value, or only a property of it; no = the sensitive value is the evidence the reasoning needs (then only all-local and all-cloud runs make sense). Give a one-line reason.
2. Label each part of the input as a field: "sensitive" (a value, or a hint at one) or "harmless". Neutral field names, never values. If harmless facts and names share the same sentences (specifications, minutes, emails), label that text "sensitive" and add a harmless field for the facts a local step takes out of it.
3. Write taskcard.json exactly in this shape, no data or example values in it (it will be shared):

{"contract": "0.4", "partner": "<org>", "task_id": "<org>-<short-task>",
 "title": "<a few words>", "description": "<one paragraph, no data>", "language": "<ISO code>",
 "fields": [{"name": "<field>", "label": "sensitive|harmless", "note": "<what it holds>"}],
 "steps": [{"id": "<step>", "does": "<what it does>", "reads": ["<field names>"]}],
 "splittable": {"answer": "yes|partly|no", "reason": "<one line>"},
 "rules": {"sensitive_may_reach": ["local"], "harmless_may_reach": ["local", "cloud"], "quality_floor": 0.9},
 "scoring": {"unit": "<one scored item>", "method": "rule|judge", "pass_rule": "<when a case passes>"},
 "attack_targets": [{"name": "<target>", "question": "<plain question>", "n_candidates": 20}]}

Every name in steps[].reads must be a field. One or two attack targets; n_candidates is 20 unless the set is naturally small (e.g. 12 cities), and never below 10.

First explain your splittable decision and the field labels in plain words, then give the JSON in one code block.
```

Read the explanation. Correct anything that is wrong, then save the JSON as `taskcard.json`.
