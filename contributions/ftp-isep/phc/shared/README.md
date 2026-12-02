# FTP + ISEP deliverables

This folder will receive the four files specified by [contract v0.4.1](../../../../docs/file-contract.md), after the cases have been executed and validated:

| File | Contents |
|---|---|
| `taskcard.json` | Task description, fields, steps, rules and evaluation, without case data |
| `results.jsonl` | Metrics per case and split |
| `factcard.json` | Facts about the models and operators used |
| `run.json` | Run identity, coverage, models and metadata |

Proposed partner identifier: `ftp-isep`. The `task_id` will be set once the task scope is agreed.

There are no deliverable files yet. Do not create example metrics that could be mistaken for measured results. Source CSV files and dataset access links do not belong in these four contract files. The SharePoint dataset reference is documented separately in the [PHC use case](../README.md).

Before sharing, apply the contract's "Before you share anything" checks: synthetic data classification, no planted secrets or correct attacker target values in shared files, allowed fields and consistent counts. The dataset checker does not replace validation of the four deliverables: `python -m kit share` runs the pre-share check and writes them (see the [kit README](../../../../kit/README.md)).
