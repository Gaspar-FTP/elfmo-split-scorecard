# Provider switching, sovereignty and AI governance

Research note for the ELFMo hackathon concept. Date: 1 December 2026. Not legal advice.

**Summary.** The EU rules that matter to us are now fixed. The AI Omnibus (Reg. (EU) 2026/1744) is in force. It moved high-risk obligations to 2 Dec 2027 for Annex III systems and 2 Aug 2028 for Annex I systems. GPAI duties have applied since Aug 2025, and Art. 50 transparency since Aug 2026. For a Granlund-style multi-model pipeline the practical duties are modest: we are a GPAI deployer, and probably the provider of a non-high-risk AI system. The bigger levers are GDPR processor chains, where each hop actually runs, and whether we can leave a vendor.

Vendor "EU residency" offers limit where processing happens, but they do not remove US jurisdiction. Anthropic's own API still has no EU option. Azure is narrowing its zero-retention route for new models. Gateways make the API call portable, but not prompts, tool schemas, caching or behaviour. Recent studies show that most model migrations happen late and break things, even with an abstraction layer in place.

Most of the needed tools exist (LiteLLM, the OTel GenAI conventions, Langfuse/MLflow, CycloneDX ML-BOM, the Commission's SEAL scale). Nobody yet combines them into a per-architecture score. That gap is the hackathon opportunity. A three-part rubric is proposed at the end.

---

## 1. EU AI Act duties for a multi-model pipeline

**Dates as of Dec 2026**
- The AI Omnibus, Reg. (EU) 2026/1744, was published in the OJ on 24 Jul 2026 and has been in force since 27 Jul 2026 ([ELI](http://data.europa.eu/eli/reg/2026/1744/oj), [OJ text via BOE](https://www.boe.es/doue/2026/1744/L00001-00041.pdf), [White & Case](https://www.whitecase.com/insight-alert/eu-ai-omnibus-enters-force-amending-ai-act)).
- Prohibitions and AI literacy (Art. 4) have applied since 2 Feb 2025. The Omnibus softened Art. 4 to "take measures to support the promotion of" AI literacy.
- GPAI obligations have applied since 2 Aug 2025. Commission enforcement powers started 2 Aug 2026. Models already on the market before Aug 2025 have until 2 Aug 2027 ([Commission GPAI page](https://digital-strategy.ec.europa.eu/en/policies/guidelines-gpai-providers)).
- Art. 50 transparency has applied since 2 Aug 2026. The machine-readable marking duty (50(2)) has a grace period to 2 Dec 2026 for systems already on the market.
- High-risk obligations now start on **fixed dates**: Annex III on 2 Dec 2027, Annex I on 2 Aug 2028. The proposal's link to the availability of standards did not survive.
- The SME and small mid-cap relief (simplified technical documentation, capped fines) applies to smaller companies (check eligibility).

**Who is what**
- If we call GPT, Claude or Mistral through an API, we are a **deployer** of GPAI models. Building our own AI system on top and putting it into service under our name makes us its **provider** ([Art. 3](https://artificialintelligenceact.eu/article/3/)).
- We only become a *GPAI model* provider if we modify a model with more than about **one third of its original training compute**. That is far above any LoRA or prompt work ([GPAI guidelines overview](https://artificialintelligenceact.eu/gpai-guidelines-overview/), secondary).
- [Art. 25](https://artificialintelligenceact.eu/article/25/) makes a deployer the provider of a *high-risk* system in three cases: it puts its name on the system, it makes a substantial modification, or it changes the intended purpose into a high-risk one.
- Building-engineering consulting is not an Annex III area. Watch Annex III point 2 (safety components of heating, electricity or water supply infrastructure) if the tool ever drives building automation.

**Articles to design for, even when not high-risk**
- [Art. 12](https://artificialintelligenceact.eu/article/12/): high-risk systems must log events automatically over their lifetime.
- [Art. 19](https://artificialintelligenceact.eu/article/19/) and [Art. 26(6)](https://artificialintelligenceact.eu/article/26/): providers and deployers keep logs for **at least 6 months**.
- [Art. 14](https://artificialintelligenceact.eu/article/14/): human oversight means people can understand, monitor, override and stop the system, and are guarded against automation bias. Art. 26(2) requires competent, named overseers. This maps directly onto Granlund's mandatory human review.
- [Art. 50](https://artificialintelligenceact.eu/article/50/): tell users they are dealing with AI, and mark synthetic output.
  - The final Art. 50 guidelines are dated 20 Jul 2026 ([Commission](https://digital-strategy.ec.europa.eu/en/library/guidelines-transparency-obligations-providers-and-deployers-ai-systems)).
  - The Code of Practice on marking and labelling is dated 10 Jun 2026 ([Commission](https://digital-strategy.ec.europa.eu/en/news/commission-publishes-code-practice-marking-and-labelling-ai-generated-content)).
- [Art. 53](https://artificialintelligenceact.eu/article/53/) and Annex XII: GPAI providers must give downstream providers documentation. **Ask for it and store it per model version.**
- [Art. 11](https://artificialintelligenceact.eu/article/11/) / Annex IV (technical documentation) and [Art. 72](https://artificialintelligenceact.eu/article/72/) (post-market monitoring) apply only to high-risk systems. They are still good templates.

**GPAI Code of Practice** ([Commission](https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai))
- Published 10 Jul 2025, with chapters on transparency (including the Model Documentation Form), copyright, and safety and security.
- Signatories include OpenAI, Anthropic, Google, Microsoft, Amazon, Mistral, Aleph Alpha, Cohere and IBM. xAI signed the safety and security chapter only. Meta did not sign (unverified).
- A cheap check per hop: is the model's provider a signatory?

**What a model swap should trigger (practical)**
- Outside high-risk scope there is no legal re-validation duty. Under ISO/IEC 42001, treat a swap as a controlled change:
  - re-run the fixed case set
  - check item-level regressions, not only averages
  - update the AI-BOM and the DPA/sub-processor list
  - re-check where data is processed
  - record a human sign-off
- In high-risk scope, assess whether the swap is a "substantial modification" ([Art. 3(23)](https://artificialintelligenceact.eu/article/3/)).
- The final Art. 6 high-risk guidelines are still a draft (19 May 2026, [Commission](https://digital-strategy.ec.europa.eu/en/library/draft-commission-guidelines-classification-high-risk-ai-systems)).

## 2. GDPR and data transfer

**The chain**
- Granlund is the controller. Each model API is a processor, and each processor has its own sub-processors.
- A hosted gateway (OpenRouter, Cloudflare, Portkey cloud) adds **another processor hop**. A self-hosted LiteLLM does not.
- Each hop needs a DPA, a sub-processor list, and a transfer mechanism if data leaves the EEA.

**Transfers**
- The EU-US Data Privacy Framework still stands.
  - The General Court upheld it in *Latombe* (T-553/23, 3 Sep 2025). The appeal, C-703/25 P, is pending ([WilmerHale](https://www.wilmerhale.com/en/insights/blogs/wilmerhale-privacy-and-cybersecurity-law/20251201-european-court-of-justice-to-review-challenge-to-eu-us-data-privacy-framework)).
  - The risk has risen. PCLOB has had no quorum since Jan 2025, and *Trump v. Slaughter* (Jun 2026) lets the President remove FTC commissioners at will. The EDPB asked the Commission to assess the impact on 31 Jul 2026 ([Faegre Drinker](https://www.faegredrinker.com/zh/insights/publications/2026/9/trump-v-slaughter-implications-of-the-us-supreme-court-ruling-for-eu-us-data-transfers-and-the-data-privacy-framework)).
  - **Keep the 2021 SCCs as a fallback** and keep transfer impact assessments current.

**Pseudonymised vs anonymous**
- The EDPB pseudonymisation guidelines 01/2025 are still at v1 after consultation ([EDPB](https://www.edpb.europa.eu/our-work-tools/documents/public-consultations/2025/guidelines-012025-pseudonymisation_en)). Pseudonymised data stays personal data for us.
- The CJEU in *EDPS v SRB* (C-413/23 P, 4 Sep 2025) held that data may not be personal for a **recipient** who has no means reasonably likely to re-identify ([EUR-Lex](https://eur-lex.europa.eu/case/EN/C_413_23_P)).
  - This is relevant when a local model strips identifiers before the cloud hop. It does not remove our own duties.
- The draft anonymisation guidelines 02/2026 (consultation closed 30 Oct 2026) say AI lowers the cost of re-identification and that anonymisation is not a one-off ([EDPB](https://www.edpb.europa.eu/public-consultations/guidelines-022026-on-anonymisation)).
- EDPB Opinion 28/2024 says models are not anonymous by default, and that unlawful training can taint deployment ([EDPB](https://www.edpb.europa.eu/news/edpb-opinion-on-ai-models-gdpr-principles-support-responsible-ai_en)).
- The GDPR Digital Omnibus is still in negotiation. The Council rejected the proposed rewrite of the personal-data definition ([IAPP](https://iapp.org/news/a/eu-member-states-finalize-digital-omnibus-negotiating-stance)).

**What "EU residency" actually guarantees**

| Offer | Processing location | Notes |
|---|---|---|
| Azure Foundry **DataZone EU** | Any EU member state | Data at rest stays in the resource's geography. A **Global** deployment can process anywhere, and Batch is always Global. No training on customer data, no access for OpenAI. ([MS Learn](https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/openai/data-privacy)) |
| Azure zero-retention route (Modified Abuse Monitoring) | – | **Will not be offered for models released on or after 1 Nov 2026**, from a date still to be announced (changelog 17 Nov 2026, verified) |
| AWS Bedrock `eu.` profiles | Within EU regions | Prompts can leave the source region ([AWS](https://docs.aws.amazon.com/bedrock/latest/userguide/geographic-cross-region-inference.html)). The AWS European Sovereign Cloud (Brandenburg) has been GA since 15 Jan 2026, with Bedrock ([Amazon](https://press.aboutamazon.com/aws/2026/1/aws-launches-aws-european-sovereign-cloud-and-announces-expansion-across-europe)). Which models it offers: unverified |
| Google Vertex `eu` endpoint | EU member states only | The `global` endpoint gives no guarantee. Claude and most Gemini models are available ([Google](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/data-residency)) |
| OpenAI EU residency | In region | New API Projects only, with zero data retention ([OpenAI](https://openai.com/index/introducing-data-residency-in-europe/)) |
| Anthropic first-party API | `global` or `us` only | **No EU option.** Workspace storage is `us` only (verified, [docs](https://platform.claude.com/docs/en/manage-claude/data-residency)). For EU processing of Claude, use Vertex `eu` or Bedrock `eu.` |
| Mistral `api.eu.mistral.ai` | EU/EFTA | 1.1x price. The control plane is not regional. Agents, Batch and Files are not available on it ([Mistral](https://docs.mistral.ai/inference/regional-inference)) |
| Aleph Alpha | – | Merging with Cohere. Definitive agreement signed Sep 2026, not yet closed ([TNW](https://thenextweb.com/news/cohere-aleph-alpha-definitive-agreement-transatlantic-sovereign-ai), secondary) |

**CLOUD Act caveat**
- Under oath in the French Senate (Jun 2025), Microsoft France said it **cannot guarantee** that data will not be handed to US authorities ([Sénat](https://senat.fr/compte-rendu-commissions/20250609/ce_commande_publique.html)).
- Neither Microsoft's Sovereign Cloud ([blog](https://blogs.microsoft.com/blog/2025/06/16/announcing-comprehensive-sovereign-solutions-empowering-european-organizations/)) nor AWS ([CLOUD Act FAQ](https://aws.amazon.com/compliance/cloud-act/)) claims immunity.
- Residency settings change *where* data is processed, not *whose law* applies.

## 3. Sovereignty in practice

**Existing frameworks**
- The Commission **Cloud Sovereignty Framework** (Oct 2025) ([PDF](https://commission.europa.eu/document/download/2ad80a48-166f-4c77-a513-80c53ca2a128_en)) has eight objectives: strategic, legal/jurisdiction, data & AI, operational, supply chain, technology, security, environment (SOV-1 to SOV-8).
- It rates them on levels SEAL-0 to SEAL-4. The overall level is the **lowest** across objectives. SEAL-2 was the tender minimum. The framework admits SEAL-4 is not reachable today because of chips and hardware.
  - Weights are partly unverified: supply chain 20%, three others 15% ([secondary](https://dri.es/album/blog/eu-cloud-sovereignty-framework-weights)).
- EUCS is still not adopted, and the fate of its sovereignty requirements is unclear (unverified).
- SecNumCloud 3.2 qualified S3NS (Thales/Google) in Dec 2025. Bleu is not yet qualified (secondary).
- Gaia-X Level 3 requires EU headquarters and protection from non-EU access ([Gaia-X](https://docs.gaia-x.eu/policy-rules-committee/compliance-document/3.0.0/changelog/), secondary).
- No "AI sovereignty index" for models was found.
  - The nearest proxy is the Stanford FMTI. Its Dec 2025 edition had an average of 40, and Mistral scored 18 ([CRFM](https://crfm.stanford.edu/fmti/December-2025), secondary).

**EU and open-weight options**
- EU-hosted open-weight APIs:
  - **OVHcloud AI Endpoints**: Qwen, Llama 3.3 70B, Mistral Small, gpt-oss, Gemma ([catalog](https://catalog.endpoints.ai.ovh.net/rest/v1/models_v2))
  - **STACKIT**: Qwen, Llama 3.3 70B, gpt-oss, Gemma ([docs](https://docs.stackit.cloud/products/data-and-ai/ai-model-serving/basics/available-shared-models))
  - **Scaleway**, Paris (unverified list)
  - **IONOS** and **T-Systems** (unverified lists)
- Self-hosting with vLLM or Ollama gives full control.
- OpenEuroLLM is producing EU models, with final releases due Jan 2028 ([blog](https://openeurollm.eu/blog/first-year-progress-and-next-steps), secondary).

**A defensible per-architecture rating:** score each hop on checkable facts, then take the minimum over every hop that receives data at a given sensitivity label. See rubric (b).

## 4. Provider switching and portability

**What gateways give**

| Tool | Self-host | What it normalises |
|---|---|---|
| [LiteLLM](https://docs.litellm.ai/docs/simple_proxy) | Yes (MIT core) | OpenAI-style API, 100+ providers, fallbacks, spend limits, logging callbacks, OTel |
| [Portkey gateway](https://github.com/Portkey-AI/gateway) | Yes (MIT); control plane is SaaS | Fallbacks, caching, guardrails |
| [Kong AI Gateway](https://developer.konghq.com/ai-gateway/) | Yes | Universal API, PII sanitiser, GenAI OTel attributes |
| [Vercel AI SDK](https://ai-sdk.dev/providers/ai-sdk-providers) | Library (Apache-2.0) | Unified calls, tool calling and object generation. Its own table shows uneven support across providers |
| [OpenRouter](https://openrouter.ai/docs/features/zdr) | No, SaaS | Extra processor hop. Per-request ZDR and `data_collection: deny`. EU routing only on Business/Enterprise plans |
| [Azure model router](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/concepts/model-router) | No | Routes across 45 models. Context window is the smallest in the pool. Silently drops unsupported parameters |
| [Cloudflare AI Gateway](https://developers.cloudflare.com/ai-gateway/) | No | Logging, caching, fallback. Logs payloads by default |

**What gateways do not make portable**
- Prompts tuned to one model; tool-calling and structured-output support; context limits and tokenisers; prompt-caching semantics; safety filters; server-side state (Responses API threads, files).
- Reasoning and sampling parameters. Example: Anthropic's API version 2026-10-21 rejects `temperature` and `top_p` ([deprecations page](https://platform.claude.com/docs/en/about-claude/model-deprecations)).
- Several gateways **silently drop** unsupported parameters by default (LiteLLM `drop_params`, OpenRouter, Azure router), so a switch can "work" while it changes behaviour.

**Evidence that switching breaks things**
- Formatting alone can swing accuracy by up to 76 points, and the best format differs per model ([Sclar et al.](https://arxiv.org/abs/2310.11324)). The same model also drifts over time ([Chen et al.](https://arxiv.org/abs/2307.09009)).
- An aggregate gain of up to 7.3 pp hid up to 8.3% of items that regressed ([arXiv 2608.17719](https://arxiv.org/abs/2608.17719)). **Report item-level flips, not only means.**
- In 5,139 migrations, 82% landed *after* shutdown (abstraction layer or not), 94% of apps hard-coded model IDs, and only 8% switched provider ([arXiv 2609.31288](https://arxiv.org/abs/2609.31288)).
- A migration testbed plus prompt redesign recovered lost reliability in an enterprise case ([arXiv 2507.05573](https://arxiv.org/abs/2507.05573)); see also RETAIN ([arXiv 2409.03928](https://arxiv.org/abs/2409.03928)).

**Deprecation cadence** (input for exit-risk scoring): Azure GA models are deprecated at 12 months and retired at 18 ([MS Learn](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/concepts/model-retirements)); OpenAI gives at least 6 months' notice for GA models ([deprecations](https://developers.openai.com/api/docs/deprecations)); Anthropic at least 60 days, and preserves weights ([commitments](https://www.anthropic.com/research/deprecation-commitments)); Vertex keeps GA models at least 12 months ([versions](https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versions)). **Expect each cloud hop to change at least once a year.**

**How to test portability**
1. Freeze a case set built from Granlund's own reviewed records.
2. Run it on N candidate models per hop with identical prompts ("as-is" run).
3. Repeat with an adaptation time-box ("adapted" run).
4. Report the quality spread across models, the share of items that flip from pass to fail, and the adaptation hours needed to get within tolerance.

**EU Data Act**
- The cloud-switching chapter has applied since 12 Sep 2025. **All switching charges, including egress, are abolished from 12 Jan 2027** ([Commission](https://digital-strategy.ec.europa.eu/en/factpages/data-act-explained)).
- PaaS and SaaS are covered, so LLM APIs very likely count as data processing services. That is our inference: no Commission statement on LLM APIs was found.
- It helps with exporting stored data (files, threads, fine-tuning sets). It does nothing for prompt or behaviour portability.

## 5. Governance standards and audit records

- **ISO/IEC 42001:2023** (AI management system). Relevant Annex A controls: A.5 impact assessment, A.6.2.8 event logs, A.7 data, A.10 suppliers. Titles are from secondary sources ([NIST crosswalk](https://airc.nist.gov/docs/NIST_AI_RMF_to_ISO_IEC_42001_Crosswalk.pdf)).
- **ISO/IEC 42005:2025** covers impact assessment, and 42006:2025 covers certification bodies. **ISO/IEC 23894** gives risk guidance (iso.org not opened; unverified detail).
- **ISO/IEC 24970** (AI system logging) is under publication (unverified). On harmonised standards, EN 18286 (quality management) became the first harmonised standard under the AI Act in Oct 2026 ([JTC 21](https://jtc21.eu/)). The others are still in progress.
- **NIST** AI RMF 1.0 is under revision. The GenAI profile, NIST AI 600-1, dates from Jul 2024 ([NIST](https://www.nist.gov/itl/ai-risk-management-framework)).
- **AI-BOM:**
  - CycloneDX 1.7 ML-BOM, standardised as ECMA-424 ([CycloneDX](https://cyclonedx.org/capabilities/mlbom/))
  - SPDX 3.0.1 AI profile ([SPDX](https://spdx.github.io/spdx-spec/v3.0.1/model/AI/AI/))
- **OpenTelemetry GenAI conventions** have moved to their own repo ([GitHub](https://github.com/open-telemetry/semantic-conventions-genai)).
  - The status is still Development (not stable). v0.1.0 came out 21 Nov 2026 with breaking renames (release details unverified by me; the repo was opened).
  - Required attributes: `gen_ai.operation.name` and `gen_ai.provider.name`. Others in use: `gen_ai.request.model`, `gen_ai.response.model`, token usage, and agent and tool spans.
  - **`gen_ai.evaluation.result`** event: `gen_ai.evaluation.name`, `score.value`, `score.label` and `explanation`, parented to the evaluated span ([events doc](https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-events.md)). **A human reviewer's decision can be emitted as one of these events.**
  - Langfuse, MLflow, Datadog and Foundry all ingest these conventions.
- **Langfuse** (MIT core) and **MLflow** (Apache-2.0) are self-hostable and can serve as trace stores. **Neither is tamper-evident**: Langfuse audit logs are Enterprise-only ([docs](https://langfuse.com/docs/administration/audit-logs)). For evidence-grade logs, add hash-chaining or anchoring to a transparency log (Sigstore Rekor v2 GA, [blog](https://blog.sigstore.dev/rekor-v2-ga/)).
- **W3C PROV-O** ([W3C](https://www.w3.org/TR/prov-o/)) fits "who did what with which input": Entity (input or output), Activity (model call or review), Agent (model or expert). It is a good open export format for Granlund's "record of its own work".
- **C2PA** (spec up to 2.5) is for marking media. It matters only if we generate images or documents for publication.

**Minimal governance record per run** (supports 42001 A.6.2.8 and AI Act Art. 12/26(6)-style logging)
1. Run ID, timestamp, use case and intended purpose, operator.
2. Inputs: references, hashes, sensitivity labels.
3. Per hop:
   - provider, endpoint/region, deployment type
   - model ID requested and model ID returned
   - prompt template version (hash) and parameters
   - tools called
   - tokens, cost, latency
   - retention/ZDR mode
4. Evaluation results as `gen_ai.evaluation.result`.
5. **Human sign-off:**
   - reviewer, decision, edits (diff), rationale, time
   - what evidence was shown to the reviewer
6. Output hash, link to the architecture's AI-BOM, hash-chain pointer.
7. Kept for at least 6 months, exportable as OTLP/JSON or PROV.

## What already exists vs what is missing

**Exists:** gateways (LiteLLM and others), OTel GenAI conventions with an evaluation event, trace stores (Langfuse, MLflow), AI-BOM formats, the SEAL scale for clouds, vendor residency docs, migration regression research, and published human-in-the-loop review patterns.

**Missing**
- A per-*architecture* score that combines hop jurisdiction, open weights and exit cost. SEAL rates clouds, not pipelines.
- A measured "portability spread" (quality across N models plus adaptation effort) as a standard metric.
- A record schema that joins OTel traces, the human sign-off, and DPA/residency facts per hop.
- Tamper evidence in open-source trace stores.
- A machine-readable registry of model deprecation dates and residency facts per provider.

## What this means for our tool

- Ask the user for facts per hop, or ship a small fact table:
  - operator HQ jurisdiction
  - processing location commitment
  - weights open (licence)
  - self-hostable
  - ZDR/no-training terms
  - Code of Practice signatory
  - deprecation policy
- Compute the sovereignty level as the **minimum across hops that see data at or above a label**. Enforce a policy such as "Confidential needs level 2 or higher".
- Run the portability test cheaply, on a few cases per hop alternative, and show the spread and item flips.
- Emit every run as OTel GenAI spans plus `gen_ai.evaluation.result`, with the human decision included. Score the completeness of the record.

**Proposed rubric**

| Dim. | Item (checkable) | Points |
|---|---|---|
| **(a) Portability** | Model IDs and prompts in config/version control, not code | 1 |
| | All hops behind a self-hostable, OpenAI-compatible layer; strict-params mode on | 1 |
| | Each hop has at least one tested alternative from a different provider | 2 |
| | Quality spread on the fixed case set within tolerance (e.g. ≤5 pp), and item flips ≤5% | 2 |
| | No hard dependency on provider-only features (server-side threads, provider caching, closed fine-tunes) | 1 |
| | An open-weight fallback exists for every hop | 2 |
| | Adaptation effort to switch logged (hours) | 1 |
| | **Total /10** | |
| **(b) Sovereignty** (per hop, architecture = minimum over data-receiving hops) | L0: no location commitment (global routing) | 0 |
| | L1: EU processing commitment, non-EU operator (Azure DataZone EU, Bedrock `eu.`, Vertex `eu`) | 1 |
| | L2: EU-controlled operator with EU processing, or SecNumCloud / Gaia-X L3 host (Mistral EU endpoint, OVHcloud, STACKIT) | 2 |
| | L3: open weights on an EU-controlled cloud; host can be swapped without changing the model | 3 |
| | L4: open weights on our own infrastructure (local small model) | 4 |
| | Flags shown with the level: DPA in place; ZDR/no-training; transfer mechanism (DPF/SCC); Code of Practice signatory | flags |
| **(c) Governance-record completeness** | Run fields 1–7 above present, as a share of required fields | 0–100% |
| | Human sign-off captured, with evidence shown | must-have |
| | Evaluation results attached as OTel events | yes/no |
| | Retention ≥ 6 months; open export format | yes/no |
| | Tamper evidence (hash chain or anchoring) | yes/no |
| | AI-BOM and supplier docs (Annex XII / model card) per model version | yes/no |
| | Change trigger defined: model swap re-runs the case set and needs a sign-off | yes/no |

## Unverified or uncertain

- Whether Meta signed the GPAI Code of Practice; the exact GPAI compute-modification threshold wording (secondary source only).
- The final status of the Art. 6 and serious-incident guidelines.
- Whether the GDPR Digital Omnibus outcome will change pseudonymisation rules.
- The 2026 Data Act model-clauses Recommendation (CELEX 32026H2394): date and final status.
- Whether the Data Act explicitly covers LLM APIs (our inference).
- The 30-day abuse-monitoring retention figure for Azure. The date Modified Abuse Monitoring ends for new models has not been announced.
- Which Anthropic models are available in the AWS European Sovereign Cloud.
- SEAL weights for SOV-2, SOV-3, SOV-7 and SOV-8. EUCS sovereignty requirements.
- Model lists for Scaleway, IONOS and T-Systems. EU residency for Cloudflare and Portkey.
- The OTel GenAI v0.1.0 release date and its breaking changes (from a secondary read of the repo; only the repo itself was confirmed).
- ISO 42001 control titles and 23894 content (iso.org not opened). Status of ISO/IEC 24970 and of the remaining JTC 21 prENs.
- The figures from arXiv 2608.17719, 2609.31288 and 2604.27082 were taken from abstracts. These are recent preprints, not peer-reviewed.

## Sources

- AI Omnibus: http://data.europa.eu/eli/reg/2026/1744/oj ; https://www.boe.es/doue/2026/1744/L00001-00041.pdf ; https://www.whitecase.com/insight-alert/eu-ai-omnibus-enters-force-amending-ai-act
- AI Act articles: https://artificialintelligenceact.eu/article/3/ , /11/, /12/, /14/, /19/, /25/, /26/, /50/, /53/, /72/
- GPAI: https://digital-strategy.ec.europa.eu/en/policies/guidelines-gpai-providers ; https://digital-strategy.ec.europa.eu/en/policies/contents-code-gpai ; https://artificialintelligenceact.eu/gpai-guidelines-overview/
- Art. 50 / Art. 6: https://digital-strategy.ec.europa.eu/en/library/guidelines-transparency-obligations-providers-and-deployers-ai-systems ; https://digital-strategy.ec.europa.eu/en/news/commission-publishes-code-practice-marking-and-labelling-ai-generated-content ; https://digital-strategy.ec.europa.eu/en/library/draft-commission-guidelines-classification-high-risk-ai-systems
- Data Act: https://digital-strategy.ec.europa.eu/en/factpages/data-act-explained
- EDPB and CJEU: https://www.edpb.europa.eu/our-work-tools/documents/public-consultations/2025/guidelines-012025-pseudonymisation_en ; https://www.edpb.europa.eu/public-consultations/guidelines-022026-on-anonymisation ; https://www.edpb.europa.eu/news/edpb-opinion-on-ai-models-gdpr-principles-support-responsible-ai_en ; https://eur-lex.europa.eu/case/EN/C_413_23_P ; https://iapp.org/news/a/eu-member-states-finalize-digital-omnibus-negotiating-stance
- DPF: https://www.wilmerhale.com/en/insights/blogs/wilmerhale-privacy-and-cybersecurity-law/20251201-european-court-of-justice-to-review-challenge-to-eu-us-data-privacy-framework ; https://www.faegredrinker.com/zh/insights/publications/2026/9/trump-v-slaughter-implications-of-the-us-supreme-court-ruling-for-eu-us-data-transfers-and-the-data-privacy-framework
- Vendors:
  - Azure: https://learn.microsoft.com/en-us/azure/foundry/responsible-ai/openai/data-privacy ; https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/deployment-types ; https://learn.microsoft.com/en-us/azure/ai-foundry/openai/concepts/model-retirements ; https://learn.microsoft.com/en-us/azure/ai-foundry/openai/concepts/model-router
  - AWS: https://docs.aws.amazon.com/bedrock/latest/userguide/geographic-cross-region-inference.html ; https://press.aboutamazon.com/aws/2026/1/aws-launches-aws-european-sovereign-cloud-and-announces-expansion-across-europe
  - Google: https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/data-residency ; https://docs.cloud.google.com/vertex-ai/generative-ai/docs/learn/model-versions
  - OpenAI: https://openai.com/index/introducing-data-residency-in-europe/ ; https://developers.openai.com/api/docs/deprecations
  - Anthropic: https://platform.claude.com/docs/en/manage-claude/data-residency ; https://platform.claude.com/docs/en/about-claude/model-deprecations ; https://www.anthropic.com/research/deprecation-commitments
  - Mistral and Aleph Alpha: https://docs.mistral.ai/inference/regional-inference ; https://thenextweb.com/news/cohere-aleph-alpha-definitive-agreement-transatlantic-sovereign-ai
- CLOUD Act: https://senat.fr/compte-rendu-commissions/20250609/ce_commande_publique.html ; https://blogs.microsoft.com/blog/2025/06/16/announcing-comprehensive-sovereign-solutions-empowering-european-organizations/ ; https://aws.amazon.com/compliance/cloud-act/
- Sovereignty: https://commission.europa.eu/document/download/2ad80a48-166f-4c77-a513-80c53ca2a128_en ; https://dri.es/album/blog/eu-cloud-sovereignty-framework-weights ; https://docs.gaia-x.eu/policy-rules-committee/compliance-document/3.0.0/changelog/ ; https://crfm.stanford.edu/fmti/December-2025 ; https://catalog.endpoints.ai.ovh.net/rest/v1/models_v2 ; https://docs.stackit.cloud/products/data-and-ai/ai-model-serving/basics/available-shared-models ; https://openeurollm.eu/blog/first-year-progress-and-next-steps
- Gateways: https://docs.litellm.ai/docs/simple_proxy ; https://docs.litellm.ai/docs/completion/drop_params ; https://openrouter.ai/docs/features/zdr ; https://github.com/Portkey-AI/gateway ; https://developers.cloudflare.com/ai-gateway/ ; https://developer.konghq.com/ai-gateway/ ; https://ai-sdk.dev/providers/ai-sdk-providers
- Portability research: https://arxiv.org/abs/2310.11324 ; https://arxiv.org/abs/2307.09009 ; https://arxiv.org/abs/2410.12405 ; https://arxiv.org/abs/2411.10541 ; https://arxiv.org/abs/2409.03928 ; https://arxiv.org/abs/2505.13360 ; https://arxiv.org/abs/2507.05573 ; https://arxiv.org/abs/2608.17719 ; https://arxiv.org/abs/2609.31288
- Standards and records: https://airc.nist.gov/docs/NIST_AI_RMF_to_ISO_IEC_42001_Crosswalk.pdf ; https://www.nist.gov/itl/ai-risk-management-framework ; https://jtc21.eu/ ; https://cyclonedx.org/capabilities/mlbom/ ; https://spdx.github.io/spdx-spec/v3.0.1/model/AI/AI/ ; https://github.com/open-telemetry/semantic-conventions-genai ; https://github.com/open-telemetry/semantic-conventions-genai/blob/main/docs/gen-ai/gen-ai-events.md ; https://langfuse.com/docs/administration/audit-logs ; https://mlflow.org/docs/latest/genai/tracing/opentelemetry/ ; https://www.w3.org/TR/prov-o/ ; https://blog.sigstore.dev/rekor-v2-ga/
