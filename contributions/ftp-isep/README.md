# FTP + ISEP

Joint FTP + ISEP contribution to the ELFMo Split Scorecard. We develop the work in this repository through VS Code, with one folder per use case. Consortium documentation and proposed evaluation questions are written in English.

## First use case: PHC

The initial use case is in [`phc/`](phc/README.md): answer questions about PHC tables and compare different ways of dividing the work between small and big language models. The available source files are a combined FT + FI + CL export and an employee export. The data owner confirmed that PE represents employees; field mappings and relationships still need validation.

The [reviewed question plan](phc/questions/hackathon-question-plan.md) proposes 25 questions within one commercial billing-review task using CL + FT + FI. PE is reserved for a separate employee task unless a relevant commercial relationship is confirmed. The plan documents the purpose of each family, evidence requirements and how to measure quality and information exposure across splits.

FTP and ISEP work together in the same workspace. Participant responsibilities will be recorded here once agreed.

## Data location

The dataset location is [FTP + ISEP datasets on SharePoint](https://helsinkifi.sharepoint.com/:f:/r/sites/ELFMo/Shared%20Documents/General/Meetings/Plenaries/2026-12%20Helsinki/Datasets/FTP%26ISEP?d=w7fac8469aa724d37bd7df8c3009018a6&csf=1&web=1&e=TEoLEF). This repository is public: it includes the access reference, column metadata and preparation code. Source rows stay out of public Git history; local working data is ignored by Git. See the [PHC use case](phc/README.md#source-data-and-sharepoint) for the source-data scope.

Folder contents and access permissions have not been verified here. Access is managed by SharePoint and may require authorization; publishing the link does not grant access. Separately supplied headered billing and PE exports have been prepared as ignored local CSVs. Their [billing mapping](phc/schema/billing-columns.md), [employee mapping](phc/schema/employees-columns.md) and converters are versioned without source rows. The SharePoint CSV files have not been changed, and no data has been uploaded by the repository tooling. Only synthetic cases may be used in the hackathon evaluation.

## Status

- Workspace structure created; documentation is in English.
- SharePoint dataset link provided and documented; folder contents and access are unverified.
- Billing and PE headers recorded and local CSVs prepared; field semantics, keys and relationships still need confirmation.
- Final questions, synthetic cases and reference answers still need preparation and review.
- Models, execution and measured results are not implemented yet.

Example questions are discussion proposals. There is no validated dataset or submission yet.

## References

- [Partner guide](../../docs/partner-guide.md)
- [File contract v0.4.1](../../docs/file-contract.md)
- [Split Scorecard kit](../../kit/README.md)
- [Dataset preparation tools](../../partner-skills/README.md)
