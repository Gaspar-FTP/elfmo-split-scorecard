# Scam check with a real classifier on the phone

2 December 2026, run `scam-classifier`. Every message is synthetic and every requirement is assumed.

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


## Files

- `scorecard.md`: rules, the classifier (`all_local`), Ministral 8B (`all_cloud_open_eu`) and Claude Opus 5.5 (`all_cloud_top`, reused from `scam-r4`).
- `home-files/`: home results (with answer and confidence), run file, task card. `shared/`: the four shared files.
- `suggest/`, `suggest-whatif/`: the classifier sheets. `../phone-3b-small-cloud/`: the like-for-like sheets with Ministral 3B as the phone model.
- Settings: `data/scam-example/settings.classifier.env`. Facts and device profiles: `data/scam-example/facts.classifier.json`.
