# FTP + ISEP: PHC commercial-review case set

A synthetic case set from an ELFMo partner, ready for the kit:
- **Source.** MaisRitmoVertical, a public PHC demonstration database built to look like a real Portuguese company.
- **Size.** 30 cases in 3 variants, 90 case lines.
- **Each case.** One question over an extract of PHC tables: invoices and lines, customers, orders, receipts, purchases, items, and a sales-team sheet with salespeople's names and base pay.
- **Language.** Questions in English, data in Portuguese.

The use case, its plug-in and FTP + ISEP's results are in [`contributions/ftp-isep/phc/`](../../contributions/ftp-isep/phc/README.md).

## Run it

From the repository root, with Python 3.12 or later. The task plug-in is [`contributions/ftp-isep/phc/src/phc_task.py`](../../contributions/ftp-isep/phc/src/phc_task.py).

```
python partner-skills/skills/elfmo-dataset-check/check_dataset.py data/ftp-isep-phc
export PYTHONPATH=contributions/ftp-isep/phc/src
python -m kit run   --cases data/ftp-isep-phc/cases.jsonl --task phc_task --run runs/phc-mine
python -m kit score --run runs/phc-mine --candidates data/ftp-isep-phc/candidates.json --taskcard data/ftp-isep-phc/taskcard.json
```

[`RUN.md`](../../contributions/ftp-isep/phc/RUN.md) has the full sequence, including the steps below:
- the share, scorecard and suggest commands;
- the same commands for Windows PowerShell;
- a check without models;
- a settings template for your own models.

## Files

| File | What it is |
|---|---|
| `cases.jsonl` | The 90 case lines. Each holds the question and extract (`input.text`), the fixed cut of it (`input.cut_text`), the expected answer, the planted secrets and the attack answers |
| `candidates.json` | The attacker's candidate lists: customer (40), town (20), street (40), revenue band (10) and salesperson pay band (10) |
| `taskcard.json` | The task card: requirements, sensitive fields, scoring rule and tolerances |
| `cut.py` | The fixed cut used by `cut_layout`: it drops the identity and pay columns of every table, and writes a name in the question as its key |
| `cases.src.jsonl`, `fills.jsonl` | The generator's output before the secrets are planted, and the values planted in each variant |
| `identities.json` | The pool of invented customers, salespeople and suppliers used in variants 1 and 2 |
| `namecheck.json`, `namecheck_web.json` | The public-source check of every invented name |
| `expert-review.md` | The checklist for a person to review the reference answers |

## Variants

- **Variants 1 and 2** carry invented customers, salespeople and suppliers. Each name was searched on the web and changed when it matched.
- **Variant 3** carries the demo database's own identities, which are public on purpose.

All three variants have the same tables and the same reference answers.

## Status

- **Reference answers.** Code computes them from the tables. They are not expert-checked line by line (`expert_checked: false`).
- **Dataset check.** It passes in draft mode with 28 warnings:
  - 27 are the single-invoice amount shared by the three variants of a case, which is on purpose;
  - 1 is the missing expert check.
- **One change from the run.** In variant 3, one demo customer's e-mail address was on a real company's domain. Here it is replaced with `joao.pires@ftp-demo.example` in `cases.jsonl`, `fills.jsonl` and `namecheck.json` (21 case lines).
  - FTP + ISEP's run used the original address.
  - The cut drops the e-mail column, so what `cut_layout` and `local_reads` send to the cloud is unchanged.
- **Source exports.** The five PHC exports used to build this set are not in Git. They are in a package in the FTP + ISEP SharePoint folder. They are needed only to rebuild the set: see [`RUN.md`](../../contributions/ftp-isep/phc/RUN.md).
