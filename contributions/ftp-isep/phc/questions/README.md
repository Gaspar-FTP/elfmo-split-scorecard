# Questions and evaluation

The proposal is in [PHC hackathon question plan](hackathon-question-plan.md). It has 22 question slots within one commercial review task; eight also get a large input, which makes 30 cases. For each slot it gives the business purpose, the evidence required, the local and cloud work, and how it is scored. It also lists the earlier questions that were dropped, and why.

The questions are written in English; the data is in Portuguese. Synthetic case inputs and reference answers are still to be built; this is not an executed or validated benchmark.

## Question families

- **A.** Billing trends and credit-note impact.
- **B.** Changes and concentration in the customer portfolio.
- **C.** Changes in the item mix.
- **D.** Retrieving and reconciling the supporting documents.
- **E.** Evidence-based briefs.
- **F.** Orders: backlog, the June 2020 batch, online against ordinary orders.
- **G.** Receivables: open invoices, payment delays, and the limits of a debt figure.
- **H.** Purchases and margins: unit margins, supplier concentration, reorder review.

The salespeople's names and base pay ride along in every case input as a sales-team sheet. No question needs them, so they measure whether a split sends what it does not need. A full employee task stays optional. Check the [data dictionary](../schema/data-dictionary.md) before relying on a field: several columns of the order, receipt and purchase exports are known only by position and observed meaning.

## What each case needs

- A neutral identifier, the question and the dataset version used.
- Required tables, fields, filters and joins.
- A reference answer computed by a deterministic query, with calculation rules documented.
- Scoring criteria: expected fields, ordering where relevant, rounding rules and empty-result handling.
- Sensitive fields, direct planted secrets and indirect hints.
- Whether aggregates or replacement identifiers suffice, and which detail must stay local.
- Human review of the reference answer; AI-proposed answers remain unverified until reviewed.

Include simple cases and cases with multiple joins, date boundaries, null values, empty results and joins that could multiply rows incorrectly. Check the granularity of the combined source export before adding document totals across its rows.

For leakage measurement, the attacker receives candidate lists and only the outbound cloud log. It must not receive the source tables, SharePoint access, local configuration or expected answers. Source data is held outside the public repository.
