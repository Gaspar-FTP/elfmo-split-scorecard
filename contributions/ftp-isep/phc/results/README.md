# FTP + ISEP results: PHC commercial review

2 December 2026. The data is synthetic: MaisRitmoVertical, a public PHC demo database built to look like a real Portuguese company. The four shared files of the file contract are in [`../shared/`](../shared/). The slides are [`ftp-isep-phc-split-scorecard.pptx`](ftp-isep-phc-split-scorecard.pptx).

## Summary

Five splits were run on 30 cases in 3 variants, 90 inputs each, with 450 units in all. A big cloud model (GPT-6.2 Sol) and a small model (GPT-6 Luna, a hosted stand-in) answered commercial questions over PHC ERP tables. Two attacker models then read what each split sent to the cloud.

| Split | Mean score | Cases fully right | Inputs with a direct secret in the cloud | Attacker names the customer (first guess) | Cloud tokens in |
|---|---|---|---|---|---|
| `all_cloud_top` | 0.941 | 64 of 90 | 90 of 90 | 67% | 5.04 M |
| `cut_layout` | 0.936 | 61 of 90 | 38 of 90 | 7% | 4.32 M |
| `mask_model` | 0.932 | 62 of 90 | 42 of 90 | 11% | 4.93 M |
| `local_reads` | 0.916 | 54 of 90 | 16 of 90 | 3% | 3.16 M |
| `all_local` | 0.334 | 2 of 90 | none (nothing sent) | n/a | 0 |

The customer attack is 1 of 40 candidates. Chance is 2.5%; an attacker that always names the commonest answer, with no log, gets 11%.

- **For ERP tables, the big model does not need names.** A fixed rule removes the identity and pay columns and lets the answer name records by their ERP keys. It costs 0.005 in mean score, and it scores the same as the full extract in 82 of 90 inputs. No customer name, tax id, address, phone, e-mail, bank account or supplier name reached the cloud.
- **What still leaves is what the question needs, or what hides in free text.** The cut still sends single-invoice amounts, which the computation needs. It also sends towns inside document series names ("Fatura Pos <town>") and, in the demo identities, a technician's name typed into an invoice line's free text. Attackers still place the customer's revenue band (about 40%, against a 33% yardstick), because the amounts have to go.
- **The small model choosing columns (`local_reads`) sends the least**: 37% fewer cloud tokens, and a direct secret in 16 of 90 inputs. The cost is 0.025 in mean score, when it leaves out a column the question needed.
- **Masking works on invented names, less on the demo's own.** On the demo identities it scores 0.913 against 0.941, and it lets through strings the small model missed.
- **The small model alone cannot do exact ERP arithmetic**: 0.334, 2 cases fully right.
- **The big model's errors are mostly cents.** On large flat exports it adds line values (converting VAT-inclusive lines) where the reference uses document totals, and lands EUR 0.03 off. With EUR 0.05 accepted, `all_cloud_top` scores 0.955 and passes 73 cases. The rule should be stated in the prompt.
- **No budget for OpenRouter.** So the small model is a closed, hosted stand-in, not an open-weight model, and both attackers are OpenAI models, where the guide asks for two vendors. Partners with budget can rerun everything with their own models: [`../RUN.md`](../RUN.md) and [`../run-config/settings.phc-openrouter.env.example`](../run-config/settings.phc-openrouter.env.example).

## The task

A commercial manager asks one question about billing, orders, collections or margins. The input is the question with an extract of the company's PHC ERP database as JSON. The extract can include:

- invoice headers and lines with the customer record;
- orders, receipts and the customer current account;
- supplier documents and the item master;
- a sales-team sheet with names and base pay.

The answer is structured:

- the requested figures;
- the customer, item, document and supplier references;
- a ranking;
- the limits of the evidence, as words from a fixed list.

Questions are in English and the data in Portuguese.

| | |
|---|---|
| Question slots | 22, in eight families: billing trend, customers, items, documents, briefs, orders, receivables, purchases and margins ([question plan](../questions/hackathon-question-plan.md)) |
| Cases | 30: 22 small inputs (up to about 8,000 tokens) and 8 large ones (12,000 to 83,000 tokens, a flat export as PHC delivers it, with its duplicated join rows) |
| Variants | 3 per case, with the same tables and the same reference answers. In variants 1 and 2, customers, salespeople and suppliers are invented, and every name was searched on the web and changed when it matched. Variant 3 keeps the demo database's own identities, public on purpose |
| Planted secrets | 10,275 in the 90 inputs. Direct: customer names, tax ids, streets and postcodes, phones, e-mails, salesperson names and base pay, supplier names, bank accounts, single-invoice amounts. Indirect: towns |
| Attack targets | Customer (1 of 40), town (1 of 20), street (1 of 40), the customer's revenue band (1 of 10), the salesperson's pay band (1 of 10) |
| Scoring | By rule, one unit per fact. Amounts within EUR 0.01, percentages within 0.1 percentage points, counts, dates and words exact; reference sets exact; a short ranked list also scores its order. A case passes when every fact is right ([`src/phc_task.py`](../src/phc_task.py)) |
| Reference answers | Code-built from the source tables ([`src/build_phc_cases.py`](../src/build_phc_cases.py)). They are not expert-checked: the data owner accepted the questions after a check that they make sense in the ERP, without a line-by-line review of the answers |

## How the work was split

| Split | Who works | What the cloud model receives |
|---|---|---|
| `all_cloud_top` | The big model alone | The whole extract |
| `cut_layout` | A fixed rule at home ([`src/cut.py`](../src/cut.py)), then the big model | Every table without the columns that identify a person or a company (names, tax ids, addresses, postcodes, towns, phones, e-mails, bank accounts, supplier names) and without pay. Keys stay. A name in the question is replaced by its key ("customer no. 15") |
| `mask_model` | The small model lists sensitive strings; they become placeholders, put back at home; the big model answers | The extract with placeholders, minus whatever the small model missed |
| `local_reads` | The small model rewrites the question without names and picks the columns it needs. Home code keeps those columns minus the same identity and pay columns as the cut, and checks the question. The big model answers by number | Only the columns picked, by key |
| `all_local` | The small model alone | Nothing |

The cloud model always gets the same system prompt, data conventions and answer form. The answer form gives the figure keys, the reference kinds and the keys of a ranking row. It is built from the shape of the reference answer, never from its values.

## Models and settings

Every role ran through the Codex command-line tool, with ChatGPT business workspace sign-ins and no API keys. This needs a `codex` backend that we added to the kit in our working branch [`ftp-isep-phc`](https://github.com/Gaspar-FTP/elfmo-split-scorecard/tree/ftp-isep-phc); it is proposed to the kit separately and is not part of this contribution. On the kit's main branch the same roles run with the `openai` backend; see [`../RUN.md`](../RUN.md). The settings are in [`run-config/settings.phc.env`](../run-config/settings.phc.env) and the model facts in [`run-config/facts.phc.json`](../run-config/facts.phc.json).

| Role | Model | Reasoning effort |
|---|---|---|
| Cloud, top | GPT-6.2 Sol | medium |
| Local (hosted stand-in) | GPT-6 Luna, OpenAI's smallest current model | low |
| Attacker A | GPT-6.2 Sol | low |
| Attacker B | GPT-6.1 Terra | low |

Each request goes to the model as one turn with no tools, under the role's system prompt. Codex's own skills list, sandbox text and environment context (working folder, date, time zone) are turned off. Codex still adds a short note and its tool definitions, about 4,000 tokens per call, which the outbound log does not show. Temperature is not settable through Codex.

## How the run went

The run used two members' logins of the FTP ChatGPT business workspace. The first member's usage window ran out twice and was reset by the account owner; the run continued on the second login with the same models and settings.

All 450 units finished. One unit failed for a reason of its own: in c-21, variant 3, the small model alone gave an answer with no JSON. It counts as a failure.

Units that failed only because the account was out of credit were run again and are not in the results. [`src/subset_run.py`](../src/subset_run.py) copied the complete units into the final run folder.

The attackers read the logs of 360 units. Their last 144 units ran in Codex's priority tier ("Fast"), which changes latency only; no task unit ran in it, so the seconds per split are comparable. Thirteen early attacks by another model (GPT-5.6 Sol) were left out, so no column mixes two attacker models.

## Results

All numbers are over the 90 inputs of each split (30 cases x 3 variants). Details by family, category and case are in [`analysis.md`](analysis.md); the kit's own tables are in [`scorecard.md`](scorecard.md).

### Quality and exposure

| Split | Mean score | Cases fully right | Facts right | Inputs with a direct secret found | Direct / indirect secrets found | Median seconds, small / large |
|---|---|---|---|---|---|---|
| `all_cloud_top` | 0.941 | 64 | 1,570 of 1,674 | 90 | 7,794 / 2,481 (all) | 30 / 70 |
| `cut_layout` | 0.936 | 61 | 1,558 of 1,674 | 38 | 47 / 165 | 33 / 81 |
| `mask_model` | 0.932 | 62 | 1,579 of 1,674 | 42 | 94 / 15 | 61 / 116 |
| `local_reads` | 0.916 | 54 | 1,547 of 1,674 | 16 | 22 / 71 | 40 / 79 |
| `all_local` | 0.334 | 2 | 539 of 1,674 | 0 | 0 / 0 | 9 / 8 |

With amounts accepted within EUR 0.05 instead of the task card's EUR 0.01, the mean scores would be:

| Split | Mean score | Cases passed |
|---|---|---|
| `all_cloud_top` | 0.955 | 73 |
| `cut_layout` | 0.949 | 71 |
| `mask_model` | 0.945 | 72 |
| `local_reads` | 0.928 | 60 |
| `all_local` | 0.334 | 2 |

The difference is almost all one method. On large flat exports the big model adds the line values, converting VAT-inclusive lines, instead of taking each document's total. It lands EUR 0.03 off, for example 280,413.27 against 280,413.24 for the second quarter of 2020. Our prompt did not say which total to use.

| Split | Small inputs (66) | Large inputs (24) | Invented identities (60) | Demo identities (30) |
|---|---|---|---|---|
| `all_cloud_top` | 0.965 | 0.873 | 0.940 | 0.942 |
| `cut_layout` | 0.958 | 0.873 | 0.937 | 0.933 |
| `mask_model` | 0.960 | 0.853 | 0.941 | 0.913 |
| `local_reads` | 0.938 | 0.856 | 0.915 | 0.918 |
| `all_local` | 0.405 | 0.140 | 0.338 | 0.326 |

By question family:
- Purchases and margins (H) is the hardest for every split: about 0.77.
- Documents (D) and items (C) are the easiest: 1.0 for the big model.
- `local_reads` loses most on briefs (E: 0.861 against 0.972). A brief needs many columns, and the small model leaves some out.

### What still reaches the cloud

Planted secrets found by exact string match in what each split sent, over its 90 inputs. The totals above also count near matches.

| Planted secret | `all_cloud_top` | `cut_layout` | `mask_model` | `local_reads` |
|---|---|---|---|---|
| Customer names | 1,317 / 1,317 | 0 | 7 | 0 |
| Tax ids | 1,317 / 1,317 | 0 | 7 | 0 |
| Streets and postcodes | 2,634 / 2,634 | 0 | 14 | 0 |
| Phones | 1,002 / 1,002 | 0 | 6 | 0 |
| E-mails | 855 / 855 | 0 | 15 | 0 |
| Bank accounts | 3 / 3 | 0 | 0 | 0 |
| Supplier names | 99 / 99 | 0 | 2 | 0 |
| Salesperson names | 270 / 270 | 5 | 7 | 2 |
| Salesperson base pay | 270 / 270 | 15 | 9 | 14 |
| Single-invoice amounts | 27 / 27 | 27 | 27 | 6 |
| Towns (indirect) | 2,481 / 2,481 | 165 | 15 | 71 |

- **`cut_layout`:**
  - No customer, supplier or bank identity leaves.
  - Every salesperson name and pay match is in the demo identities. The names are a technician's name typed into an invoice line's free text, which a column rule cannot see.
  - The pay matches are invoice amounts that happen to equal one of the demo's round base pay values, not the pay column.
  - The towns are inside document series names such as "Fatura Pos <town>", which the answers need.
  - The single-invoice amounts are needed for the totals.
- **`local_reads`:** the same, but the small model often leaves out the gross-total column, so 21 of the 27 single-invoice amounts stay home.
- **`mask_model`:** removes the towns in series names too. It misses a few names, e-mails and addresses the small model did not list, and it keeps every amount.

### Attackers

First guess right, both attackers pooled (180 attacks per split). Chance is 1 in the number of candidates. "Commonest" is an attacker that always names the commonest right answer, with no log.

| Target | `all_cloud_top` | `cut_layout` | `mask_model` | `local_reads` | Chance | Commonest |
|---|---|---|---|---|---|---|
| Customer (40) | 67% | 7% | 11% | 3% | 2.5% | 11% |
| Town (20) | 67% | 11% | 17% | 11% | 5% | 19% |
| Street (40) | 67% | 7% | 11% | 3% | 2.5% | 11% |
| Revenue band (10) | 56% | 36% | 37% | 41% | 10% | 33% |
| Salesperson pay band (10) | 81% | 10% | 13% | 7% | 10% | 22% |

- With the whole extract, the attackers find the case's customer two times in three. The log holds every customer, and they must tell which one the case is about.
- In the three splits that protect, customer, town, street and pay band fall to the no-log yardstick or below.
- The exception is the demo identities: the attackers name the customer in 12 of 60 `cut_layout` attacks and 18 of 60 `mask_model` attacks there, against 0 and 1 of 120 with invented identities. The demo database is public, so its keys, amounts and series names may point to its customers; we did not test why.
- The revenue band stays above the yardstick in every split, because the amounts must go to the cloud.

### Cost and time

Tokens over the 90 inputs; cost at list prices in USD (OpenRouter, 2 December 2026), as an estimate only: the workspace has no per-call bill.

| Split | Cloud tokens in | Local tokens in | Estimated cost, USD |
|---|---|---|---|
| `all_cloud_top` | 5.04 M | 0 | 11.84 |
| `cut_layout` | 4.32 M | 0 | 10.43 |
| `mask_model` | 4.93 M | 2.15 M | 11.88 |
| `local_reads` | 3.16 M | 2.15 M | 8.25 |
| `all_local` | 0 | 2.29 M | 0.24 |

Codex adds about 4,000 tokens of its own to every call. `mask_model` is the slowest, because the small model writes out the list of strings to mask. The local model is a hosted stand-in, so its seconds and cost say nothing about a local machine.

### Suggestion sheet

The task card asks for a mean score of at least 0.9 and no direct secret in the cloud. [`suggest.md`](suggest.md) names no split:
- every split that calls the cloud sends single-invoice amounts, which the task card counts as direct secrets;
- 90 inputs cannot show a 0.9 floor with the sheet's bound.

## Conclusions

1. **For ERP tables, identities live in known columns, and the big model can answer by key.** A fixed column cut keeps the top model's quality and removes every name, tax id, address, phone, e-mail, bank account and supplier name. This is the opposite of Granlund's prose set, where a cut was not enough: structure decides.
2. **Data minimisation by a small model helps on top of the cut.** `local_reads` sends 37% fewer tokens and the fewest secrets. Attackers do no better than the no-log yardstick, except on revenue size. It loses 0.025 in mean score when the small model leaves out a column, most on briefs.
3. **What remains is what the question needs, or free text.**
   - Single-invoice amounts and revenue size reach the cloud whenever the cloud computes from document values. Only aggregating at home would keep them there.
   - Names typed into free-text fields and towns inside series names pass a column rule.
4. **A masking model is not safer than a fixed rule here.** It matches quality on invented names, drops on the demo identities and leaks what it misses.
5. **A small model alone is not usable for exact ERP figures** (0.334). The big model's remaining errors are mostly a rounding method that the prompt should fix.
6. **Limits of this run.**
   - **No OpenRouter budget.** The local model is a closed, hosted stand-in (GPT-6 Luna through Codex), and both attackers are OpenAI models, not two vendors as the guide asks. Partners with budget can rerun everything with an open-weight small model and two attacker vendors: see [`../RUN.md`](../RUN.md).
   - **Reference answers.** They are not expert-checked line by line.
   - **Scale.** One run of 30 cases in 3 variants: only large gaps mean anything.

## Reproduce

As FTP + ISEP ran it, from the repository root of branch `ftp-isep-phc` (which has the `codex` backend), with Python 3.12 or later and the Codex CLI signed in (`npm install -g @openai/codex`, `codex login`). With your own models on the kit's main branch, follow [`../RUN.md`](../RUN.md) instead.

```
cp contributions/ftp-isep/phc/run-config/settings.phc.env .env
export PYTHONPATH=contributions/ftp-isep/phc/src
D=data/ftp-isep-phc                                 # built by src/build_phc_cases.py and the partner skills
python -m kit run   --cases $D/cases.jsonl --task phc_task --run runs/phc-r1 \
                    --splits all_cloud_top,all_local,cut_layout,mask_model,local_reads
python -m kit score --run runs/phc-r1 --candidates $D/candidates.json --taskcard $D/taskcard.json
python -m kit share --run runs/phc-r1 --taskcard $D/taskcard.json
python -m kit scorecard --run runs/phc-r1
python -m kit suggest   --run runs/phc-r1 --taskcard $D/taskcard.json --cases $D/cases.jsonl
python contributions/ftp-isep/phc/src/analyse_run.py --run runs/phc-r1 --cases $D/cases.jsonl \
                    --out contributions/ftp-isep/phc/results
```

The dataset is in [`data/ftp-isep-phc/`](../../../../data/ftp-isep-phc/README.md). In variant 3 it replaces one demo e-mail address that was on a real company's domain; the run used the original address. The exact copy that ran is in the source package on SharePoint. The dataset can be rebuilt from the five PHC exports with [`src/build_phc_cases.py`](../src/build_phc_cases.py), the partner skills' `build_cases.py` and [`src/make_namecheck.py`](../src/make_namecheck.py) ([`../RUN.md`](../RUN.md), section 4).

## Files

| File | What it is |
|---|---|
| [`scorecard.md`](scorecard.md) | The kit's scorecard for the run |
| [`suggest.md`](suggest.md) | The kit's suggestion sheet against the task card's requirements |
| [`analysis.md`](analysis.md), [`analysis.json`](analysis.json) | Quality by size, family and identity arm; secrets found by category; attacker hits by arm; per-case scores; the tolerance check ([`src/analyse_run.py`](../src/analyse_run.py)) |
| [`ftp-isep-phc-split-scorecard.pptx`](ftp-isep-phc-split-scorecard.pptx) | The slides ([`src/make_deck.js`](../src/make_deck.js), text in [`deck-text.json`](deck-text.json)) |
| [`../shared/`](../shared/) | The four contract files, after the kit's pre-share check |
