# Split Scorecard: a small model in front of the big one

Most of us have data that may not go to a big cloud model as it is. One answer is to **split the task**: a small model inside your own walls handles the sensitive part, and the big cloud model gets only what it needs.

There are several ways to split a task, and nobody can tell you in advance which one fits yours. The Split Scorecard measures it: **the same task, run several ways between a small local model and a big cloud model, on one scorecard.** For each way you see how much quality it keeps, what reached the cloud, what an attacker could guess from that, and what it cost. Then the same tool reads those results against your own requirements and says which ways meet them, and which are still open.

Prepared by Granlund for the hackathon of ELFMo, a European research consortium in the ITEA programme.

> **Status: draft for comment, December 2026.** Here now: the Python kit (runners, logged gateway, leak scorer, attackers, scorecard and the suggest step) with its tests, the file contract 0.4.1, the partner guide, the dataset skills, and runs of the kit on two synthetic demo tasks: Granlund's document task on two case sets (drawing sheets, and prose with the names inside the sentences) and a scam check. Those runs are demonstrations on synthetic data, not benchmarks.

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

## Quick start (five minutes)

Plain Python 3.12, standard library only: no installs. From the root of this repository:

**1. Dry run, no network.** A fake backend answers every model call by fixed rules, on two invented test cases.

```
cp .env.example .env
export ELFMO_BACKEND=fake ELFMO_LOCAL_IS_STANDIN=true ELFMO_REFERENCE=tests/fixtures/reference.json
python3 -m kit run       --cases tests/fixtures/cases.jsonl --splits all_cloud_top,local_reads --run runs/dry
python3 -m kit score     --run runs/dry --candidates tests/fixtures/candidates.json
python3 -m kit share     --run runs/dry
python3 -m kit scorecard --run runs/dry
python3 -m kit suggest   --run runs/dry
```

**2. Real run.** Put your endpoints, keys and model ids in `.env` (see [`.env.example`](.env.example) and the settings in [`kit/README.md`](kit/README.md)), open a new shell so the `export` above is gone, and run on your own cases with your own task plug-in:

```
python3 -m kit run       --cases my/cases.jsonl --splits all_cloud_top,local_reads --task mytask
python3 -m kit score     --run runs/latest --candidates my/candidates.json
python3 -m kit share     --run runs/latest
python3 -m kit scorecard --run runs/latest
python3 -m kit suggest   --run runs/latest
```

Run the tests with `python3 -m unittest discover -s tests`.

| Command | What it does |
|---|---|
| `run` | Runs your task for every case and way to split, through one gateway that logs every request to a cloud model before it is sent. Resumable, with a hard limit on model calls |
| `score` | Counts the planted secrets found in what was sent, asks two attacker models to guess from the log alone, and writes the results, the fact card and the run file |
| `share` | The pre-share check: searches the four shared files for every planted secret and right answer, removes home-only fields, and writes nothing if a check fails |
| `scorecard` | Prints and writes the scorecard table for one run |
| `suggest` | Home only, no model calls: which ways to split meet the requirements in your task card |

**What `suggest` does.** It first rules out the ways your rules forbid (for example, sending sensitive fields to the cloud, or a model too big for your device), tunes any threshold on one half of your cases and reports on the other half with a cautious statistical bound per requirement. It names a suggestion only when a way meets every measured requirement; when none does, it says so and lists how many cases would settle the closest ones.

The full command reference, the task plug-in interface and the settings are in [`kit/README.md`](kit/README.md).

## Take part

| You want to | Read |
|---|---|
| The idea in two minutes | [`docs/partner-proposal.md`](docs/partner-proposal.md) |
| What a partner needs to do | [`docs/partner-guide.md`](docs/partner-guide.md), or the illustrated [partner guide](https://htmlpreview.github.io/?https://github.com/GranlundAI/elfmo-split-scorecard/blob/main/docs/partner-guide.html) (`docs/partner-guide.html`) |
| Exactly which files are produced and shared | [`docs/file-contract.md`](docs/file-contract.md), with complete example files in [`docs/contract-examples/`](docs/contract-examples/) |
| The full concept and its limits | [`docs/concept.md`](docs/concept.md) |
| Our own demo task, and one run of the kit on it | [`docs/granlund-case.md`](docs/granlund-case.md), [`results/README.md`](results/README.md) |
| Where a cut is enough and where it is not: the same task on prose, with the names inside the sentences | [`data/text-set/README.md`](data/text-set/README.md), [`results/README.md`](results/README.md) |
| The suggest step on a second task: a scam check for a security vendor, with assumed requirements | [`docs/examples/scam-check.md`](docs/examples/scam-check.md) |
| The background research | [`docs/research/`](docs/research/README.md) |

## Build your dataset with AI

Preparing the synthetic cases is the main work before the event. [`partner-skills/`](partner-skills/README.md) has skills for AI coding agents (Claude Code, Codex and others), the same steps as copy-paste prompts for a plain chat assistant, a build script and a checker. They turn your task into a task card, 20 to 30 cases with expected answers and planted secrets, and the attacker's candidate lists. Two worked examples are included: a billing reply in a contact centre (can be split) and a scam-SMS check (cannot be split, because the secret is the evidence).

```
cd partner-skills
python3 skills/elfmo-dataset-check/check_dataset.py examples/contact-centre
```

Plain Python 3.8 or newer, standard library only.

## Demo data and results

- [`data/smaco/`](data/smaco/) holds **synthetic** structure-type documents from the SMACO demo set: six English PDFs with a text layer, plus a short excerpt of one of them. They are our demo task: read one structure type, list its material layers with thickness, and match each layer to a material in the public CO2data.fi list. The names, addresses and ids in their title blocks and header bands are invented; they play the secrets.
- [`data/cases/`](data/cases/) holds the 36 cases built from them, the task card and the attacker's candidate lists. The CO2data.fi list itself is not shipped: `python3 -m kit fetch-reference` downloads it.
- [`results/`](results/README.md) holds one run of the kit on those cases: the scorecard, three worked examples, the suggestion sheet, the four shared files, and the home-only logs (shown here only because the data is synthetic). In the logs the reference list inside each prompt is replaced by a one-line marker.
- [`data/text-set/`](data/text-set/) and [`results/text-set/`](results/text-set/) hold a second case set for the same task: 18 short prose documents in two variants each (structure descriptions, site-meeting minutes, designer emails) where the project, people and places sit inside the sentences, built with the dataset skills. On the drawing sheets a fixed cut of the title block leaves a direct secret in 2 of 36 cases; on the prose the same kind of cut leaves one in 34 of 36, and only the model-based splits keep the names out, at a cost in quality. Reference answers are model-built and not expert-checked.
- [`data/scam-example/`](data/scam-example/) and [`results/scam-example/`](results/scam-example/) hold a second, synthetic task: 202 invented text messages, a scam check for a security vendor with assumed requirements, and the suggestion sheet for it. No company gave those requirements.
- [`data/solita-nurse/`](data/solita-nurse/README.md), [`kit/tasks/nurse_triage.py`](kit/tasks/nurse_triage.py) and [`results/solita-nurse/`](results/solita-nurse/README.md) hold a third task from an ELFMo partner: Solita's 60 synthetic calls to a cardiac nurse line, in Finnish dialects, labelled by relevance, with the names, addresses and towns inside the sentences, and our run of every split on it (two variants, two small models, assumed requirements). The labels are Solita's and not expert-checked, and some of Solita's addresses are real streets (the README says which).

## Settings

[`.env.example`](.env.example) shows the settings the kit reads: your own endpoints and keys for a top cloud model, an optional EU open-weight model, a small "local" model (or a hosted stand-in, marked as such) and two attacker models. Placeholders only. Copy it to `.env` and never commit that file.

## What this is not

- **No legal clearance.** A low leak count on synthetic data is a lower bound against the attacker used.
- **No ranking between partners.** Tasks and models differ.
- **No claim about local cost or speed** while a hosted stand-in plays the local model. Local time in the suggestion sheet is an estimate from published device figures, never "met".
- **No winner when none qualifies.** With 20 to 30 cases, `suggest` mostly rules out and shows large gaps, and says so.
- **No new method.** It puts existing parts together and measures them.

## Licence

Apache License 2.0. See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE). Copyright 2026 Granlund Oy.

## Contact

Davor Stjelja, Granlund. Comments and questions are welcome as GitHub issues.
