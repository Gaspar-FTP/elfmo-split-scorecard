# PE employee export column mapping

Status: supplied export headers recorded on 2026-12-02. The ordered headers and local conversion have been checked. Field types, business semantics, key constraints and any relationship to billing still require confirmation.

## Mapping and local working copy

The data owner confirmed that PE represents employees. [employees-columns.csv](employees-columns.csv) records the supplied export's 232 columns, in their original order, using the same metadata format as the [billing mapping](billing-columns.md): `position`, `table`, `source_column` and `local_column`. It contains no employee records or source values.

The local CSV is `../local/data/employees/employees_with_headers.csv`, relative to this schema folder. Its adjacent `employees_with_headers.metadata.json` records source/output/schema SHA-256 hashes, dimensions and preservation checks. Both files are ignored by Git.

- Local headers use `pe__<source-column>`, such as `pe__pestamp`, `pe__nome` and `pe__no`. All names are unique.
- Original header names remain unchanged in the mapping. The table prefix keeps employee fields distinct from similarly named fields in FT, FI and CL.
- The output uses semicolons and UTF-8 with BOM, matching the billing working copy.
- All data cells, including spaces, identifiers, decimal strings, dates and literal `NULL` values, are retained without conversion. No record is added, removed or deduplicated.
- The copy was prepared from the supplied headered attachment. The SharePoint source has not been downloaded, compared or changed.

The data owner confirmed that this export is synthetic: it comes from MaisRitmoVertical, a public PHC demonstration database. A prepared CSV is still not a hackathon evaluation dataset. Source records and preservation metadata stay local; the public repository contains the column mapping, instructions and conversion code.

## Reproduce the conversion

From the repository root, using a local headered export:

```powershell
python contributions/ftp-isep/phc/src/prepare_employees_csv.py `
  --input "<path-to-the-headered-employee-export.tsv>" `
  --output contributions/ftp-isep/phc/local/data/employees/employees_with_headers.csv `
  --data-class synthetic
```

Use `--data-class synthetic` only for an export the data owner has confirmed as synthetic; the default is `unknown`.

The default input delimiter is a tab. `--delimiter semicolon` and `--delimiter comma` are available for other headered exports with the exact same ordered schema. The employee entry point reuses the billing converter's validation and preservation logic with the PE mapping.

The converter checks the complete ordered header and every record's width, compares every output data cell to the source and verifies that the input hash is unchanged. Existing output or metadata files are never overwritten; choose a new output filename to prepare another copy. No employee records are printed, and only the standard Python library is required.

## Fields available for subsequent validation

The supplied header includes the following candidates. These names establish availability, not approved interpretations or calculation rules:

| Area | Observed local column names | Remaining validation |
|---|---|---|
| Employee identity | `pe__pestamp`, `pe__no`, `pe__nome` | Confirm identifier scope, uniqueness and the intended row granularity. |
| Employment dates and status | `pe__dataadm`, `pe__dataout`, `pe__status`, `pe__stadesc`, `pe__dtstatus` | Confirm codes, missing-date conventions and whether the export supports historical headcount, rather than only a current snapshot. |
| Organisation and contract | `pe__ccusto`, `pe__estab`, `pe__area`, `pe__contrato`, `pe__tcontr`, `pe__hsemana` | Confirm organisational definitions and units. Do not equate a cost centre with a department without confirmation. |
| Compensation | `pe__basemes`, `pe__ebasemes`, `pe__basedia`, `pe__ebasedia` | Confirm currency and meaning. A base-pay field alone does not establish actual payroll expense or full employer cost. |
| Potential sales relationship | `pe__numven`, `pe__vendnm` | Check whether `numven` maps to the documented FT/FI salesperson identifiers, including scope, cardinality and historical validity. Never join employee and customer records by their `no` fields or names alone. |

Names, contact/address details, tax and social-security identifiers, banking information and individual remuneration are candidates for the local-sensitive classification in a future employee task. Freeze that policy before constructing outbound inputs; table prefixes do not anonymise values.

PE remains a separate task by default. Its salesperson fields provide a concrete relationship to investigate if a commercial question genuinely needs employee information; header availability alone does not validate that join.
