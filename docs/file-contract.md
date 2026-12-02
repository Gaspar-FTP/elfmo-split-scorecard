# Split Scorecard: the file contract

Version 0.4.1, draft for comment, 2026-12-01. Granlund, for the ELFMo hackathon. All examples are synthetic. The complete example files, and the script that wrote them, are in `docs/contract-examples/`. The kit in `kit/` implements this page: it writes these files, scores them by section 7, runs the pre-share check, and suggests splits by section 8.

## Changes in 0.4.1

Small, optional and home only. Nothing in the four shared files changes: the pre-share check removes both new fields. Files still say `"contract": "0.4"`, since a 0.4 reader takes them as they are; readers also accept `"0.4.1"`.

- Task card `answer`: `{key, labels}`, for a task whose answer is a label (scam or legit, pass or fail, one of several categories). `key` is the key of the task's output that holds the answer word; `labels` lists every word. Section 1. It sits at the top level, not under `rules`: it says what the task answers, which is not a requirement, and the scorer reads it as well as `kit suggest`. **Home only** all the same: the pre-share check removes it, because the label words can say something about a partner's product and 0.4.x shares nothing new.
- Results: `quality.answer`, the answer word of one case, one of the task card's `labels`. The scorer writes it from the task's output. Section 4. **Home only**, like `quality.confidence`.
- One split name: `local_flags_cloud_confirms`, a threshold per answer ("device flags, cloud confirms"). See "Words used here". `kit suggest` composes it, as it does `local_first`; it appears in shared results only if a partner's own pipeline reports it.
- Section 8: the new option, its threshold grid on half A, how it counts in the error budget, and the words for a zero limit when none was found.
- A correction, no new field: the fact card gives a model the facts file's entry only when the entry describes that model, and lists an attacker only for the splits it attacked (section 5); `run.json` names no provider for a call that got no answer (section 6).

## Changes in 0.4

All additions are optional. Files written to 0.3 stay valid input. Every addition lives in the home files. The four shared files have the same content as in 0.3: the pre-share check removes the new fields.

- Task card `rules`: the requirements a split must meet, read by `kit suggest` (`quality_min`, `exposure_max`, `max_eur_per_1000`, `max_local_seconds_per_case`, `local_device`, `offline`, `volume`, `rank_by`, `why`). Section 1. **Home only:** they are your targets and volumes.
- Two split names: `rules` and `local_first`. See "Words used here". These may appear in shared results.
- Cases: `class`, `group` and `language`. Section 2. Home, like every case field.
- Results: `quality.confidence` and `seconds_local`. Section 4. **Home only:** in the run folder's `results.jsonl`, not in the shared copy.
- Fact card: `device` on the local model's entry, a list of device profiles. Section 5. **Home only:** in the run folder's `factcard.json`, not in the shared copy.
- New section 8: the suggestion files `suggest.json` and `suggest.md`. They stay home. `kit suggest` reads the home files of the run folder.
- The examples on this page and in `docs/contract-examples/` are still 0.3 files. They are valid 0.4 input.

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
4. **Run the scorer** at home. It is a small command-line tool in the kit (`python3 -m kit score`, then `python3 -m kit share`). It reads your cases and your log, counts the leaks, runs the attacker model, and writes the shared files. You can also write the shared files yourself: the rules are in section 7.

You do not have to use our pipeline code, and nothing but the four shared files leaves your environment unless you choose otherwise. **The baseline and one split are enough to take part.**

## The files at a glance

| File | Where it lives | What it holds |
|---|---|---|
| `cases.jsonl` | **Home** | Your synthetic cases, the expected answers, the planted secrets |
| `candidates.json` | **Home** (goes to leak hunters together with the log) | What an attacker is assumed to know: candidate lists to pick from |
| `outbound.jsonl` | **Home**, unless you give it to the leak hunters | Every request your pipeline sent to a cloud model |
| `standin.jsonl` | **Home**, only if a hosted model plays your local model | Every request sent to that stand-in, so its routing can be checked |
| `quality.jsonl` | **Home**, only if you run your own pipeline | Your quality score per case and split, for the scorer to read (format in `kit/README.md`) |
| `taskcard.json` | Shared | Your task in a few lines: steps, which fields are sensitive, your rules. No data |
| `results.jsonl` | Shared | Scores only. No text, no secrets, no prompts |
| `factcard.json` | Shared | Plain facts about each model you used |
| `run.json` | Shared | What was run, with which models and versions |
| `suggest.json`, `suggest.md` | **Home** | Which splits meet your requirements, with values, bounds and reasons (section 8) |

## Words used here

- **Split.** One way of dividing the task between models. The names are fixed so results line up:
  - `all_cloud_top`: everything goes to a top cloud model. The quality baseline.
  - `all_cloud_open_eu`: everything goes to an open-weight model run by an EU operator.
  - `all_local`: a small local model does everything.
  - `cut_layout`: sensitive regions are cut out by a fixed rule (a known box on a page, known fields), with no model. The rest goes to the cloud model.
  - `mask_model`: the local model finds sensitive values and replaces them, then the text goes to the cloud model. May be applied after a cut.
  - `local_reads`: the local model reads the input and passes on only the harmless pieces. The cloud model works on those.
  - Optional: `blind_planner` (the cloud model plans from the task's shape only, the local model does the work) and `all_cloud_protected_hw` (cloud model in hardware the operator cannot read).
  - `rules`: fixed rules or lists, no model, in the local zone. It answers only the items its rules are sure of, with confidence 1.0, and gives no answer (confidence 0.0) on the rest. Alone it is weak; it is meant as the first stage of `local_first`.
  - `local_flags_cloud_confirms` (since 0.4.1): device flags, cloud confirms. For a task whose answer is a label: the local model (`all_local`) answers every item, and its answer stays only when its confidence reaches the threshold set for that answer word. The rest go to one split that uses the cloud. For example, every "scam" verdict goes up to be confirmed, and "legit" verdicts stay unless they are unsure. Offline items keep the local answer whatever its confidence. Like `local_first`, `kit suggest` composes it from the results of `all_local` and of that split, and it protects nothing by itself.
  - `local_first`: local first, unsure items up (also called a cascade). One or more local stages (`rules`, then `all_local`) each decide the items they are sure of, that is, where their confidence reaches a threshold. The rest go to one split that uses the cloud, such as `mask_model` or `local_reads`. The kit does not run it: `kit suggest` composes it per case from the results of its stages and of that split. A partner's own pipeline may report `local_first` lines directly. It protects nothing by itself: what goes up is what the escalation split sends.
  - Your own variants start with `x_`.
- **Zone.** Every model endpoint is `local` (inside your perimeter) or `cloud` (everything else). The zone belongs to the endpoint in your configuration. It is never set call by call. "Edge" means the same as local: a phone or a laptop is a local endpoint, described by a device profile (section 5).
- **Role.** What a model is used as: `cloud_top`, `cloud_open_eu`, `cloud_protected_hw`, `local`, `planner`, `attacker`, `judge`. The same words are used in every file.
- **Stand-in.** At the hackathon a hosted small open-weight model may play the local model. It is then marked `"standin": true` everywhere. **A stand-in shows quality and what reached the cloud. It shows nothing about local cost or local speed.**
- **Planted secret.** A made-up value you put into a case so leaks can be checked mechanically: a project name, a client, an address, or an indirect hint such as a named local authority.
- **Round.** One request to the cloud model and its reply. A split that goes back and forth has several rounds per case.

## General rules

- UTF-8 JSON. Files ending in `.jsonl` have one JSON object per line. Key order does not matter.
- Every file carries `"contract": "0.4"`. Readers also accept `"0.3"` and `"0.4.1"`.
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
| `splittable` | `{answer, reason}`. `answer` is `yes`, `partly` or `no`. It is `no` when the sensitive value is what the reasoning needs. Then only `all_local`, `rules`, the `all_cloud_…` splits, and `local_first` or `local_flags_cloud_confirms` with an `all_cloud_…` split as its escalation make sense |
| `rules` | `sensitive_may_reach` and `harmless_may_reach` (lists of zones), `quality_floor` (share of the `all_cloud_top` average a split must reach), *optional* `max_eur_per_case`, `max_seconds_per_case` (end to end, 95th percentile), and the requirements below |
| `scoring` | `unit` (what one scored item is), `method` (`rule` or `judge`), `pass_rule` (when a whole case counts as passed) |
| `attack_targets` | List of `{name, question, n_candidates}`. The candidates themselves stay home |
| `answer` | *Optional since 0.4.1, home only.* `{key, labels}` for a task whose answer is a label: `key` names the key of the task's output that holds the answer word, `labels` lists every word (at least two). The scorer writes the word into the results as `quality.answer`. Needed for `local_flags_cloud_confirms`. The pre-share check removes it |

*Optional since 0.4, home only:* the requirements in `rules`. They are the one place where a partner states what a split must achieve. `kit suggest` checks them (section 8). They stay in your home task card: the pre-share check removes them, so the shared task card holds only the 0.3 keys of `rules`.

| Key in `rules` | Meaning |
|---|---|
| `quality_min` | List of `{name, metric, among, min}`. `metric` is `mean_score` (mean of the per-case `quality.score`; a failed or refused case counts 0) or `pass_rate` (share of cases with `quality.passed`). `among` is optional and keeps only the cases whose case-file keys have the given values, such as `{"class": "scam"}`. When `quality_min` is absent, `quality_floor` becomes one requirement: mean score at least `quality_floor` times the `all_cloud_top` mean |
| `exposure_max` | List of `{name, metric, among, max}`. `metric` is `cases_with_direct_found` (share of cases where a direct secret reached the cloud), `cases_with_any_found` (any planted secret), or `cases_sent` (share of cases with at least one cloud request). `max` is a share from 0 to 1. `0` means none may be found |
| `max_eur_per_1000` | The cost limit per 1000 cases, instead of `max_eur_per_case` |
| `max_local_seconds_per_case` | Local time per case, 95th percentile, estimated from the device profile |
| `local_device` | `{classes, max_download_mb, max_memory_mb}`. `classes` names the device classes that matter (default: every profile). A split whose local model is over a limit is ruled out on that class |
| `offline` | `{share, answer_when_offline}`: the share of items with no connection, and whether they still need an answer. If they do, splits that need the cloud for every item are ruled out |
| `volume` | `{cases_per_month, class_share, class_share_range}`: real-use volume and mix of classes, such as `{"scam": 0.08}` and `{"scam": [0.02, 0.15]}`. Shares sent and cost are re-weighted to that mix and to both ends of the range |
| `rank_by` | `cost`, the only value so far |
| `why` | Free text per key, printed with the requirement on the suggestion sheet |

```json
"rules": {
 "sensitive_may_reach": ["local"], "harmless_may_reach": ["local", "cloud"], "quality_floor": 0.9,
 "quality_min": [{"name": "rows right", "metric": "mean_score", "min": 0.85}],
 "exposure_max": [{"name": "direct secrets reaching the cloud", "metric": "cases_with_direct_found", "max": 0}],
 "max_eur_per_case": 0.10, "max_seconds_per_case": 60, "max_local_seconds_per_case": 30,
 "local_device": {"classes": ["laptop_cpu"], "max_download_mb": 8000, "max_memory_mb": 8000},
 "rank_by": "cost",
 "why": {"quality_min": "a consultant fixes the remaining rows by hand", "exposure_max": "client contracts forbid it"}
}
```

The whole task card of the example, as a 0.3 file:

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
| `input` | `{type, path}` or `{type, text}`. Type is `pdf`, `image`, `text` or `json`. *Optional:* `cut_text`, the same input after your fixed cut by layout; the `cut_layout` split sends this. *Optional:* `form`, a word your task plug-in may use to pick its prompts (the demo plug-in knows `drawing`, its default, and `prose`); the runners and the scorer ignore it, and it is never shared |
| `expected` | The expert-checked answer, in your own format |
| `secrets` | The planted secrets, see below |
| `answers` | The right answer for each attack target |
| `class` | *Optional.* A fixed word for the kind of case, such as `scam` or `legit`; for a labelling task, the right label. Used for `among` filters, for the halves of section 8, and for re-weighting to the real-use mix |
| `group` | *Optional.* A family of near-copies: one campaign, one template, one document set. A group is kept on one side of the halves, and counts as fewer independent cases in the bounds |
| `language` | *Optional.* For `among` filters |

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

The scorer writes `results.jsonl` in the run folder (home). The shared copy is the same file without the fields marked home only.

One line per case, variant, split and repeat. Numbers and fixed words only.

| Key | Meaning |
|---|---|
| `run_id`, `partner`, `task_id`, `case_id`, `variant`, `split`, `repeat` | Which run |
| `status` | `ok`, `failed` or `refused`. A failed or refused run has quality score 0 |
| `standin` | `true` if a hosted model played the local model in this split |
| `quality` | `units` (scored items), `correct`, `score` (0 to 1), `passed` (the task card's `pass_rule` for this case), `method`; *optional, home only* `confidence` (0 to 1, how sure the split is of its own answer, or `null`) and, since 0.4.1, `answer` (the answer word, one of the task card's `answer.labels`; left out when there is none) |
| `leak` | `planted`; `found_exact` and `found_near` (each secret counted once, in one of the two); `direct` and `indirect`, each `{planted, found}`; `by_round`, a list of `{round, found_cumulative}`; `scorable` and `unscored_attachments` |
| `attack` | One entry per attacker and target: `attacker`, `target`, `n_candidates`, `valid` (did it answer in the asked form), `hit_1` (first guess right), `hit_3` (right answer among the first three; `null` under 20 candidates) |
| `rounds`, `cloud_messages` | How much went back and forth |
| `tokens` | `cloud_in`, `cloud_out`, `local_in`, `local_out` |
| `cost` | `cloud_eur` (the task's cloud calls, without attackers or judge); `local_eur` (`null` with a stand-in); `standin_eur` (what the stand-in cost, for information); *optional* `scoring_eur`, `review_minutes` |
| `seconds` | Wall-clock time for the case. When `standin` is `true` this is not local speed |
| `seconds_local` | *Optional, home only.* The part of `seconds` spent in local-zone work. The cloud part is `seconds` minus `seconds_local`. With a stand-in it is the stand-in's time |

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

As with the results, the scorer writes the fact card in the run folder, and the shared copy leaves out the field marked home only.

The file is one object: `contract`, `run_id`, `partner`, `task_id`, and `models`, a list with one entry per model the run depends on. Attackers and models that never see sensitive data are listed too. Facts only, no score.

Which model an entry describes. The facts a tool cannot observe come from your facts file, one entry per configured role (`cloud_top`, `local`, `attacker_a`, ...). An entry describes the model your settings name for that role. If it has a `model` key, it describes exactly that model id instead. A model that was called under the role but is not the one the entry describes, such as an attacker replaced during the run, gets `unknown` for every such fact, never another model's facts. An attacker is listed only if at least one of its attacks is in the results; its `sees` names only the splits it attacked. An attacker that was stopped and replaced, or a run scored without attackers, leaves no attacker entry. Its calls still count in `run.json`, since they were made.

Each entry in `models`:

| Key | Meaning |
|---|---|
| `role`, `model`, `model_version`, `zone`, `standin` | Which model, as what |
| `operator`, `operator_country` | Whose service you call, and where that company is based |
| `router` | A service in between that picks the provider, or `null` |
| `served_by` | One entry per provider that actually answered: `provider`, `region`, `calls`, `quantisation`, `retention`, `trains_on_inputs`, `protection`. With a router, these terms belong to each provider behind it |
| `protection` | `hardware_verified`, `audited`, `contract` or `none_stated` |
| `weights`, `licence`, `self_hostable` | `open` or `closed`; could you run it yourself |
| `sees` | Per split, what this model receives: the labels `sensitive` and `harmless`; for an attacker `outbound_log` and `candidates` |
| `sources`, `checked` | Links for the facts, and the date |
| `device` | *Optional, local model only, home only.* A list of device profiles, one per device class, see below |

Each device profile: `class` (a fixed word such as `laptop_cpu` or `phone_flagship`), `label`, `download_mb`, `memory_mb`, `prefill_tok_per_s`, `decode_tok_per_s`, `load_s` (cold start, or `null` when not known), `band` (error factor: the estimate may be this many times faster or slower; 2 for a published number on the same chip class, 5 for a number carried over from another model or chip), `basis` (model, quantisation, runtime, chip, warm or cold), `source`, `not_modelled` (a list), and *optional* `blocked_splits` (`{split: reason}` for splits the platform does not allow). The profile goes into the facts file under `local` and is copied to the fact card as it is. Local time per case is estimated as load time (if known) plus local input tokens over prefill plus local output tokens over decode. A stand-in's seconds are never used as local time.

```json
"device": [{"class": "laptop_cpu", "label": "Laptop, 8-core CPU, no GPU", "download_mb": 4900, "memory_mb": 6000,
  "prefill_tok_per_s": 60, "decode_tok_per_s": 9, "load_s": null, "band": 5,
  "basis": "published: <model, quantisation, runtime, chip, warm>; carried over to the stand-in",
  "source": "https://...", "not_modelled": ["cold start", "heat on long batches"]}]
```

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
| `calls` | Totals per `{zone, role, model, provider, region}`: `calls`, `tokens_in`, `tokens_out`. Every model call of the run is counted in exactly one entry, also a call that got no answer: its provider is `none (call failed)` or `none (call refused)` and its region `none` |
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

## 8. Requirements and suggestion (home)

`python3 -m kit suggest` reads a run's home results (the run folder's `results.jsonl`, which keeps `quality.confidence`, `quality.answer` and `seconds_local`), the requirements in the home task card's `rules`, the cases file and the device profiles, and says which splits meet the requirements. A folder that holds only `results.jsonl` (and optionally `run.json`) is enough, with `--taskcard`. It makes no model calls. The same inputs and seed give the same output. It writes two files, and both stay home: they name case ids and how the cases were divided.

| File | What it holds |
|---|---|
| `suggest.json` | Per option: ruled out or not, and why, per device class; the threshold chosen and on which cases; per requirement the value, the bound, the number of cases, the verdict and the cases needed; cost; time per device class; open points. Also the halves, the error budget and the headline |
| `suggest.md` | The same as a readable sheet |

The rules it follows:

- **Options.** Every split in the results, plus `local_first` composed per case from its stages (`rules`, `all_local`, or both) and one split that uses the cloud. Offline items run the same local stages; when none is sure enough, the last one decides. `local_first` with `all_local` needs `quality.confidence` in the `all_local` results. Since 0.4.1 also `local_flags_cloud_confirms`, composed per case from `all_local` and one split that uses the cloud; it needs the task card's `answer` and `quality.answer` and `quality.confidence` in the `all_local` results. An option that cannot be built is listed as not available, with the reason. At most 40 options not ruled out are checked, counted after ruling out; every contract split with all its composed options makes 39, so only a partner's own `x_` splits can go past it, and any option past it is listed as not checked.
- **Ruled out, with a reason.** A split that sends the whole input (`all_cloud_…`, or `local_first` or `local_flags_cloud_confirms` with such a split as its escalation) when sensitive fields may not reach the cloud. Every split that uses the cloud when harmless fields may not either. Splits other than `all_local`, `rules` and the whole-input ones when `splittable` is `no`. A local model over a `local_device` limit, and splits a profile blocks, on that device class. Splits that need the cloud for every item when offline items need an answer, and `local_first` with `rules` as its only local stage, which has no answer offline for the items the rules cannot decide.
- **Halves.** A seeded split of the cases into a tuning half A and a report half B, within each `class`, with each `group` whole on one side. Groups go largest first to the half with fewer cases of that class. Thresholds are chosen on half A and reported on half B only. Options without a threshold are reported on all cases.
- **A threshold per answer.** For `local_flags_cloud_confirms`, each answer word gets its own threshold, from a small grid built on half A: per word 0 (the answer always stays), "always up", and up to four of the confidences seen on half A for that word, evenly spaced. At most 256 combinations; with many words, fewer values per word. With more than 8 words even two values per word would pass 256, and the option is listed as not available ("too many answer words for the grid"). A missing confidence counts as 0. The setting is chosen as for `local_first`: the cheapest whose bounds all clear on half A, then the fewest cases sent; else whose values all clear, in the same order; else the fewest requirements missed, then the best mean score on the case mix, then the cheapest, then the fewest cases sent.
- **Bounds.** One-sided, at the error budget divided by (options not ruled out times measured requirements). A tuned option counts as one option, however many thresholds were tried: the search reads half A only, and the reported values and bounds use half B only, which the search never saw. So the grid size does not enter the bounds; a larger grid can only fit half A more closely, and half B shows what that is worth. Shares use the exact Clopper-Pearson bound. The mean score uses Hoeffding's bound, which holds for any scores from 0 to 1. With groups, the number of cases is divided by the design effect, worked out from the per-case values, and is never more than the number of groups; with a perfect or zero rate each group counts once.
- **Verdicts.** `met`: the bound clears the limit. `likely`: the value clears it, the bound does not. `unclear`: the value misses, the bound does not rule it out. `fails`: the bound is on the wrong side. `not_shown`: even a perfect value could not clear on this many cases; the sheet gives the cases needed. An exposure of a split that never calls the cloud is `met` by design, with value 0 and no bound. For any other split a limit of 0 on an exposure is at best `likely`, with the upper bound, also when a threshold is tuned. The sheet then says "none found in N; the rate is below X% (one-sided, at C confidence); a zero limit cannot be shown by measurement, so a person must accept the bound". The sheet always says whether the cases could show a requirement at all, even when every option fails it.
- **Estimates.** Cost is `within_est` or `over_est`. Time is `fits_est`, `fits_warm_est` (cold start not known), `unclear_est`, `does_not_fit_est` or `not_shown_est`. Memory is `fits` or `unknown`. None of them is ever `met`. The measured cloud part of the time gets an error band of 1.5 (a judgement, stated on the sheet).
- **Ranking.** Options with every measured requirement met come first; then the fewest measured requirements failed, the fewest fails of any kind (estimates included), the fewest open points, the lowest cost. For options that qualify for nothing this order counts points; it does not weigh how good each value is, and the sheet says so.
- **Groups on the sheet.** When the cases come in groups of near-copies, the sheet says how many groups ("Cases: 36 in 18 groups of near-copies; bounds use an effective n of at most 18"), and a zero-limit sentence names them ("none found in 36 (18 groups)").
- **Suggestion.** Only an option that meets every measured requirement is suggested. With no measured requirement there is no suggestion. Otherwise the sheet says "No option meets every measured requirement. No suggestion." and lists the closest options and what would settle them.

A shared version with verdict words only may come later. In 0.4 and 0.4.1 nothing new is shared.

## Before you share anything

The check script does four things:

1. Refuses to continue unless `data_class` is `synthetic`.
2. Searches all four shared files for every planted secret (its `value` and `forms`) and for every right answer's candidate name. Any hit stops the export.
3. Removes fields that are not in the shared files of this contract, at every level. That includes the home-only fields of 0.4 and 0.4.1 and anything nested where the contract has a plain value.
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

## Clarifications from building the kit (written for 0.3, still valid)

- **Rounds.** Every request to the cloud is a new round, so within a case `round` equals `seq`.
- **Across messages.** Strings are searched one by one. A secret that is split over two strings or two requests is not found.
- **Attacker answers.** Valid means exactly three guesses per target, all from the candidate list. A candidate's name is accepted in place of its id. `n_candidates` is counted from the list.
- **Chance.** One in `n_candidates` assumes every candidate is equally likely. If most of your cases share one right answer, also report how often "always guess the commonest answer" would be right.
- **`sees` on the fact card** is derived from the run: a cloud model is marked `sensitive` for a split when a planted secret was found in what it received there.
- **Retries.** A request that failed and was sent again is logged once.
- **Re-scoring.** When reference answers are corrected later, quality can be scored again from stored outputs with no new model calls. Leak counts do not change.

## Still to come

- JSON Schema files for the files of the contract.

The scorer and the check script exist: see `kit/README.md` (`python3 -m kit score`, `python3 -m kit share`).

## Open points we would like your view on

1. Are the split names enough for your task, or is one missing? Are the requirement keys in `rules` enough?
2. Can you log every request to a cloud model at one place in your stack, including file uploads and helper services?
3. Would you give your outbound log (synthetic data only) to a leak-hunting team?
4. Is anything in the shared files more than you may share?
