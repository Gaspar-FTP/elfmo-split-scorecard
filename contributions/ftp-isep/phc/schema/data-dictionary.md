# PHC data dictionary: billing review use case

Status: draft, 2026-12-02. Written from a profile of the local exports; every count on this page refers to those exports. The same day, exports of orders, receipts and purchases were added. Field meanings marked *observed* were inferred from the values and should be confirmed by someone who knows PHC.

## Provenance

The data is **synthetic**. It was exported from MaisRitmoVertical, a public PHC demonstration database that is built to look like a real company. The data owner confirmed this on 2026-12-02. The demo company sells and rents musical instruments, with a shop in Lisbon and a shop in Porto, and also runs a restaurant ("Mais Sabores"). The item families reflect both businesses.

## How to use this page

- **Positions (Pos.) are one-based and refer to the exports of 2026-12-02** listed in [The exports at a glance](#the-exports-at-a-glance). The full ordered column lists of the billing and employee exports are in [billing-columns.csv](billing-columns.csv) (699 columns) and [employees-columns.csv](employees-columns.csv) (232 columns). The order, receipt and purchase exports have no header row; their column lists are in [orders-columns.csv](orders-columns.csv), [receipts-columns.csv](receipts-columns.csv) and [purchases-columns.csv](purchases-columns.csv), see [Orders, receipts and purchases](#orders-receipts-and-purchases).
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
| FI | BI (orders) | `fi.bistamp = bi.bistamp` | 372 of the 374 linked invoice lines resolve. `bi.fno`, `bi.fdata` and `bi.nmdoc` say which invoice each order line went into. |
| BI | BO | `bi.bostamp = bo.bostamp` | Every line. `bo.no` and `bo.estab` identify the customer. |
| RL | FT | `rl.ccstamp = ft.ftstamp` | 87 of 91 receipt lines; the other 4 settle documents outside the billing export. |
| RL | RE | `rl.restamp = re.restamp` | Every line. `re.no` is the customer number. |
| FN | FO | `fn.fostamp = fo.fostamp` | Every line. `fo.no` is the supplier number. |
| FN, FI | ST | `fn.ref = st.ref = fi.ref` | Every FN line. ST holds only items that were purchased: 114 of the 140 item codes sold. |
| FN | BI | `fn.bistamp = bi.bistamp` | 10 purchase lines come from supplier-order lines. |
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
| 304 | `bistamp` | Origin order line (`bi.bistamp` in the orders export) | 662 lines | key |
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

These three exports have no header row. Their ordered column lists, with the SQL data type of each column, come from `INFORMATION_SCHEMA.COLUMNS` (supplied on 2026-12-02). They are in:
- [orders-columns.csv](orders-columns.csv): BO 1–217, BI 218–427;
- [receipts-columns.csv](receipts-columns.csv): RE 1–210, RL 211–314;
- [purchases-columns.csv](purchases-columns.csv): FO 1–230, FN 231–371, ST 372–589.

The [converter](billing-columns.md#reproduce-the-conversion) applies them with `--schema <mapping> --delimiter semicolon --headerless`. Pos. below is the position in the export file. The meanings were checked against the values and against the billing export where a link exists.

### BO + BI: orders and other internal documents

| BO document type (`bo.nmdos`) | Documents |
|---|---|
| Encomenda de Cliente (customer order) | 123 |
| Encomenda Via Net (online order) | 43 |
| Encomenda a Fornecedor (supplier order) | 29 |
| Trf entre armazéns (warehouse transfer) | 16 |
| Guia de Transporte (transport note) | 14 |
| Proposta Cliente, Proposta (proposals) | 9 |
| Ordem de Produção (production order) | 5 |
| Perspetiva de Negócio, Folha de obra, Aluguer Equipamento, Stock inicial, unnamed | 11 |

| Pos. | Column | Meaning | In this export | Label |
|---|---|---|---|---|
| 1 | `bo.bostamp` | Document key | equals `bi.bostamp` (pos 419) on every line | key |
| 2, 54 | `bo.nmdos`, `bo.ndos` | Document type name and number | 1 customer order, 2 supplier order, 10 online order | harmless |
| 3, 40 | `bo.obrano`, `bo.boano` | Document number and year | | key |
| 4 | `bo.dataobra` | Document date | 2019–2026 | harmless |
| 5, 38, 8 | `bo.nome`, `bo.no`, `bo.estab` | Customer or supplier name, number and establishment | `no` matches the name on 587 of 604 lines with a known customer | direct / key |
| 7 | `bo.etotaldeb` | Document total, EUR (`totaldeb` in escudos) | | harmless |
| 9 | `bo.tipo` | Customer type | | harmless |
| 32, 33 | `bo.vendedor`, `bo.vendnm` | Salesperson | 13 lines | key / direct |
| 43 | `bo.fechada` | Closed flag | | harmless |
| 52 | `bo.zona` | Region | | hint |
| 56–58, 61 | `bo.morada`, `bo.local`, `bo.codpost`, `bo.ncont` | Address, locality, postcode, tax id | | direct / hint |
| 218 | `bi.bistamp` | Line key | equals `fi.bistamp` on 372 invoice lines | key |
| 221, 222 | `bi.ref`, `bi.design` | Item code and description | | harmless |
| 223, 224 | `bi.qtt`, `bi.qtt2` | Ordered quantity, and quantity already satisfied | `qtt` equals the invoiced `fi.qtt` on 355 of 372 invoiced lines | harmless |
| 228, 229 | `bi.iva`, `bi.tabiva` | VAT rate and VAT code | | harmless |
| 232 | `bi.no` | Customer number | | key |
| 237–240 | `bi.fno`, `bi.fdata`, `bi.nmdoc`, `bi.ndoc` | Number, date and series of the invoice the line went into | match the linked invoice on 365 of 372 | key |
| 341, 344 | `bi.edebito`, `bi.ettdeb` | Unit price and line total, EUR | `ettdeb` = `edebito` × `qtt` on 718 of 726 | harmless |
| 419 | `bi.bostamp` | BO document key | | key |

### RE + RL: receipts

| Pos. | Column | Meaning | In this export | Label |
|---|---|---|---|---|
| 1 | `re.restamp` | Receipt key | equals `rl.restamp` (pos 220) on every line | key |
| 2, 8 | `re.nmdoc`, `re.ndoc` | Receipt series name and number | Normal, Normal Série A, Incobráveis (bad debt, 2 receipts) | harmless |
| 3, 14 | `re.rno`, `re.reano` | Receipt number and year | | key |
| 4 | `re.rdata` | Receipt date | 2019-01-12 to 2025-02-19 | harmless |
| 5, 9 | `re.nome`, `re.no` | Customer name and number | | direct / key |
| 7 | `re.etotal` | Receipt total, EUR | = sum of `rl.erec` for 67 of 72 receipts | harmless |
| 10–13 | `re.morada`, `re.local`, `re.codpost`, `re.ncont` | Address, locality, postcode, tax id | | direct / hint |
| 19 | `re.desc1` | Free-text list of the documents settled | e.g. "N/Fatura no. 1." | direct |
| 27 | `re.nib` | Customer bank account | | direct |
| 33, 34 | `re.clbanco`, `re.clcheque` | Customer's bank and cheque number | 4 receipts | direct |
| 37 | `re.zona` | Region | | hint |
| 41, 42 | `re.vendedor`, `re.vendnm` | Salesperson | | key / direct |
| 211 | `rl.rlstamp` | Receipt line key | | key |
| 214, 215 | `rl.cdesc`, `rl.nrdoc` | Settled document type and number | `nrdoc` = `ft.fno` on all 87 linked lines | key |
| 218, 219 | `rl.datalc`, `rl.dataven` | Settled document date and due date | = `ft.fdata` and `ft.pdata` on all 87 linked lines | harmless |
| 220 | `rl.restamp` | Receipt key | | key |
| 221 | `rl.ccstamp` | Current-account entry settled; here it equals `ft.ftstamp` | 87 of 91 lines | key |
| 224, 225 | `rl.eval`, `rl.erec` | Amount due on the line and amount received, EUR | `erec` is negative on credit notes and below the document total on partial settlements | harmless |
| 258 | `rl.evori` | Original gross value of the settled document, EUR | = `ft.etotal` on all 87 linked lines | harmless |

### FO + FN + ST: purchases and items

The file name lists FN first, but the columns run FO, FN, ST.

| Pos. | Column | Meaning | In this export | Label |
|---|---|---|---|---|
| 1 | `fo.fostamp` | Supplier document key | equals `fn.fostamp` (pos 352) on every line | key |
| 2 | `fo.docnome` | Document type | V/Fatura (supplier invoice), V/Nt. Crédito (supplier credit note, 12 lines), V/Fatura Recibo | harmless |
| 3 | `fo.adoc` | The supplier's document number | | key |
| 4, 12 | `fo.nome`, `fo.no` | Supplier name and number | 17 suppliers | direct / key |
| 6 | `fo.etotal` | Gross total, EUR | | harmless |
| 7, 10 | `fo.data`, `fo.foano` | Document date and year | 2019–2021 | harmless |
| 8 | `fo.tipo` | Purchase type | Material, Serviços | harmless |
| 14 | `fo.ccusto` | Cost centre | COM, ADM, PROD | harmless |
| 18 | `fo.pdata` | Due date | | harmless |
| 21 | `fo.zona` | Region | | hint |
| 40, 42 | `fo.ettiva`, `fo.ettiliq` | VAT and net total, EUR | `ettiliq` = sum of `fn.etiliquido` for 76 of 81 documents | harmless |
| 77–80 | `fo.morada`, `fo.local`, `fo.codpost`, `fo.ncont` | Supplier address and tax id | | direct / hint |
| 231 | `fn.fnstamp` | Line key | | key |
| 232, 233 | `fn.ref`, `fn.design` | Item code and description | `ref` = `st.ref` on every line | harmless |
| 238 | `fn.qtt` | Quantity | | harmless |
| 240, 245 | `fn.iva`, `fn.tabiva` | VAT rate and code | | harmless |
| 248 | `fn.armazem` | Warehouse | same codes as `fi.armazem` | hint |
| 258, 260 | `fn.etiliquido`, `fn.epv` | Line net value and unit purchase price, EUR | `etiliquido` = `epv` × `qtt`, after the line discount `fn.desconto` (pos 303) on 43 lines | sensitive (purchase price) |
| 270 | `fn.bistamp` | Origin supplier-order line (`bi.bistamp`) | 10 lines | key |
| 274, 275 | `fn.usr1`, `fn.usr2` | Item classifications, as `fi.usr1` and `fi.usr2` | | harmless |
| 352 | `fn.fostamp` | FO document key | | key |
| 372 | `st.ststamp` | Item key | | key |
| 373–375 | `st.ref`, `st.design`, `st.familia` | Item code, description, family | 129 items | harmless |
| 376 | `st.stock` | Stock quantity, one undated snapshot | | harmless |
| 377 | `st.epv1` | Sale price, EUR | | harmless |
| 380, 402 | `st.fornecedor`, `st.fornec` | Usual supplier name and number | 15 suppliers | direct / key |
| 399, 416, 417 | `st.ptoenc`, `st.stmax`, `st.stmin` | Reorder point, maximum and minimum stock | set on 40 items; 19 are at or below their reorder point | harmless |
| 472, 473 | `st.epcpond`, `st.epcult` | Weighted average cost and last purchase cost, EUR | `epcult` set on 123 items | sensitive (purchase price) |

### Rules for the new tables (verified on these exports)

- **Settled and open amounts.** An invoice's settled amount at a date is the sum of `rl.erec` over the receipts dated up to then (`re.rdata`). Its open amount is `ft.etotal` minus that sum. Its due date is `rl.dataven`, the same as `ft.pdata`. The synthetic current account below applies this rule.
- **Bad debt.** The receipt series "Incobráveis" (2 receipts in 2020) settles documents as bad debt, not as payment.
- **Purchase totals.** A supplier document's net total (`fo.ettiliq`) is the sum of its line values (`fn.etiliquido`). A line value is the unit price times the quantity, after the line discount.
- **What was invoiced from an order.** An order line was invoiced when an FI line points to it through `fi.bistamp`. `bi.fno`, `bi.fdata` and `bi.nmdoc` say in which invoice.

### CC: synthetic customer current account

The exports include no customer current account. [`src/make_current_account.py`](../src/make_current_account.py) derives one from the billing and receipt exports and adds random opening balances. Its column names follow PHC's `cc` table, but it is generated data with its own small layout, not a PHC export.

- **One row per credit-sale document.** These are FT classes 1–3 that are not cancelled, with a named customer. Point-of-sale series (`ft.site` set) and invoice-receipts are paid at issue and get no row.
- **Debit or credit.** `edeb` holds the document's gross total, or `ecred` for a credit note. `edebf` and `ecredf` hold the part settled by receipts dated up to the cut-off date (default 2020-09-30).
- **One random opening balance per named customer,** dated 2018-12-31 and due 2019-01-31, from a fixed seed: zero for about a third of customers, otherwise between EUR 50 and 3,000. It stays open.
- **Receipts after the cut-off** (the 2025 receipt) are not counted as settled. They are listed in `erec_after_cutoff`.

The output and its metadata (seed, cut-off, input hashes, counts) are written to the ignored `local/data/current_account/`.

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
- **Batch series `Fatura_MR`.** All 173 documents carry the same date, 2020-06-07, have no currency and were created by the demo user `Demonet`. The orders export shows what they are: 289 customer-order lines were invoiced in this series (`bi.nmdoc`), so the batch invoiced open orders at once. April and May 2020 have only 5 and 4 documents. Treat June 2020 as a batch, not as a sales peak, in any trend question.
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
