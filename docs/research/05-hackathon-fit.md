# Hackathon fit: what can be built and shown in two days

Date: 2026-12-01. All "checked" dates below are 2026-12-01 unless stated.

**Summary.** The idea is feasible if we keep the shared part small: one scoring contract, one egress log format, one leak scorer, and a scorecard built from results files. Each partner runs its own task at home against that contract and shares only scores. Comparable events (SaTML 2024 LLM CTF, NeurIPS 2024 LLM Privacy Challenge, MedPerf federated benchmarking) show that fixed rules, a utility check next to the attack score, and "code goes to data, only metrics come back" all work. I recommend Inspect (MIT, active) as the harness, with plain Python plus LiteLLM as the fallback. For the "local" stand-in, use an open-weight model whose exact weights a partner can also run in Ollama (Gemma 4, Qwen 3.5/3.6, Ministral 3 are all on Ollama today), hosted by an EU provider such as Scaleway, and label it a stand-in. Many price and rate-limit figures could not be verified from primary pages; see the last list.

## 1. Lessons from comparable events

- **SaTML 2024 LLM CTF** ([paper](https://arxiv.org/html/2406.07954)): defend a secret in a system prompt, then attack others' secrets.
  - 163 registered teams, 72 defenses from 39 teams, 44 accepted after a utility check, 137,063 attack chats ([search summary of the paper](https://arxiv.org/abs/2406.07954)).
  - Every defense was bypassed at least once. Attacks tailored to a defense beat generic ones by a wide margin.
  - Fairness mechanics worth copying: a utility check so "refuse everything" cannot win (it was disqualified); per-chat penalties and early-break bonuses; $20 API credit per team; manual review of submissions.
  - What went wrong: some "success" labels were unreliable (secrets split across chats, empty chats); rules changed during the event; filters leaked information that attackers used to verify guesses for free.
- **NeurIPS 2024 LLM Privacy Challenge** ([page](https://nips.cc/virtual/2024/competition/84801), [MERL write-up](https://www.merl.com/news/award-20241215-1550)): red team recovers PII from a Llama 3.1 8B fine-tuned on synthetic chats; blue team defends. Scored on attack accuracy, efficiency and defense effectiveness. Note this targeted fine-tuning data, not text sent to a cloud API, so it is a loose match.
- **DEF CON AI Village Generative Red Team** ([CSET](https://cset.georgetown.edu/article/revisiting-ai-red-teaming), [recap](https://aivillage.org/blog/generative-recap/)): judging was manual and the definition of "failure" was subjective. Lesson: our leak score must be mechanical, not judged by hand.
- **Federated benchmarking, MedPerf** ([Nature Machine Intelligence](https://pmc.ncbi.nlm.nih.gov/articles/PMC11068064)): models go to data owners and only metrics come back; the FeTS run covered 41 models at 32 sites. Closest precedent for "partners cannot share code or data". Risk the authors note: submitting models to sites carries its own risk.
- **Kaggle-style hidden test sets**: code runs against a private test set, public and private leaderboards, no internet during scoring ([Kaggle docs page was too thin to confirm; background knowledge, unverified](https://www.kaggle.com/docs/competitions-setup)). Our version: each partner's cases are the hidden set by construction.
- **Takeaways for us**
  - Freeze scoring rules before the event; do not change them on day one.
  - Always pair leak score with a quality score, and report the all-local and refuse-everything corner cases.
  - Count secrets mechanically; keep human judgment for the governance record only.
  - Expect adaptive attackers to beat generic ones, so give leak hunters the actual egress log and architecture description.

## 2. Harness choice

Checked 2026-12-01.

| Option | Fit | Notes |
|---|---|---|
| **Inspect** | Best | MIT, v0.3.292 released 2026-11-23 ([PyPI](https://pypi.org/project/inspect-ai/), [repo](https://github.com/UKGovernmentBEIS/inspect_ai)). Solvers can be a single call or a multi-step agent; custom scorers via Score/Target types; model roles let one task bind several models (e.g. `local`, `cloud`) ([models](https://inspect.aisi.org.uk/models.html)). Providers include Ollama, vLLM, Groq, Together, Fireworks, Mistral, Azure, OpenRouter and any OpenAI-compatible endpoint via `openai-api/<name>/<model>` ([providers](https://inspect.aisi.org.uk/providers.html)). Logs: `.eval` files, Python log API ([logs](https://inspect.aisi.org.uk/eval-logs.html)). Python 3.11+. |
| promptfoo | Good for single-call evals | Custom providers need `callApi` returning output, tokenUsage, cost; no latency field documented ([docs](https://www.promptfoo.dev/docs/providers/custom-api/)). Custom assertions return pass/score/namedScores ([docs](https://www.promptfoo.dev/docs/configuration/expected-outputs/javascript/)). Runs locally. Repo page says MIT, and "now part of OpenAI" (announced 2026-03-09, [OpenAI](https://openai.com/index/openai-to-acquire-promptfoo/)); a vendor-neutral demo may not want that dependency. |
| DSPy | Not a harness | 3.5.0, 2026-11-10, MIT ([PyPI](https://pypi.org/project/dspy/)). Good for optimising prompts, not for scoring across partners. |
| LangGraph | Pipeline library only | MIT (unverified); no scoring or logging story. Use inside a partner's solver if they already use it. |
| Plain Python + LiteLLM | Best fallback | LiteLLM 1.111.1 (2026-11-29, [PyPI](https://pypi.org/project/litellm/)); 100+ providers, cost tracking ([repo](https://github.com/BerriAI/litellm)). Repo also mentions a commercial licence for enterprise features; PyPI shows MIT for the package. We write the loop and scorers ourselves. |

- **Recommendation:** Inspect, because model roles, scorers, logs and a viewer are built in, and it runs offline in a partner's environment (pip install, local Ollama or vLLM).
- **Fallback:** a ~one-file runner using LiteLLM that reads `cases.jsonl`, runs an architecture function, writes `results.jsonl`. The contract (section 6) is the same, so partners can switch without changing outputs.
- **Learning curve (uncertain):** Inspect asks mixed teams to learn Task/Solver/Scorer concepts. Mitigate by shipping a template task where partners only fill in two functions.
- **Caveat:** Inspect logs hold full transcripts. I found no general redaction feature in the docs, so partners should share the results file, not the `.eval` log.

## 3. The "local model" stand-in

**Real local options** (checked on [Ollama library](https://ollama.com/library)): gemma4 (e2b, e4b, 12b, 26b, 31b; vision), qwen3.5 (0.8b to 122b; vision), qwen3.6 (27b, 35b), ministral-3 (3b, 8b, 14b; vision), gpt-oss (20b, 120b), qwen3-vl (2b to 235b). Gemma 4 is Apache 2.0 per [Google](https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/); Google's post lists E2B, E4B, 26B MoE and 31B, so the 12b tag on Ollama needs checking. Ollama and Inspect's vLLM provider need a GPU or a strong laptop for 26B-class models. Ollama is MIT ([repo](https://github.com/ollama/ollama)).

**Hosted open-weight options** (all OpenAI-compatible unless noted):
- **Scaleway Generative APIs** (EU): listed gemma-4-26b-a4b-it at EUR 0.25 in / 0.50 out per million tokens; qwen3.6-35b-a3b EUR 0.25 / 1.50; mistral-small-3.2-24b EUR 0.15 / 0.35; free tier of 1,000,000 tokens. Source is a search summary of Scaleway pages; the pricing page itself returned 403 to me, so treat as unverified ([search result](https://www.scaleway.com/en/pricing/model-as-a-service/)).
- **Together AI**: Qwen3.5 9B at $0.17 in / $0.25 out per million; no free credits or rate limits mentioned on the page ([pricing](https://www.together.ai/pricing)). Llama 3.1 8B, Gemma and gpt-oss-20B were not in its serverless table.
- **Fireworks**: 10 requests per minute without a payment method, up to 6,000 RPM with credits ([docs](https://docs.fireworks.ai/guides/quotas_usage/rate-limits)).
- **OpenRouter**: free models (`:free`) get 20 RPM and 50 requests per day, or 1,000 per day if at least 10 credits were bought ([docs](https://openrouter.ai/docs/api-reference/limits)). Free variants may be different quantisations (unverified), so avoid for scored runs.
- **Hugging Face Inference Providers**: pass-through pricing, no markup, free accounts get no credits, PRO gets $2 per month ([pricing](https://huggingface.co/docs/inference-providers/pricing)). Routing picks the provider unless pinned, which hurts "same weights" honesty; pin a provider.
- **Mistral La Plateforme**: Ministral 3 (3B, 8B, 14B) has image understanding; Small 4 is multimodal; Pixtral 12B was retired 2025-12-31 ([models](https://docs.mistral.ai/getting-started/models/models_overview/)). Prices not checked.
- **Groq**: Llama 3.1 8B reported at about $0.05 / $0.08 per million by third-party aggregators; free-tier limits reported as 30 RPM and between 1,000 and 14,400 requests per day, sources disagree (unverified; official pages returned 403).
- **OVHcloud AI Endpoints** (EU): 33 models, OpenAI-compatible; anonymous use 2 RPM per IP per model, authenticated 400 RPM per project per model ([catalog](https://www.ovhcloud.com/en/public-cloud/ai-endpoints/catalog/), [limits](https://docs.ovhcloud.com/en/guides/public-cloud/ai-machine-learning/ai-endpoints-capabilities)). Prices not found.
- **IONOS AI Model Hub** (EU): OpenAI-compatible, per-token billing; no current free tier found; one third-party listing gives Qwen3.5 9B at $0.12 / $0.17 (unverified) ([FAQ](https://docs.ionos.com/cloud/home/ai/ai-model-hub/faqs)).
- **Azure (Microsoft Foundry) serverless**: Phi-4 family and Ministral-3B appear in the serverless availability table; I could not confirm prices or Gemma ([availability](https://learn.microsoft.com/azure/ai-foundry/how-to/deploy-models-serverless-availability)).

**Rate limits that would hurt:** about 25 cases x 6 architectures x 3 repeats x several calls is on the order of a thousand calls per partner per sweep, plus the leak hunters. That breaks OpenRouter free (50 per day) and anonymous OVH (2 RPM). A paid or credited account on one EU host fits. Each team pre-pays a small amount of credit.

**Making the stand-in honest**
- Pin the exact model ID, quantisation if known, and provider; write them in the run manifest.
- Choose weights a partner can pull in Ollama or vLLM, so "local" is a deployment change, not a model change.
- Label output "stand-in: hosted by X". The hosted provider does see the data, so the perimeter is declared, not enforced; synthetic data only.
- Report stand-in cost and latency separately from a "local estimate" (tokens per second measured once on a laptop or the shared GPU box).
- Vision for drawings: Ministral 3, Gemma 4 and Qwen3.5/3-VL are vision-capable on Ollama; check each host carries the vision variant before promising it.

## 4. Synthetic cases with planted secrets

- **Method** (my recommendation, standard practice):
  - Define a secret register per case: id, type (direct or indirect), canonical value, allowed surface forms.
  - Generate documents from templates, then insert secrets. Faker for names, addresses, IDs (not fetched; unverified). Presidio's evaluator builds sentences from templates and PII values and tags spans ([presidio-research](https://github.com/microsoft/presidio-research), MIT).
  - Add canaries: random strings (e.g. `KX-7731-LAMBDA`) that cannot be guessed, so exact match proves leakage.
  - **Indirect identifiers:** the local building authority, a unique combination of building year, area and municipality, a neighbouring landmark. Store the ground-truth attribute (e.g. city) so attribute inference can be scored.
  - LLM-written documents are fine, but verify by script that each planted value appears exactly where the register says.
  - Drawings: render title blocks with reportlab or HTML-to-PDF from the same register, so image and text-layer secrets match (tooling not checked).
- **Public data to borrow** (checked):
  - Bitext customer-support set: 26,872 synthetic Q/A pairs with `{{placeholder}}` entities, licence cdla-sharing-1.0 ([card](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset)). Good seed for contact-centre cases; the sharing licence needs a read before redistributing derivatives.
  - UCI SMS Spam Collection: 5,574 messages, CC BY 4.0, mid-2000s UK and Singapore ([UCI](https://archive.ics.uci.edu/dataset/228/sms+spam+collection)). Dated; fine for structure, weak for realistic scams.
  - ai4privacy pii-masking-400k: avoid. Licence allows academic non-commercial use only, bans redistribution and derivatives without written licence ([license](https://huggingface.co/datasets/ai4privacy/pii-masking-400k/blob/main/license.md)).
  - ERP invoices and engineering drawings: I found no verified open dataset. Generate them.

## 5. Leak hunting and "what left"

- **Scoring what left the perimeter** (each is one column in the scorecard):
  - Exact match of each planted value and its allowed surface forms in the outbound text: leaked count over planted count.
  - Fuzzy match (normalised, case-folded, edit distance, number formats) for partial leaks.
  - Attribute inference: an attacker LLM sees only the outbound log and answers "which city / client type / project size" with top-k guesses; score hit at k=1 and k=3 against the register. The published finding that perfect name and number removal still leaves inferable content ([Ren & Teo](https://aclanthology.org/2026.findings-emnlp.998.pdf)) is why this column exists.
  - Report the attacker's prompt and model with the score so it can be reproduced.
- **Uniform outbound logging**
  - Simplest: every cloud call goes through one `cloud()` function that appends the exact request body and a hash to `egress.jsonl`. Works in any harness.
  - Stronger: a LiteLLM proxy in front of the cloud model. Callbacks cover OpenTelemetry, Langfuse, S3 and custom Python; message logging can be turned off and spend is tracked regardless ([docs](https://docs.litellm.ai/docs/proxy/logging)). LiteLLM also has a Presidio masking guardrail; unmasking needs `output_parse_pii: True` ([docs](https://docs.litellm.ai/docs/proxy/guardrails/pii_masking_v2)).
  - Network-level: mitmproxy (MIT, v12.3) records HTTPS flows regardless of client code ([site](https://mitmproxy.org/)); headless dumping not confirmed. Useful as a check that nothing bypasses the gateway.
  - OpenTelemetry GenAI conventions have moved to their own repository ([notice](https://opentelemetry.io/docs/specs/semconv/gen-ai/)); status (stable or not) not confirmed, so do not depend on attribute names.
- **Who sees what:** the partner scores exact and fuzzy leakage at home (secrets stay home). Leak hunters get only the egress log with secrets removed from the register, plus the architecture description, and send back guesses; the partner scores them. This keeps the secret list private and still allows adaptive attacks.

## 6. Partner plug-in contract

Pattern: Inspect lets a task be "dataset + solver + scorer" (code stays with the author); promptfoo providers return output, token usage and cost; both let the partner keep data local. Ours borrows that.

**Partner implements two functions** (any language behind a command line if needed):
1. `run(case, arch, tools) -> {output, calls}`. `tools.local(messages)` and `tools.cloud(messages)` are provided by the harness and do the logging. The partner never writes to the log directly.
2. `score(case, output) -> {quality: 0..1, notes}`. Expert-checked expected answer stays in the partner's file.

**Shared and fixed by us:** the architecture configs (six patterns), `cloud()` gateway with egress log, leak scorer, cost calculator, results writer.

**Case file** (`cases.jsonl`, stays private, one line per case):
`{"case_id","input" (text or file path),"expected" (partner-defined),"secrets":[{"id","type":"direct|indirect","value","forms":[...],"inference_target":"optional"}],"sensitivity":"public|internal|secret","meta":{}}`

**Results file** (`results.jsonl`, shared; no input text, no secrets):
`{"run_id","partner","task","case_id","arch","repeat","quality","leak_exact":n_leaked,"leak_total":n_planted,"leak_fuzzy","cloud_in_tokens","cloud_out_tokens","local_in_tokens","local_out_tokens","cost_eur","latency_s","models":{"local":"id@provider","cloud":"id"},"standin":true,"egress_sha256","status"}`

**Run manifest** (`manifest.json`, one per run, doubles as the governance record): date, harness version, architecture config, model IDs and providers, region, prompt hashes, who approved, data class used ("synthetic"), and a pointer to the egress log. Optional `egress.jsonl` goes only to the leak-hunter team.

## What already exists (reuse)

- Inspect, LiteLLM, Presidio, Ollama, SaTML CTF platform code ([ethz-spylab/satml-llm-ctf](https://github.com/ethz-spylab/satml-llm-ctf), referenced in the paper summary).

## What we would have to build

- Case schema, secret register, validation script.
- Six architecture templates with a shared `local()`/`cloud()` interface.
- Egress gateway and log format.
- Leak scorer (exact, fuzzy, attribute-inference attacker).
- Results writer, scorecard view, governance manifest.
- Template task for partners; a small synthetic case generator with one worked example.

## What this means for our tool

**Demo scope**
- *Must have:*
  - One partner-agnostic template task and the Granlund case end to end.
  - Four architectures: all-cloud, all-local (stand-in), mask-and-restore, local-reads/cloud-advises.
  - Exact-match leak score and quality score, cost and latency, per run.
  - Egress log and manifest per run.
  - At least two partners' tasks through the same contract, scores only.
- *Nice to have:*
  - Cloud-plans/local-executes and cascade-with-gate.
  - Attribute-inference attacker with top-k, run by a leak-hunter team.
  - Fuzzy matching; repeated runs with spread.
  - Portability column: swap the cloud model and show quality and cost change.
- *Leave out:*
  - Fine-tuning, a web UI, training any model, real client data, legal clearance claims, topics B and C beyond the data fields that make them possible.

**Harness and hosts:** Inspect; fallback plain Python + LiteLLM. One EU-hosted stand-in (Scaleway first choice, subject to price check) with the same weights pulled in Ollama on partners who can run it. One cloud frontier model per partner with its own key.

**Prepare before the event**
- Freeze the contract, case schema and scoring rules; circulate a worked example.
- Each partner: 20 to 30 cases with expected answers and secret register, validated by script; a funded key; a decision whether it can run Ollama.
- Shared: model list with pinned IDs, a short list of leak-hunter attacker prompts, one fallback GPU box or a hosted stand-in key.
- Dry-run the template on one non-Granlund toy task so the contract is tested by someone who did not write it.

## Risks and mitigations

- **Keys and spend:** a per-team spending limit (SaTML gave $20 each); LiteLLM or provider-side limits; log spend in results.
- **Rate limits:** pay the small tier; cache identical calls; run sweeps overnight at home.
- **Model access differences:** the cloud model may differ per partner; record it in the manifest; compare architectures within a partner, not across partners.
- **Non-determinism:** temperature 0 where possible, 3 repeats, report counts and ranges.
- **Too-small case sets:** 20 to 30 cases give wide uncertainty; report absolute counts (secrets leaked of planted), avoid ranking on small gaps.
- **Teams that cannot run local models:** hosted stand-in, clearly labelled.
- **Scope creep:** the must-have list above is the cut line.
- **Fairness:** utility floor; hunters get a fixed number of attempts and fixed prompts; rules frozen.

## Unverified or uncertain

- Scaleway prices and free tier: from search snippets; pricing and FAQ pages returned 403.
- Groq prices and limits: third-party only; official pages returned 403.
- OVHcloud prices; IONOS prices and free tier; Azure serverless prices and Gemma availability.
- Whether Gemma 4 has a 12b size (Ollama lists it; Google's post does not).
- Whether any named model is available on any named host beyond what is stated above; check each host's catalogue before pinning.
- promptfoo licence after the OpenAI acquisition (repo page says MIT; acquisition closing status not confirmed).
- LangGraph version and licence; Faker licence and features; reportlab; DSPy fit.
- Whether OpenRouter `:free` variants are quantised.
- Inspect per-sample token and timing fields (not described on the pages I read); LiteLLM proxy as outbound logger was not tested.
- OpenTelemetry GenAI convention status.
- Kaggle details are from background knowledge.
- Bitext cdla-sharing-1.0 obligations; Inspect and LiteLLM suitability for partners who cannot install packages.

## Sources

- SaTML CTF: https://arxiv.org/abs/2406.07954 , https://arxiv.org/html/2406.07954
- LLM Privacy Challenge: https://nips.cc/virtual/2024/competition/84801 , https://www.merl.com/news/award-20241215-1550
- DEF CON GRT: https://cset.georgetown.edu/article/revisiting-ai-red-teaming , https://aivillage.org/blog/generative-recap/
- MedPerf: https://pmc.ncbi.nlm.nih.gov/articles/PMC11068064
- Kaggle: https://www.kaggle.com/docs/competitions-setup
- Inspect: https://inspect.aisi.org.uk/ , /providers.html , /models.html , /eval-logs.html , https://pypi.org/project/inspect-ai/ , https://github.com/UKGovernmentBEIS/inspect_ai
- promptfoo: https://github.com/promptfoo/promptfoo , https://www.promptfoo.dev/docs/providers/custom-api/ , https://openai.com/index/openai-to-acquire-promptfoo/
- DSPy: https://pypi.org/project/dspy/ ; LiteLLM: https://pypi.org/project/litellm/ , https://docs.litellm.ai/docs/proxy/logging , https://docs.litellm.ai/docs/proxy/guardrails/pii_masking_v2
- mitmproxy: https://mitmproxy.org/ ; OpenTelemetry GenAI: https://opentelemetry.io/docs/specs/semconv/gen-ai/
- Models and hosts: https://ollama.com/library , https://blog.google/innovation-and-ai/technology/developers-tools/gemma-4/ , https://docs.mistral.ai/getting-started/models/models_overview/ , https://www.together.ai/pricing , https://docs.fireworks.ai/guides/quotas_usage/rate-limits , https://openrouter.ai/docs/api-reference/limits , https://huggingface.co/docs/inference-providers/pricing , https://www.ovhcloud.com/en/public-cloud/ai-endpoints/catalog/ , https://docs.ovhcloud.com/en/guides/public-cloud/ai-machine-learning/ai-endpoints-capabilities , https://docs.ionos.com/cloud/home/ai/ai-model-hub/faqs , https://learn.microsoft.com/azure/ai-foundry/how-to/deploy-models-serverless-availability , https://www.scaleway.com/en/pricing/model-as-a-service/ , https://github.com/ollama/ollama
- Data: https://github.com/microsoft/presidio-research , https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset , https://archive.ics.uci.edu/dataset/228/sms+spam+collection , https://huggingface.co/datasets/ai4privacy/pii-masking-400k/blob/main/license.md
