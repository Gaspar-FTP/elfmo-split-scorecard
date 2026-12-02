# Research 10: Prior art for cascades and routing

Date of desk research: 2026-12-01. Builds on `docs/research/02-cost-speed-architectures.md` and `03-automatic-architecture-design-and-evaluation.md`. Not repeated here: FrugalGPT, RouterBench, IBM calibrated cascade, Minions, syftr basics, AFlow.

Marking: a URL beside a claim means I opened that page (fetch) or the search tool returned a summary of it. `(unverified)` means a search snippet or secondary source only. Numbers are the authors' own unless stated.

## Summary

- Device-cloud work is large but almost all of it targets long generation (token-level routing, speculative decoding, split layers). For short-text classification the useful part is small: a confidence gate on the on-device model, with cloud escalation.
- Threshold choice with a statistical guarantee exists (Learn-then-Test, conformal risk control, Clopper-Pearson gates). It is shown on LLM benchmarks such as GSM8K and MMLU, not on scam detection, and calibration set sizes are rarely stated. One paper reports a task with 99 calibration questions.
- Vendor routers (Azure, Bedrock, Vertex, OpenRouter) pick between cloud models only. They give a coarse quality/cost dial. None includes on-device models, a privacy rule or a task card `rules`.
- Hybrid SDKs (Firebase AI Logic, Apple PCC) decide by availability or a developer-set mode. None decides by confidence, and none helps the developer choose under requirements.
- Serving research (INFaaS, InferLine, Murakkab, Aragog) comes closest to "requirements in, configuration out", but for cloud serving, not for phones, and not on the partner's own labelled cases.
- No scam/smishing paper found that measures an on-device-to-cloud cascade. Only indirect evidence (small models lag; distillation helps).
- I did not find a tool that takes rules + own labelled cases + privacy rule + device profile and returns ranked options with uncertainty. See "What is missing".

## 1. Cloud-edge collaborative inference

| Family | What is tuned | Reported gain | Task / evidence | Fit for scam classification |
|---|---|---|---|---|
| Query-level routing, small vs large (Hybrid LLM, ICLR 2024, arXiv 2404.14618) | Router threshold = quality target, set at test time | Up to 40% fewer large-model calls, no quality drop; 22% of queries to a 13B model with under 1% BART-score drop. https://arxiv.org/abs/2404.14618 | Generation, BART score. Peer reviewed, one lab. | Yes in principle: same gate idea. Quality metric differs. |
| Uncertainty gate on on-device model, cloud verifies | Confidence threshold | See conformal work in section 2 | Benchmarks only | Yes. Most relevant family. |
| Token-level routing (Token Level Routing Inference System, ACL 2025 demo, arXiv 2504.07878) | Confidence threshold per token | 7% of tokens to the large model gave over 60% accuracy gain and over 80% cost reduction on CommonsenseQA (secondary summary, `(unverified)`). https://arxiv.org/pdf/2504.07878 | Short multiple-choice QA | Not needed. A label is one decision, not a token stream. |
| Draft-and-verify across device and cloud (Synera, arXiv 2511.07423, Oct 2025) | Selective offload, batching | 1.20-5.47x generation quality, 8.2-16.5% lower cloud serving cost (abstract via search, `(unverified)` in detail). https://arxiv.org/abs/2511.07423 | Long generation | No. |
| Uncertainty-aware hybrid LM (CU-HLM, arXiv 2505.11788; FedHLM, arXiv 2507.00082; margin-based, arXiv 2602.07958) | Uncertainty threshold, top-k transmitted | Skips uplink for confident tokens (no single number I could verify) https://arxiv.org/html/2505.11788v1 | Generation, radio cost | Only the threshold idea. |
| Split inference / partitioning (EdgeShard arXiv 2405.14371: up to 50% latency, 2x throughput; CE-CoLLM arXiv 2411.02829: up to 13.81% faster than cloud-only, over 84% of compute on edge; PerLLM arXiv 2405.14636: scheduling, 2.2x/2.1x/1.6x throughput) https://arxiv.org/pdf/2411.02829 | Split point, device choice, scheduler | As listed | Mostly 7B-class models on edge servers, not phones | Mostly no. Classification models are small enough to run whole. |
| Privacy of split inference (ActInv arXiv 2605.23158, BiSR arXiv 2409.00960, arXiv 2501.05965) | n/a (attacks) | Early-layer activations can be inverted to the input text; noise and sparsity only partly help. https://arxiv.org/abs/2605.23158 | Attack papers | Relevant as a warning: activations that leave the device count as leaving the text. |
| Surveys: arXiv 2507.16731 (cloud LLM and edge SLM collaboration), arXiv 2510.13890 (SLM-LLM collaboration; goals: performance, cost, privacy, trust), arXiv 2505.01821 (edge-cloud, broad) | n/a | Taxonomies | Surveys | Use for citation, not for numbers. |
| Edge with cloud distillation / update | Teacher choice, student size | Agentic Knowledge Distillation for SMS threat detection (arXiv 2602.10869, Feb 2026): student Qwen2.5-0.5B or SmolLM2-135M; results varied by teacher. https://arxiv.org/abs/2602.10869 | SMS threat detection | Yes, as a later step. Training-time, not runtime. |

Takeaway for classification: gate on confidence, calibrate the gate, and count what leaves the device. Split layers, speculative decoding and token routing do not apply.

## 2. Routers and cascades with cost, latency and guarantees

| Method | What it does | Calibration data | Link |
|---|---|---|---|
| Learn-then-Test (Angelopoulos, Bates et al.) | Treats threshold choice as multiple testing; works for several knobs and non-monotone risk; finite-sample guarantee | Any held-out set; no size rule found in my search | https://arxiv.org/abs/2110.01052 |
| Conformal risk control (Angelopoulos et al.) | Controls expected value of a monotone bounded loss; I did not open the primary paper | n/a | cited in https://arxiv.org/pdf/2611.11114 (`(unverified)` here) |
| Conformal LLM Routing, Uddin and Bauer (ACL SRW 2026) | Logistic gate on embeddings; Clopper-Pearson calibration; violation rate among routed queries under alpha with probability 1-delta; Mixtral-8x7B vs GPT-4 | Size not stated on the page | https://aclanthology.org/2026.acl-srw.70/ |
| Conformal Cascade (arXiv 2607.25018, Jul 2026) | Prediction-set size as defer rule; per-tier threshold; accuracy at least 1-K*alpha (union bound) over K tiers; black-box | Size not stated on the page; 18 multiple-choice benchmarks | https://arxiv.org/abs/2607.25018 |
| C3PO (NeurIPS 2025, arXiv 2511.07396) | Label-free cascade tuning; conformal bound on probability that cost exceeds budget | "Small calibration sets", no number on abstract | https://arxiv.org/abs/2511.07396 |
| RACER (ICML 2026, arXiv 2603.06616) | Post-hoc routing, minimises model-set size under a risk bound | not checked | https://arxiv.org/html/2603.06616v1 `(unverified)` |
| Compositional CRC for multi-stage cascades (arXiv 2611.11114) | Per-stage checks that certify risk of the whole cascade | not checked | https://arxiv.org/pdf/2611.11114 `(unverified)` |
| Risk-controlled early exit (arXiv 2606.30852) | Learn-then-Test picks cheapest certified policy; 5% risk target | One task had 99 calibration questions. Policies moved to a different task broke the risk target in 18 of 44 pairs; recalibrating fixed it. | https://arxiv.org/abs/2606.30852 |

What this means: a few hundred labelled cases is in the range these methods are tested at. The bound is on a rate such as miss rate among accepted messages, which fits "quality floor". Guarantees are marginal on the calibration distribution. Recalibration is needed when the traffic shifts (arXiv 2606.30852).

Latency-aware and SLO-aware routing: PerLLM (above) schedules edge/cloud under constraints (upper-confidence-bound bandit). Azure model router is the nearest commercial version (section 4). I found no router that treats a latency p95 as a hard constraint together with a quality guarantee for classification.

## 3. AutoML / auto-configuration for serving

| System | Input | Objective | Output | Link |
|---|---|---|---|---|
| INFaaS (2019) | Developer states accuracy and latency requirements per query | Cost, SLO violations; vs Clipper 1.23x cheaper, 1.6x fewer latency violations | A chosen model variant per query on heterogeneous hardware | https://arxiv.org/abs/1905.13348 |
| Clipper | One model | Bounded latency | Serving system, not a chooser | https://www2.eecs.berkeley.edu/Pubs/TechRpts/2019/EECS-2019-171.pdf |
| InferLine | Pipeline + latency SLO | Cost; up to 7.6x lower than baselines | Provisioning plan | https://arxiv.org/abs/1812.01776 |
| Cocktail (arXiv 2106.05345) | Accuracy and latency targets | Cost; 1.45x lower cost | Ensemble subset | https://arxiv.org/pdf/2106.05345 |
| Proteus | Load + SLO | Fewer timeouts (2-10x) | Accuracy scaling choice | https://par.nsf.gov/servlets/purl/10542657 `(unverified)` |
| Loki (arXiv 2407.03583) | Pipeline + SLO | Up to 10x fewer SLO violations | Hardware + accuracy scaling | https://arxiv.org/abs/2407.03583 `(unverified)` |
| Model-Switching, Clockwork | not verified | | | `(unverified)` |
| Murakkab (arXiv 2508.18298) | Workflow spec + SLOs | GPU, energy, cost; up to 4.3x lower cost than LangGraph | Workflow and hardware config | https://arxiv.org/abs/2508.18298 |
| Aragog (arXiv 2511.20975) | Agent workflow | Cost vs accuracy, load-aware; within 2% of accuracy of best config | Per-stage config at runtime | https://arxiv.org/abs/2511.20975 |
| syftr (arXiv 2505.20266) | RAG task + dataset | Accuracy, cost, latency Pareto; 6% more accurate at equal cost or 37% cheaper at equal accuracy (version dependent) | Pareto frontier of flows | https://arxiv.org/abs/2505.20266 |

Answer to "does any take a task card `rules` and output ranked options with margins?" INFaaS comes nearest on input (developer states accuracy and latency requirement) but picks per query at runtime in the cloud. None outputs a ranked option sheet with margins for the user's own labelled cases. None models device hardware or a privacy rule.

## 4. Vendor tools

### 4a. Model routers (cloud only)

| Tool | Dials the user has | On-device? | Notes |
|---|---|---|---|
| Azure Foundry model router | Modes: Quality, Balanced (default, within about 1-2% of best), Cost (within about 5-6%) https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-router-how-it-works | No | A 10-prompt community test saw 4.5-14% savings; sample tiny (`(unverified)`) |
| Amazon Bedrock Intelligent Prompt Routing | Pick a model family; routes by predicted quality; AWS claims up to 30% cost cut https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-routing.md | No | English-optimised; cannot use app-specific performance data (per docs summary) |
| Vertex AI Model Optimizer | PRIORITIZE_QUALITY / BALANCED / PRIORITIZE_COST; text only https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/vertex-ai-model-optimizer | No | Gemini models only |
| OpenRouter Auto (NotDiamond-powered) | Cost preference, model allow-list patterns https://openrouter.ai/docs/guides/routing/routers/auto-router.md | No | Versions in flux |
| NotDiamond, Martian | Vendor claims of 10x / 20-97% cost reduction (`(unverified)`, directory listings) | No | Trained on generic data |

None lets the user say "p95 under X" or "this field may not leave the phone".

### 4b. Hybrid on-device + cloud SDKs

| Tool | How the decision is made | Helps choose under requirements? |
|---|---|---|
| Firebase AI Logic hybrid | Developer mode: PREFER_ON_DEVICE, ONLY_ON_DEVICE, PREFER_IN_CLOUD, ONLY_IN_CLOUD. Falls back on availability. No confidence routing. Web: Chrome Desktop 139+. https://firebase.google.com/docs/ai-logic/hybrid-on-device-inference?api=dev | No. Console shows no on-device inference data. |
| Android hybrid inference (Apr 2026) | Same modes via ML Kit Prompt API (Gemini Nano). "Simple rule-based routing", more advanced planned. https://android-developers.googleblog.com/2026/04/Hybrid-inference-and-new-AI-models-are-coming-to-Android.html | No |
| Chrome built-in AI | Availability; model downloaded on first use; Desktop only for Gemini Nano APIs. https://developer.chrome.com/docs/ai/prompt-api | No |
| Apple Foundation Models + PCC | On-device model (4K context); WWDC26 material says a PrivateCloudComputeLanguageModel class gives the server model (32K, daily per-user limit, entitlement, free for small-business tier). Developer picks. `(unverified, one search)` https://developer.apple.com/foundation-models-framework/ | No |
| Microsoft Foundry Local / Windows AI | Developer chooses per request; guidance: local by default, cloud with consent. https://learn.microsoft.com/en-us/training/modules/introduction-microsoft-foundry-windows/2-shift-toward-local-hybrid-ai | No |
| Samsung Galaxy AI toggle | Not searched successfully. | `(unverified)` |
| Qualcomm AI Hub, Google AI Edge | See 4c. | |

### 4c. On-device profiling

- Qualcomm AI Hub profile jobs run on real devices; report load and inference time (minimum of repeated runs) and memory as ranges, on random input data. https://app.aihub.qualcomm.com/docs/hub/howitworks.html
- ExecuTorch, LiteRT benchmark tool, Core ML performance report, Arm and MediaTek tools: I did not open them. Expect latency and memory only `(unverified)`.
- What none of these measure (by construction, and per the AI Hub docs which use random data): task quality on the partner's data, cost against cloud, what leaves the device.

## 5. Evaluation harnesses

- promptfoo has `cost` (USD) and `latency` (ms) assertions with thresholds, combinable in an `assert-set`; per-test pass/fail, with `--no-cache` for latency. https://promptfoo.dev/docs/configuration/expected-outputs/deterministic
- HAL (Princeton, ICLR 2026, arXiv 2510.11977) plots accuracy against cost with a Pareto frontier. No user constraints. https://hal.cs.princeton.edu/
- Inspect, Langfuse, Braintrust, Arize, MLflow, Artificial Analysis: not opened in this pass. `(unverified)`. Expect scoring and tracing with cost/latency columns, no feasibility filter.
- "SLO file": found only as per-test assertions in promptfoo, not as a requirements document that filters options across candidates.

## 6. Sizing calculators and decision guides

- Pan et al., break-even for on-premise open models vs commercial API (arXiv 2509.18101): enterprise setting, break-even roughly 0.3-3 months for small models depending on the API compared; sensitive to API prices. https://arxiv.org/abs/2509.18101
- Practitioner posts model cost per daily user for on-device vs cloud (DEV Community, SitePoint). They treat on-device as near-zero marginal cost and skip download, storage, device fragmentation, and cloud fallback share. Illustrative only. https://dev.to/alichherawalla/ai-feature-cost-per-user-at-scale-on-device-vs-cloud-for-100k-500k-and-1m-dau-apps-2026-3dji
- No rigorous consumer-app per-user-per-month model found.

## 7. Scam and smishing

- IEEE S&P 2025 poster: few-shot prompted small models (Gemma-2B, Qwen2.5-3B, Phi-3 mini) label SMS; on-device deployment left as future work. https://sp2025.ieee-security.org/downloads/posters/sp25posters-final23.pdf
- MASK (arXiv 2510.18493): local lightweight LLMs lack accuracy for phone-scam detection; proposes sanitising text before cloud use. https://arxiv.org/pdf/2510.18493
- Multilingual telecom SMS (ACL NLPAICS 2026): regulated settings may bar off-premise processing. https://aclanthology.org/2026.nlpaics-1.7.pdf
- Systematic review (arXiv 2604.11429): on-device SLMs under-explored. https://arxiv.org/pdf/2604.11429
- Found no paper that runs an on-device-first cascade for scam detection and reports escalation rate, accuracy and privacy together.

## What already exists

- Gates and cascades with tunable threshold (Hybrid LLM, C3PO, Conformal Cascade).
- Guarantee machinery for thresholds (Learn-then-Test, conformal risk control, Clopper-Pearson).
- Cloud model routers with a coarse quality/cost dial.
- Hybrid SDKs with a developer-set mode.
- Device profilers for latency and memory.
- Cloud serving optimisers that take SLOs (INFaaS, InferLine, Murakkab, Aragog).
- Pareto search over pipelines (syftr).
- Eval harnesses with per-test cost/latency asserts (promptfoo).

## What is missing

I searched for a tool that takes a partner's rules, labelled cases, privacy rule and device profile, and returns ranked architecture options with uncertainty. Not found. Closest three:

1. **syftr** (arXiv 2505.20266): measures candidates on your dataset and returns a Pareto set with cost and latency. Differs: cloud RAG flows, no hard requirement filter, no device or privacy model, no uncertainty on the frontier.
2. **INFaaS** (arXiv 1905.13348): you state accuracy and latency requirements, it picks a variant. Differs: runtime selector in cloud, accuracy taken from profiled values, not your labelled cases; no privacy rule.
3. **Azure model router / Vertex Model Optimizer**: user sets a quality-cost mode on your own prompts. Differs: three coarse modes, cloud models only, no measured margins, no task card `rules`.

Also missing: any link between privacy rule and architecture pruning; per-user monthly cost that includes device and download effects; threshold guarantees demonstrated on scam data.

## Reuse rather than build

- Learn-then-Test / conformal risk control for the gate threshold (method; implement from the paper or check for an existing library, which I did not verify).
- Clopper-Pearson interval for rates on a few hundred cases (standard stats).
- Optuna-style multi-objective search and Pareto pruning if the knob space grows (syftr uses Optuna, per https://pypi.org/project/syftr/).
- promptfoo-style `cost` and `latency` asserts as a reference for pass/fail format.
- Qualcomm AI Hub (or LiteRT/ExecuTorch tooling) for device latency and memory numbers rather than our own profiler.
- Vendor price lists for the cloud side; Pan et al. (arXiv 2509.18101) as the template for a break-even calculation.
- HAL-style accuracy-cost plot for the Pareto view.

## What this means for our tool

- Our gap is the rules-in, ranked-options-out `suggest` step. Nobody ships it for edge-vs-cloud.
- Treat the cascade as one gate on an on-device classifier. Skip split layers, speculative decoding and token routing.
- Choose the threshold with Learn-then-Test or a Clopper-Pearson gate, and show the bound with the calibration size. Warn when the case count is small; recalibrate when traffic changes (arXiv 2606.30852 shows drift breaks the bound).
- Make the privacy rule a pruning step before any measurement. Count activations or embeddings that leave the device as leaving the text.
- Take device latency and memory from a profiler or a stated device profile. Task quality and cloud cost come from the partner's cases and price lists. State which numbers are measured and which are quoted.
- Report margins, not just pass/fail: distance from each requirement with an interval, per option.
- Model monthly cost per user including cloud share after the gate, not zero marginal cost for on-device.
- Do not rely on vendor "up to X%" claims; none were verified on classification.

## Unverified or uncertain

- Token-level routing numbers (arXiv 2504.07878), Synera details, Cocktail/Proteus/Loki figures: from search summaries.
- Conformal risk control primary paper, RACER, compositional CRC, Xue et al. 2025 routing: not opened.
- Calibration sizes for Conformal Cascade, C3PO and Uddin-Bauer are not on the pages I read; the full papers may state them.
- Apple PCC developer access: one search; check WWDC26 sessions.
- Samsung Galaxy AI, ExecuTorch, LiteRT, Core ML, Arm, MediaTek, Inspect, Langfuse, Braintrust, Arize, MLflow, Artificial Analysis, Clockwork, Model-Switching: not covered.
- Vertex docs snapshot may be old; Bedrock claim is vendor marketing.
- Several arXiv ids are 2026 papers returned by search; I opened 2607.25018, 2511.07396, 2606.30852 and the ACL page only.

## Sources

- https://arxiv.org/abs/2404.14618
- https://arxiv.org/abs/2607.25018
- https://arxiv.org/abs/2511.07396
- https://aclanthology.org/2026.acl-srw.70/
- https://arxiv.org/abs/2606.30852
- https://arxiv.org/abs/2110.01052
- https://arxiv.org/pdf/2611.11114
- https://arxiv.org/html/2603.06616v1
- https://arxiv.org/pdf/2504.07878
- https://arxiv.org/html/2505.11788v1
- https://arxiv.org/abs/2511.07423
- https://arxiv.org/pdf/2411.02829
- https://arxiv.org/pdf/2405.14371
- https://arxiv.org/pdf/2405.14636
- https://arxiv.org/abs/2605.23158
- https://arxiv.org/html/2507.16731v1
- https://arxiv.org/html/2510.13890v1
- https://arxiv.org/abs/2602.10869
- https://arxiv.org/abs/1905.13348
- https://arxiv.org/abs/1812.01776
- https://arxiv.org/pdf/2106.05345
- https://arxiv.org/html/2407.03583v1
- https://arxiv.org/abs/2508.18298
- https://arxiv.org/abs/2511.20975
- https://arxiv.org/abs/2505.20266
- https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-router-how-it-works
- https://docs.aws.amazon.com/bedrock/latest/userguide/prompt-routing.md
- https://cloud.google.com/vertex-ai/generative-ai/docs/model-reference/vertex-ai-model-optimizer
- https://openrouter.ai/docs/guides/routing/routers/auto-router.md
- https://firebase.google.com/docs/ai-logic/hybrid-on-device-inference?api=dev
- https://android-developers.googleblog.com/2026/04/Hybrid-inference-and-new-AI-models-are-coming-to-Android.html
- https://developer.chrome.com/docs/ai/prompt-api
- https://developer.apple.com/foundation-models-framework/
- https://learn.microsoft.com/en-us/training/modules/introduction-microsoft-foundry-windows/2-shift-toward-local-hybrid-ai
- https://app.aihub.qualcomm.com/docs/hub/howitworks.html
- https://promptfoo.dev/docs/configuration/expected-outputs/deterministic
- https://hal.cs.princeton.edu/
- https://arxiv.org/abs/2509.18101
- https://sp2025.ieee-security.org/downloads/posters/sp25posters-final23.pdf
- https://arxiv.org/pdf/2510.18493
- https://aclanthology.org/2026.nlpaics-1.7.pdf
- https://arxiv.org/pdf/2604.11429
