# Synthetic table working folders

The `pe/`, `fi/`, `ft/` and `cl/` folders are empty table placeholders. Their `.gitkeep` files preserve the structure in Git. SharePoint is the designated source-data location.

The dataset access link is recorded in the [PHC use case](../../README.md#source-data-and-sharepoint). The public repository contains the access reference, column metadata and preparation code, without source rows. Billing and PE working copies prepared from separately supplied headered exports are stored under the ignored `phc/local/data/billing/` and `phc/local/data/employees/` folders. The SharePoint CSV files have not been changed.

Data files anywhere under `phc/data/` are ignored by Git. Only README files and `.gitkeep` placeholders are included in the public repository. Do not force-add source tables, even when they are synthetic.

Confirm the [schema](../../schema/README.md) before splitting the combined export or generating related tables. Reuse the same synthetic identifiers across related records and document intentionally invalid cases. The data owner confirmed that both exports are synthetic: they come from MaisRitmoVertical, a public PHC demonstration database. See the [data dictionary](../../schema/data-dictionary.md).

When a generator exists, keep its code in `src/` and record its version, random seed and row counts. The contract dataset, planted secrets, candidate lists and expected answers belong in `local/dataset/` and remain outside public Git history.
