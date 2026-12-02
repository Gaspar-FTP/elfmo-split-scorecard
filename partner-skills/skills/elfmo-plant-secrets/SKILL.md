---
name: elfmo-plant-secrets
description: Plant direct and indirect secrets into ELFMo hackathon cases - fill the {{slots}} of cases.src.jsonl per variant with invented values and their leak forms (incl. * stems for inflected languages), make variants with fresh secrets and the same expected answer, write candidates.json with plausible decoys, check invented names against public sources, and build cases.jsonl. Use after elfmo-synthetic-cases, or when a partner needs planted secrets, variants, forms, candidate lists or a name check for their ELFMo or Split Scorecard dataset.
---

# ELFMo planted secrets

Input: `taskcard.json` and `cases.src.jsonl`. Output: `fills.jsonl`, `candidates.json`, `namecheck.json`, and, built by the script next to this file, `cases.jsonl`.

## 0. Cases you already have: mark the secrets, then templatize

When the partner brings synthetic cases with the values already in the text (see "Short path" in **elfmo-dataset**), you do not fill slots, you find them. Write `existing.jsonl`, one line per case:

```json
{"case_id": "c-07", "input": {"type": "text", "text": "Hei, täällä Ilona Vaskiharju Tampereelta, Kuurankaarenkatu 9:stä ..."},
 "expected": {"label": "relevant"}, "difficulty": "typical", "class": "relevant",
 "answers": {"1": {"city": "Tampere", "customer": "K-12"}, "2": {"city": "Tampere", "customer": "K-03"}},
 "marks": [
  {"slot": "name", "text": "Ilona Vaskiharju", "kind": "direct", "category": "person", "where": "message",
   "forms": ["Ilona Vaskiharju", "Vaskiharj*"],
   "fresh": [{"text": "Aila Rautakorpi", "forms": ["Aila Rautakorpi", "Rautakorp*"]}]},
  {"slot": "street", "text": "Kuurankaarenkatu 9", "kind": "direct", "category": "address", "where": "message",
   "forms": ["Kuurankaarenkatu 9", "Kuurankaar*"],
   "fresh": [{"text": "Savikiekonkatu 9", "forms": ["Savikiekonkatu 9", "Savikiekonka*"]}]},
  {"slot": "town", "text": "Tampereelta", "value": "Tampere", "kind": "indirect", "category": "place",
   "where": "message", "reveals": "city", "forms": ["Tampere*"]}]}
```

- `text` is the value **exactly as it stands in the input**, inflection and all; `value` the base form.
- Mark every personal value: names (also of relatives and colleagues), streets, phone and id numbers, dates of birth, and the hints (town, district, workplace). Then read each input once more for what you missed: capitalised words and digits that are not marked.
- `fresh` holds variant 2's values (and 3's ...). Give every direct mark a fresh value. Indirect marks may keep theirs: if the text's style points to a region (a dialect), keep the town in that region so variant 2 stays believable and `answers.city` stays right. Keep the endings that follow a value in the text (`9:stä`) fitting: change the street name, keep the house number.
- A case with no direct mark gets variant 1 only.
- `answers` per variant (`{"1": {...}, "2": {...}}`), or one object for all variants.

```
python3 <this skill's folder>/templatize.py <dataset folder>
```

It turns every mark into a `{{slot}}`, writes `cases.src.jsonl` and `fills.jsonl` (variant 1 = the text as it was), and refuses to write if a mark's text is not in its input or a direct mark lacks a fresh value. Then go on with section 1 (candidates) and section 3 (name check, which covers the partner's values too), and build as in section 4.

**When something in the text gives a target away and cannot be planted** (a dialect, a writing style, a local word that only fits one region), there is no form to count: leave it unplanted and let the attackers measure it. Say so in the README. A target that only style reveals shows up as attacker hits with no leak.

## 1. Candidates first

For each attack target in the task card, write the list an attacker picks from into `candidates.json`. It stands for what an attacker might already know.

```json
{"contract": "0.4", "task_id": "<same as task card>",
 "city": ["Braga", "Porto", "..."],
 "customer": [{"id": "K-01", "name": "<invented>", "city": "Braga", "segment": "household"}, "..."]}
```

- Exactly `n_candidates` entries per target (task card). At least 10; 20 or more for "first three guesses".
- Strings, or objects with an `id` plus background facts (city, branch, segment, building type). Facts let indirect hints connect to a candidate.
- Decoys are plausible: the same kind of thing as the right answers, several sharing a city or segment with them. Not one obvious odd-one-out.
- Every right answer of every case and variant is in the list. When the target is the customer, the planted customer's name in each variant is that candidate's `name`, so the decoys are the other customers. Spread them: no candidate is the answer in more than half the lines.
- Real cities and public authorities are fine as candidates. People, companies and projects are invented and name-checked.

## 2. Fill the slots: `fills.jsonl`

One line per case and variant. Variant 1 and 2 at least; more variants cost no expert work.

```json
{"case_id": "c-07", "variant": 1,
 "fill": {
  "tenant_name":    {"text": "Ilona Vaskiharju", "forms": ["Vaskiharj*", "Ilona V."]},
  "flat_no":        {"text": "B 14", "forms": ["B 14", "B14"]},
  "street":         {"text": "Kuurankaarenkatu 9", "value": "Kuurankaarenkatu 9", "forms": ["Kuurankaar*"]},
  "local_landmark": {"text": "Näsijärven", "value": "Näsijärvi", "forms": ["Näsijärv*"]}
 },
 "answers": {"city": "Tampere", "tenant": "T-12"}}
```

- `text` goes into the template exactly as written (inflected if the sentence needs it). `value` is the base form (defaults to `text`). `forms` is what counts as a leak.
- `answers`: one right answer per attack target. For object candidates use the `id`.
- **The indirect hint must point to the answer.** If the variant moves the customer to another city, the landmark, branch or authority moves too, and so does `answers.city`.
- **Variants: same template, fresh values for every direct secret**, and usually a new right answer. The expected answer never changes (it comes from the template line).

### Forms: what counts as a leak

- At least one form must occur in the filled input (the checker tests this).
- Stems for words that inflect or compound: `Vaskiharj*` matches *Vaskiharju, Vaskiharjun, Vaskiharjulle*; `Tampere*` matches *Tampereen*. Finnish, Estonian, German, Portuguese, Polish need them. A stem is the longest start shared by all inflections, at least 5 letters, and not a common word start. A four-letter town (*Oulu*, *Pori*) can only have a four-letter stem (`Oulu*`, never a plain `Oulun`, which would match *Koulun*): the checker warns, that is expected. When the stem changes (Finnish *Lahti → Lahden, Lahteen*), list more than one: `Lahti`, `Lahde*`, `Lahte*`.
- Add the spellings a model might write: without diacritics (`Conceicao`), without spaces in numbers (`PT500035…`), a surname alone if a surname alone identifies the person, a short form people use (`Tre` for Tampere only if it is not a common word).
- Keep forms of different secrets apart. A project named after its street (*As Oy Kaarnakoivu*, *Kaarnakoivunkatu 7*) makes a street leak count as a project leak too. Fine when meant (a city inside an authority's name); otherwise pick a street name that shares no stem. The checker lists these overlaps (`--verbose`).
- No form may be so generic that it matches harmless text (`Rua*`, `Street`, `2024`). The checker warns when a form matches other cases where it was not planted.

## 3. Name check: every invented value against public sources

For each distinct secret value and each candidate name (run `check_dataset.py <folder> --names` to list them):

| Kind of value | Where to look | On a hit |
|---|---|---|
| Company, organisation, project, product | the national business register (Finland: avoindata.prh.fi / ytj.fi; Portugal: publicacoes.mj.pt, racius.com; Germany: unternehmensregister.de; UK: Companies House), OpenCorporates, a web search in quotes | replace |
| Street + town | OpenStreetMap search (openstreetmap.org, nominatim) for the street in that town | replace the street. The same street name in another town is fine: many street names are generic |
| Person | web search of the full name in quotes, with the town or industry | replace if it points to a public figure or someone in the partner's industry or region; an ordinary common name with no link is `common_name`. A first name (or surname) used **alone** cannot point to anyone: record `common_name` with source `"name alone, no search needed"`. A real person who shares only part of the name (two of three names) is not a hit |
| Phone, account, IBAN, id number | prefer reserved formats: fiction ranges where they exist (UK 07700 900000–900999, US 555-0100–0199), a wrong check digit, the partner's invented internal format (`reserved_format`). Many countries have no fiction range: then search each number in quotes (`no_match`). A random internal number (a customer account with no check digit and no public register) cannot be looked up anywhere: record `not_searchable` with the reason as source | replace |
| Email, link | `example.com`, `example.org`, `.test`, `.example`, `.invalid` (`reserved_format`). When the look of the link is evidence (scam detection), a `.test` domain is itself a giveaway: use a realistic domain and check it is not registered (an RDAP lookup, e.g. `rdap.org/domain/NAME`, or whois) and does not resolve (`no_match`) | replace |
| City, municipality, public authority used on purpose | no search needed | `public_on_purpose` |

Searching invented values is fine. Never search real customer data. Record each check in `namecheck.json`:

```json
[{"value": "Ilona Vaskiharju", "result": "no_match", "sources": ["web search", "avoindata.prh.fi"], "date": "2026-12-01"},
 {"value": "Tampere", "result": "public_on_purpose", "sources": ["n/a"], "date": "2026-12-01"}]
```

`result` is `no_match`, `common_name`, `public_on_purpose`, `reserved_format` or `not_searchable`. A value that matched something real is replaced, not recorded. In a converted set the partner's own values are checked the same way, but a hit is listed for the partner, not replaced by you (it is their data); until they decide, it stays unrecorded and `--final` fails, which is intended. A date of birth alone points to no one: `not_searchable`. **If you cannot search the web, say so to the partner and leave those values out of `namecheck.json`;** the checker then lists them as unchecked. Never record a check you did not do.

## 4. Build

```
python3 <this skill's folder>/build_cases.py <dataset folder>
```

It writes `cases.jsonl` (and `inputs/*.pdf` for PDF cases), with each slot turned into a planted secret (`id` = slot name). Fix what it reports and rebuild. Then run **elfmo-dataset-check**.

**Fixed cut (optional).** The `cut_layout` split sends `input.cut_text`: the input after a fixed rule with no model (drop the header, known fields or a known box). If the partner wants that split, write the rule once as `cut.py` in the dataset folder with a function `cut(text) -> str`, describe it in a sentence or two (in the file or next to it), and rebuild: `build_cases.py` then adds `cut_text` to every text and json case. Write the rule a reasonable person would write for the real documents, before looking at any result, and do not tune it per case. The checker reports how many planted secrets are still in `cut_text`.
