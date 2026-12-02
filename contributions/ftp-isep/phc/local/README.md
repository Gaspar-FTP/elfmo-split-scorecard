# Local evaluation workspace

Everything in this folder is ignored by Git except this README. It holds working copies of the five exports of 2026-12-02, supplied by the user. No SharePoint configuration, upload or download is involved.

```text
local/
  data/
    billing/
      billing_with_headers.csv
      billing_with_headers.metadata.json
    employees/
      employees_with_headers.csv
      employees_with_headers.metadata.json
    orders/          Tabela_BO+BI_MaisRitmo.csv, no header, + .metadata.json
    receipts/        Tabela_RE+RL_MaisRitmo.csv, no header, + .metadata.json
    purchases/       Tabela_FN+FO+ST_MaisRitmo.csv, no header, + .metadata.json
    (orders/, receipts/ and purchases/ also hold *_with_headers.csv, made with their mappings)
    current_account/ cc_synthetic.csv + .metadata.json, made by src/make_current_account.py
  dataset/
    taskcard.json
    case-plan.md
    identities.json    invented customers, salespeople and towns: the planted values of variants 1 and 2
    cases.src.jsonl
    fills.jsonl
    cases.jsonl
    candidates.json
    namecheck.json
  prompts/
  runs/
```

The billing and employee CSVs have unique table-qualified column names and retain every source data cell; see the [billing instructions](../schema/billing-columns.md) and [employee instructions](../schema/employees-columns.md). The order, receipt and purchase files are byte-for-byte copies of the supplied exports. Their metadata records the hash, size, row grain and the column range of each table. All metadata files record hashes. The [data dictionary](../schema/data-dictionary.md) documents the columns. Future contract working files, planted secrets, expected answers, prompts, outbound logs, stand-in logs and intermediate model outputs also belong here. No synthetic evaluation dataset has been built yet.

## Source data

The SharePoint dataset link is recorded in the [PHC use case](../README.md#source-data-and-sharepoint). Source rows stay out of public Git history; the working copies are stored only in this ignored local folder. SharePoint folder contents and access have not been verified here. The SharePoint CSV files have not been changed. There is no automatic upload or download configuration.

## Dataset validation

Keep future contract dataset files together in `dataset/` so the existing checker can read them. From the repository root:

```powershell
python partner-skills/skills/elfmo-dataset-check/check_dataset.py contributions/ftp-isep/phc/local/dataset
```

This command requires the dataset files to exist first. Final validation uses `--final` and requires human review of expected answers and records of invented-value checks. The evaluation cases must be synthetic.

After running the experiment and the pre-share checks, export only the four deliverable files to `../shared/`. Logs and expected answers stay local. A custom pipeline writes `outbound.jsonl` and `quality.jsonl` into a run folder and uses only `kit score` and `kit share`; the format is in the [kit README](../../../../kit/README.md#two-ways-to-take-part). The kit needs Python 3.12 or newer.
