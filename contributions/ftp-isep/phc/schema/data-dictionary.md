# PHC data dictionary: billing review use case

Status: draft, 2026-12-02. Written from a profile of the local exports; every count on this page refers to those exports. The same day, exports of orders, receipts and purchases were added. Field meanings marked *observed* were inferred from the values and should be confirmed by someone who knows PHC.

## Provenance

The data is **synthetic**. It was exported from MaisRitmoVertical, a public PHC demonstration database that is built to look like a real company. The data owner confirmed this on 2026-12-02. The demo company sells and rents musical instruments, with a shop in Lisbon and a shop in Porto, and also runs a restaurant ("Mais Sabores"). The item families reflect both businesses.

## How to use this page

- **Positions (Pos.) are one-based and refer to the exports of 2026-12-02** listed in [The exports at a glance](#the-exports-at-a-glance). The full ordered column lists of the billing and employee exports are in [billing-columns.csv](billing-columns.csv) (699 columns) and [employees-columns.csv](employees-columns.csv) (232 columns). The order, receipt and purchase exports have no header row, so their columns are identified by position only; see [Orders, receipts and purchases](#orders-receipts-and-purchases).
- **The FT + FI + CL and employee CSVs on SharePoint are an earlier snapshot of the same demo database, and the positions on this page do not apply to them.**
  - They hold other documents: 321 documents dated 2024–2025, none in common with the export used here.
  - They have 697 billing columns instead of 699, because FT has two fewer, and 32 employees instead of 24.
  - Use the 2026-12-02 exports instead, which link to each other.
- **The local CSVs use `<table>__<column>` names**, for example `ft__fdata`, produced by the converters described in [billing-columns.md](billing-columns.md).
- **This page covers only the columns that matter for the billing review task.** In the billing export, 366 of the 699 columns are empty or zero and 94 hold a single value.
- **The "Label" column is a proposal for the task card.** It is not agreed yet; see [Proposed labels](#proposed-labels-for-the-task-card).

## The exports at a glance

| Export | One row is | Rows | Columns | Content |
|---|---|---|---|---|
| Billing (FT + FI + CL), with header | one document line (FI) with its header (FT) and customer (CL) | 1,665; 1,654 after removing the join duplicates (see [Keys and joins](#keys-and-joins)) | 699: FT 1–241, FI 242–462, CL 463–699 | 521 documents, 23 customer numbers (24 CL records), 140 item codes; dated 2019-01-02 to 2020-09-28 |
| Employees (PE), with header | one employee | 24 | 232 | hire dates mostly in 2019 |
| Orders (BO + BI), `Tabela_BO+BI_MaisRitmo.csv`, no header | one BI line with its BO header | 726 | 427: BO 1–217, BI 218–427 | 250 documents: customer and online orders, supplier orders, warehouse transfers, transport notes, proposals. 199 are dated 2019–2020; 51 are dated 2021–2026 |
| Receipts (RE + RL), `Tabela_RE+RL_MaisRitmo.csv`, no header | one RL line with its RE header | 91 | 314: RE 1–210, RL 211–314 | 72 receipts (59 in 2019, 12 in 2020, 1 in 2025) settling 91 document lines |
| Purchases and items (FO + FN + ST), `Tabela_FN+FO+ST_MaisRitmo.csv`, no header | one FN line with its FO header and its ST item | 606 | 589: FO 1–230, FN 231–371, ST 372–589 | 81 supplier documents from 17 suppliers, 2019–2021; 129 items |

The order, receipt and purchase exports are semicolon-separated UTF-8 with a byte-order mark, like the billing export, and hold the same kind of synthetic data.

## Keys and joins

| From | To | Join | Notes |
|---|---|---|---|
| FI | FT | `fi.ftstamp = ft.ftstamp` | Holds on every row. |
| FT | CL | `ft.no = cl.no AND ft.estab = cl.estab` | **The supplied export joined on `no` only.** Customer 22 has two establishments (0 and 1), so 11 of its lines appear twice. In the local CSV, keep only rows where `ft__estab = cl__estab`. |
| FT | FT (origin) | `ft.nmdocft`, `ft.fnoft` | 47 documents name the document they come from. |
| FI | FI (origin) | `fi.ofistamp = fi.fistamp` | 164 lines point to an origin line, and all resolve inside the export. 97 credit- and debit-note lines point to the line they correct. 59 invoice lines point to the delivery note, quote or table check they were made from. |
| FI | BI (orders) | `fi.bistamp` = BI pos 218 | 372 of the 374 linked invoice lines resolve. BI pos 238–240 hold the date, series name and series number of the invoice each order line went into. |
| BI | BO | BI pos 419 = BO pos 1 | Every line. BO pos 38 is the customer number. |
| RL | FT | RL pos 221 = `ft.ftstamp` | 87 of 91 receipt lines; the other 4 settle documents outside the billing export. |
| RL | RE | RL pos 220 = RE pos 1 | Every line. RE pos 9 is the customer number. |
| FN | FO | FN pos 352 = FO pos 1 | Every line. FO pos 12 is the supplier number. |
| FN, FI | ST | FN pos 232 = ST pos 373 = `fi.ref` | Every FN line. ST holds only items that were purchased: 114 of the 140 item codes sold. |
| FN | BI | FN pos 270 = BI pos 218 | 4 purchase lines come from supplier orders. |
| FT, FI | PE | `ft.vendedor = pe.numven`, `fi.fivendedor = pe.numven` | Matches salespeople 1 and 2. Salesperson 3 has no PE match, and 0 means no salesperson. **Join on the number, never on the name**: the same person is "Sara Ramos" in one table and "Sara" in another. |
| PE | PE | `pe.pesupstampfe = pe.pestamp` | Supervisor. 17 of 17 resolve. |

- **Document identity.** The primary key is `ft.ftstamp`. The human-readable key is (`ndoc`, `fno`, `ftano`). Numbering restarts each year in each series, so (`ndoc`, `fno`) repeats 89 times across 2019 and 2020, while (`ndoc`, `fno`, `ftano`) never does.
- **Header values repeat on every line.** Count documents by `ftstamp`, and never add up an FT amount over the FI rows of the same document.

## Revenue rules (verified on this export)

1. **Use the euro fields, which start with `e`** (`ettiliq`, `etiliquido`, `epv` and so on). The same names without `e` (`ttiliq`, `total`, `tiliquido`, `pv`) are legacy escudo values, exactly 200.482 times the euro value.
2. **Line value:** `fi.etiliquido = ± epv × qtt × (1 − desconto / 100)`. This holds on all 1,654 lines. It is negative on credit notes, where quantities stay positive.
3. **VAT-inclusive lines.** When `fi.ivaincl = 1` (563 lines, mostly shop and restaurant sales), `etiliquido` includes VAT. In that case the net line value is `etiliquido / (1 + iva / 100)`.
4. **Header totals.** The net line values of a document add up to `ft.ettiliq` for all 521 documents (within 0.05). `ft.etotal = ft.ettiliq + ft.ettiva` holds for 520 of 521.
5. **Credit notes** (`tipodoc = 3`) are negative in both the header and the lines, so signed sums need no extra sign handling.
6. **What counts as billed revenue:**
   - include `tipodoc` 1 (invoices), 2 (debit notes) and 3 (credit notes);
   - exclude `tipodoc` 4 (delivery and transport notes) and 5 (quotes, pro forma invoices, restaurant table checks and return notes);
   - exclude `anulado = 1` (5 documents).
7. **Trim text before grouping.** PHC pads fixed-width text fields, so the export holds both `'Centro'` and `'Centro'` followed by spaces. Item families also differ in case (`IDIOFONES` and `Idiofones`).

```sql
-- Net billed revenue per line, written against PHC tables
SELECT ft.ftstamp, ft.fdata, ft.no, ft.estab, fi.ref, fi.familia,
       CASE WHEN fi.ivaincl = 1 THEN fi.etiliquido / (1 + fi.iva / 100)
            ELSE fi.etiliquido END AS net_eur
FROM ft
JOIN fi ON fi.ftstamp = ft.ftstamp
JOIN cl ON cl.no = ft.no AND cl.estab = ft.estab
WHERE ft.tipodoc IN (1, 2, 3) AND ft.anulado = 0;
```

## Document series

`ndoc` identifies the series and `nmdoc` names it. `tipodoc` is the document class. The class mapping is *observed* from the series names. Some series are tied to a shop or point of sale through `ft.site`.

| ndoc | nmdoc | English | tipodoc | Docs | Shop (`ft.site`) |
|---|---|---|---|---|---|
| 37 | Fatura_MR | Invoice, batch series | 1 | 173 | |
| 1 | Fatura | Invoice | 1 | 47 | |
| 23 | Fatura Pos Lisboa | Invoice, Lisbon point of sale | 1 | 33 | LOJA 2 (LISBOA) |
| 28 | Fatura Serviços | Invoice, services | 1 | 31 | |
| 8 | Fatura Simplificada | Simplified invoice | 1 | 30 | |
| 3 | Fatura Recibo | Invoice-receipt | 1 | 29 | |
| 24 | Fatura Pos Porto | Invoice, Porto point of sale | 1 | 29 | LOJA 1 (PORTO) |
| 18 | Fatura MS01 | Invoice, restaurant till 1 | 1 | 18 | MAIS SABORES |
| 11 | N/C Adiantamento | Credit note, advance payment | 3 | 16 | |
| 19 | Fatura MS02 | Invoice, restaurant till 2 | 1 | 15 | MAIS SABORES |
| 12 | Consulta de Mesa | Restaurant table check | 5 | 14 | MAIS SABORES |
| 9 | Orçamento | Quote | 5 | 13 | |
| 26 | Nota Crédito POS | Credit note, point of sale | 3 | 10 | all three |
| 2 | Guia de Remessa | Delivery note | 4 | 9 | |
| 22 | Fatura Vila de rei | Invoice, Vila de Rei | 1 | 9 | |
| 4 | Nota Crédito 78º,nº2 | Credit note (VAT Code art. 78(2)) | 3 | 9 | |
| 13 | Nota Crédito 78º,nº3 | Credit note (VAT Code art. 78(3)) | 3 | 7 | |
| 25 | Fatura Equipamento | Invoice, equipment | 1 | 5 | |
| 30 | Fatura Ecovalor | Invoice, eco-fee | 1 | 3 | |
| 10 | Nota Débito 78º, nº3 | Debit note (VAT Code art. 78(3)) | 2 | 3 | |
| 20 | Fatura R&S01 | Invoice, Ritmos & Sabores till 1 | 1 | 3 | RITMOS&SABORES |
| 35 | Fatura eSPap | Invoice to public administration (eSPap) | 1 | 2 | |
| 15 | Nota Débito 78º, nº4 | Debit note (VAT Code art. 78(4)) | 2 | 2 | |
| 32 | Nota de Devolução | Return note | 5 | 2 | |
| 34 | Fatura Eletrónica | Electronic invoice | 1 | 1 | |
| 36 | Fatura Europeia | European invoice | 1 | 1 | |
| 31 | Fatura Manual | Manual invoice | 1 | 1 | |
| 21 | Fatura R&S02 | Invoice, Ritmos & Sabores till 2 | 1 | 1 | |
| 29 | Fatura Instalações | Invoice, installations | 1 | 1 | |
| 7 | Fatura Proforma | Pro forma invoice | 5 | 1 | |
| 33 | Guia de Transporte | Transport note | 4 | 1 | |
| 27 | Fatura UE | Invoice, EU customer | 1 | 1 | |
| 17 | Fatura RIC | Invoice, RIC series | 1 | 1 | |

Series names that name a place (Lisboa, Porto, Vila de rei) or a kind of customer (eSPap, UE) give away where the sale happened or who bought. They are indirect hints.

## Column dictionary

Label key:
- **direct:** identifies a person or company by itself.
- **hint:** an indirect clue to location or identity.
- **key:** a technical identifier, kept local or replaced by a token.
- **harmless:** analytic content.
- **unused:** not needed for this task.

### FT: document header

| Pos. | Column | Meaning | In this export | Label |
|---|---|---|---|---|
| 1 | `ftstamp` | Document primary key | 521 unique | key |
| 32 | `ndoc` | Series number | 33 series, see above | harmless |
| 3 | `nmdoc` | Series name | some names reveal the shop or region | hint |
| 4 | `fno` | Document number within series and year | restarts every year | key |
| 19 | `ftano` | Document year | 2019, 2020 | harmless |
| 18 | `fdata` | Document date | 2019-01-02 to 2020-09-28 | harmless |
| 22 | `pdata` | Due date | equals `fdata` + `cl.vencimento` in 218 documents; in 170 more it equals `fdata` although the customer has a 15- or 30-day term | harmless |
| 58 | `tipodoc` | Document class: 1 invoice, 2 debit note, 3 credit note, 4 delivery/transport note, 5 non-fiscal (*observed*) | 434 / 5 / 42 / 10 / 30 | harmless |
| 213 | `anulado` | Cancelled flag | 5 cancelled | harmless |
| 5 | `no` | Customer number | 23 customers; no. 2 is the generic walk-in customer | key |
| 41 | `estab` | Customer establishment (branch) | 0, except two documents | key |
| 6 | `nome` | Customer name at document time | same as `cl.nome` in every document | direct |
| 10 | `ncont` | Customer tax id (NIF) | `000000000` for the generic customer; check digits are not valid | direct |
| 7 | `morada` | Customer street address at document time | differs from `cl.morada` in 10 documents | direct |
| 8 | `local` | Customer locality | 22 localities | hint |
| 9 | `codpost` | Postcode, sometimes with the town | | direct |
| 14 | `telefone` | Customer phone | | direct |
| 2 | `pais` | Customer origin: 1 domestic, 2 abroad (*observed*) | 486 / 35 | hint |
| 15 | `zona` | Sales region | Centro, Norte, Sul, Espanha, Indefinida (padded) | hint |
| 52 | `tipo` | Customer type | Cliente Final (end customer), Revendedor (reseller), Funcionário (employee) | harmless |
| 46 | `segmento` | Customer segment | Alto, Médio, Baixo (high, medium, low) | harmless |
| 16 | `vendedor` | Salesperson number; 0 = none | 1, 2, 3; differs from `cl.vendedor` in 46 documents | key |
| 17 | `vendnm` | Salesperson name | | direct |
| 36 | `ccusto` | Cost centre | COM, ADM, DIR (commercial, administration, management) | harmless |
| 34 | `moeda` | Currency | EURO; empty on all 173 `Fatura_MR` documents | harmless |
| 93 | `ettiliq` | Net total excluding VAT, EUR, signed | | harmless |
| 95 | `ettiva` | VAT total, EUR | | harmless |
| 96 | `etotal` | Gross total, EUR | `ettiliq + ettiva` | harmless |
| 94 | `edescc` | Header discount, EUR | 3 documents | harmless |
| 87–92, 97–98 | `eivain1`–`4`, `eivav1`–`4` | VAT base and VAT amount per rate slot | | harmless |
| 27–29, 43 | `ivatx1`–`4` | Rate of each VAT slot | 6 %, 23 %, 13 %, 0 % | harmless |
| 106 | `ecusto` | Document cost, EUR (for margin) | | harmless |
| 171 | `tpdesc` | Payment terms | e.g. "2% a pronto para clientes" (2 % prompt-payment discount) | harmless |
| 39–40 | `fnoft`, `nmdocft` | Number and series of the origin document | 47 documents | key |
| 206 | `site` | Shop or restaurant of a point-of-sale document | LOJA 1 (PORTO), LOJA 2 (LISBOA), MAIS SABORES, RITMOS&SABORES | hint |
| 207 | `pnome` | Point-of-sale terminal | e.g. "Lisboa 01", "Porto 02" | hint |
| 210 | `cxusername` | Cashier | a person's name | direct |
| 25 | `descar` | Unloading place | free text; sometimes a company name | hint |
| 55 | `cobrado` | Paid flag | always 0: no payment status in this export | unused |
| 118, 158, 160 | `total`, `ttiliq`, `ttiva` | Legacy escudo values (× 200.482) | | unused |
| 235–240 | `ousrinis` … `usrhora` | Audit: created and changed by and when | 1 to 6 years before `fdata`; the demo database was re-dated | unused |

### FI: document lines

| Pos. | Column | Meaning | In this export | Label |
|---|---|---|---|---|
| 242 | `fistamp` | Line primary key | 1,654 unique after removing the duplicates | key |
| 291 | `ftstamp` | Document the line belongs to | | key |
| 274 | `lordem` | Line order within the document | 10000, 20000, … | harmless |
| 245 | `ref` | Item code | 140 codes; 235 lines without a code, 68 of them with a value | harmless |
| 246 | `design` | Item description | free text, 266 distinct | harmless; check for hints |
| 301 | `familia` | Item family | 38 families; case varies | harmless |
| 285–290 | `usr1`–`usr6` | Company-defined item classifications (brand-like label, category, subcategory, menu group) | | harmless |
| 247 | `qtt` | Quantity | 0 on text lines; positive on credit notes | harmless |
| 250 | `unidade` | Unit of measure | empty on 1,645 lines | unused |
| 315 | `epv` | Unit price, EUR; includes VAT when `ivaincl = 1` | | harmless |
| 249 | `etiliquido` | Line value, EUR; see the revenue rules | negative on credit notes | harmless |
| 252 | `iva` | VAT rate, % | 23, 13, 0, 6 | harmless |
| 255 | `tabiva` | VAT code: 1 = 6 %, 2 = 23 %, 3 = 13 %, 4 = 0 % | | harmless |
| 253 | `ivaincl` | Price includes VAT | 563 lines | harmless |
| 346 | `desconto` | Line discount, % | 3 lines | harmless |
| 324, 396 | `ecusto`, `epcp` | Unit cost and weighted average cost, EUR | | harmless |
| 257 | `armazem` | Warehouse: 1 central, 20 Porto shop, 30 Lisbon shop, 61 restaurant (*observed*) | | hint |
| 344–345 | `fivendedor`, `fivendnm` | Salesperson of the line | | key / direct |
| 300 | `tipodoc` | Copy of the header class | 0 on 16 advance-payment credit lines | harmless |
| 311 | `ofistamp` | Origin line: the line corrected, or the delivery note, quote or table check invoiced | 164 lines | key |
| 304 | `bistamp` | Origin order line (BI pos 218 in the orders export) | 662 lines | key |
| 421–427 | `morada`, `local`, `codpost`, `cladrszona`, `telefone`, `contacto`, `email` | Delivery address and contact for the line | 635 lines | direct |
| 248, 313 | `tiliquido`, `pv` | Legacy escudo values | | unused |

### CL: customers

| Pos. | Column | Meaning | In this export | Label |
|---|---|---|---|---|
| 463 | `clstamp` | Customer record primary key | 24 records | key |
| 465–466 | `no`, `estab` | Customer number and establishment; the join key | customer 22 has two establishments | key |
| 464 | `nome` | Name | 23 distinct, including "Cliente Genérico" (generic customer) | direct |
| 468 | `ncont` | Tax id (NIF) | | direct |
| 489–491 | `morada`, `local`, `codpost` | Address, locality, postcode | | direct (`local`: hint) |
| 501 | `pais` | 1 domestic, 2 abroad (*observed*) | 20 / 4 | hint |
| 492 | `zona` | Sales region | | hint |
| 493 | `tipo` | Customer type | | harmless |
| 535 | `segmento` | Segment | 8 customers in each | harmless |
| 495, 467 | `vendedor`, `vendnm` | Assigned salesperson | | key / direct |
| 474, 536, 475, 557 | `telefone`, `email`, `contacto`, `url` | Contact details, contact person, website | | direct |
| 512 | `nib` | Bank account (NIB) | 17 filled | direct |
| 508 | `conta` | Accounting account; contains the customer number | | key |
| 471 | `esaldo` | Current balance, EUR: one snapshot, no history | | harmless; not evidence of overdue debt |
| 496 | `vencimento` | Payment term, days | 30, 15, 0 | harmless |
| 498 | `eplafond` | Credit limit, EUR | 2 customers | harmless |
| 502 | `particular` | Private individual | 2 customers | harmless |
| 559 | `tpdesc` | Payment conditions | | harmless |
| 499 | `obs` | Notes | free text, 2 filled | hint |

### PE: employees (separate task)

PE belongs in a separate employee task. The only link to billing is the salesperson number. Its personal fields would be sensitive in a real scenario, so plan on keeping them local.

| Pos. | Column | Meaning | In this export |
|---|---|---|---|
| 1 | `pestamp` | Employee primary key | 24 |
| 3, 2 | `no`, `nome` | Employee number and name | |
| 191–192 | `numven`, `vendnm` | Salesperson number and name; joins `ft.vendedor` | 2 employees |
| 10, 8 | `dataadm`, `dataout` | Hire and exit dates; 1900-01-01 means none | no exits |
| 19–20 | `status`, `stadesc` | Status | Ativo/Activo (active, both spellings), Baixa (sick leave), Licença de Maternidade (maternity leave) |
| 43, 146 | `ccusto`, `estab` | Department (cost centre) and establishment | |
| 219–220 | `pesupstampfe`, `supnomefe` | Supervisor | 17 filled |
| 124, 39 | `ebasemes`, `hsemana` | Monthly base pay (EUR) and weekly hours | 40 hours for everyone |
| 172 | `tcontr` | Contract type | |
| 14, 15, 91 | `ncont`, `nbenef`, `nib` | Tax id, social security number, bank account | |
| 12–13, 16, 36 | `morada`, `codpost`, `nasc`, `sexo` | Address, postcode, birth date, sex | |

## Orders, receipts and purchases

These three exports have no header row. The tables below give the key columns by position, with meanings *observed* from the values and checked against the billing export where a link exists. Column names will be added once the ordered column list of each table is available. It can be listed in SQL Server with:

```sql
SELECT TABLE_NAME, ORDINAL_POSITION, COLUMN_NAME, DATA_TYPE
FROM INFORMATION_SCHEMA.COLUMNS
WHERE TABLE_NAME IN ('bo', 'bi', 're', 'rl', 'fo', 'fn', 'st')
ORDER BY TABLE_NAME, ORDINAL_POSITION;
```

### BO + BI: orders and other internal documents

| BO document type (pos 2) | Documents |
|---|---|
| Encomenda de Cliente (customer order) | 123 |
| Encomenda Via Net (online order) | 43 |
| Encomenda a Fornecedor (supplier order) | 29 |
| Trf entre armazéns (warehouse transfer) | 16 |
| Guia de Transporte (transport note) | 14 |
| Proposta Cliente, Proposta (proposals) | 9 |
| Ordem de Produção (production order) | 5 |
| Perspetiva de Negócio, Folha de obra, Aluguer Equipamento, Stock inicial, unnamed | 11 |

| Pos. | Table | Observed meaning | Evidence | Label |
|---|---|---|---|---|
| 1 | BO | Document key | equals BI pos 419 on every line | key |
| 2, 54 | BO | Document type name and number | e.g. 1 customer order, 2 supplier order, 10 online order | harmless |
| 3, 40 | BO | Document number and year | | key |
| 4 | BO | Document date | 2019–2026 | harmless |
| 5 | BO | Customer or supplier name | | direct |
| 6, 7 | BO | Document total, escudos and euros | pos 7 = pos 6 / 200.482 | harmless |
| 32, 33 | BO | Salesperson number and name | 13 lines | key / direct |
| 38 | BO | Customer number | matches the customer named in pos 5 on 587 of 604 lines | key |
| 43 | BO | Closed flag | 1 on 180 lines | harmless |
| 52 | BO | Region | | hint |
| 56–58 | BO | Address, locality, postcode | | direct / hint |
| 218 | BI | Line key | equals `fi.bistamp` on 372 invoice lines | key |
| 221, 222 | BI | Item code and description | | harmless |
| 223 | BI | Ordered quantity | equals the invoiced `fi.qtt` on 355 of 372 invoiced lines | harmless |
| 224 | BI | A second quantity, possibly delivered so far | to confirm | harmless |
| 228, 229 | BI | VAT rate and VAT code | same codes as `fi.tabiva` | harmless |
| 238–240 | BI | Date, series name and series number of the invoice the line went into | match the linked invoice on 365 of 372 | key |
| 413, 414 | BI | Unit price, escudos and euros | | harmless |
| 419 | BI | BO document key | | key |

### RE + RL: receipts

| Pos. | Table | Observed meaning | Evidence | Label |
|---|---|---|---|---|
| 1 | RE | Receipt key | equals RL pos 220 on every line | key |
| 2 | RE | Receipt series | Normal, Normal Série A, Incobráveis (bad debt, 2 receipts) | harmless |
| 3, 14 | RE | Receipt number and year | | key |
| 4 | RE | Receipt date | 2019-01-12 to 2025-02-19 | harmless |
| 5, 9 | RE | Customer name and number | | direct / key |
| 6, 7 | RE | Receipt total, escudos and euros | pos 7 = sum of RL pos 225 for 67 of 72 receipts | harmless |
| 10–13 | RE | Address, locality, postcode, tax id | | direct / hint |
| 19 | RE | Free-text list of the documents settled | e.g. "N/Fatura no. 1." | direct (names document numbers) |
| 27 | RE | Customer bank account (NIB) | | direct |
| 33, 34 | RE | Bank and cheque number | 4 receipts | direct |
| 37 | RE | Region | | hint |
| 211 | RL | Receipt line key | | key |
| 214, 215 | RL | Settled document type and number | invoice, credit note, debit note; number = `ft.fno` on all 87 linked lines | key |
| 218, 219 | RL | Settled document date and due date | = `ft.fdata` and `ft.pdata` on all 87 linked lines | harmless |
| 220 | RL | RE receipt key | | key |
| 221 | RL | Settled document key = `ft.ftstamp` | 87 of 91 lines | key |
| 225 | RL | Amount settled by this receipt line, EUR | equals the document total on 76 lines; less on partial settlements | harmless |
| 258 | RL | Gross total of the settled document, EUR | = `ft.etotal` on all 87 linked lines | harmless |

### FO + FN + ST: purchases and items

The file name lists FN first, but the columns run FO, FN, ST.

| Pos. | Table | Observed meaning | Evidence | Label |
|---|---|---|---|---|
| 1 | FO | Supplier document key | equals FN pos 352 on every line | key |
| 2 | FO | Document type | V/Fatura (supplier invoice), V/Nt. Crédito (supplier credit note, 12 lines), V/Fatura Recibo | harmless |
| 3 | FO | The supplier's document number | | key |
| 4, 12 | FO | Supplier name and number | 17 suppliers | direct / key |
| 5, 6 | FO | Gross total, escudos and euros | | harmless |
| 7, 10 | FO | Document date and year | 2019–2021 | harmless |
| 8 | FO | Purchase type | Material, Serviços | harmless |
| 14 | FO | Cost centre | COM, ADM, PROD | harmless |
| 18 | FO | Due date | | harmless |
| 21 | FO | Region | | hint |
| 39, 40 | FO | Net total and VAT, EUR | pos 39 = sum of FN pos 258 for 76 of 81 documents | harmless |
| 231 | FN | Line key | | key |
| 232, 233 | FN | Item code and description | pos 232 = ST pos 373 on every line | harmless |
| 238 | FN | Quantity | | harmless |
| 240 | FN | VAT rate | | harmless |
| 248 | FN | Warehouse | same codes as `fi.armazem` | hint |
| 258 | FN | Line net value, EUR | = pos 260 × pos 238 on 563 lines | sensitive (purchase price) |
| 260 | FN | Unit purchase price, EUR | | sensitive (purchase price) |
| 270 | FN | Origin supplier-order line (BI pos 218) | 4 lines | key |
| 274, 275 | FN | Item classifications, as `fi.usr1` and `fi.usr2` | | harmless |
| 352 | FN | FO document key | | key |
| 372 | ST | Item key | | key |
| 373–375 | ST | Item code, description, family | | harmless |
| 376 | ST | Stock quantity, one snapshot | | harmless |
| 377, 378 | ST | Sale price, euros and escudos | | harmless |
| 380 | ST | Usual supplier name | 15 suppliers | direct |
| 390, 399 | ST | Two stock thresholds, possibly reorder point and minimum | to confirm | harmless |

### Rules for the new tables (verified on these exports)

- **Settled and open amounts.** An invoice's settled amount at a date is the sum of RL pos 225 over the receipts up to that date. Its open amount is `ft.etotal` minus that sum. Its due date is RL pos 219, the same as `ft.pdata`.
- **Bad debt.** The receipt series "Incobráveis" (2 receipts in 2020) settles documents as bad debt, not as payment.
- **Purchase totals.** A supplier document's net total (FO pos 39) is the sum of its FN line values (pos 258). The line value is the unit price times the quantity, except on 43 lines not yet explained.
- **What was invoiced from an order.** An order line was invoiced when an FI line points to it through `fi.bistamp`. BI pos 238–240 say in which invoice.

## Proposed labels for the task card

A proposal for the `fields` of `taskcard.json`. The contract labels each field `sensitive` or `harmless`.

- **Sensitive, direct:**
  - customer name, tax id, street address, postcode, phone, email, contact person, website and bank account (FT, CL, BO, RE and the FI delivery fields);
  - salesperson and cashier names, and salespeople's base pay;
  - supplier names;
  - cheque numbers, and the free-text list of settled documents on a receipt.
  - These become the planted direct secrets.
- **Sensitive, business values:** purchase prices and purchase line values (FN), and single-document amounts where a question needs only totals. They can be planted as numeric secrets.
- **Sensitive, hint:**
  - locality and region;
  - shop, terminal and warehouse;
  - series names that name a place or a kind of customer;
  - free-text unloading places and notes.
  - These become the planted indirect secrets, and they are what masking usually misses.
- **Keys:** document, line and customer stamps, customer and document numbers, and accounting accounts. They stay local, or go to the cloud only as replacement tokens.
- **Harmless:** dates, document classes, amounts, VAT, quantities, items, families, customer type and segment. Exact amounts and dates, or very small groups, can still point to one customer, so agree on how much detail may leave before the run.

## Data-quality notes

- **Duplicated lines from the export join** (11 lines, customer 22). See [Keys and joins](#keys-and-joins).
- **Batch series `Fatura_MR`.** All 173 documents carry the same date, 2020-06-07, have no currency and were created by the demo user `Demonet`. The orders export shows what they are: 289 customer-order lines were invoiced in this series (BI pos 239), so the batch invoiced open orders at once. April and May 2020 have only 5 and 4 documents. Treat June 2020 as a batch, not as a sales peak, in any trend question.
- **Orders after the billing period.** 51 order documents are dated 2021–2026, after the last invoice in the billing export. Treat them as open orders, or leave them out by date. Online orders (Encomenda Via Net) were never invoiced, and only 5 of their 87 lines are dated 2020. Supplier orders and proposals were never invoiced either; 10 supplier-order lines reappear as purchase lines.
- **Few receipts.** 279 of the 353 invoices to named customers have no receipt line. Part of this is expected: invoice-receipts, simplified invoices and point-of-sale sales are paid at issue. The rest cannot be told apart from unpaid invoices without the customer current account (CC). 11 invoices are settled only in part.
- **Receipts outside the billing period.** One receipt is dated 2025, and 4 receipt lines settle documents that are not in the billing export.
- **Items without purchases.** ST rows exist only for items with purchase lines. 26 of the 140 item codes sold have no ST row, so no purchase price.
- **Generic customer.** Customer no. 2, "Cliente Genérico", tax id `000000000`, has 100 documents, mostly at points of sale. Decide whether rankings exclude it.
- **No payment history.** `ft.cobrado` is always 0, and `cl.esaldo` is a current snapshot. Billing alone cannot show unpaid or overdue amounts.
- **Customer fields in FT are a snapshot at document time.** Name, tax id, region and type match CL everywhere. Address, locality and postcode differ in up to 26 documents, and the salesperson in 46. Use FT for document-time attributes.
- **Most tax ids are not valid.** The check digit fails for 17 of 22 customer NIFs and 22 of 24 employee NIFs. Planted secrets should still be invented and name-checked, following the [partner skills](../../../../partner-skills/README.md).
- **Units and discounts are almost unused**, so questions about compatible units or discount reconciliation have little to work with.
- **Advance-payment credit lines.** 16 lines of `N/C Adiantamento` have `fi.tipodoc = 0`, no item code and an empty `fi.nmdoc`.
