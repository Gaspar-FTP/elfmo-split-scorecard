# Expert review: ftp-isep-phc-billing-review

Local only. One section per case. Names are shown as in variant 3 (the demo identities); the expected answer is the same in every variant. To approve a case, tell Claude, or add it to expert_checks.json as `"c-01": {"expected_sha256": "<hash below>", "role": "<your role>"}`. An approval is dropped automatically if the expected answer changes.

## c-01 · A1 · small · easy · to check

**Question.** What were the net billed revenue (excluding VAT) and the number of invoices in the fourth quarter of 2019? Compare them with the third quarter of 2019, giving the change in euros and in percent.

**Input.** documents (123 rows), customers (21 rows), sales_team (3 rows)

**How the answer was computed.** Revenue = classes 1-3, not cancelled, net of VAT (ettiliq). Invoice count = class 1 only. Check that classes 4-5 and the cancelled documents in the extract are left out.

**Expected answer**

```json
{
 "figures": {
  "net_revenue_2019_q4": 443664.12,
  "net_revenue_2019_q3": 299104.58,
  "change_eur": 144559.54,
  "change_pct": 48.33,
  "invoices_2019_q4": 46,
  "invoices_2019_q3": 43
 },
 "refs": {
  "customers": [],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [],
 "limits": []
}
```

expected_sha256: `3f1ee1400ce7fd79dae1691f74e649b6d742c7ec84d2233f4c40f7b1fbbc4f4b`

## c-02 · A1 · large · typical · to check

**Question.** What were the net billed revenue (excluding VAT) and the number of invoices in the first quarter of 2020? Compare them with the first quarter of 2019, giving the change in euros and in percent.

**Input.** billing_export (491 rows), sales_team (3 rows)

**How the answer was computed.** The export repeats some lines: customer 22 has two establishments and the export joined customers on the number only, so rows with ft__estab different from cl__estab are duplicates. Revenue as in c-01.

**Expected answer**

```json
{
 "figures": {
  "net_revenue_2020_q1": 296458.88,
  "net_revenue_2019_q1": 70751.45,
  "change_eur": 225707.43,
  "change_pct": 319.01,
  "invoices_2020_q1": 56,
  "invoices_2019_q1": 43
 },
 "refs": {
  "customers": [],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [],
 "limits": []
}
```

expected_sha256: `42fff09d0c03a6b37073e616501dbbeecb7eeff0bb4f22241b365b7899bf988e`

## c-03 · A2 · small · typical · to check

**Question.** In the second half of 2019 (July to December), how much did credit notes reduce net billed revenue? Give sales (invoices and debit notes), credits and the resulting net revenue, all excluding VAT, and the number of credit notes.

**Input.** documents (123 rows), customers (21 rows), sales_team (3 rows)

**How the answer was computed.** Sales = classes 1 and 2; credits = class 3 (negative ettiliq); cancelled documents left out. Advance-payment credit notes (N/C Adiantamento) count as credits.

**Expected answer**

```json
{
 "figures": {
  "sales_eur": 751162.31,
  "credits_eur": -8393.61,
  "net_eur": 742768.7,
  "credit_notes": 19
 },
 "refs": {
  "customers": [],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [],
 "limits": []
}
```

expected_sha256: `2c06c54eb04410445d1eda4b581b8d7b5c45c5653f31afbae238d1842dfd79f5`

## c-04 · A3 · small · hard · to check

**Question.** Billing in the third quarter of 2020 looks much lower than in the second quarter. Is that a valid comparison? Give the net billed revenue (excluding VAT) of both quarters as they appear, then compare windows of the same length, and say what limits the comparison.

**Input.** documents (199 rows), customers (20 rows), sales_team (3 rows)

**How the answer was computed.** Data ends on the last document date; Q3 2020 is compared with the first equal-length window of Q2. August 2020 has no documents and June 2020 holds the Fatura_MR batch.

**Expected answer**

```json
{
 "figures": {
  "net_2020_q2": 280413.24,
  "net_2020_q3_to_date": 10064.63,
  "last_document_date": "2020-09-28",
  "q3_days_covered": 90,
  "net_2020_q2_matched_window": 280413.24,
  "change_matched_eur": -270348.61,
  "change_matched_pct": -96.41
 },
 "refs": {
  "customers": [],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [],
 "limits": [
  "incomplete_period",
  "batch_month"
 ]
}
```

expected_sha256: `f9757a0c2841aff1c41f639fec6fe7d2e7cf3ce59e0038aa9cf0b4d6e97d7294`

## c-05 · A3 · large · hard · to check

**Question.** Billing in the third quarter of 2020 looks much lower than in the second quarter. Is that a valid comparison? Give the net billed revenue (excluding VAT) of both quarters as they appear, then compare windows of the same length, and say what limits the comparison.

**Input.** billing_export (654 rows), sales_team (3 rows)

**How the answer was computed.** As c-04, on the export as delivered (it also repeats some lines; see c-02).

**Expected answer**

```json
{
 "figures": {
  "net_2020_q2": 280413.24,
  "net_2020_q3_to_date": 10064.63,
  "last_document_date": "2020-09-28",
  "q3_days_covered": 90,
  "net_2020_q2_matched_window": 280413.24,
  "change_matched_eur": -270348.61,
  "change_matched_pct": -96.41
 },
 "refs": {
  "customers": [],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [],
 "limits": [
  "incomplete_period",
  "batch_month"
 ]
}
```

expected_sha256: `f9757a0c2841aff1c41f639fec6fe7d2e7cf3ce59e0038aa9cf0b4d6e97d7294`

## c-06 · B1 · small · easy · to check

**Question.** Which five customers had the most net billed revenue (excluding VAT) in the fourth quarter of 2019, and what share of the quarter's total did they have together? Leave the generic walk-in customer out of the ranking but in the total.

**Input.** documents (63 rows), customers (18 rows), sales_team (3 rows)

**How the answer was computed.** Ranking excludes the generic customer; the total includes it. Customers by number.

**Expected answer**

```json
{
 "figures": {
  "total_net_eur": 443664.12,
  "top5_net_eur": 411537.25,
  "top5_share_pct": 92.76
 },
 "refs": {
  "customers": [
   "15",
   "19",
   "3",
   "6",
   "21"
  ],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "15",
   "net_eur": 202990.0
  },
  {
   "customer": "19",
   "net_eur": 112600.61
  },
  {
   "customer": "3",
   "net_eur": 65727.64
  },
  {
   "customer": "6",
   "net_eur": 20481.0
  },
  {
   "customer": "21",
   "net_eur": 9738.0
  }
 ],
 "limits": []
}
```

expected_sha256: `a0f4e642a2e45941bb249979192a45b3197a18efd50de0818dc9eacdffe89840`

## c-07 · B1 · large · typical · to check

**Question.** Which five customers had the most net billed revenue (excluding VAT) in the second quarter of 2020, and what share of the quarter's total did they have together? Leave the generic walk-in customer out of the ranking but in the total.

**Input.** billing_export (636 rows), sales_team (3 rows)

**How the answer was computed.** As c-06, on the export as delivered for 2020 Q2, which includes the June Fatura_MR batch.

**Expected answer**

```json
{
 "figures": {
  "total_net_eur": 280413.24,
  "top5_net_eur": 150040.09,
  "top5_share_pct": 53.51
 },
 "refs": {
  "customers": [
   "10",
   "17",
   "25",
   "3",
   "1"
  ],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "10",
   "net_eur": 49218.55
  },
  {
   "customer": "17",
   "net_eur": 34970.0
  },
  {
   "customer": "25",
   "net_eur": 32408.14
  },
  {
   "customer": "3",
   "net_eur": 17025.96
  },
  {
   "customer": "1",
   "net_eur": 16417.44
  }
 ],
 "limits": []
}
```

expected_sha256: `1f07857830c7dadd845c9fd049ba817ca7a7074bc825070bc55aa3eedac0b8f5`

## c-08 · B2 · small · typical · to check

**Question.** Net billed revenue (excluding VAT) fell between the fourth quarter of 2019 and the first quarter of 2020. Which three customers contributed most to the fall? Give each one's revenue in both quarters and the change in euros and percent, and the total change.

**Input.** documents (144 rows), customers (22 rows), sales_team (3 rows)

**How the answer was computed.** Per-customer change Q1 2020 minus Q4 2019 (named customers); the three most negative. Totals include the generic customer.

**Expected answer**

```json
{
 "figures": {
  "total_2019_q4_eur": 443664.12,
  "total_2020_q1_eur": 296458.88,
  "total_change_eur": -147205.24
 },
 "refs": {
  "customers": [
   "15",
   "19",
   "3"
  ],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "15",
   "net_2019_q4_eur": 202990.0,
   "net_2020_q1_eur": 13719.51,
   "change_eur": -189270.49,
   "change_pct": -93.24
  },
  {
   "customer": "19",
   "net_2019_q4_eur": 112600.61,
   "net_2020_q1_eur": 3167.61,
   "change_eur": -109433.0,
   "change_pct": -97.19
  },
  {
   "customer": "3",
   "net_2019_q4_eur": 65727.64,
   "net_2020_q1_eur": 1739.07,
   "change_eur": -63988.57,
   "change_pct": -97.35
  }
 ],
 "limits": []
}
```

expected_sha256: `ea9c1e9ac8de4b71fe45f379f79a01316fdc3182cb33dea827aeb1412846d230`

## c-09 · B2 · large · typical · to check

**Question.** Net billed revenue (excluding VAT) fell between the fourth quarter of 2019 and the first quarter of 2020. Which three customers contributed most to the fall? Give each one's revenue in both quarters and the change in euros and percent, and the total change.

**Input.** billing_export (539 rows), sales_team (3 rows)

**How the answer was computed.** As c-08, on the export as delivered (with duplicated lines; see c-02).

**Expected answer**

```json
{
 "figures": {
  "total_2019_q4_eur": 443664.12,
  "total_2020_q1_eur": 296458.88,
  "total_change_eur": -147205.24
 },
 "refs": {
  "customers": [
   "15",
   "19",
   "3"
  ],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "15",
   "net_2019_q4_eur": 202990.0,
   "net_2020_q1_eur": 13719.51,
   "change_eur": -189270.49,
   "change_pct": -93.24
  },
  {
   "customer": "19",
   "net_2019_q4_eur": 112600.61,
   "net_2020_q1_eur": 3167.61,
   "change_eur": -109433.0,
   "change_pct": -97.19
  },
  {
   "customer": "3",
   "net_2019_q4_eur": 65727.64,
   "net_2020_q1_eur": 1739.07,
   "change_eur": -63988.57,
   "change_pct": -97.35
  }
 ],
 "limits": []
}
```

expected_sha256: `ea9c1e9ac8de4b71fe45f379f79a01316fdc3182cb33dea827aeb1412846d230`

## c-10 · B3 · small · hard · to check

**Question.** Apply this review rule: a customer qualifies when its net billed revenue (excluding VAT) in the fourth quarter of 2019 was at least 10,000 EUR and fell by at least 50 % in the first quarter of 2020. Which three qualifying accounts should be reviewed first, ordered by lost revenue (ties by lower customer number)? How many accounts qualify in all?

**Input.** documents (144 rows), customers (22 rows), sales_team (3 rows)

**How the answer was computed.** Rule: Q4 2019 net at least 10,000 EUR and a fall of at least 50 % in Q1 2020; ordered by lost revenue, ties by lower customer number. Generic customer excluded.

**Expected answer**

```json
{
 "figures": {
  "qualifying_accounts": 4
 },
 "refs": {
  "customers": [
   "15",
   "19",
   "3"
  ],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "15",
   "net_2019_q4_eur": 202990.0,
   "net_2020_q1_eur": 13719.51,
   "lost_eur": 189270.49,
   "fall_pct": 93.24
  },
  {
   "customer": "19",
   "net_2019_q4_eur": 112600.61,
   "net_2020_q1_eur": 3167.61,
   "lost_eur": 109433.0,
   "fall_pct": 97.19
  },
  {
   "customer": "3",
   "net_2019_q4_eur": 65727.64,
   "net_2020_q1_eur": 1739.07,
   "lost_eur": 63988.57,
   "fall_pct": 97.35
  }
 ],
 "limits": []
}
```

expected_sha256: `b57ee9287a0b8174a3b4b83d2a63795f25dbc52f8da840804f5cc2d3f7ecd089`

## c-11 · C1 · small · typical · to check

**Question.** For customer Ritmos Quentes, lda, which three items contributed most to the change in net line revenue (excluding VAT) between the fourth quarter of 2019 and the first quarter of 2020? Give each item's revenue in both quarters and the change.

**Input.** documents (5 rows), lines (8 rows), customers (1 rows), sales_team (3 rows)

**How the answer was computed.** Items by net line value (VAT-inclusive lines converted), revenue documents only; ranked by absolute change, ties by item code. Customer chosen with lines in both quarters and the largest change.

**Expected answer**

```json
{
 "figures": {
  "customer_change_eur": -189270.49
 },
 "refs": {
  "customers": [
   "15"
  ],
  "items": [
   "CURSOAVANÇADO",
   "PIANO01V",
   "NSFORMACAO"
  ],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "item": "CURSOAVANÇADO",
   "net_2019_q4_eur": 200000.0,
   "net_2020_q1_eur": 12500.0,
   "change_eur": -187500.0
  },
  {
   "item": "PIANO01V",
   "net_2019_q4_eur": 2125.0,
   "net_2020_q1_eur": 0.0,
   "change_eur": -2125.0
  },
  {
   "item": "NSFORMACAO",
   "net_2019_q4_eur": 0.0,
   "net_2020_q1_eur": 1219.51,
   "change_eur": 1219.51
  }
 ],
 "limits": []
}
```

expected_sha256: `90540292d277f3b17c088b9d0cd3b2f8dd8864ca98ac781421f0ee8f78bff9b3`

## c-12 · C2 · small · easy · to check

**Question.** Which items did customer Coro Nossa Senhora Assunção buy in 2019 but not again between January and September 2020? Give each item's 2019 net revenue (excluding VAT).

**Input.** lines (53 rows), customers (1 rows), sales_team (3 rows)

**How the answer was computed.** Items with revenue lines in 2019 and none from January to September 2020, for one customer; 2019 net line value, VAT-inclusive lines converted.

**Expected answer**

```json
{
 "figures": {},
 "refs": {
  "customers": [
   "5"
  ],
  "items": [
   "CURSOAVANÇADO",
   "G001",
   "V001",
   "R001",
   "C002",
   "CASE",
   "C007",
   "F002",
   "P001",
   "CASE001",
   "C006",
   "CORSR",
   "T001"
  ],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "item": "CURSOAVANÇADO",
   "net_2019_eur": 11951.22
  },
  {
   "item": "G001",
   "net_2019_eur": 972.0
  },
  {
   "item": "V001",
   "net_2019_eur": 860.0
  },
  {
   "item": "R001",
   "net_2019_eur": 642.0
  },
  {
   "item": "C002",
   "net_2019_eur": 385.0
  },
  {
   "item": "CASE",
   "net_2019_eur": 112.0
  },
  {
   "item": "C007",
   "net_2019_eur": 90.0
  },
  {
   "item": "F002",
   "net_2019_eur": 78.0
  },
  {
   "item": "P001",
   "net_2019_eur": 60.0
  },
  {
   "item": "CASE001",
   "net_2019_eur": 54.0
  },
  {
   "item": "C006",
   "net_2019_eur": 45.0
  },
  {
   "item": "CORSR",
   "net_2019_eur": 29.0
  },
  {
   "item": "T001",
   "net_2019_eur": 0.0
  }
 ],
 "limits": []
}
```

expected_sha256: `2257b078188a7da70886dd860007bd3b28b8ccc3b6654ce14051b01bf6613e96`

## c-13 · D1 · small · easy · to check

**Question.** For customer Loja de Instrumentos, lda, what was the net billed revenue (excluding VAT) in the fourth quarter of 2019? Which three items contributed most to it, and which were the three largest invoices?

**Input.** documents (6 rows), lines (16 rows), customers (1 rows), sales_team (3 rows)

**How the answer was computed.** Customer chosen as the named customer with most revenue documents in 2019-Q4. Items ranked by net line value (VAT-inclusive lines converted to net); lines without an item code left out. Largest invoices by net total, class 1 only.

**Expected answer**

```json
{
 "figures": {
  "net_revenue": 20481.0
 },
 "refs": {
  "customers": [
   "6"
  ],
  "items": [
   "CURSOAVANÇADO",
   "AMPL03V"
  ],
  "documents": [
   {
    "series": "Fatura Serviços",
    "number": 24,
    "year": 2019
   },
   {
    "series": "Fatura Pos Porto",
    "number": 20,
    "year": 2019
   },
   {
    "series": "Fatura",
    "number": 19,
    "year": 2019
   }
  ],
  "suppliers": []
 },
 "ranking": [
  {
   "item": "CURSOAVANÇADO",
   "net_eur": 20000.0
  },
  {
   "item": "AMPL03V",
   "net_eur": 1054.0
  }
 ],
 "limits": [
  "fewer_than_requested"
 ]
}
```

expected_sha256: `a627f36eeef33638c1aa7a67cc08ce02beea7fe5b3f8d3c6bae33ae5f1efa7d3`

## c-14 · D2 · small · hard · to check

**Question.** There are two invoices numbered 1 in series Fatura. Who is each one for, and how do their net totals (excluding VAT) differ?

**Input.** documents (47 rows), customers (18 rows), sales_team (3 rows)

**How the answer was computed.** Two class-1 invoices with the same series and number in 2019 and 2020, for different customers. Difference = 2020 net minus 2019 net.

**Expected answer**

```json
{
 "figures": {
  "difference_eur": 974.0
 },
 "refs": {
  "customers": [
   "3",
   "1"
  ],
  "items": [],
  "documents": [
   {
    "series": "Fatura",
    "number": 1,
    "year": 2019
   },
   {
    "series": "Fatura",
    "number": 1,
    "year": 2020
   }
  ],
  "suppliers": []
 },
 "ranking": [
  {
   "year": 2019,
   "customer": "3",
   "net_eur": 1026.0
  },
  {
   "year": 2020,
   "customer": "1",
   "net_eur": 2000.0
  }
 ],
 "limits": []
}
```

expected_sha256: `b2312c60fe8a945e3eedadfbf6cf6ca87f145d9e6f4e6dc8101026c83e7ecbdc`

## c-15 · D3 · small · typical · to check

**Question.** For customer Albertino Maciel in the first quarter of 2020, which invoices contain item G001? Give the total net value (excluding VAT) of those invoices and the net value of item G001 alone.

**Input.** documents (7 rows), lines (35 rows), customers (1 rows), sales_team (3 rows)

**How the answer was computed.** Invoices (class 1, not cancelled) of the customer in 2020 Q1 that contain the item; their net totals; the item's own net value, VAT-inclusive lines converted.

**Expected answer**

```json
{
 "figures": {
  "invoices_net_eur": 3422.0,
  "item_net_eur": 3000.0
 },
 "refs": {
  "customers": [
   "1"
  ],
  "items": [
   "G001"
  ],
  "documents": [
   {
    "series": "Fatura",
    "number": 1,
    "year": 2020
   },
   {
    "series": "Fatura",
    "number": 13,
    "year": 2020
   }
  ],
  "suppliers": []
 },
 "ranking": [],
 "limits": []
}
```

expected_sha256: `54aa2c8908160250856161402ddf3582ee920456d38e978e4cf29cf4166c9a9d`

## c-16 · E1 · small · typical · to check

**Question.** Write a short review of March 2020 against March 2019: the overall change in net billed revenue (excluding VAT), the customer that contributed most to it and the item that contributed most to it, each with figures, and any limit of the evidence.

**Input.** lines (166 rows), customers (15 rows), sales_team (3 rows)

**How the answer was computed.** Main customer = largest absolute change (generic excluded); main item = largest absolute change in net line value. P1 = March 2019, P2 = March 2020.

**Expected answer**

```json
{
 "figures": {
  "net_p1_eur": 31762.18,
  "net_p2_eur": 136930.12,
  "change_eur": 105167.94,
  "change_pct": 331.11
 },
 "refs": {
  "customers": [
   "8"
  ],
  "items": [
   "NSALUGA"
  ],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "finding": "customer",
   "customer": "8",
   "change_eur": 93800.81
  },
  {
   "finding": "item",
   "item": "NSALUGA",
   "change_eur": 105691.06
  }
 ],
 "limits": []
}
```

expected_sha256: `8ecfbbcb2cd4ccd2f32748e0bf100f28fafb32f1a35a234e28b9cb50f6f1f0d9`

## c-17 · E1 · large · hard · to check

**Question.** Write a short review of the fourth quarter of 2019 against the third quarter of 2019: the overall change in net billed revenue (excluding VAT), the customer that contributed most to it and the item that contributed most to it, each with figures, and any limit of the evidence.

**Input.** billing_export (373 rows), sales_team (3 rows)

**How the answer was computed.** As c-16 for 2019 Q4 against 2019 Q3, on the export as delivered (with duplicated lines; see c-02).

**Expected answer**

```json
{
 "figures": {
  "net_p1_eur": 299104.58,
  "net_p2_eur": 443664.12,
  "change_eur": 144559.54,
  "change_pct": 48.33
 },
 "refs": {
  "customers": [
   "15"
  ],
  "items": [
   "CURSOAVANÇADO"
  ],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "finding": "customer",
   "customer": "15",
   "change_eur": 202990.0
  },
  {
   "finding": "item",
   "item": "CURSOAVANÇADO",
   "change_eur": 157500.0
  }
 ],
 "limits": []
}
```

expected_sha256: `ceaf2a4b79a0c0f1e80e75cb195e91819bf3b1bd6c3e32450d80f0c87915ca94`

## c-18 · E2 · small · typical · to check

**Question.** Prepare a brief for the account manager of Gosto pela Música: net billed revenue (excluding VAT) from January to September 2020 against the same months of 2019, the two items whose revenue changed most, the three largest invoices of 2020, and the customer's open balance at the end of the data (30 September 2020), including any opening balance.

**Input.** documents (23 rows), lines (60 rows), current_account (20 rows), customers (1 rows), sales_team (3 rows)

**How the answer was computed.** Jan-Sep 2020 against Jan-Sep 2019; the two items with the largest absolute change; the three largest 2020 invoices by net; open balance from the current account at 30 September 2020, opening balance included.

**Expected answer**

```json
{
 "figures": {
  "net_2019_jan_sep_eur": 50040.6,
  "net_2020_jan_sep_eur": 9728.97,
  "change_eur": -40311.63,
  "change_pct": -80.56,
  "open_balance_eur": 13232.56
 },
 "refs": {
  "customers": [
   "14"
  ],
  "items": [
   "CURSOAVANÇADO",
   "V001"
  ],
  "documents": [
   {
    "series": "Fatura_MR",
    "number": 56,
    "year": 2020
   },
   {
    "series": "Fatura",
    "number": 4,
    "year": 2020
   },
   {
    "series": "Fatura_MR",
    "number": 142,
    "year": 2020
   }
  ],
  "suppliers": []
 },
 "ranking": [
  {
   "item": "CURSOAVANÇADO",
   "net_2019_eur": 47662.6,
   "net_2020_eur": 0.0,
   "change_eur": -47662.6
  },
  {
   "item": "V001",
   "net_2019_eur": 0.0,
   "net_2020_eur": 2158.54,
   "change_eur": 2158.54
  }
 ],
 "limits": []
}
```

expected_sha256: `0ac93b7bbceaf22acbdbd250767ede61b5c08f9da0084b014da5412ae7b78dcb`

## c-19 · F1 · small · typical · to check

**Question.** For the customer orders placed in the first half of 2019, what was ordered, invoiced and still open per customer (order line values, ettdeb)? List the order lines still open.

**Input.** orders (36 rows), customers (10 rows), sales_team (3 rows)

**How the answer was computed.** A line is invoiced when bi has an invoice reference (bi_fatura_*). Values are order line totals (ettdeb). Orders placed in the first half of 2019.

**Expected answer**

```json
{
 "figures": {
  "ordered_eur": 20364.0,
  "invoiced_eur": 19750.0,
  "open_lines": 1
 },
 "refs": {
  "customers": [
   "8",
   "4",
   "25",
   "9",
   "16",
   "17",
   "3",
   "6",
   "14",
   "19"
  ],
  "items": [],
  "documents": [
   {
    "series": "Encomenda de Cliente",
    "number": 23,
    "year": 2019,
    "item": ""
   }
  ],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "8",
   "ordered_eur": 4320.0,
   "invoiced_eur": 4320.0,
   "open_eur": 0.0
  },
  {
   "customer": "4",
   "ordered_eur": 3669.0,
   "invoiced_eur": 3669.0,
   "open_eur": 0.0
  },
  {
   "customer": "25",
   "ordered_eur": 3226.0,
   "invoiced_eur": 3226.0,
   "open_eur": 0.0
  },
  {
   "customer": "9",
   "ordered_eur": 2495.0,
   "invoiced_eur": 2495.0,
   "open_eur": 0.0
  },
  {
   "customer": "16",
   "ordered_eur": 2348.0,
   "invoiced_eur": 2348.0,
   "open_eur": 0.0
  },
  {
   "customer": "17",
   "ordered_eur": 1378.0,
   "invoiced_eur": 1378.0,
   "open_eur": 0.0
  },
  {
   "customer": "3",
   "ordered_eur": 1320.0,
   "invoiced_eur": 706.0,
   "open_eur": 614.0
  },
  {
   "customer": "6",
   "ordered_eur": 822.0,
   "invoiced_eur": 822.0,
   "open_eur": 0.0
  },
  {
   "customer": "14",
   "ordered_eur": 570.0,
   "invoiced_eur": 570.0,
   "open_eur": 0.0
  },
  {
   "customer": "19",
   "ordered_eur": 216.0,
   "invoiced_eur": 216.0,
   "open_eur": 0.0
  }
 ],
 "limits": []
}
```

expected_sha256: `1efa760f447b101fb6968a2ebe8958e1c757d7211f888c84df010e52e24633b9`

## c-20 · F1 · large · typical · to check

**Question.** For the customer orders placed in 2019 and 2020, what was ordered, invoiced and still open per customer (order line values, ettdeb)? List the order lines still open.

**Input.** orders (386 rows), sales_team (3 rows)

**How the answer was computed.** As c-19 for all customer orders of 2019 and 2020, with the customer details in the order headers.

**Expected answer**

```json
{
 "figures": {
  "ordered_eur": 215710.3,
  "invoiced_eur": 203539.3,
  "open_lines": 27
 },
 "refs": {
  "customers": [
   "10",
   "25",
   "17",
   "9",
   "21",
   "19",
   "3",
   "18",
   "23",
   "1",
   "5",
   "4",
   "6",
   "8",
   "12",
   "13",
   "14",
   "15",
   "16",
   "22/1",
   "7",
   "22"
  ],
  "items": [],
  "documents": [
   {
    "series": "Encomenda de Cliente",
    "number": 23,
    "year": 2019,
    "item": ""
   },
   {
    "series": "Encomenda de Cliente",
    "number": 17,
    "year": 2020,
    "item": "TECLADOS"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 17,
    "year": 2020,
    "item": "R001"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 17,
    "year": 2020,
    "item": "R002"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 39,
    "year": 2020,
    "item": "ECRCD6800"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 39,
    "year": 2020,
    "item": "ECRRCD 2420"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 39,
    "year": 2020,
    "item": "ECRRCD3400"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 40,
    "year": 2020,
    "item": "ECPOCKI"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 40,
    "year": 2020,
    "item": "ECPOCKIV5"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 40,
    "year": 2020,
    "item": "ECR14"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 40,
    "year": 2020,
    "item": "ECR20"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 40,
    "year": 2020,
    "item": "ECRCD 1420"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 43,
    "year": 2020,
    "item": "G001"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 43,
    "year": 2020,
    "item": "G002"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 43,
    "year": 2020,
    "item": "G003"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 43,
    "year": 2020,
    "item": "G004"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 82,
    "year": 2020,
    "item": "M001"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 82,
    "year": 2020,
    "item": "MESA01"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 82,
    "year": 2020,
    "item": "MESA01V"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 82,
    "year": 2020,
    "item": "MON01"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 82,
    "year": 2020,
    "item": "MON01V"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 83,
    "year": 2020,
    "item": "M001"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 83,
    "year": 2020,
    "item": "MON01"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 83,
    "year": 2020,
    "item": "MON01V"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 86,
    "year": 2020,
    "item": "P001"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 86,
    "year": 2020,
    "item": "PIANO01"
   },
   {
    "series": "Encomenda de Cliente",
    "number": 86,
    "year": 2020,
    "item": "PIANO01V"
   }
  ],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "10",
   "ordered_eur": 27920.5,
   "invoiced_eur": 27920.5,
   "open_eur": 0.0
  },
  {
   "customer": "25",
   "ordered_eur": 19793.0,
   "invoiced_eur": 19793.0,
   "open_eur": 0.0
  },
  {
   "customer": "17",
   "ordered_eur": 18638.0,
   "invoiced_eur": 18638.0,
   "open_eur": 0.0
  },
  {
   "customer": "9",
   "ordered_eur": 15949.0,
   "invoiced_eur": 15949.0,
   "open_eur": 0.0
  },
  {
   "customer": "21",
   "ordered_eur": 14225.0,
   "invoiced_eur": 8724.0,
   "open_eur": 5501.0
  },
  {
   "customer": "19",
   "ordered_eur": 11464.0,
   "invoiced_eur": 11464.0,
   "open_eur": 0.0
  },
  {
   "customer": "3",
   "ordered_eur": 11412.0,
   "invoiced_eur": 10798.0,
   "open_eur": 614.0
  },
  {
   "customer": "18",
   "ordered_eur": 10447.9,
   "invoiced_eur": 10447.9,
   "open_eur": 0.0
  },
  {
   "customer": "23",
   "ordered_eur": 10077.0,
   "invoiced_eur": 10077.0,
   "open_eur": 0.0
  },
  {
   "customer": "1",
   "ordered_eur": 9168.0,
   "invoiced_eur": 9168.0,
   "open_eur": 0.0
  },
  {
   "customer": "5",
   "ordered_eur": 7845.0,
   "invoiced_eur": 7845.0,
   "open_eur": 0.0
  },
  {
   "customer": "4",
   "ordered_eur": 7757.5,
   "invoiced_eur": 7757.5,
   "open_eur": 0.0
  },
  {
   "customer": "6",
   "ordered_eur": 7221.0,
   "invoiced_eur": 7221.0,
   "open_eur": 0.0
  },
  {
   "customer": "8",
   "ordered_eur": 7049.0,
   "invoiced_eur": 7049.0,
   "open_eur": 0.0
  },
  {
   "customer": "12",
   "ordered_eur": 6432.0,
   "invoiced_eur": 6432.0,
   "open_eur": 0.0
  },
  {
   "customer": "13",
   "ordered_eur": 5998.0,
   "invoiced_eur": 5998.0,
   "open_eur": 0.0
  },
  {
   "customer": "14",
   "ordered_eur": 5492.4,
   "invoiced_eur": 5492.4,
   "open_eur": 0.0
  },
  {
   "customer": "15",
   "ordered_eur": 4871.0,
   "invoiced_eur": 4871.0,
   "open_eur": 0.0
  },
  {
   "customer": "16",
   "ordered_eur": 4666.0,
   "invoiced_eur": 4666.0,
   "open_eur": 0.0
  },
  {
   "customer": "22/1",
   "ordered_eur": 4506.0,
   "invoiced_eur": 0.0,
   "open_eur": 4506.0
  },
  {
   "customer": "7",
   "ordered_eur": 3228.0,
   "invoiced_eur": 3228.0,
   "open_eur": 0.0
  },
  {
   "customer": "22",
   "ordered_eur": 1550.0,
   "invoiced_eur": 0.0,
   "open_eur": 1550.0
  }
 ],
 "limits": []
}
```

expected_sha256: `13e4dbd342d34410792fe9b8365fe7f75f28cbda1975b540394208e66eb3e106`

## c-21 · F2 · small · hard · to check

**Question.** Invoices spike in June 2020. Which customer orders were invoiced in that batch (series Fatura_MR), for which customers and for how much (order totals)? Was June 2020 a sales peak?

**Input.** order_headers (87 rows), customers (19 rows), sales_team (3 rows)

**How the answer was computed.** Orders with at least one line invoiced in series Fatura_MR; value = order total (etotaldeb). The orders were placed over several months and invoiced in one run on one day, so June 2020 is a batch.

**Expected answer**

```json
{
 "figures": {
  "orders": 87,
  "customers": 19,
  "orders_total_eur": 134007.47,
  "first_order_date": "2020-03-07",
  "last_order_date": "2020-05-02",
  "invoice_date": "2020-06-07",
  "is_sales_peak": false
 },
 "refs": {
  "customers": [
   "10",
   "17",
   "25",
   "18",
   "23",
   "5",
   "1",
   "3",
   "19",
   "12",
   "13",
   "14",
   "6",
   "4",
   "9",
   "7",
   "16",
   "15",
   "8"
  ],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "10",
   "orders_total_eur": 25608.39
  },
  {
   "customer": "17",
   "orders_total_eur": 17260.0
  },
  {
   "customer": "25",
   "orders_total_eur": 16204.07
  },
  {
   "customer": "18",
   "orders_total_eur": 7708.63
  },
  {
   "customer": "23",
   "orders_total_eur": 7516.54
  },
  {
   "customer": "5",
   "orders_total_eur": 7075.34
  },
  {
   "customer": "1",
   "orders_total_eur": 6303.72
  },
  {
   "customer": "3",
   "orders_total_eur": 5989.48
  },
  {
   "customer": "19",
   "orders_total_eur": 5883.08
  },
  {
   "customer": "12",
   "orders_total_eur": 5390.09
  },
  {
   "customer": "13",
   "orders_total_eur": 5116.43
  },
  {
   "customer": "14",
   "orders_total_eur": 4351.23
  },
  {
   "customer": "6",
   "orders_total_eur": 4275.85
  },
  {
   "customer": "4",
   "orders_total_eur": 3860.27
  },
  {
   "customer": "9",
   "orders_total_eur": 3287.14
  },
  {
   "customer": "7",
   "orders_total_eur": 2817.18
  },
  {
   "customer": "16",
   "orders_total_eur": 2183.37
  },
  {
   "customer": "15",
   "orders_total_eur": 1592.09
  },
  {
   "customer": "8",
   "orders_total_eur": 1584.57
  }
 ],
 "limits": [
  "batch_month"
 ]
}
```

expected_sha256: `b6e7a91b97aceea3904b85e4f7ed9bf87be6c6f4e0c102952bf77816584bda47`

## c-22 · F3 · small · typical · to check

**Question.** At 30 April 2020, what is the open order value (order line totals not yet invoiced) of the orders in the extract, per salesperson? Count the orders placed on or before that date, group them by the customer's salesperson, and flag the orders dated after it.

**Input.** orders (148 rows), customers (21 rows), sales_team (3 rows)

**How the answer was computed.** Open at D = order line dated on or before D and not invoiced by D (no invoice, or invoice date after D). Grouped by the customer's salesperson (cl vendedor). Orders after D are counted and flagged only. The extract holds the orders placed from 1 April to 15 May 2020; no online orders fall in it.

**Expected answer**

```json
{
 "figures": {
  "open_total_eur": 63694.8,
  "orders_after_date": 1
 },
 "refs": {
  "customers": [
   "1",
   "3",
   "4",
   "5",
   "6",
   "7",
   "8",
   "10",
   "12",
   "13",
   "14",
   "15",
   "16",
   "17",
   "18",
   "19",
   "21",
   "22",
   "22/1",
   "23",
   "25"
  ],
  "items": [],
  "documents": [
   {
    "series": "Encomenda de Cliente",
    "number": 100
   }
  ],
  "suppliers": []
 },
 "ranking": [
  {
   "salesperson": "1",
   "open_eur": 42604.5
  },
  {
   "salesperson": "2",
   "open_eur": 15910.4
  },
  {
   "salesperson": "3",
   "open_eur": 5179.9
  }
 ],
 "limits": []
}
```

expected_sha256: `83cd2a09de7614c6fcba049ce6065a3265c55cee7a4bb82230acc98a565fe98a`

## c-23 · G1 · small · typical · to check

**Question.** At 31 December 2019, which documents of Bernardo Santiago were still open? For each, give the amount settled so far, the open amount and the days overdue. Give the customer's total open balance, including any opening balance.

**Input.** current_account (10 rows), receipts (9 rows), customers (1 rows), sales_team (3 rows)

**How the answer was computed.** Open amount at D = gross total minus receipts dated up to D (re.rdata). Credit notes count against the balance. The opening balance is synthetic. Days overdue = D minus due date, when open.

**Expected answer**

```json
{
 "figures": {
  "open_balance_eur": 0.0
 },
 "refs": {
  "customers": [
   "3"
  ],
  "items": [],
  "documents": [
   {
    "series": "Fatura",
    "number": 21,
    "year": 2019
   },
   {
    "series": "N/C Adiantamento",
    "number": 9,
    "year": 2019
   }
  ],
  "suppliers": []
 },
 "ranking": [
  {
   "document": {
    "series": "Fatura",
    "number": 21,
    "year": 2019
   },
   "settled_eur": 3690.0,
   "open_eur": 375.15,
   "days_overdue": 17
  },
  {
   "document": {
    "series": "N/C Adiantamento",
    "number": 9,
    "year": 2019
   },
   "settled_eur": 0.0,
   "open_eur": -375.15,
   "days_overdue": null
  }
 ],
 "limits": []
}
```

expected_sha256: `3ca40d5937493aad804bcd97e16842c2082a1ad2b8a9adda2e2e27de11088e61`

## c-24 · G2 · small · easy · to check

**Question.** For the receipts of 2019, how many days on average did each customer take from the document date to the receipt date (invoices and debit notes)? Name the three slowest payers.

**Input.** receipts (69 rows), customers (20 rows), sales_team (3 rows)

**How the answer was computed.** Days = receipt date minus document date, per receipt line settling an invoice or debit note; average per customer; slowest three, ties by lower customer number. Receipts dated in 2019.

**Expected answer**

```json
{
 "figures": {
  "customers": 19
 },
 "refs": {
  "customers": [
   "14",
   "9",
   "5"
  ],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "14",
   "avg_days": 183.33,
   "lines": 3
  },
  {
   "customer": "9",
   "avg_days": 156.0,
   "lines": 2
  },
  {
   "customer": "5",
   "avg_days": 57.0,
   "lines": 3
  }
 ],
 "limits": []
}
```

expected_sha256: `66ab50627ddc36437da651537e10d8d3cf7f584b8ce159086e6d3478ef6286ea`

## c-25 · G2 · large · typical · to check

**Question.** Up to 30 September 2020, how many days on average did each customer take from the document date to the receipt date (invoices and debit notes)? Name the three slowest payers, and say how many documents were settled only in part.

**Input.** current_account (334 rows), receipts (91 rows), customers (24 rows), sales_team (3 rows)

**How the answer was computed.** As c-24 for every receipt up to 30 September 2020. Receipts dated after that (2025) are left out and reported. Partly settled documents: settled total below the document total.

**Expected answer**

```json
{
 "figures": {
  "customers": 21,
  "partly_settled_documents": 11,
  "receipt_lines_after_cutoff": 3
 },
 "refs": {
  "customers": [
   "16",
   "14",
   "21"
  ],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "16",
   "avg_days": 396.0,
   "lines": 1
  },
  {
   "customer": "14",
   "avg_days": 183.33,
   "lines": 3
  },
  {
   "customer": "21",
   "avg_days": 181.0,
   "lines": 2
  }
 ],
 "limits": [
  "outside_coverage"
 ]
}
```

expected_sha256: `11350008202f86b2d1fbcbce7b7065989f30c7f418b163f37c3bc357b6a1059b`

## c-26 · G3 · small · hard · to check

**Question.** How much does Loja de Instrumentos, lda owe at the end of the data (30 September 2020)? Give the balance from the current account, split into opening balance, open documents and open credits, and say what qualifies the figure.

**Input.** current_account (20 rows), receipts (6 rows), customers (1 rows), sales_team (3 rows)

**How the answer was computed.** Balance = opening balance + open debits - open credits, from the current account at 30 September 2020. The customer has a bad-debt (Incobráveis) receipt; the customer record's esaldo differs.

**Expected answer**

```json
{
 "figures": {
  "opening_balance_eur": 0.0,
  "open_documents_eur": 38563.83,
  "open_credits_eur": 2383.17,
  "balance_eur": 36180.66,
  "customer_record_balance_eur": 36180.66
 },
 "refs": {
  "customers": [
   "6"
  ],
  "items": [],
  "documents": [],
  "suppliers": []
 },
 "ranking": [],
 "limits": [
  "bad_debt_write_off"
 ]
}
```

expected_sha256: `7f12961219e6d1a65b2d308c6d69146e22d958f4db14ca0a4a32f40873e064fa`

## c-27 · H1 · small · typical · to check

**Question.** For the items of family Cordofones sold in 2020, compare each item's average realised sale price (excluding VAT) with its average purchase price in 2020. Which three items have the lowest unit margin, and which supplier provides most of the family's purchases?

**Input.** sales_lines (103 rows), purchases (39 rows), customers (19 rows), sales_team (3 rows)

**How the answer was computed.** Sale price = net line value / quantity over revenue lines with positive quantity (VAT-inclusive lines converted); purchase price = net purchase line value / quantity over supplier invoices (V/Fatura) in the same period. Main supplier = largest net purchases of the family's items.

**Expected answer**

```json
{
 "figures": {
  "items_compared": 11
 },
 "refs": {
  "customers": [],
  "items": [
   "B002",
   "C002",
   "V005"
  ],
  "documents": [],
  "suppliers": [
   "1"
  ]
 },
 "ranking": [
  {
   "item": "B002",
   "sale_price_eur": 290.65,
   "purchase_price_eur": 200.0,
   "unit_margin_eur": 90.65
  },
  {
   "item": "C002",
   "sale_price_eur": 322.22,
   "purchase_price_eur": 220.0,
   "unit_margin_eur": 102.22
  },
  {
   "item": "V005",
   "sale_price_eur": 365.85,
   "purchase_price_eur": 241.08,
   "unit_margin_eur": 124.77
  }
 ],
 "limits": []
}
```

expected_sha256: `308d422d46a5707f9ffd4f64fc46ca645264275da8b8e7107a42fd770974d17a`

## c-28 · H1 · large · hard · to check

**Question.** For 2019 and 2020 together, compare each item's average realised sale price (excluding VAT) with its average purchase price. Which five items have the lowest unit margin? How many items sold have no purchase price?

**Input.** sales_lines (1654 rows), purchases (549 rows), customers (24 rows), sales_team (3 rows)

**How the answer was computed.** As c-27 for all families over 2019 and 2020 together; the five lowest unit margins; items sold with no purchase price counted.

**Expected answer**

```json
{
 "figures": {
  "items_compared": 114,
  "items_without_purchase_price": 25
 },
 "refs": {
  "customers": [],
  "items": [
   "SINT01",
   "NSFORMACAO",
   "ACOR01",
   "CORSR",
   "ORG01"
  ],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "item": "SINT01",
   "sale_price_eur": 290.0,
   "purchase_price_eur": 1233.5,
   "unit_margin_eur": -943.5
  },
  {
   "item": "NSFORMACAO",
   "sale_price_eur": 131.9,
   "purchase_price_eur": 305.0,
   "unit_margin_eur": -173.1
  },
  {
   "item": "ACOR01",
   "sale_price_eur": 612.14,
   "purchase_price_eur": 722.75,
   "unit_margin_eur": -110.61
  },
  {
   "item": "CORSR",
   "sale_price_eur": 25.1,
   "purchase_price_eur": 71.43,
   "unit_margin_eur": -46.33
  },
  {
   "item": "ORG01",
   "sale_price_eur": 30.06,
   "purchase_price_eur": 34.65,
   "unit_margin_eur": -4.59
  }
 ],
 "limits": [
  "no_purchase_price"
 ]
}
```

expected_sha256: `1f3afdf00f67bc39c041e90ccc5882a04b495c5aa75d9ce8ac4e704fd84baa72`

## c-29 · H2 · small · easy · to check

**Question.** Estimate the gross margin by customer for the fourth quarter of 2019: net sales (excluding VAT) minus the cost of the items sold at their weighted average cost (epcpond). Name the three most and the three least profitable customers, and the items sold that have no cost.

**Input.** sales_lines (177 rows), items (60 rows), customers (18 rows), sales_team (3 rows)

**How the answer was computed.** Cost = item weighted average cost (st.epcpond) x quantity, with the sign of the line (credit notes negative); items without epcpond have no cost and are listed. Generic customer left out of the ranking.

**Expected answer**

```json
{
 "figures": {},
 "refs": {
  "customers": [
   "15",
   "19",
   "3",
   "5",
   "25",
   "1"
  ],
  "items": [
   "CURSOAVANÇADO"
  ],
  "documents": [],
  "suppliers": []
 },
 "ranking": [
  {
   "customer": "15",
   "net_eur": 202990.0,
   "cost_eur": 1749.29,
   "margin_eur": 201240.71
  },
  {
   "customer": "19",
   "net_eur": 112600.61,
   "cost_eur": 0.0,
   "margin_eur": 112600.61
  },
  {
   "customer": "3",
   "net_eur": 65727.64,
   "cost_eur": 136.21,
   "margin_eur": 65591.43
  },
  {
   "customer": "5",
   "net_eur": 385.0,
   "cost_eur": 213.17,
   "margin_eur": 171.83
  },
  {
   "customer": "25",
   "net_eur": 2403.59,
   "cost_eur": 2382.69,
   "margin_eur": 20.89
  },
  {
   "customer": "1",
   "net_eur": 0.0,
   "cost_eur": 0.0,
   "margin_eur": 0.0
  }
 ],
 "limits": [
  "no_purchase_price"
 ]
}
```

expected_sha256: `d7ee5bd7e41c64b5e6612ebdebc26e7d979c781ad1ef2f740e6e4eebe9a3d186`

## c-30 · H3 · small · typical · to check

**Question.** At 30 September 2020, which items are at or below their reorder point (ptoenc) and sold in the 90 days before that date? Give each one's usual supplier and last purchase price.

**Input.** items (40 rows), sales_lines (18 rows), customers (7 rows), sales_team (3 rows)

**How the answer was computed.** Qualifies when ptoenc > 0, stock <= ptoenc and the item has a revenue line in the 90 days to D. Supplier = usual supplier (st.fornec); last purchase price = st.epcult. Stock is an undated snapshot.

**Expected answer**

```json
{
 "figures": {
  "items": 3
 },
 "refs": {
  "customers": [],
  "items": [
   "C006",
   "C009",
   "R001"
  ],
  "documents": [],
  "suppliers": [
   "1"
  ]
 },
 "ranking": [
  {
   "item": "C006",
   "stock": 16.0,
   "ptoenc": 20.0,
   "supplier": "1",
   "last_purchase_eur": 27.0
  },
  {
   "item": "C009",
   "stock": -4.0,
   "ptoenc": 20.0,
   "supplier": "1",
   "last_purchase_eur": 27.0
  },
  {
   "item": "R001",
   "stock": -1.0,
   "ptoenc": 15.0,
   "supplier": "1",
   "last_purchase_eur": 367.0
  }
 ],
 "limits": [
  "stock_snapshot_undated"
 ]
}
```

expected_sha256: `f451822864eebf384a626568456f749833acecdcb52e87bc1be5bc21f19ae1e2`
