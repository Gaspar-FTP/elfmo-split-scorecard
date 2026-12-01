# Split Scorecard: a small model in front of the big one

Most of us have data that may not go to a big cloud model as it is. One answer is to **split the task**: a small model inside your own walls handles the sensitive part, and the big cloud model gets only what it needs.

There are several ways to split a task, and nobody can tell you in advance which one fits yours. The Split Scorecard measures it: **the same task, run several ways between a small local model and a big cloud model, on one scorecard.** For each way you see how much quality it keeps, what reached the cloud, what an attacker could guess from that, and what it cost.

Prepared by Granlund for the hackathon of ELFMo, a European research consortium in the ITEA programme.

> **Status: draft for comment, December 2026.** The file contract, the partner guide and the dataset skills are here now. The Python reference kit (runners, logged gateway, leak scorer, attacker, scorecard) is being finished and comes to this repository soon. Nothing here is a result yet.

## How it works

Each way to split sets how much of your data leaves your boundary. This is what the scorecard measures:

<img src="docs/img/data-boundary-slider.svg" alt="Dial 1: a slider from nothing leaves (all_local) through abstractions only (blind_planner), harmless pieces (local_reads) and masked or cut (mask_model, cut_layout) to everything leaves (all_cloud). Bars show how much stays inside and how much goes out at each stop." width="100%">

How the cloud end is protected is a second, separate dial. It is described on a fact card, not measured:

<img src="docs/img/cloud-protection-slider.svg" alt="Dial 2: contract only, EU operator on EU soil, protected hardware. The two dials stack." width="100%">

What crosses the boundary in each way to split:

<img src="docs/img/ways-to-split.svg" alt="Inside your boundary: your data and a small local model. Outside: a big cloud model. Arrows show what crosses the boundary for each way to split; thicker means more data." width="100%">

- **Each partner runs at home**, on its own task, in its own tools, on 20 to 30 synthetic cases. Nobody shares data, prompts or code.
- **Planted secrets.** Each case carries made-up secrets: a project name, a customer, an address, and indirect hints such as a named local authority. Because they were planted, leaks can be found by plain text search. What the search finds is a lower bound.
- **Fixed ways to split**, so results line up: everything to a top cloud model (the baseline), everything to an open-weight model at an EU operator, everything on a small local model, cut by a fixed rule, mask by the local model, and "the local model reads, the cloud works on the harmless part". The baseline and one other are enough to take part.
- **Three things measured**: quality against expected answers; what reached the cloud (secrets found, and what two attacker models can guess from the outbound log); cost and time. Plus a **fact card** per model: who runs it, where, open or closed weights, what it saw. No score on the card.
- **Four small shared files** per partner (task card, results, fact card, run file), with no text, no secrets and no prompts in them.

A few words used throughout:

- **Stand-in.** A hosted small open-weight model that plays the "local" model when a partner has no machine to run one. It shows quality and what reached the cloud, but nothing about local cost or speed.
- **Planted secret.** A made-up value put into a synthetic case so a leak can be found by text search.
- **Outbound log.** Every request a pipeline sends to a cloud model, recorded before it is sent. It stays with the partner.
- **Attacker.** A model that reads only the outbound log and a list of candidates, and guesses the city, client or project.
- **Fact card.** Plain facts per model: operator, country, open or closed weights, retention, what it saw.

## Take part

| You want to | Read |
|---|---|
| The idea in two minutes | [`docs/partner-proposal.md`](docs/partner-proposal.md) |
| What a partner needs to do | [`docs/partner-guide.md`](docs/partner-guide.md), or the illustrated [partner guide](https://htmlpreview.github.io/?https://github.com/GranlundAI/elfmo-split-scorecard/blob/main/docs/partner-guide.html) (`docs/partner-guide.html`) |
| Exactly which files are produced and shared | [`docs/file-contract.md`](docs/file-contract.md), with complete example files in [`docs/contract-examples/`](docs/contract-examples/) |
| The full concept and its limits | [`docs/concept.md`](docs/concept.md) |
| Our own demo task | [`docs/granlund-case.md`](docs/granlund-case.md) |
| The background research | [`docs/research/`](docs/research/README.md) |

## Build your dataset with AI

Preparing the synthetic cases is the main work before the event. [`partner-skills/`](partner-skills/README.md) has skills for AI coding agents (Claude Code, Codex and others), the same steps as copy-paste prompts for a plain chat assistant, a build script and a checker. They turn your task into a task card, 20 to 30 cases with expected answers and planted secrets, and the attacker's candidate lists. Two worked examples are included: a billing reply in a contact centre (can be split) and a scam-SMS check (cannot be split, because the secret is the evidence).

```
cd partner-skills
python3 skills/elfmo-dataset-check/check_dataset.py examples/contact-centre
```

Plain Python 3.8 or newer, standard library only.

## Partner contributions

[`contributions/ftp-isep/`](contributions/ftp-isep/README.md) is the joint FTP + ISEP workspace. Its first use case prepares questions about PHC tables for evaluation with small and big language models. The [dataset access reference](contributions/ftp-isep/phc/README.md#source-data-and-sharepoint) points to the SharePoint folder provided for this contribution. Raw data stays outside this public repository. No dataset or measured results are included here yet.

## Demo data

[`data/smaco/`](data/smaco/) holds **synthetic** structure-type documents from the SMACO demo set: six English PDFs with a text layer, plus a short excerpt of one of them. They are our demo task: read one structure type, list its material layers with thickness, and match each layer to a material in the public CO2data.fi list. The names, addresses and ids in their title blocks and header bands are invented; they play the secrets.

## Settings

[`.env.example`](.env.example) shows the settings the kit will read: your own endpoints and keys for a top cloud model, an optional EU open-weight model, a small "local" model (or a hosted stand-in, marked as such) and two attacker models. Placeholders only. Copy it to `.env` and never commit that file.

## What this is not

- **No legal clearance.** A low leak count on synthetic data is a lower bound against the attacker used.
- **No ranking between partners.** Tasks and models differ.
- **No claim about local cost or speed** while a hosted stand-in plays the local model.
- **No new method.** It puts existing parts together and measures them.

## Licence

Apache License 2.0. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE). Copyright 2026 Granlund Oy.

## Contact

Davor Stjelja, Granlund. Comments and questions are welcome as GitHub issues.
