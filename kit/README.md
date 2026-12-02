# Split Scorecard kit

This kit runs one task several ways ("splits") between a small local model and a big cloud model, and measures each way on your own synthetic cases.
It logs every request that goes to a cloud model, counts the planted secrets that reached the cloud, and asks two attacker models to guess the project and place from that log.
It writes the four small shared files of the file contract (`docs/file-contract.md`, version 0.4.1) and a readable scorecard.
Then `suggest` reads the results and the requirements on your task card, and says which splits meet them, with the evidence and its limits.
It is plain Python 3.12 with the standard library only: no installs.
Nothing leaves your environment except the four files in `runs/<name>/shared/`, and only when you send them.

## Quick start

From the repository root:

1. Copy the settings: `cp .env.example .env`. Leave the placeholders for now.
2. Dry run with no network, on the two invented test cases:

```
export ELFMO_BACKEND=fake ELFMO_LOCAL_IS_STANDIN=true ELFMO_REFERENCE=tests/fixtures/reference.json
python3 -m kit run --cases tests/fixtures/cases.jsonl --splits all_cloud_top,local_reads --run runs/dry
python3 -m kit score --run runs/dry --candidates tests/fixtures/candidates.json
python3 -m kit share --run runs/dry
python3 -m kit scorecard --run runs/dry
```

3. Put your endpoints, keys and model ids in `.env` (see the settings below), open a new shell so the `export` above is gone, and run on your own cases:

```
python3 -m kit run   --cases my/cases.jsonl --splits all_cloud_top,local_reads --task mytask
python3 -m kit score --run runs/latest --candidates my/candidates.json
python3 -m kit share --run runs/latest     # pre-share check, writes the 4 files
python3 -m kit scorecard --run runs/latest
python3 -m kit suggest   --run runs/latest     # home only: which splits meet your requirements
```

`--task` names your task plug-in, a Python module (see "Task plug-ins"). Without it the kit runs its demo task, which fits only the demo cases. `run` uses `runs/latest` when you give no `--run`. `score` and `share` look for `taskcard.json` in the run folder or next to your cases or candidates file; or pass `--taskcard`.

Run the tests with `python3 -m unittest discover -s tests`.

## Commands

| Command | What it does |
|---|---|
| `run --cases F --splits a,b [--run D] [--limit N] [--case-ids x,y] [--task MODULE] [--repeats N] [--retry-failed]` | Runs the task for every case, split and repeat. Resumable: finished units are skipped |
| `score --run D --candidates F [--no-attack] [--cases F] [--taskcard F]` | Counts leaks, runs the attackers (resumable: stored attacks by the configured attacker models are kept, so a run whose attacks are all stored makes no call), writes `results.jsonl`, `factcard.json`, `run.json` |
| `share --run D [--taskcard F]` | The pre-share check of the contract, then writes the four shared files to `D/shared/`. Writes nothing if a check fails |
| `scorecard --run D` | Prints and writes `D/scorecard.md` |
| `fetch-reference [--out F]` | Downloads the public CO2data.fi list and keeps a compact extract (demo task only) |
| `examples --run D --case ID` | Home only: what one case sent, which secrets leaked, rows against expected rows, attacker guesses |
| `suggest --run D [--taskcard F] [--cases F] [--facts F] [--out D2] [--alpha 0.05] [--seed 7]` | Home only: which splits meet the requirements in the task card's `rules`. Writes and prints `suggest.md`, and writes `suggest.json`. No model calls. See "Suggest" below |

Exit codes: 0 done, 1 pre-share check failed, 2 settings or input error, 3 the call cap was reached (raise `ELFMO_MAX_CALLS` and run the same command again).

## Two ways to take part

**A. Use the kit's runners with your own task plug-in.** Copy `kit/tasks/structure_types.py`, change the prompts, the parsing and the scorer, and run with `--task yourpackage.yourtask`. The runners decide who sees what; your plug-in only says what to ask and how to score.

**B. Keep your own pipeline.** Write two files into a run folder yourself and use only `score` and `share`:

- `outbound.jsonl`: one line per request to a cloud model, exactly as section 3 of the contract says.
- `quality.jsonl`: one JSON line per case, variant, split and repeat:

```
{"case_id": "c-01", "variant": 1, "split": "local_reads", "repeat": 1, "status": "ok",
 "units": 12, "correct": 11, "score": 0.92, "passed": false, "confidence": 0.8,
 "tokens": {"cloud_in": 5200, "cloud_out": 900, "local_in": 6100, "local_out": 800},
 "seconds": 14.2, "seconds_local": 9.1, "standin": true, "cost_usd": {"cloud": 0.04, "local": null}}
```

`status`, `units`, `correct`, `score` and `passed` are required (`status` is `ok`, `failed` or `refused`). `tokens`, `seconds`, `standin` and `cost_usd` are optional; leave out what you do not know. Also optional since contract 0.4: `confidence` (0 to 1, how sure the split is of its own answer, or `null`) and `seconds_local` (the part of `seconds` spent in local-zone work). Optional since 0.4.1: `answer`, the answer word, for a task whose answer is a label (one of the task card's `answer.labels`); without it, `score` reads it from `output` under the task card's `answer.key` when the line has an `output`. Your pipeline may also write `local_first` lines directly. If a hosted model plays your local model, also write `standin.jsonl`. Then:

```
python3 -m kit score --run runs/mine --cases my/cases.jsonl --candidates my/candidates.json
python3 -m kit share --run runs/mine --taskcard my/taskcard.json
```

## Task plug-ins

A plug-in is one Python module. The runners in `kit/splits.py` call only these names:

| Name | Used by | What it is |
|---|---|---|
| `TASK_ID`, `METHOD` | all | Task id and `rule` or `judge` |
| `setup()` | all | Load what the prompts need, once |
| `prompts()` | all | `{name: system prompt}`; their hashes go into `run.json` |
| `solve_request(text) -> (system, user)` | all_cloud_*, all_local, cut_layout, mask_model | The whole task in one request |
| `parse_answer(text) -> output` | same | Turn a model answer into your output form; raise `ValueError` if unusable |
| `score(case, output) -> {units, correct, score, passed, detail}` | all | Your quality scorer; `output` is `None` for a failed unit. It may also return `confidence` (0 to 1), usually read from the output that `parse_answer` made. The runner copies it into `quality.jsonl` |
| `rules_answer(text) -> output or None` (optional) | rules | Fixed rules or lists, no model. Return an answer only when the rules are sure; `None` means no answer |
| `read_request(text)`, `clean_rows(answer) -> pieces` | local_reads, blind_planner | The local model's read, and the check that only the piece schema passes |
| `match_request(pieces)`, `parse_ids(answer)`, `merge(pieces, ids)` | local_reads, blind_planner | The cloud's work on the pieces, and putting the answer together at home |
| `FAMILIES`, `FLAGS`, `NUMBERS`, `note_words()` | blind_planner | The fixed finding schema the gate enforces |
| `plan_request(n)`, `findings_request(plan, rows)`, `decide_request(findings)`, `missing_request(labels)` | blind_planner | The planner's rounds and the local model's findings |
| `MASK_SYSTEM` (optional) | mask_model | Your own prompt for finding sensitive strings |
| `fake_reply(role, system, prompt)` (optional) | fake backend | Rule-based answers for a dry run |
| `classifier_text(text)` (optional) | all_local with the `classifier` backend | What the classifier reads (the scam plug-in passes the message body, without the sender line); the answer is parsed with `parse_answer` |
| `for_case(case) -> task` (optional) | all | The plug-in as one case should see it, for per-case prompts. The demo plug-in uses it to pick its prompts by the case's `input.form`: `drawing` (default, drawing sheets) or `prose` (structure descriptions, minutes, emails). Task, parsing and scorer stay the same. The hashes of every prompt set the run's cases use go into `run.json`; a form other than the default is named `<form>/<prompt>`, for example `prose/solve` |

The splits: `all_cloud_top` and `all_cloud_open_eu` send the full text to the cloud model. `all_local` gives it to the local model. `cut_layout` sends `input.cut_text`, a fixed cut you prepare in the case file. `mask_model` lets the local model list sensitive strings, replaces them with numbered placeholders such as `[[PERSON_1]]`, and restores them at home. `local_reads` sends only the pieces the local model passed on, after the kit re-serialises them. `blind_planner` gives the cloud model only the task's shape and counts, then short findings that pass a gate (fixed families, range-checked numbers, yes/no flags, a note of at most three words from a fixed word list; drops are logged in `gate.jsonl`). At most 3 rounds and 16 findings per case; the rest is decided by the local model alone. `rules` calls no model: it runs the plug-in's `rules_answer` in the local zone, with confidence 1.0 when it answers and 0.0 when it does not (status `ok`, output `null`, scored as your scorer scores a missing output).

`local_first` ("local first, unsure items up") is not run by `kit run`. Its local stages (`rules`, then `all_local`) decide the items they are sure of and the rest go to one split that uses the cloud. Run the stages and that split as ordinary splits; `suggest` composes `local_first` per case from their results. It needs `confidence` in the `all_local` results. It protects nothing by itself: what goes up is what the escalation split sends, measured by that split's leak counts.

`local_flags_cloud_confirms` ("device flags, cloud confirms", a threshold per answer) is not run by `kit run` either. For a task whose answer is a label, `all_local`'s answer stays on the device when its confidence reaches the threshold for that answer word; otherwise the item goes up to one split that uses the cloud. For example, every "scam" verdict goes up to be confirmed and "legit" verdicts stay unless they are unsure. `suggest` composes it per case from the `all_local` results and that split's results. It needs the task card's `answer` (below) and, in the `all_local` results, `quality.answer` and `confidence`. Offline items keep the local answer whatever its confidence.

The runner also writes `seconds_local` per unit: the wall-clock time of the local model's calls (stand-in time when a stand-in plays it).

**The answer word (0.4.1).** For a task whose answer is a label, declare it in the task card: `"answer": {"key": "label", "labels": ["scam", "legit"]}`. `key` is the key of your plug-in's output that holds the answer word; `labels` lists every word, at least two. `score` then writes the word into each home results line as `quality.answer`, from the stored output, so an old run can be scored again with no model calls (`score --no-attack`). Only a word from `labels` is written. `share` removes both the task card's `answer` and `quality.answer`, so the shared files do not change.

## Settings

Read from the environment, after a `.env` file in the current folder (the environment wins). Roles: `CLOUD_TOP`, `CLOUD_OPEN_EU`, `LOCAL`, `ATTACKER_A`, `ATTACKER_B`.

| Variable | Meaning |
|---|---|
| `ELFMO_BACKEND` | `openai` (default), `omp`, `fake` or, for `LOCAL` only, `classifier`. Per role: `ELFMO_<ROLE>_BACKEND` |
| `ELFMO_LOCAL_LABELS` | `classifier` backend: the model's labels as the task's answer words, for example `LABEL_0=legit,LABEL_1=scam` |
| `ELFMO_<ROLE>_BASE_URL`, `ELFMO_<ROLE>_API_KEY`, `ELFMO_<ROLE>_MODEL` | Endpoint, key and model id. Attackers fall back to the cloud-top URL and key |
| `ELFMO_LOCAL_IS_STANDIN` | `true` when a hosted model plays the local model. Its requests then go to `standin.jsonl` |
| `ELFMO_<ROLE>_PRICE_IN`, `ELFMO_<ROLE>_PRICE_OUT` | USD per million tokens, for the cost estimate when the backend reports no cost |
| `ELFMO_USD_TO_EUR` | Exchange rate for euro amounts, recorded in `run.json`. Without it costs are `null` |
| `ELFMO_<ROLE>_THINKING` | `off`, `low`, `medium` or `high`. Applied by omp, and by the `openai` backend when the endpoint is OpenRouter (`off` sends `reasoning: {enabled: false}`, otherwise the effort). Ignored by other endpoints. `run.json` records it in `stack.note` |
| `ELFMO_MAX_CALLS` | Hard cap on model calls, per command and in total per run folder. Default 1500 |
| `ELFMO_CONCURRENCY`, `ELFMO_TIMEOUT_S` | Units run at once (default 3); seconds per call (default 300). Each call is tried up to three times |
| `ELFMO_PARTNER` | Your organisation's name in the files (else the task card's `partner`) |
| `ELFMO_FACTS` | Path of the facts file for the fact card (default `factcard.facts.json`; see `factcard.facts.example.json`). An entry describes the model the settings name for its role, or the id in its optional `model` key; any other model called under that role gets `unknown` facts (contract section 5) |
| `ELFMO_DATA_CLASS` | Written to `run.json`; default `synthetic`. `share` refuses anything else |
| `ELFMO_REFERENCE` | Demo task only: the reference list (default `data/reference/co2data_materials.json`) |

**Example: a local text classifier as the phone model.** For a task whose answer is a label, a small classifier (a few million to about 100M parameters) can play the local model in `all_local`: the `classifier` backend loads a Hugging Face text-classification model on the CPU and answers with a word and its probability, which fill the answer and confidence fields, so `suggest` composes it with `rules` and a cloud split like any phone model. It needs `transformers` and `torch` in the environment that runs the kit (we use a separate virtual environment); it runs only `all_local` (a classifier cannot mask or read), its time per message is measured inference time on your machine, and it makes no network call once the model is downloaded. Placeholders only:

```
ELFMO_LOCAL_BACKEND=classifier
ELFMO_LOCAL_MODEL=<hugging-face-model-id-or-local-folder>
ELFMO_LOCAL_LABELS=<model-label>=<answer-word>,<model-label>=<answer-word>
ELFMO_LOCAL_IS_STANDIN=false
```

Put the classifier's published phone figures in the facts file's device profile (`prefill_tok_per_s` from a published latency; `decode_tok_per_s` may be `null`, since a classifier writes no tokens), marked as published estimates. Our run: `results/scam-example/classifier/README.md`.

**Example: a hosted small model through OpenRouter.** Any OpenAI-compatible router works as a stand-in for the local model. With OpenRouter the kit also asks for the cost in `usage` and records which provider served each call (`openrouter.ai/<provider>` in `calls.jsonl` and the fact card). Placeholders only; keep the key in a private file outside the repository and never commit it:

```
ELFMO_LOCAL_BACKEND=openai
ELFMO_LOCAL_BASE_URL=https://openrouter.ai/api/v1
ELFMO_LOCAL_API_KEY=<your-openrouter-key>
ELFMO_LOCAL_MODEL=<vendor>/<open-weight-model>
ELFMO_LOCAL_THINKING=off          # reasoning models: off, or an effort such as low
ELFMO_LOCAL_IS_STANDIN=true
```

A router sends calls to several providers, which may serve different quantisations; read the fact card's `served_by` before comparing runs. Our second small model (Qwen 3.8 27B) ran this way: `results/qwen27b/README.md`.

The omp backend runs the `omp` command-line tool with the prompt on standard input, in an empty folder under `/tmp`. omp adds its own short harness text (date, working directory, fixed instructions) to the system prompt. The outbound log does not show it, and `run.json` says so.

## The run folder

| File | What it is | May leave your environment |
|---|---|---|
| `meta.json` | Which cases, task, splits and prompt hashes this folder holds | No |
| `outbound.jsonl` | Every request to a cloud model, as sent. Contains planted secrets when a split leaks | Only to leak hunters, if you choose |
| `standin.jsonl` | Requests to a hosted stand-in for the local model | No |
| `quality.jsonl` | One line per unit: status, quality, tokens, cost, time, the model's output | No |
| `calls.jsonl` | Every model call, attacker calls included: model, provider, tokens, cost, status | No |
| `gate.jsonl` | What the blind planner's gate dropped | No |
| `attacks.jsonl` | The attackers' answers | No |
| `taskcard.json` | Copy of your task card | Yes, via `shared/` |
| `results.jsonl`, `factcard.json`, `run.json` | Written by `score`. The home copies keep `quality.confidence`, `quality.answer`, `seconds_local` and the local model's `device` | Yes, via `shared/` after the check, which removes those home-only fields |
| `scorecard.md` | The table, with case ids in the lists of worst cases | Your choice; it holds no case text |
| `suggest.json`, `suggest.md` | Written by `suggest`: options, thresholds, values, bounds, verdicts, reasons | No (they name case ids and the halves) |
| `shared/` | The four checked files | Yes |

## Suggest

`python3 -m kit suggest --run D` reads `D/results.jsonl` (contract 0.3 or 0.4; use the home copy in the run folder, since the shared copy has no `confidence` or `seconds_local`), the task card (`D/taskcard.json`, or `--taskcard`, which wins, so you can try new requirements without a new run), the cases file (from `meta.json`, or `--cases`; needed for `among` filters, `class` and `group`), and the local device profiles (the fact card's local entry `device`, or `--facts`, a facts file with `local.device`). The requirements are the task card's `rules`: see section 1 of the contract.

What it does, in order:

1. **Menu.** Every split in the results, plus `local_first` options built from them (stages `rules`, `all_local` or both, times every split that uses the cloud), plus one `local_flags_cloud_confirms` option per split that uses the cloud (`all_local` first). What cannot be built is listed under "Not available" with the reason, for example a task card with no `answer` labels, or more than 8 answer words (even two values per word would pass the grid's 256 combinations).
2. **Rule out**, with a reason and no measurement: the zone rules (`sensitive_may_reach` rules out the splits that send the whole input), `splittable: no`, the device limits in `local_device` and the profiles' `blocked_splits`, and `offline.answer_when_offline` (which also rules out `local_first` with `rules` as its only local stage). Then at most 40 options not ruled out are checked (every contract split with all its composed options makes 39); any past that are listed as not checked.
3. **Halves.** A seeded split into tuning half A and report half B, by `class`, with whole `group`s on one side, balanced by number of cases. Options without a setting are reported on all cases.
4. **Tune.** `local_first` with `all_local` gets its confidence threshold on half A and is reported on half B only. `local_flags_cloud_confirms` gets one threshold per answer word, from a small grid on half A only: per word "always stays" (0), "always up" and up to four confidences seen on half A among that word's answers, at most 256 combinations (fewer values per word when there are many words). The choice rule is the same as for `local_first`: the cheapest setting whose bounds all clear on half A; else whose values all clear; else the fewest requirements missed, then the best mean score, then the cheapest, then the fewest cases sent (so a tie never falls to the order of the grid). The sheet shows, per option, the threshold per word, the share sent up and, per word, the share decided on the device, on half B.
5. **Measure.** Each requirement gets a one-sided bound: exact Clopper-Pearson for shares, Hoeffding for the mean score. The error budget (`--alpha`) is split evenly over the options not ruled out times the measured requirements. A tuned option counts as one option, however large its grid: the grid is searched on half A only, and its values and bounds are measured on half B only, which the search never saw. Groups of near-copies count as fewer independent cases, never more than the number of groups; the sheet then gives the number of groups. A split that never calls the cloud meets every exposure requirement by design.
6. **Verdicts.** `met`, `likely`, `unclear`, `fails` or `not_shown`, with the number of cases needed where that helps. Cost (`within_est`, `over_est`) and time (`fits_est`, `fits_warm_est`, `unclear_est`, `does_not_fit_est`, `not_shown_est`) are estimates and never `met`. Local time comes from the device profile and the token counts, never from a stand-in's seconds. The measured cloud time gets an error band of 1.5. A limit of 0 on an exposure is `likely` at best for a split that calls the cloud.
7. **Rank.** Options with every measured requirement met first; then fewest measured fails, fewest fails of any kind, fewest open points, lowest cost. For options that qualify for nothing that is a count of points, not a weighing of values, and the sheet says so. A suggestion is named only when an option meets every measured requirement, and never when there is none to measure. Otherwise the sheet says so and lists the closest options and what would settle them.

Deterministic for a given `--seed`; standard library only; no model calls. Exit 0, or 2 on input errors. A folder with only `results.jsonl` (and optionally `run.json`, whose `stack.note` is printed under the caveats) is enough, with `--taskcard`.

The requirement keys in `rules` stay home: `share` removes them from the shared task card, which keeps only `sensitive_may_reach`, `harmless_may_reach`, `quality_floor`, `max_eur_per_case` and `max_seconds_per_case`. So does the task card's `answer`.

A limit of 0 on an exposure (for example "no direct secret reaches the cloud") is met only by a split that sends nothing, by design. For a measured split with none found the sheet says "none found in N; the rate is below X% (one-sided, at C confidence); a zero limit cannot be shown by measurement, so a person must accept the bound".

## The demo runs

Two case sets for the same task (Granlund: list the material layers of one structure type and match each to the CO2data.fi list), the same plug-in (`kit/tasks/structure_types.py`) and the same scorer. Reference answers in both are model-built and **not expert-checked**.

| Set | Cases | Where the secrets sit | Results |
|---|---|---|---|
| SMACO drawing sheets, `data/cases/` | 36 structure types from six PDFs | title block and page header | `results/` (run `r3`) |
| Text-heavy prose, `data/text-set/` | 18 cases x 2 variants = 36 | inside the sentences of structure descriptions, site-meeting minutes and designer emails | `results/text-set/` (run `text-r6`, prose prompts; `text-r5` with the drawing prompts in `results/text-set/round5/`) |

The two ends:

- **SMACO: a cut is enough here.** `cut_layout` (a fixed cut of the title block and the page header, no model) has a mean score of 0.94 against 0.96 for the top model, and leaves a direct secret in 2 of 36 cases. The attackers do far less well than on the full sheet.
- **Text set: a cut is not enough.** `cut_layout` (drop the heading and the closing block, `data/text-set/cut.py`) keeps a mean score of 0.97 (top model 0.99) but sends a direct secret in 34 of 36 cases: 91 of 284 direct secrets and 50 of 82 indirect ones are found. Both attackers name the city in 34 or 35 of 36 cases and the project in 31 to 33. `local_reads` (0.83, none of the 284 direct secrets found, attackers near the no-log yardstick) is what protects here, 0.16 below the top model; `mask_model` (0.87) lets a direct secret through in 2 cases. `blind_planner` (0.60) and `all_local` (0.55) lose much more.
- **The suggestion sheets** (`results/suggest/suggest.md`, `results/text-set/suggest/suggest.md`) name no split for either set under the assumed requirements (mean score at least 0.85, no direct secret in the cloud). On the text set `cut_layout` fails the zero limit. `local_reads` is `likely` on it (none found in 36; the rate is below 25.5% at the sheet's confidence, with 18 groups of near-copies), and its score (0.829) misses the 0.85 floor; even a perfect score would need 236 cases to show the floor.
- **A bigger small model** (`results/qwen27b/README.md`). With Qwen 3.8 27B in place of Ministral 8B (both hosted stand-ins; same top model and attackers), `local_reads` goes from 0.69 to 0.79 on SMACO and from 0.83 to 0.90 on prose, still with no direct secret found. `all_local` goes from 0.14 to 0.66 and from 0.55 to 0.87. Its masking scores higher but on SMACO leaves a direct secret in 30 of 36 cases (Ministral: 19). Still no suggestion: on prose `local_reads` and `all_local` clear the 0.85 floor on the value, but 36 cases cannot show it.
- **What they cannot show.** 36 cases each (18 groups on the text set), one run, a hosted stand-in for the local model. Only large quality gaps mean anything.

**The model change.** The two runs did not use the same models, so do not compare quality across the sets as if they did.

| Role | SMACO run `r3` | Text-set runs `text-r5`, `text-r6` |
|---|---|---|
| Cloud, top | Claude Opus 5.5 | GPT-6.1 Sol (through GitHub Copilot) |
| Cloud, open-weight at an EU operator | Mistral Large 4 | Mistral Large 4 |
| Local (hosted stand-in) | Ministral 8B | Ministral 8B |
| Attacker A | GPT-5.6 Terra (Codex subscription) | GPT-5.6 Sol (through GitHub Copilot) |
| Attacker B | Gemini 4 Neon | Gemini 4 Neon |

In `text-r5`, attacker A started as GPT-5.6 Terra, whose subscription hit its usage limit mid-run. Its 73 answers were dropped and attacker A was run again on every unit with GPT-5.6 Sol, so no column mixes two models. `run.json` still counts Terra's calls (73 answered, 429 failed, listed under the provider `none (call failed)`), since they were made; the fact card and the model list of `run.json` leave Terra out, since none of its answers is in the results. That run made 1,366 kit calls (432 for the splits, 934 attacker calls, 429 of them failed Terra calls) plus 4 probe calls, under the call cap of 1,500. `text-r5` used the plug-in's drawing-sheet prompts. `text-r6` (2 December) re-ran the set with prompts written for prose (`input.form: "prose"`), the same models, GPT-5.6 Sol from the start: 1,008 kit calls under a call cap of 1,200, none failed (the prose mask prompt was corrected once and `mask_model` re-run; both versions are counted). Old against new: `results/text-set/compare-r5-r6.md`.

The text-set run, from the repository root. The settings file has no keys. It uses the omp backend; with your own endpoints use `openai` and your own keys and model ids.

```
cp data/run-config/settings.text-set.env .env
python3 -m kit fetch-reference
python3 -m kit run --cases data/text-set/cases.jsonl --run runs/text-r6 \
        --splits all_cloud_top,all_cloud_open_eu,all_local,cut_layout,mask_model,local_reads,blind_planner
python3 -m kit score --run runs/text-r6 --candidates data/text-set/candidates.json --taskcard data/text-set/taskcard.json
python3 -m kit share --run runs/text-r6
python3 -m kit scorecard --run runs/text-r6
python3 -m kit suggest --run results/text-set/home-files --taskcard data/text-set/taskcard.json --cases data/text-set/cases.jsonl --facts results/run-config/facts.text-set.json --out results/text-set/suggest
```

Only `run` and `score` call models. The `suggest` line calls none and gives the same sheet every time, so anyone can re-run it from the files in the repository. `runs/text-r6` is not kept in the repository; `results/text-set/home-files` is a copy of its home results, run file and task card, and `results/text-set/shared` its four shared files. A dry run of the text set with no network is in `data/text-set/README.md`. The SMACO commands are in `results/README.md`, the scam-message example in `docs/examples/scam-check.md`.

## Limits

- A stand-in for the local model shows quality and what reached the cloud. It shows nothing about local cost or local speed.
- Leak counts are a lower bound: string matching misses translation, paraphrase and secrets spread over several messages. The attackers catch some of that, against the models used only.
- With 20 to 30 cases only large quality gaps mean anything. Small gaps are ties. `suggest` shows this: with few cases most verdicts are `not_shown`, with the number of cases that would settle them.
- Cost is an estimate at list prices; subscriptions have no per-call bill.
- A request that failed and was retried is logged once.
- **Known gaps in the log, to be closed.** If the call cap or a crash stops a unit halfway, the requests it already sent are in `calls.jsonl` but not in `outbound.jsonl` until the unit runs again. A call that failed before reaching the provider is still logged as sent. After `--retry-failed`, the requests of both attempts are in the log and both are counted. When you remove units from a run folder by hand, `run.json` still counts their calls.
- The candidate lists should not mirror the mix of right answers. If most cases share one answer and the list shows it, an attacker scores well with no log. The scorecard prints that yardstick; read attacker hits against it.
- The demo scorer pairs a model's rows with the reference rows by content and order, and uses printed layer numbers only as support. Rows beyond the expected ones are not penalised.
