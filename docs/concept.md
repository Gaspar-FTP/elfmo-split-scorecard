# Split Scorecard: concept

Draft for comment, December 2026. Granlund, for the ELFMo hackathon. The research behind it is in [`research/`](research/README.md). What partners produce is in the [file contract](file-contract.md); the short version for partners is the [partner proposal](partner-proposal.md).

## In short

**Same task, several ways to split it, one scorecard.** You bring a task, a small set of checked cases with planted secrets, and your prompts. The kit has a fixed set of ways to divide the work between a local model and a big cloud model. You plug your task into them, run them on your cases, and see side by side what each one costs you in quality, what reached the cloud, and what it costs in money and time.

It is a measurement kit built from existing parts. It invents no new splitting method.

## The problem

- **The best models are outside.** Client documents, personal data and design values may not go to them as they are.
- **Hiding names is one option, and weak alone.** In a published test, removing all personal data perfectly still left most of what an attacker could infer (from 52% of attributes to 43%). [Note 01](research/01-privacy-task-splitting.md)
- **The task itself can be divided.** A local model reads the sensitive material and does the work, while the big model plans, advises or handles the harmless parts. Recent papers show this for one fixed design each. Most are 2026 preprints that nobody has reproduced yet.
- **Nobody can tell you which division fits your task.** We found no tool that takes your task, your labels and your rules and compares the options. The closest are research benchmarks with fixed tasks (LLM-Redactor, EC2-Bench). [Note 03](research/03-automatic-architecture-design-and-evaluation.md)

## Two dials

A real setup sets two things.

- **Dial 1: how much leaves.** Everything, a cut or masked version, only harmless pieces or abstractions, or nothing. At the low end the data owner keeps its data, its local model does the work, and the cloud model only coordinates.
- **Dial 2: how the cloud end is protected.** By contract only (retention and no-training terms), by an EU operator on EU soil, or by protected hardware where the operator cannot read the data and this can be checked remotely.
- **They stack.** Even a good split leaves hints and the task's intent visible, so the cloud end still needs protecting. And protected hardware is still a transfer where a contract bans any transfer.
- **Protected hardware today.** On sale for open-weight models, also from EU hosts, with small overhead. No top closed model is generally available this way on a public cloud. Trust moves to the chip maker. [Note 06](research/06-federated-vs-server.md)
- **Two kinds of evidence.** Dial 1 is measured: we count what reached the cloud. Dial 2 is described: a fact card says who can read the data in clear, under which law, and whether that is verified by hardware, audited, or only promised.
- **One data owner at a time.** At the hackathon each partner runs its own task, and only the scoring is shared. No model coordinates across partners.
- **The name.** We call this "local-cloud splitting". To researchers "federated" means several independent parties, and "federated learning" means training shared weights, so we avoid the word.

## What goes in

- **The task.** A short description, its steps, and 20 to 30 synthetic cases with checked answers.
- **Sensitivity labels.** Which fields or document regions are sensitive, and per case a private list of its secrets: direct ones (project, client, address) and indirect ones (a named building authority, a local supplier).
- **The rules.** What may reach which zone (local or cloud), the quality floor, and optionally a cost and a time limit per case.

## First question: can this task be split at all?

If the sensitive item is what the reasoning needs (the phone number in a scam message, the design value being checked), masking or splitting removes the task. The task card asks this first. If the answer is no, only two options are compared: all local, or everything to the cloud with stronger protection at that end (dial 2).

## The ways to split

| Way | What the cloud model sees | Status |
|---|---|---|
| **All cloud, top model** (`all_cloud_top`) | Everything, protected by contract | Quality baseline |
| **All cloud, open-weight model at an EU operator** (`all_cloud_open_eu`) | Everything, under EU law | The simple alternative every split must beat |
| **All cloud, open-weight model in protected hardware** | Everything, unreadable to the operator | Works even when the secret is the task. Open-weight models only. Stretch |
| **Cut by layout, then send** (`cut_layout`) | The document with fixed regions cut out by rule, no model | The cheapest version, and the one every model-based split must beat. Misses every hint outside the cut |
| **Mask by model, then send** (`mask_model`) | The document with the secrets the local model found replaced | Handles what a cut cannot. Misses what the model does not recognise. Indirect hints remain |
| **Local reads, cloud works on the harmless part** (`local_reads`) | Only the extracted non-sensitive pieces | The document never leaves. Depends on the local model reading well |
| **Blind planner** (`blind_planner`, optional) | The task, the data's shape (field types, counts, placeholders) and short abstracted findings | Preprints report small quality loss. The hard judgement falls on the weakest model, the planner learns what the task is, and it learns more each round |
| **All local** (`all_local`) | Nothing | Shows what is lost without a big model |
| **Gate** (later) | The items the local model is unsure about, in full | Saves money. It protects nothing unless what goes up passes through one of the ways above |

The first three rows turn dial 2 only. The rest turn dial 1, and each can be combined with any setting of dial 2.

## How it scores

- **Quality.** Scored against the expected answers, by rule where possible. Where a judge model is needed, its agreement with the expected answers is reported. Shown as counts (19 of 25) and as the difference from "all cloud" on the same cases. Small gaps are ties.
- **What reached the cloud.** Every message to a cloud model is logged, in every round.
  - Planted secrets found in what was sent, out of those planted, per round and in total. String matching misses paraphrase and translation, so this is a lower bound.
  - Attacker guesses: an attacker model, or a leak-hunting team, reads only the outbound log plus a list of candidates and names the city, client or project. Compared with chance and with "all cloud".
  - A range over two attacker models, never one privacy percentage.
- **Cost and time.** Euros per case for the cloud model, and time per case. When a hosted model stands in for the local model, local cost and local speed are not claimed, and the time of any split that uses it is marked as stand-in time.
- **Fact card, no score.** Per model: operator and its home country, where it runs, open or closed weights, whether you could host it yourself, retention terms, what data it sees, and whether its protection is verified by hardware, audited, or only promised. A pipeline that hides the data but stops working when a provider cuts access shows that on the card.
- **Run file.** Splits, models and versions, the provider that served each call with its region where the provider reports one (otherwise `unknown`), and a person's decision where a person actually reviewed.

The leak count is computed for the "all cloud" rows too. There it is close to everything planted, which makes it the baseline for the other rows and a check that the scorer works.

## Hackathon scope

- **Must have.** Six ways: all cloud on a top model, all cloud on an open-weight model at an EU operator, all local, cut by layout, mask by model, local reads. A partner can take part with the baseline and one other. Three measures: quality, secrets found with attacker guesses, cost and time. The fact card. The files of the contract.
- **Prepared by Granlund for its own case.** The blind planner.
- **Stretch.** A protected-hardware row, if a partner has access to such a service. A task-intent guess by the attacker. A case with a planted instruction (prompt injection). A re-run with a swapped model.
- **Later.** The gate (it needs its own calibration cases). A coordinator across several data owners.

## Demo

- **Granlund's task, on synthetic documents.** English structure-type drawings from the SMACO demo set ([`data/smaco/`](../data/smaco/)): read one structure type, list its material layers with thickness, and match each to a material in the public CO2data.fi list. Details in [`granlund-case.md`](granlund-case.md).
- **"Local" in the demo.** A hosted small open-weight model stands in, with weights anyone could run locally. Every result is labelled "stand-in".
- **Leak hunters.** An attacker model gives the standard score. A human leak-hunting team is a possible game for the event.

## What exists and what the kit adds

**Exists:** each split as a research prototype (PAPILLON, Minions, PlanTwin, CaMeL). Comparisons of privacy techniques on fixed tasks (LLM-Redactor, EC2-Bench). Leak measurement inside agent pipelines (AgentLeak, AgentSCOPE). Label rules enforced at run time (FIDES, CaMeL). Gateways that mask, log and switch provider (LiteLLM with Presidio, Kong, Portkey). Evaluation runners (Inspect, promptfoo, MLflow).

**The kit adds:**
- the comparison on each partner's own task, cases and rules, at home;
- one small file contract, so results from different stacks land on one sheet;
- business secrets in documents, drawings and tool outputs across several industries, where published work is mostly personal data in chat;
- both dials on one sheet: measured leakage for the splits, a fact card for the protection at the cloud end.

## How partners plug in

- **The file contract.** A partner logs what its pipeline sends to the cloud and scores its own quality, from any stack. A scorer run at home turns that into four small shared files: task card, results with scores only, fact card and run file.
- **A small reference kit** in plain Python for those who want it: the runners for the must-have ways, the logged gateway, the leak scorer and the attacker. The partner supplies its cases, its prompts and its scorer. Coming to this repository soon.
- **Dataset skills.** [`partner-skills/`](../partner-skills/README.md) helps a partner build its synthetic cases with an AI assistant.
- **Leak hunting.** The partner scores planted secrets at home. If it agrees, the outbound log goes to the hunters, who return guesses.

## What we do not claim

- **No legal clearance.** A low leak count is a lower bound on synthetic data under a named attacker. Client documents are also covered by contracts and trade-secret law, where one leaked client name is a breach.
- **No ranking of close candidates.** 20 to 30 cases separate large gaps only.
- **No new method and no automatic design.**
- **No compliance or sovereignty rating.** The fact card states facts.
- **A stand-in proves nothing about running locally.** It shows quality and what reached the cloud. Cost, speed and whether a partner can host the model are outside what it shows.
