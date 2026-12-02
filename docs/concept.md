# Split Scorecard: concept

Draft for comment, December 2026. Granlund, for the ELFMo hackathon. The research behind it is in [`research/`](research/README.md). What partners produce is in the [file contract](file-contract.md) (version 0.4.1); the short version for partners is the [partner proposal](partner-proposal.md). The kit that implements both steps is in [`kit/`](../kit/README.md).

## In short

**One tool, two steps: measure, then suggest.**

**Measure: same task, several ways to split it, one scorecard.** You bring a task, a small set of checked cases with planted secrets, and your prompts. The kit has a fixed set of ways to divide the work between a local model and a big cloud model. You plug your task into them, run them on your cases, and see side by side what each one costs you in quality, what reached the cloud, and what it costs in money and time.

**Suggest: which ways meet your requirements.** The same tool reads the same results and the requirements you wrote in your task card. It rules out what cannot work, says which ways qualify and which are still open, and how many cases would settle them. It names no winner when none qualifies.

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
- **The rules, which are also your requirements.** One place, in the task card. Each value can carry a short reason, which is printed on the suggestion sheet. Leave out what does not matter to you.
  - **Quality floor per metric:** a mean score, or a pass rate among one class of cases.
  - **What may leave:** which zone each label may reach (local or cloud), and an exposure limit measured from the leak counts.
  - **Cost and time:** per case, end to end and on the local side.
  - **Local device limits:** download size and memory, per device class.
  - **Offline share:** how many items arrive with no connection, and whether they still need an answer.
  - **Volume:** cases per month, and the real mix of classes.
- **Optionally, per case,** a class (for example scam or legitimate) and a group (near-copies from one campaign or one document set), so the suggest step can keep the mix and keep near-copies together.

## First question: can this task be split at all?

If the sensitive item is what the reasoning needs (the phone number in a scam message, the design value being checked), masking or splitting removes the task. The task card asks this first. If the answer is no, only ways that keep the input whole are compared: all local, rules first, local first with all cloud as the way up, or everything to the cloud with stronger protection at that end (dial 2). The suggest step rules out the rest, with the task card's reason.

Often the answer is "partly". In a scam check, the link domain and a few fixed cues can be judged without the text, but some messages need the wording.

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
| **Rules first** (`rules`) | Nothing | Fixed rules or lists, no model. Answers only the items it is sure of. Weak alone; its use is as the first stage of local first |
| **Device flags, cloud confirms** (`local_flags_cloud_confirms`) | The items whose local answer is one the local model often gets wrong, or is unsure of | For tasks whose answer is a label: a threshold per answer word, for example "scam" verdicts go up to be confirmed and "legitimate" verdicts stay unless unsure. Built by the suggest step like local first; protects nothing by itself |
| **Local first, unsure items up** (`local_first`) | The items the local stages are unsure of, in the form one chosen way sends them | Built by the suggest step from the per-case results of its stages; not run on its own. Saves money and time. It protects nothing unless what goes up passes through one of the ways above |

The first three rows turn dial 2 only. The rest turn dial 1, and each can be combined with any setting of dial 2.

## Then: suggest

First the kit runs every way on the same cases through one logged gateway and scores it. Then `python3 -m kit suggest` reads those results and the rules, at home, and writes one sheet.

1. **The menu.** Every way in the results, plus local first options put together from them, by a fixed rule set before any result is seen. No automatic search over hundreds of designs: with 20 to 30 cases it would fit noise. [Note 03](research/03-automatic-architecture-design-and-evaluation.md), [note 10](research/10-cascades-and-routing-prior-art.md)
2. **Rule out, with reasons.** What needs no measurement: a way that sends the whole input where sensitive fields may not go, a model over the device's download or memory limit, a way that needs the cloud for every item when items must still be answered offline.
3. **Tune on one half, report on the other.** A way with a threshold (local first) gets it on one half of the cases and is reported on the other half. The halves keep the class mix, and near-copies stay on one side. Ways with nothing to tune are reported on all cases. [Note 11](research/11-small-sample-thresholds.md)
4. **Bounds, not point values.** Each measured requirement gets a one-sided bound, and the error allowance is shared over all options and requirements. One word per requirement: met, likely, unclear, fails, or not shown.
5. **Not shown, with the cases needed.** When even a perfect result on this many cases could not clear a requirement, the sheet says so and gives the number of cases that would.
6. **Rank what qualifies.** Options that meet every measured requirement come first, then the cheapest. When none qualifies, the sheet names no winner. It lists the closest options and what would settle them.
7. **Device time and cost are estimates.** Local time comes from a device profile on the local model's fact card: published speed figures with an error band, never a stand-in's seconds. Cost is a list-price estimate. Neither is ever "met". [Note 09](research/09-on-device-time.md), [note 13](research/13-device-time-tables.md)

Plain arithmetic throughout, and no model picks: the same input gives the same sheet. The sheet stays home, because it names cases and shows the partner's targets. So do the new requirement keys, the confidence per case and the device profile: the shared task card keeps only where data may go, the quality floor and the cost and time limits.

On our own 36 demo cases no way meets every measured requirement, and the sheet says so instead of naming one ([`results/suggest/suggest.md`](../results/suggest/suggest.md)). A second worked example, a scam check with assumed requirements, is in [`examples/scam-check.md`](examples/scam-check.md).

## How it scores

- **Quality.** Scored against the expected answers, by rule where possible. Where a judge model is needed, its agreement with the expected answers is reported. Shown as counts (19 of 25) and as the difference from "all cloud" on the same cases. Small gaps are ties.
- **What reached the cloud.** Every message to a cloud model is logged, in every round.
  - Planted secrets found in what was sent, out of those planted, per round and in total. String matching misses paraphrase and translation, so this is a lower bound.
  - Attacker guesses: an attacker model, or a leak-hunting team, reads only the outbound log plus a list of candidates and names the city, client or project. Compared with chance and with "all cloud".
  - A range over two attacker models, never one privacy percentage.
- **Cost and time.** Euros per case for the cloud model, and time per case. When a hosted model stands in for the local model, local cost and local speed are not claimed, and the time of any split that uses it is marked as stand-in time.
- **Fact card, no score.** Per model: operator and its home country, where it runs, open or closed weights, whether you could host it yourself, retention terms, what data it sees, and whether its protection is verified by hardware, audited, or only promised. A pipeline that hides the data but stops working when a provider cuts access shows that on the card.
- **Run file.** Splits, models and versions, the provider that served each call with its region where the provider reports one (otherwise `unknown`), and a person's decision where a person actually reviewed.
- **Confidence per case, optional.** How sure a way is of its own answer, from 0 to 1. Only local first needs it, to decide which items stay local. It stays home.
- **Device profile, optional.** For the local model, per device class: download size, memory, and published speeds with their source and an error band. The suggest step estimates local time from it. It stays home.

The leak count is computed for the "all cloud" rows too. There it is close to everything planted, which makes it the baseline for the other rows and a check that the scorer works.

## Hackathon scope

- **Must have.** Six ways: all cloud on a top model, all cloud on an open-weight model at an EU operator, all local, cut by layout, mask by model, local reads. A partner can take part with the baseline and one other. Three measures: quality, secrets found with attacker guesses, cost and time. The fact card. The files of the contract.
- **Suggest on each partner's own results.** Each partner writes its requirements in the task card and runs suggest at home. It costs no model calls. With 20 to 30 cases it mostly rules out and shows large gaps, and the sheet says so.
- **Prepared by Granlund for its own case.** The blind planner.
- **Local first.** Built by suggest from results a partner already has. It needs a confidence per case from the local model, and more cases than 20 to 30, because its threshold is tuned on one half and reported on the other.
- **Stretch.** A protected-hardware row, if a partner has access to such a service. A task-intent guess by the attacker. A case with a planted instruction (prompt injection). A re-run with a swapped model.
- **Later.** A coordinator across several data owners. A shared version of the suggestion sheet with verdict words only, if partners ask for it.

## Demo

- **Granlund's task, on synthetic documents.** English structure-type drawings from the SMACO demo set ([`data/smaco/`](../data/smaco/)): read one structure type, list its material layers with thickness, and match each to a material in the public CO2data.fi list. Details in [`granlund-case.md`](granlund-case.md).
- **The same task on prose** ([`data/text-set/`](../data/text-set/)): short structure descriptions, site-meeting minutes and designer emails with the project, people and places inside the sentences. It shows both ends: on the drawings a fixed cut of the title block is nearly enough (a direct secret left in 2 of 36 cases); on the prose the same kind of cut keeps the quality but leaves a direct secret in 34 of 36 cases, and only the model-based splits keep the names out, at 0.12 to 0.16 lower quality. The two sets ran with different top models, so compare the patterns, not the quality numbers. Reference answers are model-built and not expert-checked.
- **"Local" in the demo.** A hosted small open-weight model stands in, with weights anyone could run locally. Every result is labelled "stand-in".
- **Leak hunters.** An attacker model gives the standard score. A human leak-hunting team is a possible game for the event.

## What exists and what the kit adds

**Exists:** each split as a research prototype (PAPILLON, Minions, PlanTwin, CaMeL). Comparisons of privacy techniques on fixed tasks (LLM-Redactor, EC2-Bench). Leak measurement inside agent pipelines (AgentLeak, AgentSCOPE). Label rules enforced at run time (FIDES, CaMeL). Gateways that mask, log and switch provider (LiteLLM with Presidio, Kong, Portkey). Evaluation runners (Inspect, promptfoo, MLflow). Cascades with a confidence threshold (FrugalGPT, RouterBench) and threshold choice with a statistical guarantee (Learn-then-Test), shown on research benchmarks. [Note 02](research/02-cost-speed-architectures.md), [note 10](research/10-cascades-and-routing-prior-art.md), [note 11](research/11-small-sample-thresholds.md)

**The kit adds:**
- the comparison on each partner's own task, cases and rules, at home;
- one small file contract, so results from different stacks land on one sheet;
- business secrets in documents, drawings and tool outputs across several industries, where published work is mostly personal data in chat;
- both dials on one sheet: measured leakage for the splits, a fact card for the protection at the cloud end;
- a suggestion on the same results, against the partner's own requirements, with bounds and the number of cases needed instead of a bare winner.

## How partners plug in

- **The file contract.** A partner logs what its pipeline sends to the cloud and scores its own quality, from any stack. A scorer run at home turns that into four small shared files: task card, results with scores only, fact card and run file.
- **A small reference kit** in plain Python for those who want it, in [`kit/`](../kit/README.md): the runners for the ways to split, the logged gateway, the leak scorer, the attackers, the scorecard and the suggest step. The partner supplies its cases, its prompts and its scorer as one task plug-in. A partner with its own pipeline can write the outbound log and its quality scores itself and use only the scorer, the pre-share check and suggest.
- **Dataset skills.** [`partner-skills/`](../partner-skills/README.md) helps a partner build its synthetic cases with an AI assistant.
- **Leak hunting.** The partner scores planted secrets at home. If it agrees, the outbound log goes to the hunters, who return guesses.

## What we do not claim

- **No legal clearance.** A low leak count is a lower bound on synthetic data under a named attacker. Client documents are also covered by contracts and trade-secret law, where one leaked client name is a breach.
- **No ranking of close candidates.** 20 to 30 cases show large gaps and what to rule out, nothing finer. The suggestion sheet says how many cases would settle the rest.
- **No winner when none qualifies.** The sheet then names none.
- **Device time is never met.** It is an estimate from a published profile with an error band. A partner replaces it with times measured on its own devices.
- **No new method and no automatic design.** Suggest chooses among measured ways by arithmetic.
- **No compliance or sovereignty rating.** The fact card states facts.
- **A stand-in proves nothing about running locally.** It shows quality and what reached the cloud. Cost, speed and whether a partner can host the model are outside what it shows; local time appears only as an estimate.
