# Prompt pack for chat assistants

For partners without an agent tool. The same steps as the skills, as prompts you copy into a plain chat assistant (ChatGPT, Microsoft Copilot, Le Chat, Gemini). You copy the answers into files and run two small scripts.

## Before you start

- **Synthetic only.** The chat assistant is a cloud service. Do not paste any real document, chat, customer name or project into it, not even "to anonymise it". Describe your inputs in your own words.
- Use one chat conversation for all steps, so the assistant remembers the task card.
- Make a folder, e.g. `elfmo-dataset/`, and save every file there as **UTF-8** plain text. In Notepad: *Save as → Encoding: UTF-8*. In a `.jsonl` file every line is one complete JSON object; do not wrap or pretty-print the lines.
- You need Python 3.8 or newer for the two scripts. If you cannot run Python, ask a colleague who can; the scripts install nothing and send nothing anywhere.

## The steps

| Step | Prompt | You save |
|---|---|---|
| 1 | [01-task-card.md](01-task-card.md) | `taskcard.json` |
| 2 | [02-cases.md](02-cases.md) | `cases.src.jsonl` |
| 3 | [03-secrets-and-candidates.md](03-secrets-and-candidates.md) | `candidates.json`, `fills.jsonl` |
| 4 | [04-name-check.md](04-name-check.md) | `namecheck.json` |
| 5 | build and check (below), then [05-fix-and-expert-check.md](05-fix-and-expert-check.md) | corrected files |

Text in `[square brackets]` inside a prompt is for you to replace.

## Build and check

From the folder that holds `partner-skills/`:

```
python3 partner-skills/skills/elfmo-plant-secrets/build_cases.py elfmo-dataset
python3 partner-skills/skills/elfmo-dataset-check/check_dataset.py elfmo-dataset
```

On Windows use `py` instead of `python3`. The first command writes `cases.jsonl` from your two source files. The second prints a report that ends in `RESULT: PASS` or `RESULT: FAIL`. Paste the report into the chat with prompt 05, save the corrected files, and run both commands again until it passes.

Before the hackathon, when your expert has checked every case, run the checker once more with `--final` at the end.

## Tips for chat assistants

- Long answers get cut off. Ask for cases in batches of five ("continue with c-06 to c-10").
- If a line comes back broken (wrapped, with comments, with `...`), ask: "Give that line again as one valid JSON line, nothing else."
- Check that the assistant did not drop the `{{slot}}` markers or change an expected answer between batches.
