# PHC schema

Document the structure used by FTP before building the evaluation dataset. This folder does not yet contain a confirmed PHC schema.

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

The local CSV inputs have no field-name header. Obtain an ordered field dictionary or the original export query with its column list and aliases. Do not infer field names or semantics solely from column positions or sample values.

Use a field dictionary or a data-free table creation script. Keep source records, server addresses and credentials out of the public schema documentation. Raw source files remain in SharePoint and ignored local storage; their original column names can be documented with English explanations after review.
