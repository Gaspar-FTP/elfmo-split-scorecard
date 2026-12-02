# Billing export column mapping

Status: supplied export headers recorded on 2026-12-02. Column order and conversion have been checked against the supplied tab-separated export. Database types, business semantics and the original SQL join conditions still need confirmation.

## Files and scope

The versioned [billing-columns.csv](billing-columns.csv) contains **column metadata only**, with no customer records or document values:

| Field | Meaning |
|---|---|
| `position` | One-based position in the supplied export. |
| `table` | FT, FI or CL block in the supplied FT + FI + CL export order. |
| `source_column` | Original column name, preserved exactly. |
| `local_column` | Unique name used in the prepared local CSV. |

The table blocks follow the supplied export order and their starting markers:

| Block | Positions, inclusive | Columns | Starting marker |
|---|---|---|---|
| FT | 1-241 | 241 | `ftstamp` |
| FI | 242-462 | 221 | `fistamp` |
| CL | 463-699 | 237 | `clstamp` |

This establishes an ordered mapping for this export, not a complete PHC database schema. The original SQL statement, types, key constraints and join conditions have not been supplied here. PE employee headers were supplied separately and are documented in the [employee mapping](employees-columns.md).

## Prepared local CSV

The local working copy is `../local/data/billing/billing_with_headers.csv`, relative to this schema folder. It is generated from the supplied headered export, not by modifying or downloading the SharePoint CSV.

- Delimiter: semicolon (`;`).
- Encoding: UTF-8 with BOM, for local spreadsheet compatibility.
- Header names: `<lowercase-table>__<source-column>`; for example, `ft__nome`, `fi__ftstamp` and `cl__nome`.
- Every source cell is retained as text, in the original row and column order. No trimming, numeric/date conversion, null replacement or deduplication is performed. A literal `NULL` remains a literal `NULL`.
- No index column or extra data record is added.

The source header contains 95 repeated name occurrences across tables. Table prefixes make all 699 local names unique, preventing a dictionary-based CSV reader from silently losing values with names such as `nome`, `morada`, `fno` or `ftstamp`. The original names and their positions remain available in the versioned mapping.

The adjacent local `billing_with_headers.metadata.json` records source/output/schema SHA-256 hashes, row and column counts and the result of a cell-by-cell preservation check. These local files are ignored by Git. The data owner confirmed that this export is synthetic: it comes from MaisRitmoVertical, a public PHC demonstration database. A prepared copy is still not a hackathon evaluation dataset; cases are built from it separately. The [data dictionary](data-dictionary.md) documents the columns used by the billing review task.

## Reproduce the conversion

Save a headered export locally, then run from the repository root:

```powershell
python contributions/ftp-isep/phc/src/prepare_billing_csv.py `
  --input "<path-to-the-headered-export.tsv>" `
  --output contributions/ftp-isep/phc/local/data/billing/billing_with_headers.csv `
  --data-class synthetic
```

`--data-class` is recorded in the metadata file. It defaults to `unknown`; pass `synthetic` only for an export the data owner has confirmed as synthetic, because a real PHC export has the same columns.

The order, receipt and purchase exports have no header row. Convert them with their own mapping, and let the converter write the header:

```powershell
python contributions/ftp-isep/phc/src/prepare_billing_csv.py `
  --input contributions/ftp-isep/phc/local/data/orders/Tabela_BO+BI_MaisRitmo.csv `
  --output contributions/ftp-isep/phc/local/data/orders/orders_with_headers.csv `
  --schema contributions/ftp-isep/phc/schema/orders-columns.csv `
  --delimiter semicolon --headerless --data-class synthetic
```

Use `receipts-columns.csv` and `purchases-columns.csv` the same way. These mappings carry a fifth column, `data_type`, the SQL type of each column.

The default input delimiter is a tab, matching the supplied pasted export. For another headered source, use `--delimiter semicolon` or `--delimiter comma` as appropriate. The full ordered header must still match the mapping exactly. The script refuses to overwrite an existing output or metadata file; choose a new output filename to prepare another copy.

The converter checks every record's width before writing and compares all output data cells to the source before reporting success. It also checks that the source hash is unchanged. No source rows are printed. Only the standard Python library is needed.

Do not apply these names blindly to a different or headerless export. Verify that export's complete column order and width first; the SharePoint version has not been compared or changed as part of this preparation.

## Consequences for the question plan

The [question plan](../questions/hackathon-question-plan.md) can now refer to concrete, unambiguous source names. Examples present in the supplied header include:

- Documents: `ft__ftstamp`, `ft__fdata`, `ft__ftano`, `ft__ndoc`, `ft__nmdoc`, `ft__anulado`, `ft__etotal`, `ft__ettiliq` and `ft__ettiva`.
- Lines: `fi__fistamp`, `fi__ftstamp`, `fi__ref`, `fi__design`, `fi__qtt`, `fi__unidade`, `fi__etiliquido`, `fi__epv`, `fi__familia` and `fi__desconto`.
- Customers: `cl__clstamp`, `cl__no`, `cl__estab`, `cl__nome` and `cl__zona`.

These are observed column names, not approved calculation formulas or sensitivity labels. Confirm the meaning of monetary fields, document types, dates, discounts and cancellation flags before implementing reference answers. In particular, do not assume that `ettiliq`, line net amounts and the final total reconcile without accounting for the applicable adjustments.

The header already includes `fi__familia`; check whether it supports the required grouping before requesting ST. It also includes fields named `cl__esaldo`, `cl__vencimento`, `ft__cobrado` and `ft__pagamento`. Their names alone do not establish an invoice-level open balance or its history. Q25 must continue to use a deliberately bounded fixture without sufficient debt evidence; a production debt question requires verified balance, settlement and due-date semantics.

Likewise, `ft__vendedor`, `ft__vendnm`, `fi__fivendedor` and `fi__fivendnm` do not by themselves establish a relationship to PE. Confirm the relevant identifiers before using employee data in the commercial task.
