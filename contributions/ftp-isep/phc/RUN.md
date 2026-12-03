# Run the PHC use case with your own models

This guide is for partners who want to repeat the FTP + ISEP experiment, or extend it, with their own models. Everything runs from the repository root, with Python 3.12 or later and only the standard library. FTP + ISEP's own run and its results are in [`results/`](results/README.md).

## 0. Get the code

Until pull request [#3](https://github.com/GranlundAI/elfmo-split-scorecard/pull/3) is merged, the use case is on its branch:

```
git clone https://github.com/GranlundAI/elfmo-split-scorecard
cd elfmo-split-scorecard
git fetch origin pull/3/head:ftp-isep-phc-pr
git checkout ftp-isep-phc-pr
```

After the merge, `main` has everything.

## 1. The dataset

**The built dataset is in the repository, in [`data/ftp-isep-phc/`](../../../data/ftp-isep-phc/README.md). You need nothing else to run.** It holds 30 cases in 3 variants (90 case lines), the attacker's candidate lists, the task card, the fixed cut and the name checks. Check it:

```
python partner-skills/skills/elfmo-dataset-check/check_dataset.py data/ftp-isep-phc
```

It should report PASS with 28 warnings:
- 27 are the single-invoice amount shared by the three variants of a case, which is on purpose;
- 1 says the reference answers are not expert-checked.

The data is synthetic: MaisRitmoVertical, a public PHC demonstration database built to look like a real Portuguese company. Every column is named and explained without looking at the rows:
- [`schema/`](schema/README.md): the ordered mapping of every export (position, table, PHC column, local column, and the SQL type for the headerless ones);
- [`schema/data-dictionary.md`](schema/data-dictionary.md): keys, joins, revenue rules, document series and sensitivity labels.

## 2. Choose your models

[`run-config/settings.phc-openrouter.env.example`](run-config/settings.phc-openrouter.env.example) is a template for the kit's `openai` backend through OpenRouter. It sets:
- an open-weight small model as the local stand-in;
- an open-weight model at an EU operator;
- two attackers from different vendors.

Copy it to `.env` at the repository root. Put the keys in your shell, never in a committed file. Any OpenAI-compatible endpoint works, including your own local server for the local role (`ELFMO_LOCAL_IS_STANDIN=false`).

FTP + ISEP ran every role through the Codex command-line tool with a ChatGPT sign-in, as recorded in [`run-config/settings.phc.env`](run-config/settings.phc.env). That needs the kit's `codex` backend. It lives in branch `ftp-isep-phc` of [Gaspar-FTP/elfmo-split-scorecard](https://github.com/Gaspar-FTP/elfmo-split-scorecard/tree/ftp-isep-phc) and is proposed to the kit separately. Nothing else here depends on it.

## 3. Run, score and compare

**Check the set-up first, without any model.** The `fake` backend answers at once and costs nothing. Two cases are enough. In Linux, macOS or Git Bash:

```
PYTHONPATH=contributions/ftp-isep/phc/src ELFMO_BACKEND=fake python -m kit run --cases data/ftp-isep-phc/cases.jsonl \
  --task phc_task --run runs/phc-check --limit 2 --splits all_cloud_top,all_local,cut_layout,mask_model,local_reads
```

In Windows PowerShell:

```
$env:PYTHONPATH = "contributions/ftp-isep/phc/src"; $env:ELFMO_BACKEND = "fake"
python -m kit run --cases data/ftp-isep-phc/cases.jsonl --task phc_task --run runs/phc-check --limit 2 --splits "all_cloud_top,all_local,cut_layout,mask_model,local_reads"
Remove-Item Env:ELFMO_BACKEND
```

Every unit should end `ok`. The scores are 0, because the fake answers are empty.

**Then the real run** (Linux, macOS, or Git Bash on Windows):

```
export PYTHONPATH=contributions/ftp-isep/phc/src          # the task plug-in: phc_task.py
D=data/ftp-isep-phc
python -m kit run   --cases $D/cases.jsonl --task phc_task --run runs/phc-mine \
                    --splits all_cloud_top,all_cloud_open_eu,all_local,cut_layout,mask_model,local_reads
python -m kit score --run runs/phc-mine --candidates $D/candidates.json --taskcard $D/taskcard.json
python -m kit share --run runs/phc-mine --taskcard $D/taskcard.json
python -m kit scorecard --run runs/phc-mine
python -m kit suggest   --run runs/phc-mine --taskcard $D/taskcard.json --cases $D/cases.jsonl
python contributions/ftp-isep/phc/src/analyse_run.py --run runs/phc-mine --cases $D/cases.jsonl --out runs/phc-mine/analysis
```

**The same in Windows PowerShell:**

```
$env:PYTHONPATH = "contributions/ftp-isep/phc/src"
$D = "data/ftp-isep-phc"
python -m kit run   --cases $D/cases.jsonl --task phc_task --run runs/phc-mine `
                    --splits "all_cloud_top,all_cloud_open_eu,all_local,cut_layout,mask_model,local_reads"
python -m kit score --run runs/phc-mine --candidates $D/candidates.json --taskcard $D/taskcard.json
python -m kit share --run runs/phc-mine --taskcard $D/taskcard.json
python -m kit scorecard --run runs/phc-mine
python -m kit suggest   --run runs/phc-mine --taskcard $D/taskcard.json --cases $D/cases.jsonl
python contributions/ftp-isep/phc/src/analyse_run.py --run runs/phc-mine --cases $D/cases.jsonl --out runs/phc-mine/analysis
```

`PYTHONPATH` must be set for both `run` and `score`, because `score` loads the plug-in again. The template sets `ELFMO_MAX_CALLS=2600`. The full run with six splits and two attackers makes about 1,620 model calls, more than the kit's default cap of 1,500. With your own `.env`, raise the cap, or `score` stops halfway (run it again to resume). After the attacker calls, `score` searches the outbound log for every planted secret. It makes no model calls then, but on this set it takes a while: about 28 minutes on a laptop for all 90 lines and six splits. It may look stuck, so let it finish. Use `py -3.13` or `python3` in place of `python` if your default Python is older than 3.12.

The run is resumable: run the same command again after a stop, and add `--retry-failed` to redo failed units. To run one variant first, pass a cases file with only that variant's lines.

FTP + ISEP's tokens per split give a rough idea of the size before you start: see the cost table in [`results/README.md`](results/README.md). The large cases (up to 83,000 tokens of input) are most of it, and an attacker call reads the whole log of a unit. [`src/subset_run.py`](src/subset_run.py) copies the complete units of chosen variants into a new run folder, for a balanced scorecard after a partial run.

## 4. Optional: rebuild the dataset from the PHC exports

You need this only to change the questions or the planted secrets. The source exports are not in Git. They are in the FTP + ISEP folder on SharePoint:

**[FTP + ISEP datasets on SharePoint](https://helsinkifi.sharepoint.com/:f:/r/sites/ELFMo/Shared%20Documents/General/Meetings/Plenaries/2026-12%20Helsinki/Datasets/FTP%26ISEP?d=w7fac8469aa724d37bd7df8c3009018a6&csf=1&web=1&e=TEoLEF)** (access is managed by SharePoint).

Use the package `ftp-isep-phc-dataset-2026-12-02.zip` in that folder. The older billing and employee CSV files in the same folder are an earlier snapshot. Their column layout differs and they cannot be used with the mappings below.

| Folder in the package | Content |
|---|---|
| `exports/` | The five exports of 2026-12-02 with their header row restored, each with a `.metadata.json` file holding hashes and counts. See the list below |
| `exports/raw/` | The three exports as delivered without a header row (orders, receipts, purchases) |
| `current_account/` | The synthetic customer current account (CC), made by [`src/make_current_account.py`](src/make_current_account.py) |
| `dataset/` | The dataset exactly as FTP + ISEP ran it. It differs from [`data/ftp-isep-phc/`](../../../data/ftp-isep-phc/README.md) only by one demo e-mail address, which the repository copy replaces |

The five exports in `exports/`:
- billing FT+FI+CL: 699 columns, 1,665 rows;
- employees PE: 232 columns, 24 rows;
- orders BO+BI: 427 columns, 726 rows;
- receipts RE+RL: 314 columns, 91 rows;
- purchases and items FO+FN+ST: 589 columns, 606 rows.

Copy the package's `exports/` files to `contributions/ftp-isep/phc/local/data/<billing|employees|orders|receipts|purchases>/`. Keep the names the generator expects:
- `billing_with_headers.csv`;
- `employees_with_headers.csv`;
- `orders_with_headers.csv`;
- `receipts_with_headers.csv`;
- `purchases_with_headers.csv`.

The `local/` folder is ignored by Git.

If you start from a headerless export instead, convert it with its mapping. [`schema/billing-columns.md`](schema/billing-columns.md) has all the commands:

```
python contributions/ftp-isep/phc/src/prepare_billing_csv.py \
  --input <Tabela_BO+BI_MaisRitmo.csv> --output contributions/ftp-isep/phc/local/data/orders/orders_with_headers.csv \
  --schema contributions/ftp-isep/phc/schema/orders-columns.csv --delimiter semicolon --headerless --data-class synthetic
```

Then build. The task card, the pool of invented identities and the web name checks are hand-made inputs, so copy them from the repository first:

```
mkdir -p contributions/ftp-isep/phc/local/dataset
cp data/ftp-isep-phc/taskcard.json data/ftp-isep-phc/identities.json data/ftp-isep-phc/namecheck_web.json contributions/ftp-isep/phc/local/dataset/
python contributions/ftp-isep/phc/src/make_current_account.py       # synthetic CC, seed 20261202
python contributions/ftp-isep/phc/src/build_phc_cases.py            # cases.src.jsonl, fills.jsonl, candidates.json, cut.py
cd contributions/ftp-isep/phc/local/dataset
python ../../../../../partner-skills/skills/elfmo-plant-secrets/build_cases.py .      # cases.jsonl with input.cut_text
python ../../src/make_namecheck.py                                   # namecheck.json
cd -
python partner-skills/skills/elfmo-dataset-check/check_dataset.py contributions/ftp-isep/phc/local/dataset
```

A rebuild gives the same questions, tables and reference answers: all 90 expected answers are identical. It is reproducible, because the generator now assigns invented identities in a fixed order. The FTP + ISEP build used an order that changed from one run to the next. So in 46 of the 60 inputs of variants 1 and 2, a rebuild picks other invented identities than the repository copy. In 21 inputs of variant 3, a rebuild brings back the original demo e-mail address that the repository copy replaces.

## What the plug-in does

| Part | File | In short |
|---|---|---|
| Task plug-in | [`src/phc_task.py`](src/phc_task.py) | Prompts and the answer form, built from the shape of the expected answer. Also the rule scorer: amounts within EUR 0.01, percentages within 0.1 points, counts, dates and sets exact. Then the mask prompt and `local_reads` |
| Fixed cut | [`src/cut.py`](src/cut.py) | Drops the identity and pay columns of every table and writes a name in the question as its key |
| Case generator | [`src/build_phc_cases.py`](src/build_phc_cases.py) | The 22 question slots, the reference answers computed from the tables, the planted secrets and the attack targets |
| Analysis | [`src/analyse_run.py`](src/analyse_run.py) | Quality by input size, family and identity arm. Secrets found by category, attacker hits and a tolerance sensitivity check |
| Slides | [`src/make_deck.js`](src/make_deck.js) | The results deck from `results/analysis.json` and `results/deck-text.json` (needs `pptxgenjs` from npm) |
