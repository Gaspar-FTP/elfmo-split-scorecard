# Worked example: scam check of text messages (the suggest step)

**Status.** 2026-12-01, round 5. The 202 messages are synthetic: an agent wrote a fixed generator (`data/scam-example/make_cases.py`) and every name, number and domain in them is invented. The requirements are assumed for "a security vendor"; no company gave them and none is named. The model run is real: Claude Opus 5.5 as the cloud model, Ministral 3B as a hosted stand-in for a phone model, both through a subscription route. So the measurements are real for these models on these messages. They say nothing about a real company's traffic, and nothing about speed or cost on a real phone.

The result files this page quotes are `results/scam-example/scorecard.md`, `results/scam-example/suggest/suggest.md` (round 5), `results/scam-example/suggest/suggest-r4.md` (the round 4 sheet, kept for comparison) and `results/scam-example/suggest-whatif/suggest.md` (one requirement changed, see "Round 5"). Round 5 made no new model calls: it scored the stored outputs of the round 4 run again, which added the answer word to the home results, and ran `suggest` again. The scorecard and the shared files did not change.

## The task, and why it is a hard case for splitting

Is one incoming text message from an unknown sender a scam? It is a silent background check: a label and a confidence, no written reason.

- **The evidence is the sensitive part.** The sender and the link are what tell a scam from a legitimate message, and the wording does the rest. Hiding names does not help when the link, the number and the wording are the evidence.
- **So the choice is where the model runs and which messages go up.** It is not what to hide in them.
- **Splittable: partly.** The task card says it plainly: features such as the link domain and the cues can be judged without the text, but some scams and some legitimate messages need the wording, which only the text shows.
- **The phone has to answer alone sometimes.** An assumed 5% of messages arrive with no connection and still need a verdict.

The kit's fields: `message_text` and `sender_id` are sensitive, `link_domain` and `cues` are harmless. Step `read` finds the link domain and the cues. Step `decide` labels the message from them.

## Requirements (assumed)

All values are assumptions made for the example. The `why` is in `data/scam-example/taskcard.json`.

| Requirement | Value | Why | Measured or estimate |
|---|---|---|---|
| **Scams caught** | at least 85% of scams | A floor, not a target. Published tests of top cloud models without tuning miss about 7 to 14% of spam at 0.2% false alarms | Measured |
| **Legitimate left alone** | at least 99% of legitimate messages | A wrongly hidden one-time code is worse than a missed advert | Measured |
| **Legitimate text leaving** | at most 10% of legitimate messages reach the cloud | Whether any text may leave is a legal yes or no (consent, ePrivacy), assumed yes with consent. The 10% is a product target on top | Measured |
| **Direct secrets reaching the cloud** | in at most 10% of legitimate cases | Same reasoning | Measured |
| **Cost** | at most EUR 0.67 per 1,000 messages | About 1% of an assumed wholesale price of EUR 2 per user and month, at 30 messages a month | Estimate (list prices) |
| **End to end time** | 95th percentile at most 2.0 s | The verdict should exist before the message is shown or tapped | Estimate |
| **Local time** | 95th percentile at most 1.0 s | Assumed split of the 2 s | Estimate |
| **Device** | download at most 2,500 MB on a flagship and a mid-range phone | Assumed budget for a model inside a consumer security app | Rules out |
| **Offline** | 5% of messages still need an answer | Roaming, no data | Rules out |
| **Volume** | 30,000,000 messages a month, 8% scams (range 2 to 15%) | 1,000,000 users at 30 messages | Used for the class mix of cost and cases sent |

Sensitive and harmless fields may both reach the local model and the cloud. The consent assumption is what lets text leave at all.

## What was run

- **Splits.** `rules` (a blocklist of link domains and a sender allowlist, no model), `all_local` (the 3B stand-in decides alone), `all_cloud_top` (the top model gets the whole message), `local_reads` (the local model extracts features only, and the cloud model decides from those), and `mask_model` (the local model lists sensitive strings, they are replaced with placeholders, the cloud model decides on the masked text).
- **Messages.** 202 in all: 100 scams and 102 legitimate. By language: Finnish 103 (54 scams, 49 legitimate), English 65 (29, 36), Swedish 34 (17, 17). The 100 scams come from 25 campaigns, with several variants of each. The 102 legitimate messages are in 45 groups (template groups and single chat messages). Some messages in both classes are built to be hard: urgent wording, a link, or both. Every second campaign with a link is on the blocklist.
- **Planted secrets.** 206 in total, all in the message text: phone numbers, account and order numbers, addresses, person names.
- **Scoring.** By rule: the label is right. No attacker models were run (`--no-attack`), so the attacker column of the scorecard says "none".

The commands, from the repository root. The settings file has no keys; copy it to `.env`.

```
cp data/scam-example/settings.example-vendor.env .env
python3 -m kit run --cases data/scam-example/cases.jsonl --splits all_cloud_top,all_local,mask_model,local_reads,rules --task kit.tasks.scam_check --run runs/scam-r4
python3 -m kit score --run runs/scam-r4 --candidates data/scam-example/candidates.json --taskcard data/scam-example/taskcard.json --no-attack
python3 -m kit share --run runs/scam-r4
python3 -m kit scorecard --run runs/scam-r4
python3 -m kit suggest --run results/scam-example/home-files --taskcard data/scam-example/taskcard.json --cases data/scam-example/cases.jsonl --facts data/scam-example/facts.example-vendor.json --out results/scam-example/suggest
python3 -m kit suggest --run results/scam-example/home-files --taskcard data/scam-example/taskcard-no-text-target.json --cases data/scam-example/cases.jsonl --facts data/scam-example/facts.example-vendor.json --out results/scam-example/suggest-whatif
```

Only `run` calls models and needs the subscription route. `score` with `--no-attack` calls no model: in round 5 it was run again with `ELFMO_BACKEND=fake` on a copy of the round 4 run, and wrote the same results plus the answer word. The two `suggest` commands call no model and give the same sheets every time, so anyone can re-run them from the files in the repository. `runs/scam-r4` is not kept in the repository. The shared files in `results/scam-example/shared` carry only the 0.3 content: they have no `confidence`, no `seconds_local`, no device profiles and none of the requirement keys, since those stay home. So the demo reads `results/scam-example/home-files`, a copy of the home files of the run, which has them. Since round 5 the home results also carry `quality.answer`, the answer word (`scam` or `legit`), which the task card's new `answer` field tells the scorer where to find. The shared files are byte for byte the same as in round 4.

## What the scorecard measured

Every split on all 202 messages. Scams caught, legitimate left alone and legitimate text leaving are the sheet's figures on all cases (`suggest.md`); the others are from `scorecard.md`. Cost is the cloud part of the scorecard total.

| Split | Units correct | Scams caught | Legitimate left alone | Legitimate cases with a cloud request | Direct secrets found (of 206 planted) | Cloud cost per 1,000 messages (EUR, scorecard) |
|---|---|---|---|---|---|---|
| all_cloud_top | 191 of 202 | 98.0% | 91.2% | 100.0% | 206 | 4.67 |
| all_local (stand-in) | 156 of 202 | 98.0% | 56.9% | 0.0% | 0 | 0 in the cloud |
| mask_model (stand-in) | 177 of 202, 17 units failed | 87.0% | 88.2% | 95.1% | 6 | 4.11 |
| local_reads (stand-in) | 156 of 202 | 92.0% | 62.7% | 100.0% | 0 | 2.72 |
| rules | 59 of 202 | 38.0% | 20.6% | 0.0% | 0 | 0 |

- **The top model alone is good, not good enough.** It catches 98.0% of scams and leaves 91.2% of legitimate messages alone, against a floor of 99%. It also sends all text, so it carries every planted secret.
- **The 3B stand-in catches scams by calling most things scams.** Alone it catches 98.0% and leaves only 56.9% of legitimate messages alone.
- **Rules are cheap and cover little.** They answer only what the blocklist and allowlist settle. The rest has no answer and counts as wrong. They send nothing to the cloud.
- **Masking works as a leak filter here.** Of 206 planted secrets, 6 reached the cloud in `mask_model`. It still sends 95.1% of legitimate messages up, which breaks the 10% target.
- **Cost.** The sheet puts the same splits at the 8% scam class mix, and its figures differ a little from the plain scorecard average (all_cloud_top 4.72, mask_model 4.16, local_reads 2.91). Cost is a list-price estimate, because the run used subscriptions with no per-call bill. One cloud answer costs about EUR 4.7 per 1,000 here, so the EUR 0.67 limit allows about one message in seven to go up (own arithmetic, not a sheet figure).

## What the suggestion sheet says

**Headline: no option meets every measured requirement. No suggestion.** The sheet names no winner and lists the closest options.

Figures in this section are from the round 5 sheet unless they say round 4. Round 5 has three more options (the per-answer ones, next section), so the error budget is shared more thinly and every bound is a little wider than in round 4.

- **Ruled out, with reasons.** Six of the 17 options. `all_cloud_top`, `local_reads` and `mask_model` have no answer offline, because each needs the cloud for every message and 5% of messages must be answered offline. `local_first` with `rules` first and a cloud stage last (`rules > local_reads`, `rules > mask_model`, `rules > all_cloud_top`) has no answer offline for the items the rules cannot decide. The 11 that remain share the error budget: 5% one-sided over 11 options and 4 measured requirements, 0.11% each (round 4: 8 options, 0.16% each). The download limit rules nothing out: the 3B model is 2,038 MB against 2,500 MB.
- **Exposure is met by design where nothing leaves.** `all_local` and `rules` never call the cloud. The sheet shows "sends nothing to the cloud by design" and counts both exposure requirements as met for them. For the other options the exposure requirements are measured.
- **The closest options.** `all_local` and the `local_first` combinations that end in `local_reads`. For `all_local` on all 202 cases, scams caught is `not shown` (98.0%, bound at least 69.0%). Legitimate left alone `fails` (56.9%, bound at least 29.4%). The `local_first` rows are tuned on half A (102 cases) and reported on half B (100 cases, halves balanced by case count). On half B they catch 100.0% of scams (bound at least 56.8%, `not shown`) and leave 43.1% of legitimate messages alone, or 54.9% when `rules` come first (both `fails`).
- **What would settle them.** The bounds count near-copies as fewer cases: the effective number of cases is never more than the number of groups. So the bounds are wide. For scams caught, a perfect value would need 168 cases for `all_local`, and 172 for the `local_first` rows (168 to 183 over all options). The measured value of `all_local` would need about 280 if it held. For legitimate left alone, a perfect value would need 2,025 to 2,994 cases, depending on the option. For the `local_first` rows, which sit on half B only, legitimate text leaving and direct secrets each need 151 cases with a perfect value (0.0% measured, bound at most 26.5%, on 51 cases). Round 4's figures were 160, 164, 268, 1,929 to 2,852 and 144: the same cases, a thinner error budget. Where a figure is for a half-B row, the total case set would need to be about twice as large, because half B is about half of it.
- **The confidence finding.** `local_first` sends a message up only when the local model's confidence is low. On the tuning half A (102 cases) the 3B model's stated confidence was 0.95 on average for its right answers (85) and 0.93 for its wrong ones (17). It barely separates them, and no threshold clears every requirement on half A. Tuning chose threshold 0 for the two rows that end in `local_reads`: the phone decides everything and nothing goes up. For the four rows that end in `all_cloud_top` or `mask_model`, tuning chose threshold 0.9. They decide 99.0% of half B on the phone and send 1.7% of items up. Their legitimate text leaving is 1.9% (bound at most 34.5%, `not shown`), and their legitimate left alone is the same as the rows without a cloud stage, 43.1% or 54.9%. So sending a few items up does not repair the quality.
- **By answer** (new in round 5). On half A the 3B model said `scam` 64 times, 15 of them wrongly, with mean confidence 0.97 when right and 0.96 when wrong. It said `legit` 38 times and was wrong twice, with mean confidence 0.92 when right and 0.70 when wrong. So its mistakes sit almost all in its `scam` answers, and confidence does not pick them out there either.
- **Local time does not fit.** The sheet estimates 5.9 s at the 95th percentile on a flagship phone (1.2 to 29.6 s across the error band) and 58.8 s on a mid-range phone (11.8 to 294.1 s), against a 1.0 s limit. The `local_first` rows are close: 5.8 to 5.9 s and 58.1 s. The scorecard counts about 134 output tokens per case against 414 input tokens, and the profile's decode rate is 46 tokens a second on the flagship and 5 on the mid-range phone. Output length dominates (own arithmetic, not a sheet line). The profiles are published rates for other 3B-class models, carried over, with a band of 5 times and no cold start time.
- **The stack note.** The omp harness adds its own short text to the prompts (date, working directory, fixed instructions), and the outbound log does not show it. The local time estimates use the run's token counts, so they include that text and read somewhat high.
- **End to end time.** For `all_local` on the flagship the sheet says `unclear` (5.9 s, band 1.2 to 29.6 s, against 2.0 s). On the mid-range phone it `does not fit`. The measured cloud part has an error band of 1.5, our judgement. The cloud-first options `does not fit` too: `all_cloud_top` is 3.5 s (2.3 to 5.2).
- **17 `mask_model` units failed.** The 3B stand-in gave no usable list of sensitive strings. The kit fails closed: nothing is sent for those messages, and the scorecard counts them as wrong.
- **Estimates are never "met".** Cost and time are estimates in the sheet. The `local_first` options and `all_local` are `within` the cost limit (at most EUR 0.08 per 1,000). The cloud-first options are `over` it.

## Round 5: device flags, cloud confirms (a threshold per answer)

Round 5 adds "device flags, cloud confirms". The idea: since the 3B model's mistakes are mostly legitimate messages called scams, send its `scam` verdicts up to be confirmed by a cloud split, and let its `legit` verdicts stay unless they are unsure.

**How it is built.** General, not for scams only. The task card declares the answer: `"answer": {"key": "label", "labels": ["scam", "legit"]}`. The scorer writes the answer word into each home results line (`quality.answer`). `suggest` composes a new option, `local_flags_cloud_confirms: all_local > X`, for each split X that uses the cloud: `all_local`'s answer stays on the phone when its confidence reaches the threshold for that word, else the message goes up to X. Offline messages keep the phone's answer. Each word's threshold is chosen on half A from a small grid (here 3 values for `scam` and 4 for `legit`, 12 combinations), by the same rule as `local_first`, and reported on half B. Each option counts once in the error budget.

**What the sheet chose.** With the requirements as assumed, no setting clears every requirement on half A. The rule then takes the setting that misses the fewest requirements. Sending `scam` verdicts up adds misses: the phone flags about half of the legitimate messages, so confirming every flag sends about half of them to the cloud, far over the 10% target for legitimate text leaving, and the 99% floor is missed either way. So the sheet chose "`scam` always stays, `legit` stays at confidence 0.9 or more" for the `all_cloud_top` and `mask_model` rows, and "everything stays" for `local_reads`. These route exactly as round 4's `local_first` rows do: same values, same verdicts.

**A what-if.** To see what the routing can do when sending flags up is allowed, `data/scam-example/taskcard-no-text-target.json` changes one thing: it drops the two exposure targets (the 10% product target on legitimate text and on its direct secrets), as if the vendor accepted, with consent, that every flagged message goes up. Everything else is the same. Its sheet is `results/scam-example/suggest-whatif/suggest.md`. There the per-answer option with `mask_model` ranks first: "`scam` stays at confidence 0.98 or more, `legit` stays at 0.9 or more".

Before and after, from the three sheets. Half B (100 cases: 49 scams, 51 legitimate) unless marked "all"; bounds are one-sided at each sheet's error budget. Sent up is the sheet's "cases sent" at the assumed 8% scam mix, with the 5% offline share. Cost is a list-price estimate per 1,000 messages, limit EUR 0.67.

| Sheet | Option | Thresholds from half A | Scams caught (bound) | Legitimate left alone (bound) | Sent up | EUR per 1,000 |
|---|---|---|---|---|---|---|
| Round 4 | all_local (all 202) | none | 98.0% (at least 70.0%) not shown | 56.9% (at least 30.1%) fails | 0% | 0.00 |
| Round 4 | local_first: all_local > local_reads | 0: nothing goes up | 100.0% (at least 58.4%) not shown | 43.1% (at least 9.3%) fails | 0% | 0.00 |
| Round 4 | local_first: all_local > all_cloud_top | 0.9 | 100.0% (at least 58.4%) not shown | 43.1% (at least 9.3%) fails | 1.7% | 0.08 |
| Round 5 | local_flags_cloud_confirms: all_local > all_cloud_top | scam always stays; legit 0.9 | 100.0% (at least 56.8%) not shown | 43.1% (at least 8.8%) fails | 1.7% | 0.08 |
| What-if | local_flags_cloud_confirms: all_local > mask_model | scam 0.98; legit 0.9 | 94.2% (at least 48.4%) not shown | 80.4% (at least 37.8%) not shown, value misses | 42.7% | 2.09 over |
| What-if | local_first: all_local > mask_model | 0.98 | 94.2% (at least 48.4%) not shown | 80.4% (at least 37.8%) not shown, value misses | 78.7% | 3.44 over |
| What-if | local_first: rules > all_local > mask_model | 0.98 | 94.2% (at least 48.4%) not shown | 90.3% (at least 56.5%) not shown, value misses | 62.3% | 3.05 over |
| Round 5 | all_cloud_top (all 202; ruled out: no answer offline) | none | 98.0% (at least 69.0%) not shown | 91.2% (at least 71.1%) not shown, value misses | 100% | 4.72 over |

What this shows:

- **With the requirements as assumed, nothing changes.** Still no suggestion. The per-answer rows match round 4's `local_first` rows. The 3B model flags too many legitimate messages for "confirm every flag" to fit a 10% limit on legitimate text leaving.
- **When flags may go up, the per-answer split does what it is for.** On half B it reaches the same quality as one threshold over all answers (`local_first: all_local > mask_model`: 94.2% and 80.4%) while sending about half as many messages up (42.7% against 78.7%) at about 60% of the cost (EUR 2.09 against 3.44 per 1,000). Putting the rules first helps the single threshold more (90.3% of legitimate messages left alone) at EUR 3.05; the per-answer split has no rules stage yet.
- **The rule exactly as named** ("every `scam` verdict up to `all_cloud_top`, every `legit` verdict stays") is one point of the grid. On half A it catches fewer scams than the setting the sheet chose (96.1% against 99.8%), so the sheet did not take it. On half B it would leave 89.7% of legitimate messages alone and catch 96.1% of scams, sending 54% of legitimate messages up at about EUR 2.8 per 1,000 (own arithmetic with the kit's functions on half B, not a sheet line; given only because it is the rule as named before any result was seen).
- **Every cost is over the limit.** One cloud answer costs about EUR 4.7 per 1,000 messages; the limit allows about one message in seven to go up. A phone that flags half the legitimate messages cannot stay within it by confirming its flags.
- **It still cannot clear the floors at this size.** Even with a perfect value, scams caught would need 168 to 183 scams and legitimate left alone 2,025 to 2,994 legitimate messages (round 5 sheet; on the what-if sheet 152 to 166 and 1,472 to 2,688, with fewer requirements to share the error budget). For the per-answer and `local_first` rows these counts are for half B, so the whole set would need to be about twice as large. And the what-if's best value, 80.4% of legitimate messages left alone, is far from 99%: no number of cases would show 99% for it.
- **What would help.** A phone model that flags fewer legitimate messages, so that fewer flags need confirming, and more legitimate messages, in more groups, to show the 99% floor at all.

## Round 6: a real classifier on the phone

**What.** The first design for this example, an earlier option finder, was simulated. Its winner was "rules, then a small classifier on the phone, unsure messages to a small cloud model", with an assumed 25M-parameter multilingual classifier fine-tuned for the task, on 22,000 simulated messages. Round 6 runs that design for real on the 202 synthetic messages, with a public classifier as the phone model.

- **The classifier.** `mariagrandury/distilbert-base-uncased-finetuned-sms-spam-detection`: DistilBERT, 66,955,010 parameters, 268 MB in float32, Apache-2.0, English, fine-tuned on the UCI SMS Spam Collection (5,574 English messages from about 2011, UK and Singapore). No credible multilingual SMS classifier was found. The better-known BERT-tiny model (4.4M parameters) has no licence on its card, so it was not used. **Not tuned on our messages**: they are the test set.
- **How it runs.** It is a new kit backend, `classifier` (`kit/classifier.py`). It plays the local model in `all_local` only, reads the message body (the plug-in's `classifier_text`), and answers with a word and a probability. That fits the existing answer and confidence fields, so `suggest` composes it like any phone model. It ran on this machine's CPU (AMD Ryzen 7 9700X, PyTorch, float32), at 11.1 ms per message median, 14.2 ms at the 95th percentile, measured. The phone figures on its device profile are **published estimates**: stock DistilBERT runs in 145 ms for 128 tokens on a Galaxy S20 CPU (arXiv 2009.06823, Table 1), about 0.1 s per message here. The mid-range figure is that number slowed three times, our judgement.
- **The small cloud model** for unsure messages: Ministral 8B at Mistral (EU), run once as `all_cloud_open_eu` (202 calls; 4 answers had no JSON and count as failures). The Claude Opus 5.5 answers are reused from run `scam-r4`.
- **Calls.** 202 Ministral 8B calls and 202 local classifier runs (no network). Also 96 attacker calls that should not have been made: the run's settings named no attackers, so the kit took them from a `.env` file. 71 of them failed at a usage limit and 25 answered; none is used. The kit now makes no attacker call when the task has no attack targets (`kit/score.py`, tested). Run folder `runs/scam-classifier` (not in the repository). Results: `results/scam-example/classifier/`.

**Two sheets, like for like.** Each sheet has the rules, one phone model, Ministral 8B and Claude Opus 5.5, with the same assumed requirements, halves and bounds. `results/scam-example/classifier/suggest/` uses the classifier as the phone model. `results/scam-example/phone-3b-small-cloud/suggest/` uses the Ministral 3B stand-in. Both have a `suggest-whatif/` without the two 10% limits.

| Option (assumed requirements) | Scams caught (bound) | Legitimate left alone (bound) | Sent up | Verdict |
|---|---|---|---|---|
| Classifier alone | 79.0% (≥ 44.8%) not shown, value misses | 44.1% (≥ 18.9%) fails | 0% | fails |
| Rules, classifier, unsure to Ministral 8B (half B, threshold 0.705) | 75.3% (≥ 29.7%) not shown, value misses | 52.9% (≥ 13.0%) fails | 0.8% | fails |
| Classifier, per answer, to Ministral 8B (scam stays at 0.58, legit always) | 69.4% (≥ 23.0%) not shown, value misses | 52.9% (≥ 13.0%) fails | 0.3% | fails |
| Classifier, unsure to Claude Opus 5.5 | 73.3% (≥ 23.0%) not shown, value misses | 52.9% (≥ 13.0%) fails | 0.8% | fails |
| Ministral 3B alone (for comparison) | 98.0% (≥ 70.0%) not shown | 56.9% (≥ 30.1%) fails | 0% | fails |
| Rules, Ministral 3B, unsure to Ministral 8B (half B, threshold 0.9) | 100% (≥ 58.4%) not shown | 54.9% (≥ 15.9%) fails | 1.7% | fails |

**No option meets every measured requirement, with either phone model.** The classifier option does not win, for three reasons:

1. **It flags legitimate messages.** 57 of 102, and 35 of the 36 English ones (Finnish 16 of 49, Swedish 6 of 17). It reads phone numbers, codes and links as spam, which fits SMS from 2011, not one-time codes and delivery notices today.
2. **Its confidence does not separate right from wrong.** On half A its wrong answers average 0.94 and its right ones 0.93, so no threshold can send just the wrong ones up.
3. **Too few cases.** Even with perfect results, about 51 legitimate messages per half cannot show 99% left alone; that needs about 1,300 to 2,200 per half.

Its strengths are real but not enough: it fits the phone time (about 0.1 s on a flagship, est.), costs nothing per message, sends nothing, and downloads 268 MB.

**What-if without the two 10% limits.** The best option with the classifier is "rules, classifier, unsure to Claude Opus 5.5". Its tuned threshold is above every confidence, so the classifier never decides: the rules decide 29% and the top model the rest. That gives 94.7% caught (bound 49.9%) and 90.2% left alone (bound 56.6%), both not shown, with 68.7% sent at EUR 3.35 per 1,000, over the EUR 0.67 limit. The same option with Ministral 3B gives 96.1% and 88.4% with 62.6% sent.

**Simulated against real.** The simulation predicted 89.8% caught, 0.04% false alarms and 10.9% sent, meeting every requirement. The real run gives 75.3% caught, 47.1% false alarms and 0.8% sent, and fails. The difference is the classifier: an off-the-shelf English model trained on SMS from about 2011, not a fine-tuned multilingual one. A vendor's own classifier, trained on current messages in its languages, is what this option needs. The kit can now run it in its place, with `ELFMO_LOCAL_BACKEND=classifier`.

## What a vendor would do next

- **More legitimate messages.** The sheet says 151 cases on the report half for the exposure requirements, so about twice that in total, and 2,025 to 2,994 for legitimate left alone even with a perfect value. The legitimate class is the one that decides the result, so these are the cases to collect first. More campaigns and groups help more than more copies of the same one. Real, expert-labelled ones would replace the synthetic set.
- **A model with a usable score.** A local model whose confidence separates right from wrong, so a threshold can send the unsure messages up. This could be a small fine-tuned classifier or a calibrated model. The kit takes any, as long as it writes `confidence` in its results.
- **Measured phone rates.** Prefill and decode rates, load time and cold start on a few real phones, which replace the carried-over figures and shrink the band.
- **Decide whether flags may go up.** The per-answer split (built in round 5) helps only when the vendor accepts that the messages the phone flags go to the cloud. With the 10% target on legitimate text, it cannot help this phone model. A `rules` stage before the per-answer split is not built yet.

## Limits

- **One-time codes carry no planted secret.** The 14 one-time-code messages carry a code that was not listed as a planted secret, so direct-secret counts there are zero by construction.
- **Synthetic messages.** Made by a generator with fixed templates, in three languages. They are neither real traffic nor expert-labelled. Real scams are more varied.
- **Assumed requirements.** Every number in the table of requirements is an assumption.
- **A stand-in for the phone model.** The hosted 3B model shows quality and what reached the cloud. Its speed and cost say nothing about a phone. Device time comes from published rates for other models.
- **The cost basis.** List prices, not what the subscription route charged. The stand-in's price is assumed and not checked.
- **Leak counts are a lower bound.** String matching misses paraphrase, translation and a secret split over messages. No attacker models were run.
- **Bounds hold for cases like these.** Messages from the same campaign are near-copies, and the bound counts them as fewer cases: never more than the number of groups. New campaigns, languages and model versions get no guarantee.
- **The what-if is one changed requirement, not a new run.** It reads the same results with a task card that drops the two exposure targets. It shows what the routing can do, not what any vendor accepts.
- **Small halves pick thresholds by chance.** With about 50 messages per class on each half, ties on half A are common, and half B can then differ by several points. In the what-if, for `all_cloud_top`, "`scam` always up, `legit` 0.9" ties on half A with the chosen "`scam` 0.98, `legit` 0.9" (a tie on half A goes to the cheaper option, then to the one that sends less, so here to 0.98); on half B the two leave 89.7% and 78.5% of legitimate messages alone. Only more cases fix that.
- **One run, one repeat, one seed.** The thresholds and halves use seed 7. A different seed would give other halves. The halves are balanced by case count, with whole groups on one side.
- **The scorecard and the sheet differ in two places on purpose.** The sheet weighs classes by the assumed real class mix and reports the `local_first` options on half B only. The scorecard averages over all 202 messages.
- **What the sheet answers.** It does not say which model is best. It says which ways to split can be ruled out without a measurement, which meet the requirements on these cases, which are close, and how many more cases would settle each one.
