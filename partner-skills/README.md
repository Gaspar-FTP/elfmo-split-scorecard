# ELFMo partner skills: make your hackathon dataset with AI

- **What this is.** Four small AI-agent skills, a build script and a checker that turn your task into the dataset the ELFMo hackathon needs: a task card, 20 to 30 synthetic cases with expected answers and planted secrets, and the attacker's candidate lists.
- **Who does what.** The AI asks you a few questions and writes the files. A person who knows the task checks the expected answers. Plan on two to three hours of that person's time.
- **What you get.** `taskcard.json`, `cases.jsonl` and `candidates.json` in the format of the file contract v0.4 (0.3 files stay valid), checked by a script.
- **Synthetic only.** Nothing real goes in. Never paste a real document into an AI to "make it synthetic".
- **No agent tool?** The same steps as copy-paste prompts for ChatGPT, Copilot, Le Chat or Gemini are in [`prompts/`](prompts/README.md).

## What is in the folder

```
partner-skills/
  README.md                       this page
  AGENTS.md                       pointer for agents that read AGENTS.md (Codex, Cursor, others)
  skills/
    elfmo-dataset/                 the whole job, steps 1 to 4 in order
    elfmo-task-card/               step 1: interview, splittable, taskcard.json
    elfmo-synthetic-cases/         step 2: 20-30 cases with expected answers (cases.src.jsonl)
    elfmo-plant-secrets/           step 3: secrets, variants, candidates, name check, build_cases.py,
                                   templatize.py for cases you already have
    elfmo-dataset-check/           step 4: check_dataset.py and the expert checklist
  prompts/                        the same steps for a plain chat assistant
  examples/
    contact-centre/               worked example: billing reply in Portuguese, splittable yes
    scam-sms/                     small example: is this SMS a scam, splittable no
```

## Install

You need Python 3.8 or newer for the two scripts. Nothing else to install.

**Claude Code.** Copy the skill folders into your project, or into your user folder for all projects:

```
cp -r partner-skills/skills/elfmo-* .claude/skills/        # this project
cp -r partner-skills/skills/elfmo-* ~/.claude/skills/      # all projects
```

Start Claude Code in that project and say: *"Use elfmo-dataset to build our ELFMo hackathon dataset."*

**Codex.** Copy the folders into `.agents/skills/` in your repository (Codex scans it), or into your user skills folder (`~/.codex/skills/` or `~/.agents/skills/`, depending on the version; restart Codex after copying). If skills do not show up, put `partner-skills/` in the repository: `AGENTS.md` tells Codex where to read.

**Other agents** (Cursor, Gemini CLI, Copilot agent, Aider …). Put `partner-skills/` in the workspace and say: *"Read partner-skills/AGENTS.md and follow it."* Every `SKILL.md` is plain Markdown, so any agent that can read files and run Python can follow it.

## The order

1. **Task card** (`elfmo-task-card`). About six plain questions about your task. The AI decides whether the task can be split (yes, partly, no) and writes `taskcard.json`. You approve it.
2. **Cases** (`elfmo-synthetic-cases`). The AI plans 20 to 30 cases (easy, typical, hard) as a table. You approve the plan, then the first three cases, then it writes the rest, with an expected answer for each.
3. **Secrets** (`elfmo-plant-secrets`). The AI fills each case with invented names, numbers and addresses (direct secrets) and hints such as a local branch (indirect secrets), makes a second variant with fresh secrets, writes the candidate lists, checks every invented name against public registers and maps, and builds `cases.jsonl`.
4. **Check** (`elfmo-dataset-check`). `check_dataset.py` checks everything against the contract. The AI fixes errors. Your expert goes through the checklist and marks each case `expert_checked: true`.

## Ten-minute walkthrough

1. Install the skills (above) and open your agent in an empty folder.
2. Say: *"Use elfmo-dataset. Our task: draft the agent's reply to a customer chat about a billing problem. Inputs are Portuguese chats. Put the dataset in ./elfmo-dataset."*
3. Answer the interview. Short answers are fine. Read the task card it shows you, especially `splittable` and the fields marked sensitive. Say yes or correct it.
4. Read the case plan table. Is the mix of situations right? Are the hard cases hard? Say yes or correct it.
5. Read the first three cases. Do they sound like your real work? Correct the tone now; it carries to the rest.
6. Let it plant secrets, run the name check and build. If it has no web access it will tell you which names still need checking.
7. Look at the checker report at the end. It should say `RESULT: PASS` (the draft check; `--final` waits for your expert). The warnings it lists are explained in the report.
8. Give the expert checklist (in `skills/elfmo-dataset-check/SKILL.md`) to the person who knows the task.

See `examples/contact-centre/` for what you should end up with.

## What a person must still check

- **Every expected answer.** The AI wrote them. They are marked `"expert_checked": false` until your expert has checked and corrected them.
- **Realism.** Would these inputs turn up in your work? Are the hard cases the ones your colleagues find hard?
- **Nothing real.** No real customer, colleague, project or address, even by accident. The name check helps; it does not replace a look by someone who knows your customers.
- **The secrets.** Are the planted values the ones your company would not want sent out? Does the indirect hint really give the city or branch away?
- **The task card**, before it is shared: no names or values in it.

Then run `python3 skills/elfmo-dataset-check/check_dataset.py <your folder> --final`. It fails until your expert has marked every case `expert_checked: true` and every invented value is in `namecheck.json`; that is on purpose. When it passes, the dataset is ready for the hackathon.

A first try or a worked example can be smaller than 20 cases; the checker only warns about the count.

## The files you end up with

| File | Stays | Holds |
|---|---|---|
| `taskcard.json` | shared later | the task in a few lines, no data |
| `cases.jsonl` | home | the cases, expected answers, planted secrets, right answers |
| `candidates.json` | home | what an attacker picks from |
| `cases.src.jsonl`, `fills.jsonl` | home | the sources `cases.jsonl` is built from; edit these, then rebuild |
| `namecheck.json` | home | which invented values were checked, where |

The formats are defined in the ELFMo file contract v0.4 (`docs/file-contract.md` in this repository, https://github.com/GranlundAI/elfmo-split-scorecard; 0.3 files stay valid). `cases.jsonl` carries three extra home fields the contract allows: `difficulty`, `expert_checked`, `notes_for_expert` (and `source_text` for PDF inputs). If you put a `cut.py` with a fixed cut in the folder, the build also writes `input.cut_text`, which the `cut_layout` split sends.

## Questions

**Can we write the cases ourselves, without the AI?** Yes. Write `cases.jsonl` by hand or with your own generator and run the checker on it. The skills are a shortcut, not a requirement.

**We already have synthetic cases. Do we start over?** No. Tell the agent they are synthetic and say *"Use elfmo-dataset, short path: convert our existing cases."* It writes the task card, marks the names, addresses and other values already in your text as planted secrets (`existing.jsonl`), and `templatize.py` turns them into the usual source files. Your labels or answers stay as they are (mapped to fixed words); cases with nothing personal in them stay in. See "Short path" in `skills/elfmo-dataset/SKILL.md`.

**Can we use our real documents as a model?** Describe them in your own words, or give a blank template or a public sample. Do not paste a real one into a cloud AI. If you want to work from real documents, do it with a model that runs inside your own walls.

**What if our task cannot be split?** Then `splittable` is `no` (the secret is the evidence, as in a scam SMS). You still make cases and plant secrets; the hackathon then compares a local model with a better-protected cloud model. See `examples/scam-sms/`.
