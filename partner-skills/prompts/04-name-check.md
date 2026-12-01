# Step 4: check that the invented values are not real

Every invented name, company, address, number and domain must not match a real one. First list them:

```
python3 partner-skills/skills/elfmo-dataset-check/check_dataset.py elfmo-dataset --names
```

(If `cases.jsonl` does not exist yet, run the build command from the [README](README.md) first.)

## With a chat assistant that can search the web

Copilot, Gemini and ChatGPT with search can do this. Paste the list in batches of about 15:

```
Check each of these invented values against public sources, so that none of them matches a real person, company, product, street address, phone number or web domain in [country].
- Companies, organisations, projects, products: the national business register ([e.g. Finland avoindata.prh.fi; Portugal publicacoes.mj.pt; Germany unternehmensregister.de; UK Companies House]), OpenCorporates, and a web search in quotes.
- Street + town: OpenStreetMap.
- People: a web search for the full name in quotes, with the town or industry. A hit is a problem if it is a public figure or someone in our industry or region. A common name with no such link is fine. A first name or surname used alone cannot point to anyone: give it result common_name with source "name alone, no search needed".
- Phone numbers, account numbers, domains: search them; a domain must not be registered. A random internal account number that no public source lists is not_searchable (say why in sources).
Real cities and public authorities on the list are there on purpose; mark them public_on_purpose without searching.

For each value give one JSON object: {"value": "<value>", "result": "no_match|common_name|public_on_purpose|reserved_format|not_searchable", "sources": ["<where you looked>"], "date": "<today>"}. If a value matches something real, do not give a JSON object for it: say so, and propose a replacement. Only report searches you actually did.

[paste the list here]
```

Replace any value that matched something real, in `fills.jsonl` and `candidates.json` (or ask the assistant to give you the corrected lines), and check the replacement too. Put all the objects in one list in `namecheck.json`:

```json
[{"value": "Marta Quintela", "result": "common_name", "sources": ["web search"], "date": "2026-12-01"},
 {"value": "Braga", "result": "public_on_purpose", "sources": ["n/a"], "date": "2026-12-01"}]
```

## Without web search

Do it by hand for the companies, streets and projects at least: the register and OpenStreetMap take a minute each. Leave out of `namecheck.json` anything you did not check; the checker lists it as unchecked, and that is the honest state.
