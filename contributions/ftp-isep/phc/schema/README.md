# PHC schema

Document the structure used by FTP before building the evaluation dataset. **Start with the [data dictionary](data-dictionary.md):** the columns used by the billing review task, by position in the headerless SharePoint CSVs, with keys, joins, revenue rules and proposed sensitivity labels. The data is synthetic, from MaisRitmoVertical, a public PHC demonstration database. The dictionary also covers the headerless order (BO + BI), receipt (RE + RL) and purchase (FO + FN + ST) exports by position, until their column lists are available.

The supplied billing export's [ordered column mapping](billing-columns.md) is recorded in [billing-columns.csv](billing-columns.csv). It contains 699 columns across FT, FI and CL, with unique names for the local working copy.

The separate [PE employee mapping](employees-columns.md) records 232 ordered columns in [employees-columns.csv](employees-columns.csv). Both local CSVs use unique table-qualified names and preserve every source data cell.

## Per table: PE, FI, FT and CL

Record:

- The table's purpose and what one row represents.
- Relevant fields, types, required values and the meaning of missing values.
- Primary keys, composite keys and uniqueness rules.
- Foreign keys, relationship cardinality and handling of missing references.
- Fields that represent sensitive information and fields suitable for sharing, with reasons.
- Rules for dates, states, quantities, monetary values and rounding, where applicable.

For each relationship, identify the source and target columns and the join conditions. Confirm FI-to-FT and CL-to-FT explicitly; do not infer keys only from column names. The data owner confirmed that PE represents employees. Document the employee export's field mapping and any relationships separately; a connection to billing has not been established.

The initial billing input is already a combined FT + FI + CL export. Document its row granularity and repeated header or customer values before reconstructing tables or calculating totals.

The original CSV workflow used headerless inputs. The data owner supplied headered FT + FI + CL and PE exports on 2026-12-02; their ordered names are now preserved in separate mappings. Local CSVs with table-qualified headers have been prepared from those attachments. The original SQL statements have not been supplied. The data dictionary records the join the export actually used, the corrected join and the field meanings verified against the values; meanings marked *observed* there still need confirmation by someone who knows PHC.

Use a field dictionary or a data-free table creation script. Keep source records, server addresses and credentials out of the public schema documentation. Raw source files remain in SharePoint and ignored local storage; their original column names can be documented with English explanations after review.
