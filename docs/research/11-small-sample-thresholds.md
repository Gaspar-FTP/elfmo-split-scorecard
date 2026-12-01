# Research 11: what the suggest step can honestly conclude from a few hundred cases

Date: 2026-12-01. Scope: statistics for the `suggest` step of the Split Scorecard kit, which checks each measured split against the task card's `rules`. First example: binary SMS scam classification on phones for a security vendor.

Numbers marked **[computed]** come from my own scripts (plain Python + numpy, kept outside the repo). Numbers marked **[source]** come from the linked paper or page.

## Summary

- **Recall is cheap to pin down, false-positive rate (FPR) is expensive.** 100 scams gives recall to about ±6 points. Showing FPR ≤ 1% needs about 300 clean negatives with zero false alarms. Showing FPR ≤ 0.1% needs about 3,000 clean negatives, which no partner set of 200–2,000 cases has. At that level the tool must say `not shown`.
- **Ties.** With paired cases, the smallest gap the tool can reliably detect is about 9–12 points at n = 100, 5–7 points at n = 300 and 3–4 points at n = 1,000 (at 10–20% disagreement). Smaller gaps are reported as ties.
- **Picking the threshold on the same data you report on fails the requirement about half the time.** In my simulation it did so 50–62% of the time, at every n. A held-out half alone does not fix this. Requiring a confidence bound to clear the floor (Learn-then-Test) cuts failures to 2–4%. The price is more escalation to the cloud: about 25% instead of the ideal 16% at n = 1,000.
- **Many configurations.** At n = 300, with 20 configurations that are all truly 5 points below the floor, the best one passes on its point estimate about half the time. On its lower bound it passes almost never. Keep the menu to about 10–20 per round and gate on bounds.
- **Precision, accuracy, escalation rate and cost are not portable.** They depend on scam prevalence. Measure them per class, then re-weight to a stated production prevalence.
- **Latency.** p95 needs at least 72 runs before any upper bound exists, and 300 or more to be useful. p99 needs at least 367 runs for any upper bound, so a p99 from 300 runs is not meaningful. Device latency taken from a profile is always marked `estimated`.

## 1. Precision of the basic metrics

Wilson 95% intervals, where the observed count is the true rate × n, rounded **[computed]**. For recall, n is the number of scams. For FPR, n is the number of clean messages.

| True value | n=25 | n=50 | n=100 | n=200 | n=500 | n=1000 |
|---|---|---|---|---|---|---|
| Recall 0.80 | 0.61–0.91 | 0.67–0.89 | 0.71–0.87 | 0.74–0.85 | 0.76–0.83 | 0.77–0.82 |
| Recall 0.90 | 0.70–0.96 | 0.79–0.96 | 0.83–0.94 | 0.85–0.93 | 0.87–0.92 | 0.88–0.92 |
| Recall 0.95 | 0.80–0.99 | 0.87–0.99 | 0.89–0.98 | 0.91–0.97 | 0.93–0.97 | 0.93–0.96 |
| FPR 0.01 | 0–13.3% | 0–7.1% | 0.2–5.4% | 0.3–3.6% | 0.4–2.3% | 0.5–1.8% |
| FPR 0.02 | 0–13.3% | 0.4–10.5% | 0.6–7.0% | 0.8–5.0% | 1.1–3.6% | 1.3–3.1% |
| FPR 0.05 | 0.7–19.5% | 1.1–13.5% | 2.2–11.2% | 2.7–9.0% | 3.4–7.3% | 3.8–6.5% |

**Zero errors (the rule of three).** If you see 0 false alarms in n negatives, the one-sided 95% upper bound is 1 − 0.05^(1/n), which is about 3/n **[computed; rule from Hanley & Lippman-Hand 1983, unverified]**.

| Clean negatives, 0 false alarms | 100 | 300 | 1,000 | 3,000 | 5,000 |
|---|---|---|---|---|---|
| FPR upper bound | 3.0% | 1.0% | 0.30% | 0.10% | 0.06% |

**Sample sizes for 80% power** to show the requirement with an exact one-sided 95% bound (Clopper-Pearson) **[computed]**:

| Requirement | True value | Cases needed (of that class) |
|---|---|---|
| FPR ≤ 5% | 3% | 650 negatives |
| FPR ≤ 2% | 1% | 1,050 negatives |
| FPR ≤ 1% | 0.5% | 1,950 negatives |
| FPR ≤ 1% | 0% (perfect) | 299 negatives |
| FPR ≤ 0.1% | 0.05% | 19,500 negatives |
| FPR ≤ 0.1% | 0% (perfect) | 2,995 negatives |
| Recall ≥ 0.80 | 0.90 | 90 positives |
| Recall ≥ 0.90 | 0.95 | 180 positives |
| Recall ≥ 0.90 | 0.93 | 550 positives |
| Recall ≥ 0.95 | 0.98 | 275 positives |

**What this means for a consumer scam filter.** A consumer filter probably needs FPR around 0.1%. Partner sets of 200–2,000 cases cannot show that, even with zero errors. The tool can show "FPR ≤ 1–3%" and must say plainly that 0.1% is `not shown`. A realistic route to 0.1% is a large unlabelled stream of known-clean traffic. Even then, every false alarm in it must be checked by a person.

## 2. Separating two architectures

Run both architectures on the same cases and test with McNemar (or a paired bootstrap). Only the cases where the two disagree carry information. Below is the smallest gap detectable with 80% power at two-sided α = 0.05. I used the Connor (1987) approximation **[computed]**. One point was checked by simulation with the exact McNemar test: n = 300, 10% disagreement, 5.4-point gap gave 82% power.

| n (cases scored by both) | 5% disagree | 10% disagree | 20% disagree | 30% disagree |
|---|---|---|---|---|
| 100 | not detectable | 8.8 pts | 12.4 pts | 15.2 pts |
| 300 | 3.6 pts | 5.1 pts | 7.2 pts | 8.8 pts |
| 1,000 | 2.0 pts | 2.8 pts | 4.0 pts | 4.8 pts |

For recall, n means scams only. For FPR, n means negatives only. So a 300-case set with 40% scams has 120 cases for recall comparisons, which puts it between the n = 100 and n = 300 rows.

**Practical rule.** If the paired 95% interval on the difference includes zero, or the gap is below the n row above, report `tie`. Then choose between the tied options on cost, latency or privacy.

## 3. Tuning a threshold without overfitting

### 3a. Simulation **[computed]**

**Setup.**
- Edge-first cascade. The edge model's score on the logit scale is N(+1.5, 1.5) for scams and N(−1.5, 1.5) for clean messages.
- Confidence is max(p, 1 − p). If confidence is below t, the message is escalated to the cloud.
- Cloud recall is 0.97 and cloud FPR is 1%. Cloud errors are independent of the edge score.
- Requirement: recall ≥ 0.90 at the lowest possible escalation.
- 40% of cases are scams. Grid t = 0.50, 0.51, …, 1.00.
- Ground truth comes from 800,000 fresh cases. The best true threshold is t = 0.62, which escalates 15.8% of a 50/50 mix. The edge model alone has recall 0.84.
- 1,000 repetitions for each n.

**Methods compared.**
- **Naive:** pick the cheapest t whose recall on the data is ≥ 0.90, and report that same recall.
- **Split:** tune on a stratified half, report on the other half. The "claimed met" column counts runs where the held-out point estimate was ≥ 0.90.
- **Wilson-LB:** pick the cheapest t whose Wilson lower bound is ≥ 0.90.
- **LTT:** fixed-sequence exact binomial test, α = 0.05, run from t = 1.0 downward and stopped at the first t that fails.

| n (scams) | Method | Feasible | P(true recall < 0.90) | Mean shortfall when failing | Escalation (true) |
|---|---|---|---|---|---|
| 100 (40) | Naive | 100% | **62%** | 3.7 pts | 13% |
| | Split (claimed met: 56%) | | 54% of claims wrong | 4.3 pts | 11% |
| | Wilson-LB | 55% | 3% | 2.0 pts | 50% |
| | LTT | 32% | 2% | 2.6 pts | 55% |
| 300 (120) | Naive | 100% | **58%** | 2.4 pts | 14% |
| | Split (claimed met: 52%) | | 38% of claims wrong | 3.2 pts | 13% |
| | Wilson-LB | 97% | 2% | 0.9 pts | 40% |
| | LTT | 93% | 4% | 1.1 pts | 36% |
| 1,000 (400) | Naive | 100% | **50%** | 1.1 pts | 15% |
| | Split (claimed met: 54%) | | 26% of claims wrong | 1.8 pts | 15% |
| | Wilson-LB | 100% | 1% | 0.4 pts | 26% |
| | LTT | 100% | 2% | 0.4 pts | 25% |

How to read this:

- **The naive method fails about half the time at every n.** The reported recall is biased upward by only 0.2–1.9 points. The real problem is that the chosen t sits exactly on the boundary, so noise decides which side it lands on. More data shrinks the shortfall (3.7 → 1.1 points) but not how often it happens.
- **A held-out half gives an honest estimate, but not a guarantee.** "Held-out point estimate ≥ floor" is still wrong 26–54% of the time.
- **Requiring a bound is what makes "met" mean met.** The cost is extra escalation. At n = 100 the conservative choice escalates half of all traffic, or finds no feasible t at all. At n = 1,000 it costs about 10 extra points of escalation. That cost of honesty should be shown in the report.
- **Caveat.** Wilson-LB scanned over a grid is not formally valid, because it looks at many thresholds. It behaved well here because recall changes monotonically with t. LTT is the method with a proof.

### 3b. Methods with finite-sample guarantees

| Method | What it guarantees, in plain words | Calibration data to be useful | Fit here |
|---|---|---|---|
| **Learn-then-Test (LTT)** [Angelopoulos et al.](https://arxiv.org/abs/2110.01052) | With probability ≥ 1 − δ, every threshold it returns has true risk ≤ α. Works for any risk, not only monotone ones. Uses multiple testing; fixed-sequence testing on an ordered grid needs no correction. | About 100+ cases of the class that drives the risk. At 40 scams it found a threshold only 32% of the time. | **Best fit.** Recall ≥ floor and FPR ≤ cap are both binomial tests. |
| **Conformal risk control** [Angelopoulos et al.](https://arxiv.org/abs/2208.02814) | The risk is ≤ α **on average** over the draw of calibration data, for monotone losses. Not "with 95% confidence". | Works from small n (bias is O(1/n)), but a single run can still miss. | Weaker than we need for a `met` verdict. |
| **Risk-controlling prediction sets (RCPS)** [Bates et al.](https://arxiv.org/abs/2101.02703) | With probability ≥ 1 − δ, expected loss ≤ α, using an upper confidence bound scanned over a monotone parameter. | Similar to LTT. | LTT generalises it. Same code shape. |
| **Selection with guaranteed risk (SGR)** [Geifman & El-Yaniv](https://arxiv.org/abs/1705.08500) | Chooses a confidence cut so that the error on the **accepted** (non-abstained) items is ≤ r\*, with probability ≥ 1 − δ. Uses binary search and a union bound. | Their experiments use thousands of samples. The guarantee becomes loose at a few hundred. | Matches "edge answers when confident" exactly. Use it for the edge-only error rate. |
| **Fixed-sequence test on a monotone grid** (the core of LTT) | Same as LTT. Order thresholds from safest to cheapest, test each one with an exact binomial test at level δ, and stop at the first failure. | As above. | **Simplest to implement.** |

A minimal implementation is roughly 30 lines. It needs only `scipy.stats.binom`, or a hand-written binomial cdf.

```python
def ltt_fixed_sequence(grid_safe_to_cheap, misses_at, n_pos, floor=0.90, delta=0.05):
    """Return the cheapest threshold whose recall >= floor is shown at level delta, or None."""
    chosen = None
    for t in grid_safe_to_cheap:
        m = misses_at(t)                              # scams missed at threshold t
        p = binom_cdf(m, n_pos, 1 - floor)            # P(this few misses | recall == floor)
        if p <= delta:
            chosen = t
        else:
            break                                     # fixed sequence: stop at first failure
    return chosen
```

To guarantee several requirements together (recall floor and FPR cap), test each one and accept t only if all pass. Split δ between the requirements (Bonferroni), or use the LTT paper's family-wise procedures.

### 3c. Splitting the data

- **Tune on one part, report on another.** Use LTT on the tuning part. Then confirm on a held-out part that the tuner never saw. Suggested split: 50/50 at n < 500, 60/40 above that.
- **Cross-fitting** (tune on folds A, evaluate on B, then swap) uses every case for reporting. But the "tuned threshold" is then a different number in each fold. That is fine for estimating how good the *procedure* is. It is not a guarantee for *one* shipped threshold. For a shipped threshold, use a single held-out confirmation set.
- **Stratify** by class, and also by language and scam type where they are labelled. If a stratum has fewer than about 30 scams, report it as indicative only.
- **Split by cluster, not by message.** Scam messages come in campaigns and templates. A random split puts near-copies of the same campaign on both sides. The test set then measures memory of the campaign, not generalisation, and results change from one split to the next. As the team relayed, the vendor saw exactly this and moved to curated test sets. Group splits fix it: whole campaigns, sender families or template clusters go to one side only. Also add a time split where dates exist (tune on older, test on newer). Interval widths then depend on the number of **clusters**, not messages. Use a cluster bootstrap, or the clustered standard errors in [Miller 2024](https://arxiv.org/abs/2411.00640).

## 4. Searching over many configurations

Simulation **[computed]**. 120 scams (n = 300). All M configurations have true recall 0.85 and the floor is 0.90. ρ is the correlation between configurations through shared hard cases.

| M | P(best point estimate ≥ 0.90), ρ = 0 | Same, ρ = 0.7 | P(best Wilson lower bound ≥ 0.90), ρ = 0.7 | Mean optimism of the best, ρ = 0.7 |
|---|---|---|---|---|
| 1 | 8% | 8% | 0% | 0.0 pts |
| 5 | 31% | 25% | 0% | 2.8 pts |
| 10 | 55% | 35% | 0.2% | 3.6 pts |
| 20 | 80% | 50% | 0.2% | 4.5 pts |
| 50 | 98% | 63% | 0.4% | 5.2 pts |
| 100 | 100% | 74% | 1.1% | 5.9 pts |
| 300 | 100% | 85% | 2.0% | 6.6 pts |

Picking the winner among configurations with real spread [computed]. Here true recalls are spread evenly from 0.80 to 0.90, ρ = 0.7, and the table shows how often the empirical winner is within 2 points of the true best:

| Scams | 5 configs | 20 configs | 100 configs |
|---|---|---|---|
| 40 | 58% | 61% | 63% |
| 120 | 76% | 78% | 85% |
| 400 | 93% | 94% | 98% |

How to read this:

- Point-estimate winners are mostly noise once M grows past about 5.
- Gating on bounds holds up well, but the bound has to be corrected for M. With Bonferroni, showing recall ≥ 0.90 at a true value of 0.95 takes 180 scams for one configuration, 375 for 10, 425 for 20 and 450 for 50 **[computed]**.
- At 120 scams, the winner is within 2 points of the best only about 80% of the time. So "best" really means "one of the near-best".

Defences, in order of value:

1. **Pre-register a small menu** before seeing results: about 5 architectures × 2–3 models, with thresholds handled by LTT rather than by free search.
2. **Gate requirements on bounds, with Holm correction** across the M checks.
3. **Show the whole Pareto front** with intervals, not one winner.
4. **Confirm the top 2–3 on held-out data.**
5. **One-standard-error rule** (Breiman et al., CART; Hastie et al., *ESL*): among configurations within one SE of the best, choose the simplest or cheapest.

**Sensible M at n = 300 (about 120 scams):** 10–20 configurations that each get a requirement check, with threshold tuning on top. Not hundreds.

## 5. Confidence signals for the gate

| Signal | Needs | Notes |
|---|---|---|
| Probability of the label token ("scam"/"ok") | Logits or log-probs | Best and cheapest. Rank by it, then calibrate. |
| Margin between the two label tokens | Logits | Same as above, often a bit more stable. |
| Verbalised confidence ("90% sure") | Text only | Coarse, clusters at round numbers, often overconfident. Usable only as a rough ranking. |
| Self-consistency (k samples, vote share) | Sampling with temperature | Costs k edge calls per message. With k = 5 the score takes only 6 values. Price it in. |
| Small trained calibrator (logistic regression on features: length, URLs, sender type, vote share) | Labelled data | Needs its own training split, and its own held-out data. |

**Calibration and sample size.**
- **Platt** (logistic, 2 parameters) and **temperature scaling** (1 parameter) are stable with a few hundred labels.
- **Isotonic** regression is non-parametric and overfits with small calibration sets. scikit-learn's guidance prefers sigmoid when calibration data is limited and isotonic when it is large ([source](https://scikit-learn.org/stable/modules/calibration.html)). The commonly quoted cut-off of about 1,000 calibration samples traces to [Niculescu-Mizil & Caruana 2005](https://mlanthology.org/icml/2005/niculescumizil2005icml-predicting) (unverified wording).
- **The cascade gate does not need calibrated probabilities.** It only needs a score that ranks well, plus an LTT threshold. LTT works on the raw score, so calibration is optional here.

**When the OS model gives no logits.** The ML Kit GenAI Prompt API for Gemini Nano exposes generation settings such as temperature, topK and candidateCount. I found no log-prob output ([Android blog](https://android-developers.googleblog.com/2025/10/ml-kit-genai-prompt-api-alpha-release.html); unverified for the current version). Fallbacks:
- vote share across several candidates or samples;
- verbalised confidence;
- a separate small classifier as the gate.

Each fallback is coarser, so the gate escalates more for the same guarantee. The tool should record which signal was used and treat "no logits" as a property of that architecture.

## 6. Prevalence shift

**Metrics that transfer.** Recall and FPR are conditional on the class, so they transfer under pure label shift. The caveat: production scams may be a different *mix* of scam types (and production clean traffic a different mix of senders). Stratum-level reporting helps.

**Metrics that do not transfer.** Precision, accuracy, F1, escalation rate, and cost and latency per 1,000 items all depend on prevalence.

Measure each quantity per class, then re-weight to an assumed production prevalence π.
- Recall r, FPR f.
- e₊ and e₋: escalation rates among scams and among clean messages.
- c₊ and c₋: mean cost per item in each class (edge cost + cloud cost if escalated, using measured token counts).

```
precision(π)        = π·r / (π·r + (1−π)·f)
escalation(π)       = π·e₊ + (1−π)·e₋
cost per 1,000(π)   = 1000 · (π·c₊ + (1−π)·c₋)
accuracy(π)         = π·r + (1−π)·(1−f)
```

**How the uncertainty carries over.** The two classes are independent samples, so Var(escalation) = π²·Var(e₊) + (1−π)²·Var(e₋). At low π the negatives dominate everything. For precision, bootstrap within each class and push every resample through the formula. Report a **range of π** (for example 0.1%, 1%, 5%), not one value.

Precision with r = 0.90 **[computed]**:

| FPR | π = 0.1% | π = 1% | π = 5% |
|---|---|---|---|
| 0.1% | 0.47 | 0.90 | 0.98 |
| 0.5% | 0.15 | 0.65 | 0.91 |
| 1% | 0.08 | 0.48 | 0.83 |
| 2.3% (upper bound, 5 errors in 500) | 0.04 | 0.28 | 0.67 |

At production prevalence, the FPR upper bound drives the precision bound. Precision measured on the curated 30–50% set must never be shown as-is.

## 7. Latency percentiles

**Distribution-free 95% intervals for a quantile from n timed runs**, using order statistics **[computed]**. The intervals are given as ranks, converted to quantile levels.

| n runs | p50 interval | p95 interval | p99 interval |
|---|---|---|---|
| 50 | 36th–66th pct | 88th pct – **none** | none |
| 100 | 40th–61st | 90th – max obs | none |
| 300 | 44th–56th | 92nd–98th | 98th – **none** |
| 1,000 | 47th–53rd | 94th–96th | 98.3rd–99.7th |

- **p95.** An upper bound exists only from 72 runs on, because 0.95^n must fall below 0.025. Even then it is the single largest run.
- **p99.** An upper bound needs 367 or more runs. With 300 runs, about 3 runs lie above the estimate. One slow run moves it.
- **Spread example** (log-normal, median 300 ms, true p95 683 ms) **[computed]**:
  - 50 runs: estimates range 504–866 ms.
  - 300 runs: 603–763 ms.
  - 1,000 runs: 638–727 ms.

**Rule:** at least 300 runs for a p95 verdict. No p99 below 1,000 runs. Runs must be spread over cases, not repeats of one message.

**Combining a device estimate with measured tokens.** The model is:

latency = prefill_tokens / prefill_rate + output_tokens / decode_rate + overhead.

- Token counts are measured per case.
- The rates come from a device profile and carry a wide band, say ±30–50% until measured on the device.
- Propagate both: compute the per-case latency at the low, mid and high rate, then take p95 across cases at each.
- **Verdict.** `met (estimated)` only if the *slow-rate* p95 clears the limit. `fails (estimated)` only if the *fast-rate* p95 misses it. Anything in between is `unknown (estimated)`. Cloud and network terms are measured and reported separately.

## 8. Where an LLM helps and where arithmetic is better

**An LLM can help, but a person checks the output:**
- reading requirement text into the task card `rules` (always shown back for confirmation);
- proposing candidate models and knobs for the menu, before data is seen;
- drafting the plain-language explanation of a finished report.

**Must be deterministic code:**
- pruning by hard constraints (privacy, device limits);
- threshold fitting (LTT);
- intervals and multiple-testing corrections;
- prevalence re-weighting;
- Pareto filtering;
- assigning verdicts.

**Risks of letting an LLM pick the winner:**
- It looks at point estimates and ignores intervals.
- It quietly widens the search (an unlimited M).
- It may prefer familiar brand names.
- It is not reproducible.
- It may describe a `likely` result as `met`.

If an LLM proposes configurations *after* seeing results, they count as a new round and need fresh held-out data.

## 9. Report format

Verdicts per requirement per option:

| Verdict | Meaning |
|---|---|
| `met` | The 95% bound (lower for floors, upper for caps), corrected for the number of options checked, clears the limit. The threshold was tuned on a different split, or by LTT. |
| `likely` | The point estimate clears the limit, the bound does not. |
| `unclear` | The point estimate misses the limit, the bound does not rule out meeting it. |
| `fails` | The bound is on the wrong side of the limit (the upper bound of recall is below the floor). |
| `not shown` | Too few cases of the relevant class to ever reach `met`, for example FPR ≤ 0.1% with fewer than 3,000 negatives. Shown with the number of cases needed. |
| `estimated` | A modifier on any verdict that rests on a device profile or an assumed prevalence (e.g. `met (estimated)`). |
| `tie` | For comparisons: the paired interval on the difference includes 0. |

Each verdict carries the n of the relevant class, the interval, the margin to the limit, and which split it came from.

**The tool refuses to say:**
- "best architecture" without the front and its ties;
- any precision, accuracy or cost not tied to a stated prevalence;
- p99 from fewer than about 1,000 runs;
- `met` for a threshold chosen on the reporting data;
- any extrapolation to languages or scam types with fewer than about 30 examples;
- "FPR 0%".

## Rules the tool should enforce

1. **Minimum class counts before `met` is possible:** 90 scams for a 0.80 recall floor, 180 for 0.90, 275 for 0.95. For an FPR cap c, at least ⌈3/c⌉ negatives (300 for 1%, 3,000 for 0.1%). Below that the verdict is `not shown`, with the count needed.
2. **Thresholds are chosen by LTT fixed-sequence testing**, or on a tuning split. They are never reported from the data they were picked on. A `met` verdict needs a bound computed on data the tuner did not see, or an LTT guarantee.
3. **Every requirement check uses a one-sided exact or Wilson 95% bound**, with Holm correction across the options checked in that round.
4. **Configuration cap per round:** at most 20 options at fewer than 500 cases, at most 50 at 1,000 or more. The menu is fixed before results are seen. Anything added later is a new round with new held-out data.
5. **Splits are grouped by campaign or template**, and by time where dates exist, and stratified by class. A split is refused if one cluster ends up on both sides.
6. **Paired comparisons only.** Differences inside the paired 95% interval, or below the detectable gap for that n, are reported as `tie`.
7. **Prevalence-dependent metrics are shown only after re-weighting** to a stated range of production prevalence. The curated-set precision is hidden.
8. **No p95 verdict below 100 runs** (aim for 300). No p99 below 1,000 runs. Runs span cases.
9. **Profile-based device latency is always `estimated`.** It is `met` only if the slow end of the band clears the limit.
10. **The Pareto front is shown with intervals.** One-SE rule: among options within one SE of the best, prefer the cheapest or simplest.
11. **LLMs may parse, propose and explain.** Verdicts, thresholds, bounds and fronts come only from deterministic code, and the code and its input data are stored with the report.
12. **The report shows the "cost of honesty":** how much more escalation the guaranteed threshold needs compared with the point-estimate threshold.

## Unverified or uncertain

- The simulation's score model is invented (Gaussian logits, independent cloud errors). In reality, hard cases are hard for both edge and cloud. That makes the cascade less useful but does not change the selection-bias findings.
- Sample sizes in §1 assume independent cases. Clustered data needs more.
- Hanley & Lippman-Hand (1983) for the rule of three: cited from memory, not opened. The numbers themselves are computed.
- Connor (1987) McNemar sample-size formula: cited from memory. One point was checked by simulation.
- Isotonic needing about 1,000 calibration samples: attributed to Niculescu-Mizil & Caruana; the exact wording is not verified.
- No log-probs in the Gemini Nano Prompt API: based on the published examples only. The current API reference was not checked.
- The CART/ESL one-SE rule is cited from memory.

## Sources

- Angelopoulos, Bates, Candès, Jordan, Lei. *Learn then Test.* https://arxiv.org/abs/2110.01052 (abstract opened)
- Angelopoulos, Bates, Fisch, Lei, Schuster. *Conformal Risk Control.* https://arxiv.org/abs/2208.02814 (abstract opened)
- Bates, Angelopoulos, Lei, Malik, Jordan. *Distribution-Free, Risk-Controlling Prediction Sets.* https://arxiv.org/abs/2101.02703 (abstract opened)
- Geifman, El-Yaniv. *Selective Classification for Deep Neural Networks.* https://arxiv.org/abs/1705.08500 (abstract opened)
- Miller. *Adding Error Bars to Evals.* https://arxiv.org/abs/2411.00640 (cited via the repo's research note 03; not re-opened)
- Niculescu-Mizil, Caruana. *Predicting Good Probabilities with Supervised Learning*, ICML 2005. https://mlanthology.org/icml/2005/niculescumizil2005icml-predicting (search result only; not opened)
- scikit-learn, Probability calibration. https://scikit-learn.org/stable/modules/calibration.html (seen via search summary; not opened)
- Android Developers Blog, ML Kit GenAI Prompt API alpha. https://android-developers.googleblog.com/2025/10/ml-kit-genai-prompt-api-alpha-release.html (search summary only; not opened)
- Unverified, not opened: Wilson (1927); Brown, Cai & DasGupta (2001) on binomial intervals; Hanley & Lippman-Hand (1983) "If nothing goes wrong, is everything all right?"; Connor (1987) McNemar sample size; Breiman et al. (1984) CART; Hastie, Tibshirani & Friedman, *Elements of Statistical Learning*.
