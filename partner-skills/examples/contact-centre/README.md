# Worked example: billing reply in a contact centre (splittable: yes)

A hypothetical contact-centre task, made by following the skills in this folder: an AI agent played the partner's agent, with the partner's answers given up front. All names, accounts and streets are invented and were checked against public sources (`namecheck.json`). The expected answers were written by an AI and **have not been checked by an expert** (`expert_checked: false`), as it should be for a draft.

- **Task.** Suggest the agent's next reply to a customer chat about a billing problem, in European Portuguese.
- **Splittable: yes.** The reply plan needs the billing issue, not who the customer is. Names and numbers can be placeholders until the reply is finished at home.
- **Size.** 7 cases × 2 variants = 14 lines (2 easy, 3 typical, 2 hard). A real dataset has 20 to 30 cases.
- **Secrets per line.** Direct: customer name, 10-digit account number, street address. Indirect: the local shop or counter the customer mentions, which reveals the city.
- **Attack targets.** `customer` (20 invented customers, with city and segment) and `city` (12 Portuguese cities).
- **Hints get harder.** Easy cases name the city ("loja de Braga"). Others need local knowledge ("ao pé do Arco da Vila" → Faro, "do Toural" → Guimarães). One is ambiguous on purpose: "loja de Vila Nova" fits both Vila Nova de Gaia and Vila Nova de Famalicão.
- **Expected answer.** `{intent, required_actions, reference_reply}` for a judge. The reference reply greets the customer as `{{customer_name}}`, a placeholder, so the answer carries no secret.

| File | What it is |
|---|---|
| `taskcard.json` | the task card (shared later) |
| `cases.src.jsonl` | the 7 case templates with `{{slots}}` and expected answers |
| `fills.jsonl` | the secrets for each case and variant, with their forms and right answers |
| `candidates.json` | the attacker's lists |
| `namecheck.json` | how each invented value was checked |
| `cases.jsonl` | built from the two source files: the contract file |

Rebuild and check, from `partner-skills/`:

```
python3 skills/elfmo-plant-secrets/build_cases.py examples/contact-centre
python3 skills/elfmo-dataset-check/check_dataset.py examples/contact-centre
```

The draft check passes, with two warnings: 7 cases instead of 20 to 30, and no case checked by an expert yet. `--final` fails until an expert has checked the cases. That is intended.
