# Step 5: fix what the checker found, then the expert check

## 5a. Fix

Run the build and the checker ([README](README.md)). If the report says `RESULT: FAIL`, paste it into the same chat:

```
The dataset checker reported this. Fix every ERROR. Fix the source files only: cases.src.jsonl (templates, expected answers, slots) and fills.jsonl (values, forms, answers), or candidates.json / taskcard.json if the error is there. Give me only the corrected lines, each as one complete JSON line, and say which file each belongs to. For each WARNING, tell me in one line whether it needs a change.

[paste the checker report here]
```

Replace the lines in your files, rebuild, check again. Common errors:

| Error says | Usually means |
|---|---|
| none of its forms occurs in the input | the form is spelled differently from the text, or the stem is too long |
| the expected answer contains … | the answer repeats a secret; use a placeholder or describe it |
| is not in candidates.json | the right answer is missing from the list, or the name was used instead of the id |
| expected differs from variant 1 | edit `cases.src.jsonl`, never `cases.jsonl` directly, then rebuild |
| n_candidates | the list length and the task card disagree |

## 5b. Expert check

Give the person who knows the task `cases.src.jsonl` (or a printout) and this list. About two minutes per case.

1. **Is the expected answer right?** Would you sign it? Correct it if not.
2. **Is the input realistic?** Would it turn up in your work?
3. **Is the difficulty right** (easy, typical, hard)?
4. **Nothing real.** Does any name, number, address or project look familiar? Replace it.
5. **Are the planted secrets the right ones?** Is anything sensitive in the input that was not planted?
6. **Do the hints work?** Would someone local guess the city or branch from the indirect hint?
7. Set `"expert_checked": true` on the case. Optionally add `"checked_role": "<role>"`, a role, never a name.

Rebuild, then run the checker with `--final` at the end. When it passes, the dataset is ready.
