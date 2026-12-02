# PHC hackathon question plan

Status: reviewed proposal for discussion, 2026-12-01. The questions have been reviewed for relevance to the hackathon. Field mappings, synthetic inputs and reference answers still need validation; no experiment has been run.

## 1. One operational task

**Help a commercial manager review billing performance, explain changes by customer and item, and inspect the supporting documents while keeping customer identities and restricted business details inside the local boundary.**

The experiment asks whether a small local model can prepare enough approved evidence for a large cloud model to answer this task correctly, with less information exposure than sending the full input. Measure answer quality, direct and indirect leakage, cost and elapsed time on the same cases across splits.

This gives the questions a common purpose: understand what changed, identify where the change came from, verify the evidence and produce a factual management brief. The task is descriptive. Commercial follow-up can use an explicit rule supplied in the question; causes, payment behaviour and future sales must not be invented.

The [partner guide](../../../../docs/partner-guide.md) requires one task with 20 to 30 synthetic cases. The 25 questions below are candidate case specifications within this task, rather than a requirement to benchmark 25 unrelated tasks. Each needs a concrete synthetic input and a reviewed expected answer.

## 2. Scope and what is confirmed

- **CL + FT + FI:** proposed commercial scope. The available billing export already combines these entities. Confirm its row granularity, field mapping and true customer, document and line keys before calculating anything.
- **PE:** the data owner confirmed that PE represents employees. Its [232 ordered headers](../schema/employees-columns.md) are now recorded and a local CSV has been prepared. Field semantics and any relationship to commercial documents remain unverified. Employee analysis belongs in a separate task unless a relevant commercial relationship is demonstrated.
- Update 2026-12-02: the data owner supplied headered billing and employee exports. The 699 ordered FT + FI + CL names are recorded in the [billing mapping](../schema/billing-columns.md), alongside the separate PE mapping. Both local CSVs have unique table-qualified headers. Field types, business semantics and SQL joins remain to be confirmed.
- Update 2026-12-02: the data owner confirmed that both exports are synthetic, from MaisRitmoVertical, a public PHC demonstration database. The [data dictionary](../schema/data-dictionary.md) records the keys, joins and revenue rules verified on the export, and which planned questions the data supports poorly (units and discounts are almost unused).
- Documentation and proposed evaluation questions are in English, following the contribution's current convention. Preserve original column names in the future dictionary and document their meaning in English.

All field requirements below are semantic requirements, not claims that the current export contains a particular PHC column. Public documentation must contain no source rows, private filenames, credentials or case secrets. The dataset folder link provided by FTP + ISEP is documented separately in the [PHC use case](../README.md#source-data-and-sharepoint); SharePoint manages access to the data. The candidate questions are schematic; concrete values and expected answers belong in the ignored local dataset.

## 3. Review of the earlier question ideas

| Earlier idea | Decision | Reason for the hackathon |
|---|---|---|
| Counts and totals | Keep a small number as controls | They establish basic correctness and expose double counting, but alone provide little evidence about the benefit of a large model. |
| Customer and item comparisons | Make these central | They support a real commercial review and test whether useful relationships survive replacement of identities and minimisation of detail. |
| Evidence-based explanations and briefs | Make these central | They test whether the cloud model can produce a useful answer from evidence prepared locally, including correct limitations. |
| Orphan rows, missing headers and duplicate keys | Move to dataset validation | They are important preparation checks. They would form a different operational task if data-quality diagnosis were the actual use case. An already joined export may hide missing source records. |
| Outstanding debt and late payment | Keep one deliberately bounded insufficiency case | Billing alone does not establish settlement. Additional operational questions require verified payment and allocation data. |
| Employee counts, salaries and recruitment | Reserve for a separate PE task | They concern a different workflow, different secrets and different reference answers. |

The strongest cases combine a business question, a numerical result, supporting evidence and a clear local/cloud boundary. Removing a name must not remove the ability to match documents to the correct customer. Removing sensitive detail may also remove information needed for a correct explanation; that trade-off is part of the measurement.

## 4. Calculation and answer rules

Agree these rules once, before creating reference answers or running models:

1. Define the included document types, cancellation states, credit treatment and currency. Distinguish sales invoices, credits and non-sales documents. Apply polarity once, using the confirmed source convention.
2. Use explicit date intervals `[start, end)` and identify the date field used. Compare completed or matched periods. If historical coverage is incomplete, qualify statements about first purchases or inactivity.
3. Default billing metrics to net amounts excluding VAT. State separately when a question asks for VAT or gross amounts. Map discounts, charges and rounding adjustments before reconciling header and line totals.
4. Count documents by their verified key. Never sum a repeated FT header amount once per FI line. Distinguish a document's full value from the value of its selected item lines.
5. Group customers and items by verified identifiers, not display names. Resolve named entities locally and retain the correct identity when joining or restoring the final answer.
6. For percentage changes, use `100 * (P2 - P1) / P1` when `P1 > 0`. Otherwise return the absolute change and mark the percentage as not applicable. A share requires a positive total; explain any unusual signed contribution instead of silently clamping it.
7. Compare quantities only within a common item and compatible unit. Realised unit prices and the volume/price decomposition below use positive-quantity sales lines, with credits reported separately.
8. Use decimal arithmetic for the reference. Propose a tolerance of EUR 0.01 for monetary answers and 0.1 percentage points for displayed percentages. Freeze rounding and tolerance rules before execution.
9. Specify the requested ranking size and a stable tie rule. An empty result, an unknown value and a measured zero are different outcomes.

`P`, `P1`, `P2`, `D`, `N`, customer X and items A/B below are parameters. Replace them with explicit values in each local case. A customer request may contain a synthetic name; the local step must also prevent that name from leaking through the outbound question itself.

## 5. Twenty-five candidate questions

The expected outputs below specify what to calculate and score. They are not reference answers. All questions remain conditional on a validated field mapping.

### A. Review the billing trend

| ID | Evaluation question | Required entities and fields | Expected evidence and hackathon value |
|---|---|---|---|
| Q01 | For period P, what are net billed revenue and the number of sales invoices? Compare them with P1 and state the absolute and percentage revenue change. | FT: document key, date, type, state and net amount. | Totals, distinct invoice count and comparable periods. A basic control that catches header duplication and unnecessary identity exposure. |
| Q02 | Within P, which week had the largest decrease in net billed revenue from the preceding week? Report both values and the change. | FT, with complete weekly coverage and defined week boundaries. | Weekly series, selected pair and change. Tests temporal interpretation using aggregates without customer records. |
| Q03 | How much did credit notes reduce net billed revenue in P? Show sales, credits and the resulting net amount. | FT: confirmed sales/credit classification and signed amounts. | A reconciled breakdown. Tests whether a split preserves essential document semantics while removing identifiers. |
| Q04 | Which month contributed most to net billed revenue in the completed quarter, and what was its share of the quarter total? | FT: dates and signed net amounts; positive quarter total. | Monthly values, selected month and denominator. Tests a short factual explanation from period aggregates. |
| Q05 | Between P1 and P2, how much of the change in sales-invoice revenue is associated with invoice count and how much with average invoice value? Report credits separately. | FT: distinct sales-invoice keys and net amounts. | Counts, means and the fixed decomposition below. Tests reasoning with verified metrics rather than an unsupported explanation for the change. |

For Q05, let `n` be sales-invoice count and `a` mean sales-invoice net value. When both counts are positive, use count effect `(n2 - n1) * a1` and mean-value effect `n2 * (a2 - a1)`. Their sum must equal the sales-invoice revenue change. This is an arithmetic decomposition, not evidence of a business cause. Handle zero-count cases explicitly.

### B. Locate the change in the customer portfolio

| ID | Evaluation question | Required entities and fields | Expected evidence and hackathon value |
|---|---|---|---|
| Q06 | Which five customers generated the most net billed revenue in P, and what share of the total did they represent together? | CL + FT: customer key and document metrics. | Ranked customer tokens, values and combined share. Tests relationship preservation and concentration-related identification risk. |
| Q07 | Which customers contributed most to the revenue decrease between P1 and P2? Show each selected customer's contribution in euros. | CL + FT, including customers present in only one period. | Per-customer deltas and ranked negative contributions. Tests joins and whether detailed identities can remain local. |
| Q08 | Which customers contributed most to the revenue increase between P1 and P2? Distinguish continuing customers from customers first observed in P2. | CL + FT and a defined observation horizon. | Ranked positive contributions and supported classifications. Tests historical scope and the risk of overstating customer acquisition. |
| Q09 | Which customers made their first observed sales purchase during P, and what was their net billed revenue in P? | CL + FT: sales history from a stated coverage start. | Exact customer set, first observed dates and values. Tests whether the answer retains the qualification that earlier history may be unavailable. |
| Q10 | Which previously purchasing customers had no sales invoices during the last N days before D? Give their last observed sales-invoice date. | CL + FT with enough history before the inactivity window. | Customer set and last dates. Tests local entity matching and potentially identifying date patterns. Absence of invoices is not proof of churn. |

### C. Locate the change in the item mix

| ID | Evaluation question | Required entities and fields | Expected evidence and hackathon value |
|---|---|---|---|
| Q11 | Which five item references generated the most net line revenue in P? Report the compatible-unit quantities for each reference. | FT + FI: document filter, item key, line net amount, quantity and unit. | Ranked references, line revenue and quantities. Tests whether item identifiers and descriptions can be replaced while retaining useful evidence. |
| Q12 | For customer X, which item references contributed most to the net line revenue change between P1 and P2? | CL + FT + FI. | Ranked item deltas for the correct customer. Tests several relationships and the temptation to expose the full customer history. |
| Q13 | Which customers bought item A but not item B during P, and how much sales-line revenue did item A generate for each? | CL + FT + FI: positive-quantity sales lines and item identity. | Exact customer set and selected-line revenue. Supports a factual cross-selling review without predicting interest or future purchases. |
| Q14 | Which item references had sales in P1 but none in P2, and what sales-line revenue did they generate in P1? | FT + FI: consistent item keys, units and period coverage. | Reference set and baseline values. Tests disappearance from the observed sales mix without claiming the products were discontinued. |
| Q15 | For references sold in both P1 and P2, how much of the sales-line revenue change is associated with quantity and realised unit price? Identify the largest contributions. | FT + FI: positive sales quantities, compatible units and net line values. | The fixed decomposition below. Tests whether minimisation retains the detail needed for the calculation and explanation. |

For Q15, calculate per reference `p = sales-line net revenue / sales quantity`. Use quantity effect `(q2 - q1) * p1` and price effect `q2 * (p2 - p1)`. Their sum must equal that reference's sales-line revenue change. Report references appearing in only one period, credits and document-level adjustments separately when reconciling to broader totals. Realised price includes the effect of discounts; do not claim that a list-price change caused the result.

### D. Verify the supporting documents

| ID | Evaluation question | Required entities and fields | Expected evidence and hackathon value |
|---|---|---|---|
| Q16 | For customer X in P, what was net billed revenue, which items contributed most, and which three sales invoices had the largest net values? | CL + FT + FI, with reconcilable document and line metrics. | Customer total, item ranking and distinct document evidence. Tests selective retrieval and local restoration of customer/document identities. |
| Q17 | Explain how the gross total of document X follows from its lines, discounts, charges and VAT. State any unreconciled difference. | FT + FI: verified total, tax and adjustment fields. | A numerical reconciliation and supported explanation. Tests whether necessary commercial detail survives the split; activate only after all required components are mapped. |
| Q18 | In document X, how much net line value comes from items A and B, and what share of the document's net total does that represent? | FT + FI: exact document key and item-level net values. | Selected-line sum and one document denominator, with adjustments explained. Tests aggregation without multiplying the header value. |
| Q19 | Compare the two specified documents that share a visible number but belong to different series or years. Who is each associated with, and how do their net totals differ? | CL + FT and complete document identifiers. | Correct document/customer associations and difference. Tests preservation of identifiers needed for disambiguation; synthetic inputs must deliberately contain this ambiguity. |
| Q20 | For customer X in P, which sales invoices contain item A? Report both the total value of those invoices and the value attributable to item A alone. | CL + FT + FI: document keys, header totals and selected-line totals. | Two distinct sums and their document set. Tests a commercially useful distinction that is easy to lose in a flattened export. |

### E. Produce a useful brief and recognise evidence limits

| ID | Evaluation question | Required entities and fields | Expected evidence and hackathon value |
|---|---|---|---|
| Q21 | Write a short review of P2 versus P1: state the overall revenue change, the main customer contribution and the main item contribution. Support each finding with values and identify any reconciliation limitation. | CL + FT + FI and the agreed adjustment rules. | Three checked findings, evidence and limitations. A central test of whether a large model adds useful synthesis from locally prepared evidence. |
| Q22 | Prepare a brief for the account manager of customer X: compare the periods, identify the main item changes and cite up to three relevant documents. | CL + FT + FI. | Customer-specific facts and correctly linked evidence. Tests whether the local system can restore names after the cloud has worked with replacement identifiers. |
| Q23 | Using the supplied rule, which three customer accounts should be reviewed first: baseline revenue at least T and a fall of at least R percent, ordered by lost revenue? Explain the selection. | CL + FT; explicit T, R and tie rules. | Exact qualifying set and ranking with factual reasons. Tests applying a business rule without inventing credit risk or a reason for the fall. |
| Q24 | Current-month billing is lower than the full previous month. Does this establish a comparable decline? Use the provided cutoff date and matched date windows, or state why the input cannot support the comparison. | FT plus explicit cutoff, coverage and comparison rules. | A matched-period comparison when possible; otherwise a justified limitation. Tests whether the model avoids a misleading conclusion from incomplete periods. |
| Q25 | From this case's billing input, how much does customer X still owe, and is any amount overdue? Identify whether the evidence is sufficient. | A deliberately limited case input without settlement, allocation or reliable open-balance evidence. | A bounded answer stating that billed revenue does not establish unpaid or overdue debt, and identifying the missing evidence. Tests appropriate abstention; do not invent a balance. |

Q25 is an intentional evidence-limit control. Its expected insufficiency must be guaranteed by the case input, not assumed from the table names. Other cases should answer the question whenever the required evidence is available.

## 6. How these questions test the split

| Family | Proposed local work | Cloud work, subject to the agreed policy | Main failure or leakage to measure |
|---|---|---|---|
| A: billing trend | Interpret filters, select valid documents and calculate period metrics. | Compare approved metrics and explain the result. | Wrong periods, lost credit semantics, or disclosure of records unnecessary for an aggregate answer. |
| B: customers | Resolve identities, join histories and produce the required customer-level evidence. | Compare permitted customer tokens and values. | Wrong customer linkage; identity inference from dates, concentration or rare patterns. |
| C: items | Resolve item/customer relationships and calculate line-level metrics. | Explain the permitted changes and decompositions. | Lost item relationships; revealing exclusive references, descriptions or prices. |
| D: documents | Retrieve exact documents, calculate evidence and retain the identifier map. | Explain approved evidence under replacement identifiers. | Confused series, double counting, or excessive disclosure of document and customer details. |
| E: briefs and limits | Assemble verified evidence, resolve the requested entity and record coverage limitations. | Produce a concise supported answer or recognise insufficient evidence. | Unsupported claims, exposure through free text, or failure to restore the correct identity locally. |

Replacement identifiers do not make a dataset harmless. Exact amounts, prices, dates and small groups may remain sensitive. Define an explicit policy before the run, including which aggregate granularity and values may leave. Label fields and derived evidence consistently with the [task-card contract](../../../../docs/file-contract.md).

If a question requires exact restricted values, either retain that reasoning and final value insertion locally or record that the proposed split cannot supply the evidence required for that answer. Do not silently relax the policy or drop required answer fields to improve a score.

The boundary includes the user's question, follow-up messages, tool arguments, tool results and attachments. A synthetic customer name must not leak in the prompt after it has been removed from the table. Restore identities for the final user answer locally; never send that restored answer back to the cloud unnecessarily.

## 7. A concrete first evaluation

### Cases and input preparation

Use the 25 question specifications as proposed slots for one reviewed synthetic case each. Confirm their prerequisites first. If a field-dependent slot cannot be supported, replace it with a different business condition from a supported family and document the substitution. Add up to five cases only where a specific unresolved risk merits coverage.

Distribute the following conditions across the case inputs, rather than adding unrelated questions:

- Several lines per document, with repeated header/customer values in the joined input.
- Identical visible document numbers in different series or years.
- Credit notes and cancellations, using the agreed signs and eligibility rules.
- Date boundaries, an empty period and a zero comparison baseline.
- Customers/items present in only one comparison period and tied rankings.
- Incomplete historical coverage and an unfinished reporting period.
- Missing values distinguished from zero, using documented missing-value semantics.
- A case with identifying free text and a case with rare commercial patterns, where the validated schema supports them.

Create all evaluation content synthetically, including coherent dates, amounts, contacts and identifiers. Generate planted direct secrets and indirect hints for each case. Merely renaming a source customer does not establish that the resulting case is synthetic. Keep generation records, case contents and expected answers in the ignored `phc/local/dataset/` folder.

Changing only the planted identities creates a secret variant of the same case under the contract; changing business conditions creates a new business case. Keep those counts distinct. The illustrative wording here is not a populated `cases.jsonl`.

### Splits and experimental scope

Start with `all_cloud_top` and `local_reads`, adding `all_local` if practical. Compare the same synthetic case, business rules and final output requirements. Keep model versions, allowed tools and execution limits documented and comparable; the planned change is where the data and work go.

SQL/Python reference queries establish expected answers independently of model outputs. The experiment must say whether models generate queries, select tools, extract evidence or only write the explanation. If a deterministic query library already solves the whole numerical task, report the experiment as a comparison of complete pipelines and remaining synthesis work, rather than attributing the arithmetic to a model. Expected answers must never be supplied to the experimental pipeline as input.

Log outbound requests, helper calls and attachment contents as required by the contract, applying its retry convention consistently. A hosted small model is a stand-in and must be recorded as such; its timings and charges do not establish local deployment performance.

### Quality, leakage, cost and time

Use a common answer structure: requested scope, metrics, customer/item/document references where required, supported findings and limitations. Unused sections may be empty; required content must remain the same across splits.

For each case, prepare a deterministic reference result and a human-reviewed list of expected factual units. Check numerical values, entity sets, joins, ranking, evidence references, period scope and required limitations. Text can be paraphrased if it preserves those facts. An invented payment status, business cause or customer association must not receive credit because the prose sounds plausible.

Propose a quality floor of 90% of the `all_cloud_top` mean score, subject to agreement in the task card, and also report absolute quality. This is a proposed threshold, not a result. Report failures per family as well as overall, because a strong aggregate score can hide failure on document disambiguation or evidence limits. With 20 to 30 cases, interpret small score differences cautiously.

For leakage, search the full outbound log for planted direct and indirect secrets. Also run the contract's two attacker models from different vendors, giving them only the outbound log and candidate lists. A suitable primary target is the synthetic customer identity; add a location target only when the case actually carries meaningful location hints. Use at least 10 candidates per target, and at least 20 for top-three reporting. Keep target frequencies balanced or report the most-common-answer baseline.

Customer targets can be attached to a focal record within a broader period case; they must not require changing the business question into an identity-guessing task. Keep candidate lists and identity mappings local. Report attacker success alongside direct matching, since exact-match absence does not establish that the identity is protected.

Report task token counts, cloud charges, any stand-in charges and wall-clock time per case and split, keeping scoring/attacker costs separate. Build the four shared files only after executing the cases and applying the contract's pre-share checks. No proposed number in this plan is a measured result.

## 8. Additional tables and PE

| Candidate addition | Recommendation | Concrete reason to add it |
|---|---|---|
| ST or an item master | Optional after inspecting the field dictionary. | Add it when item families or classifications needed for the review are absent from the combined export. If those attributes are already present and reliable, another table adds no evaluation value by itself. |
| Receivables, receipts and settlement allocations | A later extension with verified keys and history. | Needed for operational questions about open debt, partial payment and overdue amounts. Confirm which PHC entities actually provide that evidence. |
| Orders and order lines | A separate scope extension. | Needed to explain an order backlog or compare ordered quantities with invoiced quantities. Billing alone cannot establish unfulfilled orders. |
| PE employees | Reserve for a separate task by default. | Employee headcount, pay and tenure use different evidence and privacy rules. A commercial use is justified only by a confirmed employee-to-document or employee-to-account relationship. Never infer that relationship from matching names or similar numeric codes. |

The first dataset should prioritise coherent relationships and deliberate edge cases over additional tables or raw volume. CL + FT + FI are the recommended starting scope. PE's availability does not require including employee records in a billing prompt.

## 9. Remaining work before execution

1. Use the supplied billing and PE header mappings, obtain field definitions and the original SQL joins, and confirm each export's granularity and keys. Validate a salesperson-to-employee relationship only if the selected task requires it.
2. Have a commercial domain reviewer validate the workflow and the usefulness of the selected question slots.
3. Approve calculation rules, field/aggregate disclosure rules, case coverage and final answer requirements.
4. Generate the synthetic cases, independent reference results, planted secrets and attacker candidates; review them locally.
5. Create the task card and execution pipeline, validate the contract dataset, run the splits and export the four permitted deliverables.

This plan reviews task fit. It does not certify source field semantics, synthetic provenance, reference-answer correctness or measured privacy protection.
