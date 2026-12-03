# PHC: questions over related tables

## Goal

Answer questions about PHC tables representative of FTP's workflow. Compare answer quality, information sent to the cloud, cost and elapsed time across different ways of splitting the task between small and big language models. Documentation and proposed questions are in English; original column names are preserved and explained in the data dictionary.

Each question needs a reference answer computed against the same data and reviewed by a person. A plausible narrative alone is not enough.

## Layout

```text
phc/
  schema/             column mappings and the data dictionary
  data/synthetic/     table placeholders and documentation; no source files
    pe/
    fi/
    ft/
    cl/
  questions/          proposed questions, scoring and case coverage
  src/                CSV preparation, the synthetic current account, the case generator,
                      the kit task plug-in (phc_task.py), the fixed cut (cut.py), the run
                      analysis and the slide builder
  run-config/         run settings and model facts for the kit, and a template for your own models
  results/            FTP + ISEP's results: report, scorecard, analysis and slides
  local/              ignored copies of the source exports, rebuilds and logs
  shared/             four deliverable files, after validation
```

The built dataset is at the repository root, in [`data/ftp-isep-phc/`](../../../data/ftp-isep-phc/README.md), next to the other partners' case sets. Only `local/README.md` is tracked under `local/`. Under `phc/data/`, only documentation and directory placeholders are tracked. The CSV preparation scripts, data-free column mappings, case generator, task plug-in and run settings are versioned.
- **Results:** [`results/README.md`](results/README.md) is the report of the FTP + ISEP run, with the slides.
- **Run it yourself:** [`RUN.md`](RUN.md) explains how to run the use case with your own models.

## Data

**The data is synthetic.** On 2026-12-02 the data owner confirmed that the exports come from MaisRitmoVertical, a public PHC demonstration database built to look like a real company. The [data dictionary](schema/data-dictionary.md) gives the position, meaning and proposed sensitivity label of each column used here.

**The evaluation dataset is in Git:** [`data/ftp-isep-phc/`](../../../data/ftp-isep-phc/README.md). It holds 30 cases in 3 variants, the candidate lists, the task card and the fixed cut. That is all the kit needs to run.

**The source exports stay out of Git.** They are five exports of 2026-12-02:
- billing (FT + FI + CL) and employees (PE), with headers;
- orders (BO + BI), receipts (RE + RL), and purchases and items (FO + FN + ST), without headers.

They are needed only to rebuild the dataset. They are packed, with the dataset exactly as it ran, in `ftp-isep-phc-dataset-2026-12-02.zip`, in the FTP + ISEP SharePoint folder: [FTP + ISEP datasets on SharePoint](https://helsinkifi.sharepoint.com/:f:/r/sites/ELFMo/Shared%20Documents/General/Meetings/Plenaries/2026-12%20Helsinki/Datasets/FTP%26ISEP?d=w7fac8469aa724d37bd7df8c3009018a6&csf=1&web=1&e=TEoLEF). SharePoint manages access to the folder. Local copies go under `local/data/` (`billing/`, `employees/`, `orders/`, `receipts/`, `purchases/`), which Git ignores.

The older billing and employee CSV files in that folder are an earlier snapshot. They have other documents and dates, a slightly different column layout and no header row, and the mappings here do not fit them.

## Tables and relationships

The available entities are FT, FI and CL (billing), BO and BI (orders), RE and RL (receipts), FO, FN and ST (purchases and items), and PE (employees). Their row granularity, keys and joins are documented in the [data dictionary](schema/data-dictionary.md), including:
- invoice lines to order lines;
- receipt lines to the invoices they settle;
- purchase lines to the item master.

The full ordered column mappings of all five exports are in [`schema/`](schema/README.md).

A customer number or document number alone must not be assumed to identify a record uniquely. In an already joined export, check the row granularity before aggregating, so that header values are not counted once per line. The supplied billing export joins customers on the number alone, which duplicates 11 lines.

The [question plan](questions/hackathon-question-plan.md) has 22 question slots on billing, orders, receivables and margins, which make 30 cases with the large inputs. It explains each slot's role in measuring quality and information exposure. PE enters every case as a sales-team sheet with salespeople's names and base pay. A separate employee task stays optional.

## Comparing the models

A useful first experiment compares `all_cloud_top` with `local_reads`: a local step obtains the required fields or aggregates, and the big model receives only information judged suitable to leave the local boundary. `all_local` can provide an additional comparison.

Whether a task is splittable depends on the question. Some questions work with aggregates or replacement identifiers; others need the exact detail considered sensitive. That decision is recorded in the task card, [`taskcard.json`](../../../data/ftp-isep-phc/taskcard.json).

Even for invented data, identify fields that represent sensitive information in the real scenario. Dates, amounts, locations and rare combinations can remain identifying after names have been removed.

## How it was built

1. The schema, provenance and relationships of the five exports were documented in [`schema/`](schema/README.md) without publishing source rows.
2. The [question plan](questions/hackathon-question-plan.md) set 22 question slots and 30 cases.
3. [`src/build_phc_cases.py`](src/build_phc_cases.py) computed the reference answers from the tables and planted the secrets. The partner skills built and checked the dataset, now in [`data/ftp-isep-phc/`](../../../data/ftp-isep-phc/README.md).
4. The kit ran every split with the plug-in [`src/phc_task.py`](src/phc_task.py). After the pre-share check, only the four contract files went to [`shared/`](shared/README.md).
