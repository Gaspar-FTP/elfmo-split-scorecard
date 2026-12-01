# Local evaluation workspace

Everything in this folder is ignored by Git except this README. There are no source CSV copies or SharePoint configuration files here.

```text
local/
  dataset/
    taskcard.json
    cases.src.jsonl
    fills.jsonl
    cases.jsonl
    candidates.json
    namecheck.json
  prompts/
  runs/
```

This folder is reserved for future contract working files, planted secrets, expected answers, prompts, outbound logs, stand-in logs and intermediate model outputs. No evaluation dataset has been built yet.

## Source data

The SharePoint dataset link is recorded in the [PHC use case](../README.md#source-data-and-sharepoint); the CSV files and their contents stay outside this public repository. Folder contents and access have not been verified here. SharePoint manages access to the data. There is no automatic upload or download configuration.

## Dataset validation

Keep future contract dataset files together in `dataset/` so the existing checker can read them. From the repository root:

```powershell
python partner-skills/skills/elfmo-dataset-check/check_dataset.py contributions/ftp-isep/phc/local/dataset
```

This command requires the dataset files to exist first. Final validation uses `--final` and requires human review of expected answers and records of invented-value checks. The evaluation cases must be synthetic.

After running the experiment and the pre-share checks, export only the four deliverable files to `../shared/`. Logs and expected answers stay local. The updated contract also permits a local `quality.jsonl` for a custom pipeline; its format is pending publication with the kit.
