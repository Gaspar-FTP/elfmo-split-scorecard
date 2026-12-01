# What you need to take part

The essentials of the illustrated [partner guide](https://htmlpreview.github.io/?https://github.com/GranlundAI/elfmo-split-scorecard/blob/main/docs/partner-guide.html) (`partner-guide.html` in this folder; download it and open it in a browser if the preview link does not work). Draft, December 2026. File names and fields follow the [file contract](file-contract.md) v0.3, a draft for comment.

You run your own task at home, in your own tools, on synthetic data. You keep your data, prompts and code. Only four small files with scores and facts go to the shared sheet.

## Two dials

Each way to split sets how much of your data leaves your boundary. This is what the scorecard measures:

<img src="img/data-boundary-slider.svg" alt="Dial 1: a slider from nothing leaves (all_local) through abstractions only (blind_planner), harmless pieces (local_reads) and masked or cut (mask_model, cut_layout) to everything leaves (all_cloud). Bars show how much stays inside and how much goes out at each stop." width="100%">

How the cloud end is protected is a second, separate dial. It is described on a fact card, not measured:

<img src="img/cloud-protection-slider.svg" alt="Dial 2: contract only, EU operator on EU soil, protected hardware. The two dials stack." width="100%">

What crosses the boundary in each way to split:

<img src="img/ways-to-split.svg" alt="Inside your boundary: your data and a small local model. Outside: a big cloud model. Arrows show what crosses the boundary for each way to split; thicker means more data." width="100%">

## You must have

- **One task** where some data may not go to a big cloud model as it is: a document to read, a chat to answer, a record to check.
- **20 to 30 synthetic cases** with the expected answer for each. No real customer data.
- **Planted secrets** in each case: made-up names, numbers and places, and hints that give them away.
- **Two models:** a big cloud model and a small model that plays "local". A hosted small open-weight model is fine for the hackathon, marked as a stand-in.
- **One place where every cloud request is logged** before it is sent. This is the one thing only you can do.
- **A way to score quality** per case: a rule (exact match, field by field) or your own judge.

## You do not need

- A GPU machine.
- Our code. Any stack works if it writes the four shared files. Our Python kit (coming soon) is optional.
- To share data, prompts or code.
- All six ways. The all-cloud baseline plus one split is enough.
- New accounts with us. You use your own model access, at your own cost.

## Step by step

1. **Describe your task** in `taskcard.json`: the steps, which fields are sensitive, and where sensitive data may go. Also answer: can the task be split at all? If the secret is what the task reasons about, the answer is no.
2. **Make your cases** in `cases.jsonl`: input, expected answer, and the planted secrets with the forms that count as a leak. The [dataset skills](../partner-skills/README.md) help you do this with an AI assistant.
3. **Write candidate lists** in `candidates.json`: what an attacker may pick from (12 cities, 20 projects...). One is right per case.
4. **Point your pipeline at two models** and turn on the outbound log.
5. **Run the baseline and at least one split.** The fixed names: `all_cloud_top`, `all_cloud_open_eu`, `all_local`, `cut_layout`, `mask_model`, `local_reads`. Optional: `blind_planner`. Your own ideas start with `x_`.
6. **Run the scorer at home** (it comes with the kit, not published yet; the rules are in section 7 of the file contract). It counts planted secrets in the log, asks two attacker models to guess from the log alone, and adds your quality scores and costs.
7. **Pre-share check.** The scorer searches the four shared files for every planted secret and right answer. Any hit stops the export.
8. **Send the four files.** They land on the shared sheet next to everyone else's.

## The files

| File | Where | Holds |
|---|---|---|
| `cases.jsonl` | home | cases, expected answers, planted secrets |
| `candidates.json` | home | what an attacker picks from |
| `outbound.jsonl` | home (leak hunters, if you agree) | every request sent to a cloud model |
| `standin.jsonl` | home | calls to a hosted stand-in "local" model |
| `taskcard.json` | shared | the task in a few lines, no data |
| `results.jsonl` | shared | scores per case and split: quality, secrets found, attacker hits, cost, time |
| `factcard.json` | shared | per model: who runs it, country, region if known, open or closed weights, retention, what it saw |
| `run.json` | shared | what was run: splits, models and versions, token counts, hashes of prompts |

## Questions

- **How much work is it before the event?** Mostly making the synthetic cases and their expected answers.
- **What does it cost?** Your own model calls. Our estimate for one full pass of our own case set through all six ways is about €50 at list prices.
- **Does a low leak count mean we may send this data to the cloud?** No. It is a lower bound on synthetic data, against the attacker used. It is not a legal clearance.
- **Who sees our outbound log?** Nobody, unless you give it to the leak-hunting team.

## To join, tell us

1. Would your organisation join, and with which task?
2. What is the secret in your task, and what must still work after it is hidden?
3. Can you log, at one place, everything your pipeline sends to a cloud model?
4. Who would join the leak-hunting team?

Contact: Davor Stjelja, Granlund, or open an issue in this repository.
