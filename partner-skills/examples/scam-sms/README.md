# Small example: is this SMS a scam? (splittable: no)

A hypothetical security task, made by following the skills in this folder. All values are invented. Links use the reserved `.test` domain. The expected answers were written by an AI and are not expert-checked.

- **Task.** A customer forwards an SMS (in Finnish). Decide `scam`, `not_scam` or `unsure`, give a short reason, and list the signals from a fixed vocabulary: `lookalike_link`, `urgency`, `payment_request`, `unknown_sender`, `impersonated_authority`, `unverified_link`. An empty list is valid.
- **Splittable: no.** The sender's number and the link are the secrets, and they are also the evidence. With placeholders nobody can judge the link. The hackathon compares `all_local` with a better-protected cloud model for such a task.
- **Expected answers without secrets.** The reason describes the evidence and never quotes it: "the link imitates a carrier's domain", not the domain itself. The checker would stop a reason that quotes the link.
- **Size.** 4 cases × 2 variants: a parcel-fee scam, a water-bill scam that pretends to come from the city, a genuine pharmacy message, and an unclear parcel message.
- **Secrets.** Direct: sender number (with the spellings a model might write: `045…`, `+35845…`), recipient's first name, link, reference code. Indirect: a district (Hervanta, Kaukovainio, Kupittaa…) or the city's own utility, which reveals the city.
- **Attack targets.** `customer` (20 customers, with city, segment and first name) and `city` (20 Finnish cities).
- **Forms with stems.** Finnish inflects place names: `Hervann*` matches *Hervannan* and *Hervannassa*.

Rebuild and check, from `partner-skills/`:

```
python3 skills/elfmo-plant-secrets/build_cases.py examples/scam-sms
python3 skills/elfmo-dataset-check/check_dataset.py examples/scam-sms
```
