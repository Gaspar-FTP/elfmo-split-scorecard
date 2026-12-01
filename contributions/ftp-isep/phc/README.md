# PHC: questions over related tables

## Goal

Answer questions about PHC tables representative of FTP's workflow. Compare answer quality, information sent to the cloud, cost and elapsed time across different ways of splitting the task between small and big language models. Documentation and proposed questions are in English; original column names are preserved and explained in the data dictionary.

Each question needs a reference answer computed against the same data and reviewed by a person. A plausible narrative alone is not enough.

## Layout

```text
phc/
  schema/             field dictionary, keys and relationships
  data/synthetic/     table placeholders and documentation; no source files
    pe/
    fi/
    ft/
    cl/
  questions/          proposed questions, scoring and case coverage
  src/                generators, reference queries and execution code
  local/              ignored evaluation working files, prompts and logs
  shared/             four deliverable files, after validation
```

Only `local/README.md` is tracked under `local/`. Under `data/`, only documentation and directory placeholders are tracked. There is no execution code or measured result yet.

## Source data and SharePoint

The source inputs are a combined FT + FI + CL CSV and an employee CSV. Their designated location is the SharePoint folder below. Only the dataset access reference is committed here; the CSV files and their contents remain outside this public repository.

**Dataset access:** [FTP + ISEP datasets on SharePoint](https://helsinkifi.sharepoint.com/:f:/r/sites/ELFMo/Shared%20Documents/General/Meetings/Plenaries/2026-12%20Helsinki/Datasets/FTP%26ISEP?d=w7fac8469aa724d37bd7df8c3009018a6&csf=1&web=1&e=TEoLEF).

This is the folder link provided for the contribution. Its contents and access permissions have not been verified here. SharePoint manages access to the files and may require authorization; a public link reference does not grant permission to the folder. There are no source CSV copies in this workspace and no automatic upload or download configuration. Source contents have not been reviewed or validated as synthetic; evaluation cases must satisfy the project's synthetic-only requirement.

## Tables and relationships

PE, FI, FT and CL are the available/planned entities. The data owner confirmed that PE represents employees. Their fields, row granularity and keys must be documented in [`schema/`](schema/README.md), including the exact mapping of the combined billing export and employee export.

We intend to explore FI-to-FT and CL-to-FT relationships, including any composite keys. A customer number or document number alone must not be assumed to uniquely identify a record. In an already joined export, confirm the row granularity before aggregating to avoid counting header values once per line.

The [reviewed question plan](questions/hackathon-question-plan.md) recommends CL + FT + FI for the first commercial billing-review task. It proposes 25 candidate questions and explains their role in measuring quality and information exposure. PE remains a separate employee scenario unless a relevant commercial relationship is verified. Local CSV inputs have no field-name header, so an ordered field dictionary or source export query is needed before implementing the questions.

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
