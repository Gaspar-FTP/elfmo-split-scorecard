# Synthetic table working folders

The `pe/`, `fi/`, `ft/` and `cl/` folders are empty table placeholders. Their `.gitkeep` files preserve the structure in Git. SharePoint is the designated source-data location.

The dataset access link is recorded in the [PHC use case](../../README.md#source-data-and-sharepoint). Only the reference is committed; the source CSVs and their contents stay outside this repository. No source CSV copies are currently stored in this workspace.

Data files anywhere under `phc/data/` are ignored by Git. Only README files and `.gitkeep` placeholders are included in the public repository. Do not force-add source tables, even when they are synthetic.

Confirm the [schema](../../schema/README.md) before splitting the combined export or generating related tables. Reuse the same synthetic identifiers across related records and document intentionally invalid cases. Source contents have not yet been reviewed or validated as synthetic.

When a generator exists, keep its code in `src/` and record its version, random seed and row counts. The contract dataset, planted secrets, candidate lists and expected answers belong in `local/dataset/` and remain outside public Git history.
