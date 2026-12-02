# A small model in front of the big one

**Proposal for the ELFMo hackathon.** Davor Stjelja, Granlund. Draft for discussion, December 2026. The kit described here exists and has been run on two demo case sets of our own: see `results/README.md`.

## The idea

Most of us have data that may not go to a big cloud model as it is. Hiding names is one answer. Splitting the task is another: a small model inside our own walls reads the sensitive material, and the big model gets only what it needs.

We propose to **measure, on each partner's own task, what a split keeps and what it leaks.** Same task, several ways to split it, one scorecard.

## Why together

Across industries, the same three worries come up:

- our data cannot leave;
- big models cost too much at scale;
- it is hard to show that quality held.

Published results do not settle it for us. They cover mostly personal data in chat, each method on its own benchmark. When others re-tested one well-known privacy pipeline with small local models (1B to 8B), it kept answer quality on 17 to 54% of queries. And even perfect removal of personal data cut what an attacker could still infer indirectly by only 18% (from 52% of attributes to 43%). We need numbers on our own kinds of work: drawings, customer chats, ERP documents, tool outputs.

Source for both numbers: Ren and Teo, Findings of EMNLP 2026 (https://aclanthology.org/2026.findings-emnlp.998.pdf). The first is their re-test of PAPILLON (NAACL 2025).

## How it works

- **Each partner runs at home.** Its own task, its own environment, its own synthetic cases. Nothing real is used, and no code is shared.
- **Planted secrets.** Each case carries made-up secrets: a project name, a customer, an address, and hints that give something away indirectly. Because we planted them, leaks can be checked mechanically. What the check finds is a lower bound.
- **Six ways to run the task.**
  1. Everything to a top cloud model.
  2. Everything to an open-weight model run by an EU operator.
  3. Everything on a small local model.
  4. Cut out the sensitive parts by a fixed rule, then send.
  5. Let the local model mask the sensitive parts, then send.
  6. The local model reads, the cloud model works only on the harmless part.

  The first one and any one other are enough to take part.
- **When the secret is the task.** In a scam message the phone number is the evidence, and in a design check the value is what gets checked. Such tasks cannot be split. They compare the small local model with a cloud model that is better protected, for example at an EU operator.
- **Three things measured.** Quality against expert-checked answers. What reached the cloud model: planted secrets found, and what an attacker can guess from the log. Cost and time.
- **A fact card, no score.** For each model: who runs it, where, open or closed, what it saw.
- **Then: which split fits.** The same kit reads the results and the partner's own requirements (a quality floor, what may leave, cost, time, the device) and says which splits meet them. When none does, it says so, and how many cases would settle each one. It makes no model calls. It can also build splits from results already run: the small model answers what it is sure of and sends the rest up; or, when the answer is a label, a different threshold per answer, so that for example every "scam" verdict goes up for the cloud to confirm ("device flags, cloud confirms"). In our scam-message example this per-answer routing changed nothing under the assumed requirements: the small model flagged about half of the legitimate messages, and the assumed limit let at most 10% of them leave.

For the two days, a small hosted open-weight model can play the local model, clearly marked as a stand-in. Nobody needs a GPU machine. A stand-in shows quality and what reached the cloud. It does not show what running locally costs or how fast it is.

## Where a cut is enough, and where it is not

We ran the kit on two case sets for the same Granlund task: list the material layers of one structure type and match each to a public CO2 reference list. Both sets have 36 cases and use the same scorer. Their reference answers were written by AI models and are **not expert-checked**.

- **Drawing sheets: a cut is enough here.** On the SMACO sheets nearly every secret sits in the title block and the page header. Cutting those boxes by a fixed rule, with no model, kept the mean score at 0.94 (top model 0.96). A listed direct secret was left in 2 of 36 cases.
- **Prose: a cut is not enough.** The second set is structure descriptions, site-meeting minutes and designer emails, with the project, people, companies and places inside the sentences. A fixed cut of the heading and the closing block kept the score (0.97, top model 0.99) but left a direct secret in 34 of 36 cases. Both attackers named the city in 34 or 35 of 36 cases and the project in 31 to 33.
- **What protected the prose.** When the small model read the text and sent only the layer rows, no listed secret reached the cloud, and the attackers did about as well as a guesser with no log at all. It scored 0.83, 0.16 below the top model. Masking by the small model scored 0.87 but left a direct secret in 2 cases.
- **The small model matters.** We ran the small-model splits again with a bigger open-weight model (Qwen 3.8 27B instead of Ministral 8B, both hosted stand-ins, everything else the same). Reading locally rose from 0.69 to 0.79 on the drawings and from 0.83 to 0.90 on the prose, still with no listed secret in the cloud. Masking scored higher but on the drawings let a direct secret through in 30 of 36 cases instead of 19.
- **What the numbers cannot show.** 36 cases, 18 of them near-copies of the other 18, one run, a hosted stand-in for the small model. The top cloud model was different in the two runs (Claude Opus 5.5 on the drawings, GPT-6.1 Sol on the prose), so the quality numbers of the two sets should not be compared with each other. With the requirements we assumed (a score of at least 0.85, no direct secret in the cloud), the suggestion sheet named no split for the prose: the cut fails the privacy limit. Reading locally is "likely" on it (none found in 36 cases, so the rate is below 25.5% at the sheet's confidence), but its score is just under the floor, and even a perfect score would need 236 cases to show the floor. The prose numbers are from the run with prompts written for prose; an earlier run with the drawing prompts showed the same pattern.

## What each partner brings

- One task, and 20 to 30 synthetic cases with expected answers and planted secrets. Preparing these is the main work before the event.
- Its own model access, at its own cost. Our first run, 36 cases through seven ways with two attacker models, came to about $23 at list prices.
- A log of everything its pipeline sends to the cloud model, and its own quality score per case.

A small scorer, run at home, turns the log into four small shared files: a task card, scores, a fact card and a run file. No text, no secrets and no prompts are in them. The log itself stays home unless you give it to the leak hunters. The details are in the [file contract](file-contract.md). For those who want a starting point, we provide a small open kit in Python.

## The two days

- **Before.** Agree the file contract and the dates. Each partner prepares its cases.
- **Day one.** Everyone gets the baseline and one split running, and the first scores onto the shared sheet.
- **Day two.** More splits. Leak hunters attack what left. Each partner shows its scorecard and one case that leaked or failed.

## What ELFMo gets

- A file contract and an open kit that any partner can reuse on its next task.
- Numbers across industries on what splitting keeps and leaks, on documents and tool outputs where little is published.
- A base for a joint paper, built on the leak measurements. These can be multiplied by re-making each case with fresh secrets, with no extra expert work.
- Results in a plain file format that other benchmarking and cost tools should be able to read.
- Later add-ons on the same cases: a gate that decides when the small model's answer is enough, expert sign-off kept as a test set, and a re-run after a model change to see whether quality held.

## What it is not

- No legal clearance. A low leak count on synthetic data is a lower bound against the attacker we used.
- No ranking between partners. Tasks and models differ.
- No measurement of local cost or speed, as long as a stand-in plays the local model.
- No new method. We put existing parts together and measure.

## Sharing

The kit, the file contract and the dataset skills are open source under the Apache License 2.0, in this repository.

## Four questions for you

1. Would your organisation join, and with which task?
2. What is the secret in your task, and what must still work after it is hidden?
3. Can you log, at one place, everything your pipeline sends to a cloud model?
4. Who would join the leak-hunting team?
