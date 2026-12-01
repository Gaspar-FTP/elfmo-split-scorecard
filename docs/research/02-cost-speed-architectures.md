# Cost and speed: mixing small and big models

Date: 2026-12-01. Area: cost and speed. Status: research sweep for the ELFMo hackathon concept.

**Summary.** Cheap-first can work, but the gains depend on the task and on a good uncertainty signal. Best published results: Minions cuts cloud cost 5.7x at 97.9% of quality (long-document reading); IBM's calibrated guardrail cascade saves about 55% at 80% small-model coverage; Anthropic's advisor pattern cuts cost 11.9% per task while adding 2.7 points. Learned routers are much weaker than the headlines. The 2026 benchmarks (LLMRouterBench, RouterArena) find that many routers, commercial ones included, fail to beat the best single model, and that kNN or no-training baselines match complex routers. The Nov 2025 consortium note mostly still holds, with one fix: router overhead is small for lightweight routers (under 100 ms) but large for routers that call an embedding API. Prices have collapsed at the small end ($0.10 in / $0.50 out per million tokens), so the real saving now comes from the 20-80x price gap to frontier models, and the real risk is quality cliffs and hidden costs (retries, long context, review time). Our tool should score candidates on measured cost per 1,000 items at the big model's quality, and always include simple baselines.

## 1. Cascades and routers

- Older papers (all 2023-24, best case):
  - FrugalGPT: up to 98% cost cut at GPT-4 accuracy on one dataset; other datasets about 59-73% ([arXiv 2305.05176](https://arxiv.org/abs/2305.05176), dataset split via secondary summary, unverified).
  - Hybrid LLM: up to 40% fewer big-model calls, no quality drop ([arXiv 2404.14618](https://arxiv.org/abs/2404.14618)).
  - AutoMix: over 50% cost cut at comparable quality ([arXiv 2310.12963](https://arxiv.org/abs/2310.12963)).
  - RouteLLM: "over 2x" cost cut in some cases ([arXiv 2406.18665](https://arxiv.org/abs/2406.18665)). Abstract gives no quality number.
- LLMRouterBench (Jan 2026): 21 datasets, 33 models, 10 routers ([arXiv 2601.07206](https://arxiv.org/html/2601.07206)).
  - Best routers: up to +4% accuracy over the best single model, or up to 31.7% cost cut at equal accuracy.
  - "Several recent approaches, including commercial routers, fail to reliably outperform a simple baseline." OpenRouter's router came out at -24.7% vs the best single model.
  - A training-free router (Avengers) matches neural ones. Weaker embeddings changed nothing.
  - Big gap to the oracle router, mostly because routers miss the one model that is right.
- RouterArena (ICLR 2026, v3 Nov 2025): about 8,400 queries, commercial and open routers ([arXiv 2510.00202](https://arxiv.org/html/2510.00202v3)).
  - Accuracy / cost per 1,000 queries: GPT-5 as router 74.0% / $14.02; Azure router 68.1% / $0.54; NotDiamond 68.0% / $9.34; vLLM-SR 67.3% / $1.67; RouteLLM 47.0% / $0.27.
  - vLLM-SR and CARROT reach about 35% lower cost with under 2% accuracy loss vs the best model.
  - "Commercial routers do not necessarily outperform open-source routers." NotDiamond ranks 12th of 12 because it often picks expensive models.
  - Overhead: most routers stay under 100 ms on one A100. Routers that call an embedding API (vLLM-SR, RouteLLM) are much slower.
  - Robustness to noisy input is low across routers.
- kNN router beats complex learned routers on RouterBench-style tests ([arXiv 2505.12601](https://arxiv.org/pdf/2505.12601)). A later study found the top 15 routers within 0.23 points of each other (secondary report, unverified).
- Commercial routers:
  - AWS Bedrock Intelligent Prompt Routing: "up to 30%" on the product page; AWS blog reports about 60% in its own tests vs the largest model in the family ([page](https://aws.amazon.com/bedrock/intelligent-prompt-routing/), blog body not readable, unverified).
  - Azure model router: no official saving figure found. A community test of 10 prompts saw 4.5-14% ([blog](https://techcommunity.microsoft.com/blog/azuredevcommunityblog/optimising-ai-costs-with-microsoft-foundry-model-router/4494776), tiny sample).
  - Not Diamond ("30%+") and Martian ("20-97%") claims are vendor marketing. I found no independent numbers. OpenRouter Auto fee not found.
- Verdict on the Nov 2025 note:
  - "No clear best strategy": still true. Routers differ by little, and none wins on every metric.
  - "Small LLMs weak at reasoning and instruction following": partly true. Minions' naive protocol failed on exactly this (see 3).
  - "Routers add overhead": true only for heavy routers. Per-call cost of a cascade (running the small model first) is a bigger factor than router latency.

## 2. Uncertainty gates and escalation

- IBM / Cornacchia et al., EMNLP Industry 2026 ([PDF](https://aclanthology.org/2026.emnlp-industry.252.pdf), read): 18 guardrail models, 10 benchmarks.
  - Out-of-box calibration error 6-28%. After isotonic, Platt or temperature scaling, error is under 2.5% in most cases.
  - Example: a 2B to 8B cascade at 80% small-model coverage costs 1.8x the small model's cost, a 55% saving vs the large model alone. A 1B to 8B Llama Guard cascade saves 68% at the same coverage.
  - Calibration makes thresholds usable. It does not improve ranking of right vs wrong. The authors say it is an offline study, not production-proven.
- Small-model confidence quality varies a lot. In one 2026 scoring study the best small model reached AUROC 0.857 and the worst gave a near-useless confidence distribution (secondary report via search, paper not identified, unverified). Test the gate before trusting it.
- Gate methods seen in 2025-26 papers (none opened in full): token-margin uncertainty plus isotonic calibration (UCCI, [arXiv 2605.18796](https://arxiv.org/abs/2605.18796)); conformal prediction sets that escalate when more than one answer survives ([arXiv 2607.25018](https://arxiv.org/pdf/2607.25018)); confidence-tuning of the small model (Gatekeeper, [arXiv 2502.19335](https://arxiv.org/pdf/2502.19335)); online threshold updates plus a hand-off to humans ([arXiv 2506.11887](https://arxiv.org/html/2506.11887v3)).
- I found no clean head-to-head of logprobs vs verbalised confidence vs self-consistency. Self-consistency costs k small-model calls per item, so it must be priced in.

## 3. Mixed-model agent architectures

- Minions / MinionS (ICML 2025, [arXiv 2502.15964](https://arxiv.org/abs/2502.15964), read): local model holds the documents, cloud model plans.
  - Naive chat protocol: 30.4x less cloud cost but only 87% of quality. The local model fails on multi-step instructions and long context.
  - MinionS (task decomposed into chunk-level jobs): 5.7x less cloud cost, 97.9% of quality. Blog and v1 text give 17.5-18.0% of cloud cost, so check the final figure ([blog](https://hazyresearch.stanford.edu/blog/2025-02-24-minions)).
  - Cost counts cloud tokens only. Latency is not reported in the abstract, and local compute and parallel chunk jobs are not priced.
- Advisor pattern (Anthropic, April 2026, [article](https://claude.com/resources/articles/the-advisor-strategy), read): cheaper executor drives, calls a strong advisor on demand.
  - Sonnet 4.6 + Opus 4.6 advisor: +2.7 points on SWE-bench Multilingual, -11.9% cost per task.
  - Haiku 4.5 + Opus advisor on BrowseComp: 41.2% vs 19.7% alone; trails Sonnet alone by 29% at 85% lower cost per task.
  - Advisor writes only 400-700 tokens per call. `max_uses` caps calls. Vendor-run benchmark.
  - Counter-example: in one Orq.ai demo one advisor call cost as much as three agent turns ([cookbook](https://docs.orq.ai/docs/ai-studio/cookbooks/common-architecture/advisor-and-sidekick), via search, unverified).
- Orchestrator-worker (big lead, small workers): Anthropic's research system beat a single Opus 4 by 90.2% on an internal eval, but multi-agent runs use about 15x the tokens of a chat and about 4x for a single agent. Token use explains 80% of the variance ([Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system), via search). Quality rises; cost does too.
- Prompt or weights distillation: DSPy BootstrapFinetune uses a big model's traces to fine-tune a small one. Claimed 10-50x cost cut at 85-95% quality comes from community pages only (unverified). Princeton's DSPy joint optimisation cut variable cost 41-53% at equal accuracy ([arXiv 2407.01502](https://arxiv.org/pdf/2407.01502), via secondary summary).
- Price levers (Anthropic page, 2026-12-01, [pricing](https://platform.claude.com/docs/en/about-claude/pricing)): batch 50% off; cache reads 0.1x input (0.05x on Sonnet 5.5 and Opus 5.5); 5-minute cache write 1.25x. OpenAI: batch about half of standard ([pricing](https://developers.openai.com/api/docs/pricing)). Mistral: batch 50%, cache up to 90% off input ([pricing](https://mistral.ai/pricing)).

| Pattern | How it works | Reported saving | Quality kept | Latency effect | Source |
|---|---|---|---|---|---|
| Always-small, escalate on low confidence | Small model answers; uncertain items go to big model | 55-68% (guardrails, 80% coverage) | within about 1% of big model (99% target) | Escalated items pay both calls | [IBM EMNLP 2026](https://aclanthology.org/2026.emnlp-industry.252.pdf) |
| Learned router before call | Classifier picks one model per query | up to 31.7% at equal accuracy; ~35% at under 2% loss | -24.7% to +4% vs best single | Under 100 ms for light routers | [LLMRouterBench](https://arxiv.org/html/2601.07206), [RouterArena](https://arxiv.org/html/2510.00202v3) |
| Local reader + cloud planner (MinionS) | Cloud decomposes; local does chunk jobs on private docs | 5.7x cloud cost | 97.9% | Not reported | [Minions](https://arxiv.org/abs/2502.15964) |
| Advisor | Small executor, big advisor on demand | 11.9% (Sonnet) to 85% (Haiku vs Sonnet) | +2.7 pts (Sonnet); Haiku 41.2% vs Sonnet higher | One extra call per consult | [Anthropic](https://claude.com/resources/articles/the-advisor-strategy) |
| Big orchestrator + small workers | Lead plans, workers run in parallel | None: about 15x tokens vs chat | +90.2% vs single Opus (internal) | Parallel workers cut wall-clock | [Anthropic](https://www.anthropic.com/engineering/multi-agent-research-system) |
| Distill big into small | Fine-tune or prompt-optimise small model on big traces | 41-53% (DSPy); 10-50x (unverified) | Equal accuracy (DSPy); 85-95% (unverified) | Faster per call | [Princeton](https://arxiv.org/pdf/2407.01502) |
| Batch + cache | Same model, cheaper billing mode | 50% batch; up to 90% on cached input | Same | Batch is asynchronous | [Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing) |

## 4. Small models and prices (late 2026)

Capability: third-party leaderboards show 27B-class open models near the top of the sub-32B group (Artificial Analysis lists Qwen3.8 27B, Nanbeige4.3-33B and Inkling 2 Mini at the top; [page](https://artificialanalysis.ai/models/open-source/small), undated). Gemma 4 comes in E2B, E4B, 26B MoE and 31B sizes. I found no reliable, first-party numbers for extraction, document understanding or tool calling on 4-30B models. Tool-calling claims come from blogs (unverified). The team should run its own eval on Granlund documents.

Prices fetched 2026-12-01, USD per million tokens, standard tier:

| Model | Class | Input | Output | Speed | Source |
|---|---|---|---|---|---|
| Claude Haiku 5.5 | small hosted | 0.10 (0.50 above 100k prompt) | 0.50 (2.50 above 100k) | n/a | [Anthropic](https://platform.claude.com/docs/en/about-claude/pricing) |
| Claude Sonnet 5.5 | mid | 2 | 10 | n/a | same |
| Claude Opus 5.5 / Fable 5.2 | frontier | 4 / 8 | 20 / 40 | n/a | same |
| OpenAI gpt-6-luna | small | 0.10 | 0.50 | n/a | [OpenAI](https://developers.openai.com/api/docs/pricing) |
| OpenAI gpt-6.2-sol / gpt-6.2-astra | mid / frontier | 2 / 8 | 10 / 40 | n/a | same |
| Gemini 3.5 Flash-Lite | small | 0.30 | 2.50 | n/a | [Google](https://aistudio.google.com/docs/pricing) |
| Gemini 3.8 Flash | mid | 0.75 (1.50 from 2027-01-01) | 3.75 (7.50) | n/a | same |
| Gemini 3.1 Pro (preview) | frontier | 2 (4 above 200k) | 12 (18) | n/a | same |
| Mistral Large (FAQ, version unclear) | open-weight large | 0.50 | 1.50 | n/a | [Mistral](https://mistral.ai/pricing) |
| gpt-oss-120B (Together) | open-weight | 0.15 | 0.60 | n/a | [Together](https://www.together.ai/pricing) |
| Qwen3.5 9B (Together) | open-weight 9B | 0.17 | 0.25 | n/a | same |
| Mistral Small 3.2 24B (Scaleway, EU, EUR) | open-weight 24B | 0.15 | 0.35 | n/a | [Scaleway](https://www.scaleway.com/generative-apis/) (search snippet) |
| Qwen3.8 27B (Artificial Analysis blended) | open-weight 27B | 0.47 blended | | 57-68 tok/s | [AA](https://artificialanalysis.ai/models/open-source/small) |
| Inkling 2 Mini | open-weight 26B (5.4B active) | 0.09 blended | | 154 tok/s | same |

Not found: current prices for Mistral Small 4 / Ministral, OVHcloud, IONOS, Groq, Fireworks, OpenRouter (pages did not expose rates). Do not quote these without checking. Spread: frontier output is $20-40 vs $0.50 for small hosted, a 40-80x gap, so even a modest escalation rate leaves most of the saving.

## 5. Measuring cost and latency fairly

- Count per step: input, output, cached-read, cached-write and reasoning tokens, each at its own price. Output costs about 5x input here.
- Tokenizers differ. Claude 4.7+ models produce about 30% more tokens for the same text ([Anthropic pricing](https://platform.claude.com/docs/en/about-claude/pricing)), so compare cost per task, not per token.
- Watch price cliffs: Haiku 5.5 is 5x dearer above a 100k prompt; Gemini 3.1 Pro doubles input above 200k; OpenAI rises above 272k.
- Count the whole cascade: every item pays the small call, escalated items also pay the big call, plus the gate (extra samples, verifier).
- Report wall-clock for the full task and also time to first token for interactive use. Parallel workers cut wall-clock but not cost. Models of similar accuracy can differ 8x in latency (Qwen3-Thinking about 262 s vs GLM-4.6 about 32 s, LLMRouterBench, approximate).
- Include retries, failed tool calls, and human review time per escalated or low-confidence item. Price a review minute at staff cost.
- Self-hosting: cost per million output tokens = GPU price per hour x 1,000,000 / (tokens per second x 3,600). At $2/h and 1,000 tok/s that is about $0.56, and at 25% utilisation about 4x worse ([intuitionlabs](https://intuitionlabs.ai/articles/hosted-ai-api-vs-self-hosted-llm-cost), [GEICO](https://www.geico.com/techblog/when-cheaper-llm-hosting-gets-expensive/); vendor blogs, check). One vendor estimate says a self-hosted 70B never breaks even against a mini-class API ([Spheron](https://www.spheron.network/blog/gpt-6-vs-self-hosted-llm-2026/), vendor, unverified). Add staff, ops and idle time.
- Common mistakes: counting only cloud tokens (Minions); comparing to a pricey baseline instead of the cheapest adequate model (AWS "60%" is vs the largest family model); accuracy-only comparisons without cost-controlled baselines ([AI Agents That Matter](https://arxiv.org/pdf/2407.01502)); single-run results on small samples; headline figures that are best-case on one dataset (FrugalGPT 98%); thresholds tuned and tested on the same data.

## 6. Where cheap-first fails

- Routers that choose before answering: no win over best single model in LLMRouterBench; top routers differ by hardly anything; most miss the one right model.
- Hard-tail tasks: where few models are correct (at most 3 of 33), best routers reach only 23-25% accuracy (LLMRouterBench).
- Naive small-model delegation: 13 points of quality lost in Minions when the local model must follow multi-step instructions or read long context.
- Weak gates: confidence signal can be near-degenerate for some small models; calibration does not fix ranking (IBM).
- Multi-step agents: errors accumulate; small models are described as brittle over long horizons ([arXiv 2603.06713](https://arxiv.org/html/2603.06713v1), via search). Even frontier models score about 38.6% on Toolathlon ([arXiv 2510.25726](https://arxiv.org/pdf/2510.25726)). MAST finds 14 failure modes in multi-agent systems, mostly design and verification failures, and little gain over single agents ([arXiv 2503.13657](https://arxiv.org/html/2503.13657v3)).
- Savings shrink when most items are hard, when outputs are long (output is the dear part), or when the small model's "wrong but confident" rate is high.

## What already exists

- Router benchmarks (RouterBench, RouterArena, LLMRouterBench) and open routers; commercial routers on AWS, Azure, OpenRouter, Not Diamond, Martian.
- Calibrated cascades for classification and guardrails (IBM).
- Local-plus-cloud protocols (Minions) and advisor tool (Anthropic API; OpenRouter has an advisor server tool cookbook).
- Cost-controlled agent evaluation (Princeton HAL, "AI Agents That Matter").

## What is missing

- One tool that scores an architecture on quality, cost, latency, privacy leakage and governance together. Routers optimise only accuracy vs cost.
- Cost models that include human review, retries, cache effects, self-hosting fixed cost and EU hosting.
- Evidence on Finnish or building-engineering documents, and on 4-30B models for extraction in that domain.
- Standard "cost per 1,000 items at big-model quality" with confidence intervals.

## What this means for our tool

Candidate architectures to generate (6):
1. Big model only (reference).
2. Small model only (floor).
3. Small first, escalate uncertain items (calibrated gate) to big.
4. Local reader + cloud planner (MinionS-style) for sensitive long documents.
5. Advisor: small executor with capped big-model consults.
6. Small model tuned or prompted from big-model traces (distillation), optionally with batch and caching.

Scorecard (all measured on a labelled sample):
- Cost per 1,000 items at the big model's quality (lowest cost reaching 95% / 99% of big-model score).
- Tokens in/out/cached per step and per item; dollar cost with price date and tokenizer noted.
- Escalation rate, gate AUROC and ECE, and failure rate on escalated items.
- Wall-clock p50/p95 per item and time to first token; retries and tool-call failures.
- Human review minutes per 1,000 items; fixed cost of self-hosting at expected utilisation.
- Confidence intervals; cost at three price scenarios.

Baselines that must be included:
- Always-big, always-small, best single model.
- Random mix at the same escalation rate as the candidate.
- Always-small-then-escalate with a plain confidence threshold.
- kNN or no-training router.
- Same pipeline with batch and caching only (a pure billing saving).
- Oracle router as an upper bound.

## Unverified or uncertain

- AWS Bedrock blog figures (60%, 63.6%); page body would not load. Product page "up to 30%" seen via search only.
- Azure router savings: one community test, 10 prompts.
- Not Diamond, Martian, Orq.ai advisor cost example, DSPy "10-50x" claim: vendor or community sources.
- FrugalGPT per-dataset numbers beyond 98%, and the kNN "0.23 points" study: secondary reports.
- Minions cost share (17.5% vs 18.0%) differs between blog and v1 text.
- Scaleway EUR prices from search snippets; OVHcloud, IONOS, Groq, Fireworks, OpenRouter and Mistral per-model prices not found.
- Speeds for hosted models not found; Artificial Analysis page undated and its price is a blended rate.
- Small-model extraction, document and tool-calling quality: no first-party 2026 numbers found.
- Mistral Large price is from a FAQ without a model version.
- Several arXiv IDs (2603.06713, 2605.18796, 2607.25018, 2506.11887) were seen in search results only, not opened.
- "Smart Model Routing" (arXiv 2611.15911, independent authors, analytical) was read in part only and is not used for numbers.
- The Claude, OpenAI and Gemini prices are as shown on 2026-12-01 and may change; Gemini 3.8 Flash price doubles on 2027-01-01.

## Sources

- Minions: https://arxiv.org/abs/2502.15964 and https://hazyresearch.stanford.edu/blog/2025-02-24-minions
- IBM calibrated deferral: https://aclanthology.org/2026.emnlp-industry.252.pdf
- LLMRouterBench: https://arxiv.org/html/2601.07206
- RouterArena: https://arxiv.org/html/2510.00202v3
- kNN routing: https://arxiv.org/pdf/2505.12601
- FrugalGPT https://arxiv.org/abs/2305.05176; Hybrid LLM https://arxiv.org/abs/2404.14618; AutoMix https://arxiv.org/abs/2310.12963; RouteLLM https://arxiv.org/abs/2406.18665
- AWS routing: https://aws.amazon.com/bedrock/intelligent-prompt-routing/ ; Azure: https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-router and https://techcommunity.microsoft.com/blog/azuredevcommunityblog/optimising-ai-costs-with-microsoft-foundry-model-router/4494776
- Advisor: https://claude.com/resources/articles/the-advisor-strategy ; OpenRouter cookbook https://openrouter.ai/docs/cookbook/building-agents/advisor-server-tool.md
- Multi-agent research: https://www.anthropic.com/engineering/multi-agent-research-system ; MAST https://arxiv.org/html/2503.13657v3
- AI Agents That Matter: https://arxiv.org/pdf/2407.01502
- Cascade methods: https://arxiv.org/abs/2605.18796, https://arxiv.org/pdf/2607.25018, https://arxiv.org/pdf/2502.19335, https://arxiv.org/html/2506.11887v3
- Long-horizon agents: https://arxiv.org/html/2603.06713v1, https://arxiv.org/pdf/2510.25726
- Prices: https://platform.claude.com/docs/en/about-claude/pricing, https://developers.openai.com/api/docs/pricing, https://aistudio.google.com/docs/pricing, https://mistral.ai/pricing, https://www.together.ai/pricing, https://www.scaleway.com/generative-apis/
- Small models: https://artificialanalysis.ai/models/open-source/small
- Self-hosting: https://intuitionlabs.ai/articles/hosted-ai-api-vs-self-hosted-llm-cost, https://www.geico.com/techblog/when-cheaper-llm-hosting-gets-expensive/, https://www.spheron.network/blog/gpt-6-vs-self-hosted-llm-2026/
