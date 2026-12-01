# Questions and evaluation

The reviewed proposal is in [PHC hackathon question plan](hackathon-question-plan.md): 25 candidate questions within one commercial billing-review task, with business purpose, required evidence, local/cloud responsibilities and evaluation criteria. It also explains which earlier ideas belong in dataset validation or a separate employee task.

The questions are written in English. Field mappings, synthetic case inputs and reference answers still require validation; this is not an executed or validated benchmark.

## Question families

- Review billing trends and credit-note impact.
- Locate changes and concentration in the customer portfolio.
- Explain changes in the item mix using verified metrics.
- Retrieve and reconcile the supporting documents.
- Produce evidence-based briefs and recognise evidence limits.

The data owner confirmed that PE represents employees. Employee analysis is reserved for a separate task unless a relevant commercial relationship is verified. Do not assume that payment, outstanding balance, due date or employment fields exist or support a proposed question without checking the schema.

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
