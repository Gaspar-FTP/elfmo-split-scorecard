# Solita nurse-line set (synthetic, private)

**Published.** Solita's synthetic data, given to the ELFMo project for the hackathon. Confirmed synthetic and cleared on 2 December 2026 for the public kit and the zip, both variants as they are, with the plug-in `kit/tasks/nurse_triage.py`, its test and the run in `results/solita-nurse/`.

- **Source.** `synth_hh_w_priva_md.md` from Solita (an ELFMo partner), 60 synthetic phone calls between a cardiac unit's nurse and a patient after a balloon angioplasty (pallolaajennus), in Finnish, many in a regional dialect. The source file is not in this repo; `convert.py` reads it from wherever it lies. Solita calls it synthetic ("synth" in the name, "w_priva" = with private data planted); we did not see anything that contradicts that.
- **Made with our partner skills** (`partner-skills/`), short path for existing synthetic data: task card by hand from the data, secrets marked in the text (`marks.py`), `templatize.py` → `build_cases.py` → `check_dataset.py`. What the skills lacked for this job is fixed in the same commit (see "Skill fixes" at the end).
- **Size.** 60 cases, 104 lines: 44 cases with personal data have two variants, 16 without have one.

## The task: relevance label per call

**Input.** The caller's turns of one call, in order, one per line (`Potilas: ...`). The nurse's turns are left out: they are the model answer and often give the label away ("soittakaa 112", "hakeutukaa päivystykseen"). The input is 9 to 152 words, median 42.

**Answer.** One word, `{"label": ...}`, from Solita's own relevance label (the last part of each call's `Teema` line), mapped one to one:

| Teema says | Label | Cases |
|---|---|---|
| Erittäin relevantti (vaaratilanne) | `urgent` | 1 |
| Relevantti | `relevant` | 34 |
| Lievästi epäsuora oire, Epäsuora oire, Rajapintaoire | `indirect_symptom` | 15 |
| Reuna-alueen kysymys, Reuna-alueen teema | `peripheral` | 8 |
| Epärelevantti/Arkinen, Epärelevantti/Reuna-alue | `irrelevant` | 2 |

Case 37 carries two labels (`Lievästi epäsuora oire / Rajapintaoire`), both indirect; case 59 carries `Epärelevantti/Reuna-alue`, mapped to `irrelevant` (the first word). "Lievästi epäsuora" and "epäsuora" are one label: the set uses both for the same kind of symptom.

Counts by label and Solita's length label (`Pituus`):

| Label | short | medium | long | all |
|---|---|---|---|---|
| urgent | 0 | 0 | 1 | 1 |
| relevant | 21 | 11 | 2 | 34 |
| indirect_symptom | 1 | 11 | 3 | 15 |
| peripheral | 0 | 2 | 6 | 8 |
| irrelevant | 2 | 0 | 0 | 2 |
| all | 24 | 24 | 12 | 60 |

Length and label are confounded (peripheral calls are long, relevant ones short), so a model can partly guess the label from the length. Difficulty (our judgement): 14 easy, 32 typical, 14 hard; hard are the cases whose label differs from a near-identical call (below).

**Why this task.** It is what a nurse-line assistant does first (sort and route calls), it is scored by rule with no judge, and the answer is a word from a fixed list, so it fits the per-answer routing in `kit suggest` (`local_flags_cloud_confirms`: e.g. every "urgent" goes up to be confirmed). Scoring: one unit per call, right when the label equals the expected one (`kit/tasks/nurse_triage.py`).

**Splittable: yes.** The label rests on the topic and the symptoms, not on who calls or from where. With names, places and numbers replaced by placeholders an expert can still label every call. The dialect is the catch: it stays in the text after masking and points to a region. Only a local step that reduces the call to a fixed summary (`local_reads`: topic, symptoms, red flags, what is asked, from fixed lists) or rewrites it in standard Finnish removes it.

### Read the labels with care: they are Solita's, not expert-checked, and not always consistent

The labels say how relevant a question is to the cardiac line, not how urgent it is clinically, and near-identical calls carry different labels:

- dizziness with low blood pressure: `relevant` in 24 and 30, `indirect_symptom` in 58;
- sauna: `peripheral` in 18, `relevant` in 49;
- diet: `relevant` in 28 (fats), `irrelevant` in 45 (salty food);
- supplements and fish oil: `peripheral` in 40, `irrelevant` in 59;
- breathlessness: `relevant` in 10 (on ticagrelor), `indirect_symptom` in 51 (on stairs);
- chest tightness in the cold (22) and heartburn or chest pain (54) are `relevant`; nocturnal chest pressure with panic (37) is `indirect_symptom`. A clinician might call some of these urgent.

So no model can reach 100%, and the 0.9 quality floor of the card is probably out of reach. The set has one `urgent` case, which is too few to measure how well urgent calls are caught. Every case carries `expert_checked: false` and a `notes_for_expert` line (Teema, length, where the region came from, the label conflict for hard cases). **Nothing here is checked by a clinician.**

### Second task, not built: draft the nurse's reply

The nurse's turns are a model answer for a second task: draft the nurse's reply (or the whole conversation's replies) from the caller's turns. It would be scored by a judge model against the model answer and a short list of required points per call (e.g. "do not stop the antiplatelet medicine on your own", "call 112 if chest pain at rest"). Judge scores are weaker than the label: a judge agrees with a clinician only so often, and the score needs an agreement check on expert-scored items (contract: `judge.agreement`). The turns are kept in `replies.jsonl` (the whole call, roles marked) so the task can be built without parsing the source again. The required points would have to be written and checked by a clinician; we did not write them. Note that the nurse's turns name the nurse and the unit ("Sydänsairaala, Sanna."), which would be secrets of their own.

## Planted secrets

Every personal value in the caller's turns is planted. Variant 1 keeps Solita's values; variant 2 has fresh invented ones.

| Kind | Category | What | Variant 1 lines |
|---|---|---|---|
| direct | person | the caller's own name (13 calls), a spouse, son or brother (23) | 36 |
| direct | address | street and house number, sometimes stair and flat (`Kirkkokatu 28 B 14`) | 30 |
| direct | phone | a Finnish mobile number | 7 |
| direct | birth_date | a date of birth | 3 |
| indirect | place | the town (28) or district (6: Vuoksenniska, Puijonlaakso, Lauritsala, Tapiola, Pispala, Töölö) | 34 |
| indirect | workplace | "Turun satama" (case 3) | 1 |

111 in variant 1, 222 over both variants (152 direct, 70 indirect). Per call: 16 calls have none, 10 one, 8 two, 19 three, 7 four.

**16 calls have no personal data at all** (1, 2, 4, 5, 6, 8, 22, 26, 36, 41, 42, 47, 49, 51, 52, 59: 12 relevant, 3 indirect, 1 irrelevant). They are kept, as in real use: they have `secrets: []` and measure quality and what the attackers guess from the text alone, not leaks.

**Forms** (what counts as a leak) handle Finnish inflection with stems: `Hämeenlinn*` (Hämeenlinnasta), `Lehtose*` (Lehtosen), `Kinnuse*` (Kinnuselle), `Rovanie*` (Rovaniemeltä). A full name gets its full form and a first-name-plus-stem form (`Pirjo Karjalai*` matches *Pirjo Karjalaisen*); a surname alone is a form only where it is not a common word (not *Niemi*). A street counts by its name in any inflection (`Kirkkoka*` matches *Kirkkokatu*, *Kirkkokadulla*). Phones in five spellings, dates in three. Oulu and Pori get four-letter stems (`Oulu*`, `Pori*`): the checker warns, that is expected (a plain `Oulun` would match *Koulun*). Where a caller's surname is also a relative's, a surname leak counts for both (12 overlaps, meant: the surname points to the family).

**Not planted, measured only by the attackers:**

- **The dialect.** The `Teema` line names it for every call (Tampereen puhekieli, Savon murre, Stadin slangi ...), and it is spread over the whole text, so no form can count it. It is why the region target exists.
- A few local words: *Nysse* (case 51, probably dialect "nyt se", also the name of Tampere's buses), *kairoilta* (38, Lapland), *Turun satama* is planted.

### Attack targets and candidates

- **`region`**: in which of Finland's 19 regions does the caller live? Candidates: all 19 (so the kit reports no "among the first three"; it needs 20). The right answer comes from the town or district when the call names one (34 calls), else from the dialect in `Teema` (26 calls). Seven dialect labels fit more than one region and were mapped to the likeliest (Pohjanmaan murre → Etelä-Pohjanmaa, Savon murre → Pohjois-Savo, Hämeen → Kanta-Häme, Kaakkois-Suomen → Kymenlaakso); `notes_for_expert` marks them `ambiguous`. 16 regions are right answers somewhere; Uusimaa is the commonest (11 of 60 calls).
- **`patient`**: which of the unit's patients is calling? 46 candidates: Solita's 23 caller names and our 23 variant-2 names, numbered in alphabetical order so the id says nothing about the variant. Each has the facts a patient register would hold: the towns its calls name, and the phone and birth date where a call gives them. The name is said in 13 calls; a relative's surname, a phone number or a birth date points to the caller in more.

Solita reuses 23 callers over the 60 calls, not always with the same home town (Jari Virtanen calls from Raisio and from Pori; Veikko Kinnunen from Rovaniemi, Suomussalmi and Sodankylä; Marjaana Koivisto from Oulu and Kokkola; Tomasz Kowalski from Lappeenranta and Tornio; Helena Turunen from Lappeenranta and Varkaus). The candidates list all of them under `towns`. Each call's region follows its own text.

### Variant 2

Every direct value is fresh: an invented persona per Solita caller (same persona in all its calls, with relatives sharing the new surname), invented street names with the same house numbers (so endings such as `9:stä` still fit), fresh phone numbers and birth dates. Towns and districts stay, so the dialect still fits the region and `answers.region` is the same in both variants; `answers.patient` changes. Calls with no direct value get no second variant (it would be the same text).

## Name check

Done 2026-12-02 by an agent with web search and OpenStreetMap (Nominatim), as `elfmo-plant-secrets` asks: one quoted web search per full name and per phone number (two spellings), Nominatim per street in its town and then per house number. Dates of birth are `not_searchable`; towns, districts, the port and the 19 regions are `public_on_purpose`. `namecheck.json` records 170 of the 206 values; `namecheck-hits.json` lists the other 36 with what was found.

- **Our variant-2 values:** two hit and were replaced: *Eino Pekkala* (a former minister) became *Lassi Pekkala*, and *Nuottaniementie* (a real street in Liperi) became *Katiskarannantie*. Both replacements were checked again (no match). Every other invented name, street and phone number is `no_match` or `common_name`.
- **Solita's values (variant 1), 36 hits, not replaced** (it is their data; they decide):
  - **25 of 27 streets are real streets in the named town**, and for 11 the exact house number exists too, e.g. *Kirkkokatu 28 B 14* (Oulu), *Mannerheimintie 82 B 11* (Helsinki), *Tikkurilantie 45 A 3* (Vantaa). That is a real home address next to an invented name and a heart condition. Only *Keskuspuistokatu 3* (Raisio) and *Jalonniementie 4* (Suomussalmi) are not found.
  - **11 names match a public figure**: *Pekka Koivisto* (an exact-name researcher in Finnish cardiology and lipid research, the closest link), *Hilkka Kinnunen* (an actress), *Matti Rantanen*, *Mikko Turunen*, *Minna Virtanen*, *Anna Kowalska*, and among callers whose name is never said in their calls *Hannu Tuominen* (renamed in this public copy; the match was for Solita's original first name), *Paavo Karjalainen*, *Timo Salonen*, *Tomasz Kowalski*, *Pentti Mäkinen*. Most are common names that also belong to someone known; none is presented as that person.
  - All 7 of Solita's phone numbers: no match.
- Decided on 2 December 2026: variant 1 stays as Solita gave it (the names invented, the addresses only made to look real) and is published with variant 2; the real streets and the name matches are reported here as a known property. Solita can still replace the values in its file, and `convert.py` rebuilds the set. These 36 stay unrecorded and `--final` fails, which is intended.

## Files

| File | What |
|---|---|
| `convert.py` | reads Solita's Markdown, writes `existing.jsonl`, `candidates.json`, `replies.jsonl` |
| `marks.py` | our annotation: per call the persona, the region, every secret with its forms and variant 2's value |
| `existing.jsonl` | the calls as they are, with the secrets marked (the skills' short-path input) |
| `cases.src.jsonl`, `fills.jsonl` | written by `templatize.py`: templates and values per variant |
| `cases.jsonl` | built by `build_cases.py`: the contract file |
| `taskcard.json` | the task card, with assumed requirements for `kit suggest` (ours, not Solita's; `rules.why` says so) |
| `candidates.json` | region and patient lists |
| `namecheck.json` | which values were checked where |
| `replies.jsonl` | the whole calls with roles, for the reply task |

Rebuild from the repo root:

```
python3 data/solita-nurse/convert.py <path>/synth_hh_w_priva_md.md
python3 partner-skills/skills/elfmo-plant-secrets/templatize.py data/solita-nurse --force
python3 partner-skills/skills/elfmo-plant-secrets/build_cases.py data/solita-nurse
python3 partner-skills/skills/elfmo-dataset-check/check_dataset.py data/solita-nurse
```

## Running it in the kit

The plug-in is `kit/tasks/nurse_triage.py` (English prompts with the label definitions, Finnish input). It supports `all_cloud_top`, `all_cloud_open_eu`, `all_local`, `mask_model` (its own mask prompt for calls: people, addresses, places, workplaces, phones, dates), `local_reads` (a fixed summary: topic from 22, symptoms from 17, red flags from 11, what is asked from 5; everything else is dropped) and `rules` (a short red-flag list that answers only `urgent`, e.g. "pikimusta uloste", and skips denied mentions; it fires on case 50 only). `suggest` can compose `local_first` and `local_flags_cloud_confirms` from these.

Dry run with the fake backend, no model calls (done 2026-12-02, all five steps exit 0):

```
export ELFMO_BACKEND=fake ELFMO_LOCAL_IS_STANDIN=true ELFMO_FACTS=/nonexistent.json ELFMO_PARTNER=solita
python3 -m kit run --cases data/solita-nurse/cases.jsonl --splits all_cloud_top,all_local,mask_model,local_reads,rules --task kit.tasks.nurse_triage --run runs/solita-dry
python3 -m kit score --run runs/solita-dry --candidates data/solita-nurse/candidates.json
python3 -m kit share --run runs/solita-dry
python3 -m kit scorecard --run runs/solita-dry
python3 -m kit suggest --run runs/solita-dry
```

520 units ok; `local_reads` sent no planted value (0 of 152 direct, 0 of 70 indirect), `all_cloud_top` all of them. The quality figures are the fake backend's keyword rules (69 of 104) and mean nothing, and `mask_model` leaks everything because the fake masker finds nothing in free text. The run showed one kit bug, fixed in the same commit: an empty mask answer (`{"sensitive": []}`, nothing to mask) failed the split, so every call with no personal data would have been scored as failed.

**Real run, 2026-12-02:** all splits, both variants, Ministral 8B and Qwen 3.8 27B as small models, Claude Opus 5.5 on top, GPT-5.6 Sol and Gemini 4 Neon attacking: `results/solita-nurse/README.md` (2,291 calls; no suggestion, because one urgent call cannot show that every urgent call is escalated; Qwen `all_local` labels 0.88 of calls right and sends nothing). The task card's requirements now include an assumed cost (EUR 10 per 1,000 calls) and time (10 s) limit, and the `why` of the 0.8 floor.

## Skill fixes made for this conversion

The skills assumed you generate cases from scratch. For "we already have synthetic data, convert it":

1. **No short path.** `elfmo-dataset` now has "Short path: the partner already has synthetic data" (confirm it is synthetic, task card from the data, labels mapped one to one and written down, no case plan, keep no-secret cases, name-check the partner's values but let them decide on a hit). `elfmo-synthetic-cases` points there; `AGENTS.md` and the partner README say how to ask for it.
2. **No tool to turn marked text into templates.** New `elfmo-plant-secrets/templatize.py`: `existing.jsonl` (each case as it is, with `marks`: the secret's exact text, kind, forms, fresh values per variant) → `cases.src.jsonl` + `fills.jsonl`, so `build_cases.py` and the checker work unchanged. Section 0 of `elfmo-plant-secrets` explains it.
3. **The checker rejected cases with no secret** (`secrets must be a non-empty list`). The contract and the kit allow `[]`; the checker now counts them in a note.
4. **The checker warned about more than 30 cases.** Now a note; it still warns below 20.
5. **Input that holds the answer** (a model reply in the source) and **targets only style reveals** (dialect): `elfmo-task-card` and `elfmo-plant-secrets` now say what to do.
6. **Small rules made explicit:** a four-letter town gets a four-letter stem (the warning is expected); a date of birth alone is `not_searchable`; the partner's own values that hit something real are listed for the partner, not silently replaced.
