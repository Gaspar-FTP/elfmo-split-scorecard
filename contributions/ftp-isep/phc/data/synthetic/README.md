# Synthetic table working folders

The `pe/`, `fi/`, `ft/` and `cl/` folders are empty table placeholders. Their `.gitkeep` files preserve the structure in Git. SharePoint is the designated source-data location.

The dataset access link is recorded in the [PHC use case](../../README.md#data). The public repository contains the access reference, column metadata and preparation code, without source rows. Working copies of the five exports of 2026-12-02 are stored under the ignored `phc/local/data/` folder: billing, employees, orders, receipts and purchases. The SharePoint CSV files have not been changed.

Data files anywhere under `phc/data/` are ignored by Git. Only README files and `.gitkeep` placeholders are included in the public repository. Do not force-add source tables, even when they are synthetic.

Confirm the [schema](../../schema/README.md) before splitting the combined export or generating related tables. Reuse the same synthetic identifiers across related records and document intentionally invalid cases. The data owner confirmed that both exports are synthetic: they come from MaisRitmoVertical, a public PHC demonstration database. See the [data dictionary](../../schema/data-dictionary.md).

The generator is [`src/build_phc_cases.py`](../../src/build_phc_cases.py). A rebuild writes to the ignored `local/dataset/`. The published evaluation dataset, with its planted secrets, candidate lists and expected answers, is in [`data/ftp-isep-phc/`](../../../../../data/ftp-isep-phc/README.md) at the repository root.
