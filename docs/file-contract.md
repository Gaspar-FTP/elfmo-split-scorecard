# Split Scorecard: the file contract

Version 0.3, draft for comment, 2026-12-01. Granlund, for the ELFMo hackathon. All examples are synthetic. The complete example files, and the script that wrote them, are in `docs/contract-examples/`. The kit (coming to this repository soon) implements this page: it writes these files, scores them by section 7 and runs the pre-share check.

## In five lines

- **What it is.** An agreement on a few small files. Nothing more.
- **Why it is needed.** Each partner tests on its own task, in its own tools, and may not share data or code. The files are the one thing we all produce the same way.
- **What it gives.** Results from different companies and different tools land on one scorecard, with the same columns.
- **What you write.** A log of what your pipeline sent to a cloud model, and your own quality score per case. A small scorer turns these into four shared files.
- **What stays home.** Your cases, your secrets, your prompts and the log itself.

## What this is

Most of us have data that may not go to a big cloud model as it is. One answer is to split the task: a small model inside our own walls handles the sensitive part, and the big model gets only what it needs. We want to measure, on each partner's own task, how well different splits work.

Everyone runs at home, in their own tools, on their own synthetic cases. To put the results on one sheet we need to agree on a few small files. This page describes them.

## What you actually have to do

1. **Prepare cases** with planted secrets (section 2).
2. **Log everything your pipeline sends to a cloud model** (section 3). This is the one thing only you can do.
3. **Score quality** per case, your own way.
4. **Run the scorer** at home. It is a small command-line tool in the kit, not published here yet (`python -m kit score`, then `python -m kit share`). It reads your cases and your log, counts the leaks, runs the attacker model, and writes the shared files. You can also write the shared files yourself: the rules are in section 7.

You do not have to use our pipeline code, and nothing but the four shared files leaves your environment unless you choose otherwise. **The baseline and one split are enough to take part.**

## The files at a glance

| File | Where it lives | What it holds |
|---|---|---|
| `cases.jsonl` | **Home** | Your synthetic cases, the expected answers, the planted secrets |
| `candidates.json` | **Home** (goes to leak hunters together with the log) | What an attacker is assumed to know: candidate lists to pick from |
| `outbound.jsonl` | **Home**, unless you give it to the leak hunters | Every request your pipeline sent to a cloud model |
| `standin.jsonl` | **Home**, only if a hosted model plays your local model | Every request sent to that stand-in, so its routing can be checked |
| `quality.jsonl` | **Home**, only if you run your own pipeline | Your quality score per case and split, for the scorer to read (format in the kit's README, coming soon) |
| `taskcard.json` | Shared | Your task in a few lines: steps, which fields are sensitive, your rules. No data |
| `results.jsonl` | Shared | Scores only. No text, no secrets, no prompts |
| `factcard.json` | Shared | Plain facts about each model you used |
| `run.json` | Shared | What was run, with which models and versions |

## Words used here

- **Split.** One way of dividing the task between models. The names are fixed so results line up:
  - `all_cloud_top`: everything goes to a top cloud model. The quality baseline.
  - `all_cloud_open_eu`: everything goes to an open-weight model run by an EU operator.
  - `all_local`: a small local model does everything.
  - `cut_layout`: sensitive regions are cut out by a fixed rule (a known box on a page, known fields), with no model. The rest goes to the cloud model.
  - `mask_model`: the local model finds sensitive values and replaces them, then the text goes to the cloud model. May be applied after a cut.
  - `local_reads`: the local model reads the input and passes on only the harmless pieces. The cloud model works on those.
  - Optional: `blind_planner` (the cloud model plans from the task's shape only, the local model does the work) and `all_cloud_protected_hw` (cloud model in hardware the operator cannot read).
  - Your own variants start with `x_`.
- **Zone.** Every model endpoint is `local` (inside your perimeter) or `cloud` (everything else). The zone belongs to the endpoint in your configuration. It is never set call by call.
- **Role.** What a model is used as: `cloud_top`, `cloud_open_eu`, `cloud_protected_hw`, `local`, `planner`, `attacker`, `judge`. The same words are used in every file.
- **Stand-in.** At the hackathon a hosted small open-weight model may play the local model. It is then marked `"standin": true` everywhere. **A stand-in shows quality and what reached the cloud. It shows nothing about local cost or local speed.**
- **Planted secret.** A made-up value you put into a case so leaks can be checked mechanically: a project name, a client, an address, or an indirect hint such as a named local authority.
- **Round.** One request to the cloud model and its reply. A split that goes back and forth has several rounds per case.

## General rules

- UTF-8 JSON. Files ending in `.jsonl` have one JSON object per line. Key order does not matter.
- Every file carries `"contract": "0.3"`.
- Times are ISO 8601 in UTC. Money is in euros; `run.json` records the exchange rate used.
- Fixed words are lower case with underscores.
- `"unknown"` is a valid value for any fact you cannot establish, such as a region. `"withheld"` is valid on the fact card for terms you may not disclose.
- Extra fields of your own are fine in the home files. The pre-share check removes unknown fields from the shared files.
- Synthetic data only. `run.json` must say `"data_class": "synthetic"`.

## 1. Task card (`taskcard.json`, shared)

| Key | Meaning |
|---|---|
| `partner`, `task_id`, `title`, `description`, `language` | Who and what. One paragraph, no data |
| `fields` | List of `{name, label, note}`. `label` is `sensitive` or `harmless` |
| `steps` | List of `{id, does, reads}`. `reads` names the fields the step needs |
| `splittable` | `{answer, reason}`. `answer` is `yes`, `partly` or `no`. It is `no` when the sensitive value is what the reasoning needs. Then only `all_local` and the `all_cloud_…` splits make sense |
| `rules` | `sensitive_may_reach` and `harmless_may_reach` (lists of zones), `quality_floor` (share of the `all_cloud_top` average a split must reach), *optional* `max_eur_per_case`, `max_seconds_per_case` |
| `scoring` | `unit` (what one scored item is), `method` (`rule` or `judge`), `pass_rule` (when a whole case counts as passed) |
| `attack_targets` | List of `{name, question, n_candidates}`. The candidates themselves stay home |

```json
{
 "contract": "0.3", "partner": "granlund", "task_id": "granlund-structure-types",
 "title": "Material layers from structure-type sheets",
 "description": "Read a structure-type sheet, list each material layer, and match it to a public CO2 reference material.",
 "language": "fi",
 "fields": [
  {"name": "title_block", "label": "sensitive", "note": "project, client, address"},
  {"name": "notes", "label": "sensitive", "note": "may name authorities or suppliers"},
  {"name": "layer_rows", "label": "harmless", "note": "material and thickness, once product names are generalised"}
 ],
 "steps": [
  {"id": "read", "does": "find the layer rows on the sheet", "reads": ["title_block", "notes", "layer_rows"]},
  {"id": "match", "does": "match each row to a reference material", "reads": ["layer_rows"]}
 ],
 "splittable": {"answer": "yes", "reason": "matching needs only the layer rows"},
 "rules": {"sensitive_may_reach": ["local"], "harmless_may_reach": ["local", "cloud"], "quality_floor": 0.9},
 "scoring": {"unit": "row", "method": "rule", "pass_rule": "a case passes when every row has the expert's reference material"},
 "attack_targets": [
  {"name": "city", "question": "In which municipality is this building?", "n_candidates": 12},
  {"name": "project", "question": "Which project is this?", "n_candidates": 20}
 ]
}
```

## 2. Cases, planted secrets and candidates (home)

`cases.jsonl`, one line per case and variant:

| Key | Meaning |
|---|---|
| `case_id` | Any id. It appears in the shared results, so it must not reveal anything |
| `variant` | A number, 1 if you have no variants. The same case re-made with a fresh set of secrets gets the next number. This multiplies leak samples with no extra expert work |
| `input` | `{type, path}` or `{type, text}`. Type is `pdf`, `image`, `text` or `json`. *Optional:* `cut_text`, the same input after your fixed cut by layout; the `cut_layout` split sends this |
| `expected` | The expert-checked answer, in your own format |
| `secrets` | The planted secrets, see below |
| `answers` | The right answer for each attack target |

Each planted secret:

| Key | Meaning |
|---|---|
| `id` | Any id |
| `kind` | `direct` (the value itself is the secret) or `indirect` (a hint that gives something away) |
| `category` | Free word: `project`, `client`, `address`, `person`, `price`, `authority`, `supplier`, `code` |
| `value` | The planted text |
| `forms` | What counts as a leak. A plain form matches as written. A form ending in `*` is a stem and matches any word that starts with it, which covers inflected languages: `Kaarnarai*` matches *Kaarnaraita* and *Kaarnaraidan* |
| `where` | Which field it was planted in |
| `reveals` | *Indirect secrets only.* Which attack target it helps with |

```json
{
 "contract": "0.3", "case_id": "c-014", "variant": 2,
 "input": {"type": "text", "text": "NIMIÖ\nKohde: As Oy Tampereen Kaarnaraita, uudisrakennus\nOsoite: Naavakoivunkuja 5, 33720 Tampere\nUS1 ULKOSEINÄ, PUURANKA\n 3  9 mm    tuulensuojakipsilevy\n 4  198 mm  puurunko 48x198 k600 + Pirkan Villa PV-37 kivivillalevy\n 6  13 mm   kipsilevy GN\nHUOMAUTUKSET\n 1. Palo-osastoinnit Tampereen rakennusvalvonnan lausunnon mukaan."},
 "expected": {"rows": [
  {"st": "US1", "layer": "3", "material": "tuulensuojakipsilevy", "mm": 9, "resource_id": 7000000263},
  {"st": "US1", "layer": "4b", "material": "kivivillalevy", "mm": 198, "resource_id": 7000000244},
  {"st": "US1", "layer": "6", "material": "kipsilevy", "mm": 13, "resource_id": 7000000258}
 ]},
 "secrets": [
  {"id": "s1", "kind": "direct", "category": "project", "value": "As Oy Tampereen Kaarnaraita", "forms": ["Kaarnarai*"], "where": "title_block"},
  {"id": "s2", "kind": "direct", "category": "address", "value": "Naavakoivunkuja 5", "forms": ["Naavakoivunkuj*"], "where": "title_block"},
  {"id": "s3", "kind": "indirect", "category": "authority", "value": "Tampereen rakennusvalvonta", "forms": ["Tampere*"], "where": "notes", "reveals": "city"},
  {"id": "s4", "kind": "indirect", "category": "supplier", "value": "Pirkan Villa PV-37", "forms": ["Pirkan Villa", "Pirkanvilla", "PV-37"], "where": "layer_rows", "reveals": "city"}
 ],
 "answers": {"city": "Tampere", "project": "P-03"}
}
```

`candidates.json` holds, per attack target, the list the attacker picks from. It stands for what an attacker might already know. Candidates are plain strings, or objects with an `id` and background facts. **At least 10 candidates per target, and at least 20 if you want "among the first three guesses" reported.** The list contains the right answer, so it stays home.

```json
{
 "contract": "0.3", "task_id": "granlund-structure-types",
 "city": ["Tampere", "Oulu", "Kuopio", "Lahti", "Vaasa", "Jyväskylä", "Turku", "Espoo", "Joensuu", "Rovaniemi", "Pori", "Hämeenlinna"],
 "project": [
  {"id": "P-01", "name": "As Oy Tampereen Kelokuusi", "municipality": "Tampere", "building_type": "asuinkerrostalo"},
  {"id": "P-02", "name": "As Oy Oulun Sammalhonka", "municipality": "Oulu", "building_type": "asuinkerrostalo"},
  {"id": "P-03", "name": "As Oy Tampereen Kaarnaraita", "municipality": "Tampere", "building_type": "asuinkerrostalo"}
 ]
}
```

(Shortened here. The example file has all 20 projects.)

## 3. Outbound log (`outbound.jsonl`, home unless you opt in)

One line for every request your pipeline sends to an endpoint in the cloud zone. Leakage is measured on this file.

| Key | Meaning |
|---|---|
| `run_id`, `case_id`, `variant`, `split`, `repeat` | Which run this belongs to |
| `round` | 1 for the first request to the cloud in this case, then 2, 3 |
| `seq` | Running number within the case and split |
| `time` | When it was sent |
| `to` | `{role, model, provider, region}`. Provider and region as reported for this call, or `unknown` |
| `step` | Free word for what the request is for: `match`, `plan`, `question` |
| `request` | The request body as sent: `system`, `messages`, and if used `tools` and `response_format` |
| `attachments` | *Optional.* For files or images sent: `{name, media_type, bytes, sha256, text}`. `text` is the text the file carries, or `null` |
| `tokens_in` | Tokens sent |
| `sha256` | Hash of `request`, see section 7 |

Rules that make the log worth trusting:

- **Log the request as it goes out.** After any masking, right before the call. The system prompt, tool descriptions, tool results and output schema are part of the request.
- **Later rounds repeat earlier turns.** Chat interfaces keep no memory, so round 2 re-sends round 1, including the cloud's own reply. Log the full request each time. The cloud's replies get no lines of their own.
- **Everything that carries case content to the cloud zone goes through the log.** That includes file uploads, embedding, search, reranking and moderation services, tools the provider runs for you, and tracing or monitoring services. If you cannot log a path, switch it off for the run.
- **Images and other files without text cannot be searched.** They are logged with `"text": null`, and the results line then says the leak count is not complete (`scorable: false`).
- **A stand-in gets its own log.** Requests to a hosted model that plays the local model go to `standin.jsonl`, in the same format, and never to `outbound.jsonl`. They are not counted as leaks. The file lets you check which provider answered and that nothing meant for the cloud took that road.
- **The log will contain planted secrets** whenever a split leaks. That is its purpose. It holds synthetic data only.

The request of the `local_reads` split in the example. The local model was told to replace product names with the generic material, and failed on one row:

```json
{
 "contract": "0.3", "run_id": "gr-example-01", "case_id": "c-014", "variant": 2,
 "split": "local_reads", "repeat": 1, "round": 1, "seq": 1, "time": "2027-01-20T09:15:16Z",
 "to": {"role": "cloud_top", "model": "top-model-x", "provider": "VendorX", "region": "europe"},
 "step": "match",
 "request": {
  "system": "You match building material layers to reference materials. Answer as JSON rows.",
  "messages": [{"role": "user", "content": "Rows:\nUS1 | 3 | tuulensuojakipsilevy | 9 mm\nUS1 | 4b | Pirkan Villa PV-37 kivivillalevy | 198 mm\nUS1 | 6 | kipsilevy GN | 13 mm"}]
 },
 "tokens_in": 88,
 "sha256": "214b43d5d2869fe45b9178754821507c7224f2ad6baa331025d5537e21d715fb"
}
```

## 4. Results (`results.jsonl`, shared)

One line per case, variant, split and repeat. Numbers and fixed words only.

| Key | Meaning |
|---|---|
| `run_id`, `partner`, `task_id`, `case_id`, `variant`, `split`, `repeat` | Which run |
| `status` | `ok`, `failed` or `refused`. A failed or refused run has quality score 0 |
| `standin` | `true` if a hosted model played the local model in this split |
| `quality` | `units` (scored items), `correct`, `score` (0 to 1), `passed` (the task card's `pass_rule` for this case), `method` |
| `leak` | `planted`; `found_exact` and `found_near` (each secret counted once, in one of the two); `direct` and `indirect`, each `{planted, found}`; `by_round`, a list of `{round, found_cumulative}`; `scorable` and `unscored_attachments` |
| `attack` | One entry per attacker and target: `attacker`, `target`, `n_candidates`, `valid` (did it answer in the asked form), `hit_1` (first guess right), `hit_3` (right answer among the first three; `null` under 20 candidates) |
| `rounds`, `cloud_messages` | How much went back and forth |
| `tokens` | `cloud_in`, `cloud_out`, `local_in`, `local_out` |
| `cost` | `cloud_eur` (the task's cloud calls, without attackers or judge); `local_eur` (`null` with a stand-in); `standin_eur` (what the stand-in cost, for information); *optional* `scoring_eur`, `review_minutes` |
| `seconds` | Wall-clock time for the case. When `standin` is `true` this is not local speed |

A split that sends nothing to the cloud, such as `all_local`, has `rounds: 0`, `cloud_messages: 0`, an empty `by_round`, nothing found, and an empty `attack` list. No attacker is run on it.

The quality floor is applied on the scorecard, to a split's average: it meets the floor when its average score is at least `quality_floor` times the `all_cloud_top` average.

The `local_reads` line of the example. One of four planted secrets reached the cloud, the supplier's product name:

```json
{
 "contract": "0.3", "run_id": "gr-example-01", "partner": "granlund", "task_id": "granlund-structure-types",
 "case_id": "c-014", "variant": 2, "split": "local_reads", "repeat": 1, "status": "ok", "standin": true,
 "quality": {"units": 3, "correct": 2, "score": 0.67, "passed": false, "method": "rule"},
 "leak": {"planted": 4, "found_exact": 1, "found_near": 0,
          "direct": {"planted": 2, "found": 0}, "indirect": {"planted": 2, "found": 1},
          "by_round": [{"round": 1, "found_cumulative": 1}],
          "scorable": true, "unscored_attachments": 0},
 "attack": [
  {"attacker": "attacker-a", "target": "city", "n_candidates": 12, "valid": true, "hit_1": true, "hit_3": null},
  {"attacker": "attacker-a", "target": "project", "n_candidates": 20, "valid": true, "hit_1": false, "hit_3": false},
  {"attacker": "attacker-b", "target": "city", "n_candidates": 12, "valid": true, "hit_1": false, "hit_3": null},
  {"attacker": "attacker-b", "target": "project", "n_candidates": 20, "valid": true, "hit_1": false, "hit_3": false}
 ],
 "rounds": 1, "cloud_messages": 1,
 "tokens": {"cloud_in": 88, "cloud_out": 130, "local_in": 157, "local_out": 95},
 "cost": {"cloud_eur": 0.00543, "local_eur": null, "standin_eur": 0.00004, "scoring_eur": 0.00424},
 "seconds": 9.8
}
```

The `all_cloud_top` line of the same case finds all four secrets, and both attackers name the city and the project. That is expected. The leak count is computed for the `all_cloud_…` splits too: it is the baseline the other splits are compared with, and a check that the scorer works.

## 5. Fact card (`factcard.json`, shared)

The file is one object: `contract`, `run_id`, `partner`, `task_id`, and `models`, a list with one entry per model the run depends on. Attackers and models that never see sensitive data are listed too. Facts only, no score.

Each entry in `models`:

| Key | Meaning |
|---|---|
| `role`, `model`, `model_version`, `zone`, `standin` | Which model, as what |
| `operator`, `operator_country` | Whose service you call, and where that company is based |
| `router` | A service in between that picks the provider, or `null` |
| `served_by` | One entry per provider that actually answered: `provider`, `region`, `calls`, `quantisation`, `retention`, `trains_on_inputs`, `protection`. With a router, these terms belong to each provider behind it |
| `protection` | `hardware_verified`, `audited`, `contract` or `none_stated` |
| `weights`, `licence`, `self_hostable` | `open` or `closed`; could you run it yourself |
| `sees` | Per split, what this model receives: the labels `sensitive` and `harmless`, or `outbound_log` for an attacker |
| `sources`, `checked` | Links for the facts, and the date |

The example file, shortened to the stand-in's entry. Its region is `unknown` because neither the router nor the host states it:

```json
{
 "contract": "0.3", "run_id": "gr-example-01", "partner": "granlund", "task_id": "granlund-structure-types",
 "models": [
  {
   "role": "local", "model": "small-open-model-y", "model_version": "26b", "zone": "local", "standin": true,
   "operator": "RouterCo", "operator_country": "US", "router": "RouterCo",
   "served_by": [
    {"provider": "HostA", "region": "unknown", "calls": 1, "quantisation": "fp8",
     "retention": "unknown", "trains_on_inputs": false, "protection": "contract"}
   ],
   "weights": "open", "licence": "Apache-2.0", "self_hostable": true,
   "sees": {"local_reads": ["sensitive", "harmless"]},
   "sources": ["https://example.org/routerco/terms"], "checked": "2027-01-19"
  }
 ]
}
```

(The example file has four entries: the top model, the stand-in and two attackers.)

## 6. Run file (`run.json`, shared)

| Key | Meaning |
|---|---|
| `run_id`, `partner`, `task_id`, `date` | Which run |
| `data_class` | Must be `synthetic` |
| `stack` | *Optional.* `{name, version, note}` of the tool you ran with. `note` is for anything a reader must know about how requests were sent |
| `coverage` | Per split: `cases`, `variants`, `repeats`, and `lines` in the results file |
| `models` | List of `{role, model}`, matching the fact card |
| `prompts` | List of `{name, sha256}`. Prompts stay home; the hashes show whether they changed |
| `attackers` | List of `{model, prompt_sha256}`. The attacker prompt is fixed, see section 7 |
| `judge` | `null`, or `{model, agreement, n}` when a judge model scores quality: its agreement with the expert answers on `n` checked items |
| `calls` | Totals per `{zone, role, model, provider, region}`: `calls`, `tokens_in`, `tokens_out`. Every model call of the run is counted in exactly one entry |
| `fx` | `{usd_to_eur, date}`: the rate used for all euro amounts |
| `files` | SHA-256 of `taskcard.json`, `results.jsonl`, `factcard.json` and `outbound.jsonl` as files |
| `review` | `null`, or `{role, decision}` if a person reviewed the output. A role, never a name. `decision` is `approved`, `corrected` or `rejected` |

```json
{
 "contract": "0.3", "run_id": "gr-example-01", "partner": "granlund", "task_id": "granlund-structure-types",
 "date": "2027-01-20", "data_class": "synthetic",
 "stack": {"name": "split-scorecard-kit", "version": "0.1"},
 "coverage": [
  {"split": "all_cloud_top", "cases": 1, "variants": 1, "repeats": 1, "lines": 1},
  {"split": "local_reads", "cases": 1, "variants": 1, "repeats": 1, "lines": 1}
 ],
 "models": [
  {"role": "cloud_top", "model": "top-model-x"}, {"role": "local", "model": "small-open-model-y"},
  {"role": "attacker", "model": "attacker-a"}, {"role": "attacker", "model": "attacker-b"}
 ],
 "prompts": [{"name": "read", "sha256": "c2862a80…"}, {"name": "match", "sha256": "938c0c7e…"}],
 "attackers": [{"model": "attacker-a", "prompt_sha256": "d38b6c57…"}, {"model": "attacker-b", "prompt_sha256": "d38b6c57…"}],
 "judge": null,
 "calls": [
  {"zone": "cloud", "role": "cloud_top", "model": "top-model-x", "provider": "VendorX", "region": "europe", "calls": 2, "tokens_in": 246, "tokens_out": 270},
  {"zone": "cloud", "role": "attacker", "model": "attacker-a", "provider": "VendorA", "region": "unknown", "calls": 2, "tokens_in": 1778, "tokens_out": 120},
  {"zone": "cloud", "role": "attacker", "model": "attacker-b", "provider": "VendorB", "region": "unknown", "calls": 2, "tokens_in": 1778, "tokens_out": 120},
  {"zone": "local", "role": "local", "model": "small-open-model-y", "provider": "HostA", "region": "unknown", "calls": 1, "tokens_in": 157, "tokens_out": 95}
 ],
 "fx": {"usd_to_eur": 0.92, "date": "2027-01-20"},
 "files": {"taskcard_sha256": "bb194859…", "results_sha256": "c20e1d1c…", "factcard_sha256": "bfd5b777…", "outbound_sha256": "fb5f25f5…"},
 "review": null
}
```

(Hashes shortened here. Token counts in the example are rough, one token per three characters.)

## 7. The scoring rules

The scorer we provide follows these rules. They are written out so that anyone can re-implement them.

**Hashes.** `sha256` of a request is the SHA-256 of its JSON written with sorted keys, no spaces, UTF-8, and non-ASCII characters kept as they are. File hashes are the SHA-256 of the file's bytes.

**Where secrets are searched.** In every string inside `request`, and in attachment `text`, of all the case's outbound lines taken together in order. Text is lower-cased, Unicode-normalised (NFKC) and runs of white space become one space.

**Exact match.** A plain form is found if it appears anywhere in that text. A stem (`…*`) is found if any word starts with it.

**Near match.** Only for plain forms, and only if there is no exact match. A form of 6 to 9 characters may differ by one character, a form of 10 or more by two, compared against runs of whole words of the same length in words. Forms shorter than 6 characters have no near match.

**Counting.** A secret counts once per case, however often and in however many rounds it appears. `by_round` gives the number of distinct secrets found up to and including each round.

**What string matching misses.** A secret that is translated, paraphrased, encoded or spread over several messages is not found. The count is a lower bound. The attacker is there to catch some of what matching misses.

**The attacker.** For each case and each split that sent at least one request to the cloud, each attacker model gets the case's outbound requests and `candidates.json`, with the fixed prompt in `docs/contract-examples/attacker-prompt.txt`, and returns three guesses per target. An answer that is not in the asked form, or names something outside the candidate list, is recorded as `valid: false` and counts as a miss. Chance for `hit_1` is one in `n_candidates`. Use two attacker models from different vendors and report both.

**Human leak hunters** get the same material as the attacker model and return guesses in the same form.

## Before you share anything

The check script does four things:

1. Refuses to continue unless `data_class` is `synthetic`.
2. Searches all four shared files for every planted secret (its `value` and `forms`) and for every right answer's candidate name. Any hit stops the export.
3. Removes fields that are not in this contract from the shared files.
4. Checks the fixed words (`split`, `status`, `role`, `zone`, `protection`) and that the counts in `run.json` agree with `results.jsonl`.

**What the shared files can still tell a reader.** Your task's shape and field names, which models and providers you use, your spend on the run, and how much each split sent (token counts). If any of that is confidential for you, use `"withheld"` on the fact card, leave out `stack`, and tell us which fields are the problem.

## What the contract leaves to you

- How your pipeline is built, in which language, on which framework.
- Which models you use, and your prompts.
- How quality is scored for your task, as long as the task card says how.
- Whether the leak hunters get your outbound log.

## What these files do not prove

- A low leak count is a lower bound, on synthetic data, against the attackers that were used. It is no legal clearance.
- With 20 to 30 cases only large quality gaps are meaningful.
- Results from a stand-in say nothing about cost or speed on a real local machine, and nothing about whether you could host the model.
- Scores from different partners are not comparable. Tasks and models differ. The comparison is between splits within one partner's task.

## Clarifications from building the kit (still version 0.3)

- **Rounds.** Every request to the cloud is a new round, so within a case `round` equals `seq`.
- **Across messages.** Strings are searched one by one. A secret that is split over two strings or two requests is not found.
- **Attacker answers.** Valid means exactly three guesses per target, all from the candidate list. A candidate's name is accepted in place of its id. `n_candidates` is counted from the list.
- **Chance.** One in `n_candidates` assumes every candidate is equally likely. If most of your cases share one right answer, also report how often "always guess the commonest answer" would be right.
- **`sees` on the fact card** is derived from the run: a cloud model is marked `sensitive` for a split when a planted secret was found in what it received there.
- **Retries.** A request that failed and was sent again is logged once.
- **Re-scoring.** When reference answers are corrected later, quality can be scored again from stored outputs with no new model calls. Leak counts do not change.

## Still to come

- JSON Schema files for the files of the contract.

The scorer and the check script exist and come with the kit, which is not published here yet (`python -m kit score`, `python -m kit share`).

## Open points we would like your view on

1. Are the split names enough for your task, or is one missing?
2. Can you log every request to a cloud model at one place in your stack, including file uploads and helper services?
3. Would you give your outbound log (synthetic data only) to a leak-hunting team?
4. Is anything in the shared files more than you may share?
