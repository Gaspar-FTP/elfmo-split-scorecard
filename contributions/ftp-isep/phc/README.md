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
  local/              ignored billing/employee copies, evaluation files and logs
  shared/             four deliverable files, after validation
```

Only `local/README.md` is tracked under `local/`. Under `data/`, only documentation and directory placeholders are tracked. The CSV preparation scripts, data-free column mappings, case generator, task plug-in and run settings are versioned. **Results:** [`results/README.md`](results/README.md) is the report of the FTP + ISEP run, with the slides. **Run it yourself:** [`RUN.md`](RUN.md) explains how to get the data and run the use case with your own models.

## Source data and SharePoint

The source inputs are five exports of 2026-12-02:
- billing (FT + FI + CL) and employees (PE), with headers;
- orders (BO + BI), receipts (RE + RL), and purchases and items (FO + FN + ST), without headers.

The designated location for source data is the SharePoint folder below. The repository includes the dataset access reference, column metadata and preparation code. Source rows stay out of public Git history; local working data is ignored by Git.

**Dataset access:** [FTP + ISEP datasets on SharePoint](https://helsinkifi.sharepoint.com/:f:/r/sites/ELFMo/Shared%20Documents/General/Meetings/Plenaries/2026-12%20Helsinki/Datasets/FTP%26ISEP?d=w7fac8469aa724d37bd7df8c3009018a6&csf=1&web=1&e=TEoLEF).

This is the folder link provided for the contribution. Its contents and access permissions have not been verified here. SharePoint manages access to the files and may require authorization; a public link reference does not grant permission to the folder. Local copies are kept under `local/data/` (`billing/`, `employees/`, `orders/`, `receipts/`, `purchases/`), ignored by Git. There is no automatic upload or download configuration.

**The data is synthetic.** On 2026-12-02 the data owner confirmed that the exports come from MaisRitmoVertical, a public PHC demonstration database built to look like a real company. The [data dictionary](schema/data-dictionary.md) gives the position, meaning and proposed sensitivity label of each column used here.

**The SharePoint folder currently holds an earlier snapshot of the billing and employee data.** It has other documents and dates, a slightly different column layout, and no header row. It does not link to the order, receipt and purchase exports. The use case works on the 2026-12-02 exports; replacing the SharePoint files with them is pending access to the folder.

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

Whether a task is splittable depends on the question. Some questions work with aggregates or replacement identifiers; others need the exact detail considered sensitive. Record that decision in the future `taskcard.json` once the fields and questions are defined.

Even for invented data, identify fields that represent sensitive information in the real scenario. Dates, amounts, locations and rare combinations can remain identifying after names have been removed.

## Work sequence

1. Use the documented SharePoint folder for the source files and confirm access and file availability before preparing the evaluation dataset.
2. Document the schema, source provenance and relationships without publishing source rows.
3. Prepare or validate synthetic tables and agree which fields may reach the cloud.
4. Define reference answers, review the task card and agree a plan of 20 to 30 cases.
5. Build the contract dataset in `local/dataset/`, keeping its files together for the existing checker.
6. Implement execution, outbound logging and evaluation.
7. Validate and export only the four final files to `shared/`.

Source tables do not replace `cases.jsonl`: each case must identify its question, input, expected answer and planted secrets. The hackathon requires only the four files described in [`shared/`](shared/README.md).
