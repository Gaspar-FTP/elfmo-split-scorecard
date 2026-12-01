# Privacy-preserving task splitting between local and cloud models

Research note, 1 December 2026. Covers work up to late 2026.

**Summary.** Redacting data before sending it to a cloud model is the baseline, and it is a weak one. In the best study we found, perfect removal of explicit personal data cut only 18% of what an LLM attacker could still infer. The more promising direction is to split the task itself. Three patterns work: (1) mask, then send; (2) small local models do the sensitive parts and the big model touches only non-sensitive parts; (3) the big model acts as a "blind orchestrator" that plans over placeholders, schemas and abstracted findings while a local model holds and works on the real data. Pattern 3 already has 2026 papers behind it (PlanTwin, PAAC, DAM-Guard, PrivScope, cloud-written programs with local interpreters), and they report utility close to full-access agents. Every pattern still leaks through the side channels: the plan, the replies over several rounds, the task intent itself, and even routing decisions. No published tool proposes the split automatically from sensitivity labels and then scores it. That is the gap our tool can fill. A low leak score is an engineering result, not a legal clearance. Under GDPR, pseudonymised data stays personal data for whoever holds the key.

---

## Number check on often-quoted claims

| Claim | Primary source says | Verdict |
|---|---|---|
| PAPILLON: "quality kept on 85.5% of queries, 7.5% leaking" | "Our best pipeline maintains high response quality for 85.5% of user queries while restricting privacy leakage to only 7.5%" ([NAACL 2025](https://aclanthology.org/2025.naacl-long.173)) | **Correct.** Add "best pipeline" and note that leakage = share of PII units reaching the cloud model, not inference risk. An independent re-run on a cleaned version of the benchmark got much lower PAPILLON quality (17–54% depending on local model) ([Ren & Teo, Table 1](https://aclanthology.org/2026.findings-emnlp.998.pdf)). |
| Ren & Teo: "perfect removal of names and numbers took away only 18% of what could still be inferred" | "even perfect PII removal eliminates only 18% of implicit leakage relative to direct delegation" (attribute-inference leakage fell from 52.1% to 42.8%) ([EMNLP Findings 2026](https://aclanthology.org/2026.findings-emnlp.998.pdf)) | **Roughly right, wording should change.** "Names and numbers" should read "all annotated personal data (PII)". Better wording: "even perfect PII removal cut inferable attributes by only 18%". |
| Minions: "cloud cost cut 5.7 times at 97.9% of the quality; built for cost, not privacy" | MinionS "reduces costs by 5.7× on average while recovering 97.9% of the performance of the remote model alone" ([ICML 2025](https://proceedings.mlr.press/v267/narayan25a.html)). Paper: "we do not address privacy concerns" ([arXiv](https://arxiv.org/html/2502.15964)) | **Correct.** The 97.9% is for Llama-8B local + GPT-4o remote. The simpler Minion protocol: 30.4× cheaper but only 87% of quality. |

---

## 1. Splitting architectures

### Pattern 1: Mask / pseudonymise, then send (baseline)
- **Tools.** [Microsoft Presidio](https://github.com/microsoft/presidio) (regex + NER), GLiNER-based PII models, LLM anonymisers, reversible placeholders (`<CLIENT_1>`), with the mapping kept locally.
- **Detector recall is the weak point.** On the multilingual REDACT benchmark, Presidio's recall on high-risk items was 0.07, against 0.74 for GPT-4.1 ([arXiv 2606.19881](https://arxiv.org/pdf/2606.19881)) (unverified: from search snippet only). A 32-benchmark study found GLiNER trailing a dedicated PII model (F1 0.577 vs 0.855 on AI4Privacy) ([arXiv 2608.02616](https://arxiv.org/pdf/2608.02616)) (unverified: snippet).
- **LLM anonymisers do better.** An adversarial loop, where an attacker LLM guesses attributes and the anonymiser rewrites until it can't, beat commercial anonymisers on both utility and privacy across 13 LLMs ([Staab et al., ICLR 2025](https://proceedings.iclr.cc/paper_files/paper/2025/hash/f478b2e8ad9ff0756bf5b79fb31c330f-Abstract-Conference.html)).
- **Generalising beats deleting.** GIST rewrites specifics into abstractions ("Tiergehege" becomes "animal enclosure"). It was better than PAPILLON on quality, explicit leakage and inferred leakage across six local models from 1B to 8B. With gemma-3-4b, leakage was 1.6% at 66.7% quality ([Ren & Teo 2026](https://aclanthology.org/2026.findings-emnlp.998.pdf)).
- **What leaves:** the masked text, which still carries its task, structure and indirect clues.

### Privacy-conscious delegation (pattern 1 with a learned rewriter)
- **PAPILLON.** The local model rewrites the query, the cloud answers, and the local model composes the final reply. Code: [GitHub](https://github.com/siyan-sylvia-li/PAPILLON). Numbers in the table above.
- **Privacy-R1 (ACL 2026).** An RL policy routes text chunks either locally or to the cloud, and learns which PII is task-critical and which can be replaced ([ACL](https://aclanthology.org/2026.acl-long.2130/)). Leakage was 9.5% vs 14.0% for PAPILLON on a medical set (unverified: from search summary).
- **Need to Know / DelegateCI-Bench.** Uses contextual integrity: forward a span only if the task needs it. 3,167 samples. Up to +10.1 utility over on-device baselines ([arXiv 2606.04067](https://arxiv.org/abs/2606.04067)).

### Pattern 2: Many small models, big model only for non-sensitive parts
- **The gap is real.** Local-only Llama-8B scored 0.444 against GPT-4o's 0.724 on long-document finance, medical and science QA. Llama-3B scored 0.213 ([Minions, Table 1](https://arxiv.org/html/2502.15964)).
- **Decomposition closes most of it.** In MinionS the cloud model writes code that splits the job into small chunk-level questions, local models answer over the private chunks, and the cloud synthesises. That reached 0.709, or 97.9% of remote-only, at 18% of the cost ([Minions](https://arxiv.org/html/2502.15964)). However, the cloud sees the local models' extracted answers and citations. That is not privacy by design.
- **Small-only pipelines.** NVIDIA argues that most agent sub-tasks are "repetitive, scoped and non-conversational" and that models under 10B are enough for them ([Belcak et al. 2025](https://arxiv.org/abs/2506.02153)). This is a position paper, not a benchmark. We found **no** controlled study showing a small-model-only decomposition matching a frontier model on open-ended reasoning.
- **Automatic routing of sub-tasks.** P2Skill has a local model decompose the prompt, label each sub-task local or cloud, paraphrase any cloud-bound part that contains PII, and reassemble the answer. It sends fewer identifiers than competing methods, but fully local answering kept quality more often ([arXiv 2608.14094](https://arxiv.org/abs/2608.14094)). HybridFlow builds a sub-task dependency graph (DAG) for edge-cloud routing, but it is cost-driven ([arXiv 2512.22137](https://arxiv.org/html/2512.22137)).
- **What leaves:** only the sub-tasks labelled non-sensitive, plus the decomposition itself.

### Pattern 3: Big model as blind orchestrator, local model as hands
The cloud plans over abstractions and never sees raw data. The local model abstracts the data, answers narrow questions and executes the steps on the real data.
- **PlanTwin.** The cloud planner sees only a de-identified, schema-constrained "digital twin" of the environment. A local gatekeeper enforces **cumulative multi-turn disclosure budgets**. Over 60 tasks and 4 cloud planners: no sensitive items disclosed, utility loss under 2.2% ([arXiv 2603.18377](https://arxiv.org/abs/2603.18377)). Preprint, no code found.
- **PAAC.** The cloud reasons over *typed* placeholders (it can plan "balance_A minus balance_B" without seeing the numbers). The device flags sensitive spans and condenses each step's result into key findings. A deterministic registry, not an LLM, handles substitution and reversal. Results: 15–36% higher accuracy and 2–6× less leakage than device-cloud baselines ([arXiv 2605.08646](https://arxiv.org/abs/2605.08646), NeurIPS 2026 submission).
- **DAM-Guard.** A host swaps private tool outputs for opaque handles, and a constrained local agent computes over them on request. On τ²-bench, an auditor's confidence in true values rose 1.7 points under protection, against 37.0% to 94.8% with raw access ([NeurIPS 2026 workshop](https://neurips.cc/virtual/2026/170678)).
- **Cloud writes the program, local model interprets.** A cloud-written agent program calls a local small model for narrow questions about the data. On AppWorld this gained up to 14.9 points over code-only and recovered "much of the gap" to a cloud ReAct agent ([NeurIPS 2026 workshop](https://neurips.cc/virtual/2026/171311)).
- **PrivScope.** An on-device payload governor sends the least specific form that still serves the task. Profile leakage fell from 17.7% to 0.0% and attacker re-identification from 64.3% to 23.1%, with task success near baseline. Tested on 100 medical-booking workflows ([arXiv 2605.16630](https://arxiv.org/abs/2605.16630)).
- **CaMeL (security cousin).** A privileged LLM sees only the trusted query and writes the plan. A quarantined LLM reads untrusted data but has no tools. 77% of AgentDojo tasks solved with provable security, against 84% undefended ([arXiv 2503.18813](https://arxiv.org/abs/2503.18813), [code](https://github.com/google-research/camel-prompt-injection)). It was built against prompt injection, but the same structure fits privacy.
- **What leaves:** the task statement, schemas and types, placeholders, the plan, and every local reply over all rounds.

### Other patterns
- **Text differential privacy (DP-Prompt and successors).** An LLM paraphrases with noise ([Utpala et al. 2023](https://arxiv.org/abs/2310.16111)). Noise "almost undoubtedly leads to considerable utility loss" ([Meisenbacher et al. 2025](https://arxiv.org/abs/2501.19022)). The same nominal ε can mean very different real privacy ([arXiv 2603.22968](https://arxiv.org/pdf/2603.22968)). PRISM applies DP only to risky entities and sends to the cloud only for a "sketch" that the local model then refines (AAAI 2026, [arXiv 2511.22788](https://arxiv.org/abs/2511.22788)). Not practical for engineering values, where exact numbers matter.
- **Task-intent hiding.** Even with values removed, the cloud guessed the task intent at 93–99% Hit@1. PriCon reformulates the task mathematically to bring this near 0% ([arXiv 2609.32642](https://arxiv.org/abs/2609.32642)). Research stage.
- **Contextual integrity agents.** AirGapAgent uses a minimiser LLM that passes on only the data the task needs. It held 97% protection under attack, where the baseline fell from 94% to 45% ([arXiv 2405.05175](https://arxiv.org/abs/2405.05175), CCS 2024).
- **Synthetic stand-in documents.** We found no evaluated work on sending a synthetic twin *document* to a cloud model. PlanTwin's environment twin is the closest.
- **Confidential computing (TEE).** Secure Minions runs the cloud model inside an H100 confidential-computing enclave, so the operator can't read prompts. Overhead is under 1% for models over 10B. The authors call it "an academic demo rather than hardened infrastructure", and it requires trusting NVIDIA/AMD hardware and, in the demo, Azure ([Hazy Research](https://hazyresearch.stanford.edu/blog/2025-05-12-security)). It cannot run closed frontier models from vendors that don't offer TEE hosting.
- **Split inference / sending embeddings.** Not safe. Embeddings can be inverted to recover 92% of 32-token inputs exactly ([Morris et al., EMNLP 2023](https://arxiv.org/abs/2310.06816)).

### Comparison table

| Pattern | What leaves the perimeter | Quality kept | What still leaks | Cost / latency | Maturity, code |
|---|---|---|---|---|---|
| 1. Mask then send (Presidio/GLiNER) | Full task + masked text | High if masks don't remove needed info | Indirect clues: inferred attributes cut only 18% even with perfect PII removal ([Ren & Teo](https://aclanthology.org/2026.findings-emnlp.998.pdf)); detector misses | Cheapest; ms per page | Production tools, open source |
| 1b. Learned rewriting (PAPILLON, GIST, Privacy-R1) | Rewritten / generalised query | 85.5% "high quality" ([PAPILLON](https://aclanthology.org/2025.naacl-long.173)); GIST 23–67% on harder re-scored set | 1.6–22% PII; 22–32% inferred attributes (GIST) | One extra local LLM pass | Research code (PAPILLON) |
| 2. Small models do sensitive parts (MinionS-style, P2Skill) | Decomposition + non-sensitive sub-tasks; in MinionS also local findings | 97.9% of remote-only in MinionS ([Minions](https://arxiv.org/html/2502.15964)); small-only: 0.444 vs 0.724 | Local findings and citations sent up; decomposition can drop instructions | 5.7× cheaper (MinionS); more local compute | Minions open source; P2Skill preprint |
| 3. Blind orchestrator (PlanTwin, PAAC, DAM-Guard, PrivScope) | Task, schema/types, placeholders, plan, abstracted findings over N rounds | <2.2% loss (PlanTwin); near baseline (PrivScope, DAM-Guard) | Task intent (93–99% guessable without intent hiding); counts, structure, cumulative replies | More rounds, more latency; local executor needed | 2026 preprints/workshops; little code |
| DP rewriting | Noised paraphrase | Clearly lower; readability suffers | Bounded in theory; ε hard to interpret | Moderate | Research code |
| TEE / confidential GPU | Everything, encrypted to an attested enclave | 100% (same model) | Trust in hardware vendor and host; not "local" | <1% (>10B models) | Prototype; vendor TEE offerings vary |

---

## 2. How leakage is measured

- **PII span recall / share of PII units sent.** Used by PAPILLON and Privacy-R1. Easy to compute and *weak*: it misses inference. TAB's authors warn that de-identification metrics "may overestimate the actual level of privacy protection" ([Pilán et al. 2022](https://arxiv.org/abs/2202.00443)).
- **Attribute inference by an LLM attacker.** LLMs infer location, income and similar attributes from text at up to 85% top-1 and 95% top-3 accuracy, at 100× lower cost than humans. The same paper finds that anonymisation and alignment are "currently ineffective" against this ([Staab et al., ICLR 2024](https://arxiv.org/abs/2310.07298)). AIL (Ren & Teo) is a label-free version: it compares the attributes an attacker infers before and after sanitising, and agreed with human annotators 92% of the time.
- **Re-identification with background knowledge.** Reasoning models and aggregating over several attack orders make re-identification stronger. Results depend heavily on what the attacker already knows ([Charpentier & Lison 2025](https://arxiv.org/abs/2510.09184)).
- **Contextual integrity benchmarks.** ConfAIde: GPT-4 passed information to the wrong people 39% of the time and ChatGPT 57% ([ICLR 2024](https://arxiv.org/abs/2310.17884)). PrivacyLens: GPT-4 leaked in 25.68% of agent actions and Llama-3-70B in 38.69% ([NeurIPS 2024](https://arxiv.org/abs/2409.00138)). CI-Work (enterprise, ACL 2026): violation rates of 15.8–50.9%, and more utility tended to mean more violations ([arXiv 2604.21308](https://arxiv.org/abs/2604.21308)). Also CI-Bench ([arXiv 2409.13903](https://arxiv.org/abs/2409.13903)), AgentDAM for web agents ([NeurIPS 2025](https://arxiv.org/abs/2503.09780), [code](https://github.com/facebookresearch/ai-agent-privacy)), and PUPA (in PAPILLON).
- **Internal channels.** AgentLeak: 68.8% leakage in inter-agent messages against 27.2% in final outputs. Output-only audits missed 41.7% of violations ([arXiv 2602.11510](https://arxiv.org/abs/2602.11510)). **Measure every cloud-bound message, not only the final answer.**
- **Multi-round leakage (pattern 3).** Few papers measure it. "Ask Without Telling" defines privacy over the complete cloud-visible transcript. PlanTwin enforces cumulative disclosure budgets. DAM-Guard uses an auditor probe. We found **no** study measuring leakage across Minions-protocol rounds.
- **Metadata.** Routing decisions alone revealed sensitive topics: a domain router identified frequent medical askers at AUC 0.92 ([arXiv 2610.09981](https://arxiv.org/abs/2610.09981)). The choice of *which* sub-task goes to the cloud is itself a signal.
- **A defensible leak score needs:** (a) the full cloud transcript over all rounds, including tool arguments and logs; (b) a named attacker model at least as strong as the cloud model; (c) stated background knowledge, at levels from none, to public registers, to a candidate list; (d) both explicit hits (canaries) and inference (attribute or re-identification accuracy against chance); (e) a baseline (direct delegation) and a relative reduction; (f) task-intent inference as a separate number.

## 3. Beyond chat: documents, drawings, tools

- **Document images.** LeakageBench (500 document images, 11,954 GDPR-aligned annotations): GPT-5.5's localisation F1 rose from 0.090 to 0.249 with a code tool, yet **0.968 of pages still had critical leakage** ([arXiv 2609.02207](https://arxiv.org/abs/2609.02207)). Page-level "any miss" is the right metric for drawings.
- **PDF text layer.** Black boxes drawn over text often leave it underneath. Even after removal, glyph positions let attackers recover redacted text. 11 tools were tested, and two did not remove the text at all ([Bland et al., PoPETs 2023](https://petsymposium.org/popets/2023/popets-2023-0069.php)). Masking must rewrite the PDF, rasterise it, or rebuild it. Metadata, OCR layers, layer names and xrefs need the same treatment.
- **Title blocks.** Title block detection on building drawings exists: a CNN plus GPT-4o, with a public annotated dataset ([Lombardi et al. 2025](https://arxiv.org/abs/2504.08645)). A 2026 benchmark for AEC drawing layout detection exists ([arXiv 2607.18997](https://arxiv.org/pdf/2607.18997)) (unverified: not opened). We found **no work on anonymising construction drawings**. Indirect hints such as a named building authority, a grid reference, plot numbers or a north arrow plus street layout are not covered by any PII detector.
- **Tool and MCP outputs.** The practical guidance is a post-tool hook that scrubs results before they enter the model context ([TrueFoundry](https://www.truefoundry.com/blog/pii-redaction-llm-gateway-vs-application)). This is vendor material; we found no peer-reviewed evaluation. Traces and OpenTelemetry spans leak too.
- **Prompt injection is a leak path.** EchoLeak (CVE-2025-32711, CVSS 9.3) was a zero-click exfiltration from Microsoft 365 Copilot via text in an ordinary document ([arXiv 2509.10540](https://arxiv.org/html/2509.10540v1)). If the local model reads attacker text (scam messages under review, supplier PDFs), it can be told to forward secrets. CaMeL and FIDES-style isolation are the design answer.

## 4. Automatic decomposition and policy

- **Information-flow control for agents.** FIDES tracks confidentiality and integrity labels on every message and tool result, enforces policy deterministically, and has primitives to hide and reveal values from the LLM ([arXiv 2505.23643](https://arxiv.org/abs/2505.23643), [code](https://github.com/microsoft/fides); listed as a NeurIPS 2026 poster). CaMeL attaches capabilities to values and enforces policy in an interpreter. These are the closest match to "sensitivity labels in, allowed flows out".
- **Policy generation per task.** Progent has an LLM write tool-call policies per query. It cut attack success from 39.9% to 1.0% on AgentDojo ([arXiv 2504.11703](https://arxiv.org/abs/2504.11703)). Conseca generates human-auditable just-in-time policies ([arXiv 2501.17070](https://arxiv.org/abs/2501.17070)).
- **Learned splitters.** Privacy-R1 (RL routing of chunks), P2Skill (local decomposition plus routing skills), PAAC (local flagging plus typed placeholders) and PRISM (sensitivity-gated routing).
- **Gap.** None of these takes a task, labelled data and constraints, *enumerates alternative splits*, and scores them on quality, leakage and cost side by side. Each fixes one split and evaluates it. Known limits: explicit-flow IFC ignores implicit flows, and a decomposition step can silently drop instructions (a P2Skill failure case).

## 5. Failure modes and honest limits

- **The secret is the payload.** If the task is "judge this scam message" or "check this design value", masking the secret removes the task. The options are to keep that step local, use a TEE, or generalise (a value band instead of the value).
- **Residual inference is the norm.** Inferred-attribute leakage stays at 22–43% even in the best text methods ([Ren & Teo](https://aclanthology.org/2026.findings-emnlp.998.pdf)). Drawings add visual clues that no tool handles.
- **Intent leaks.** A blind orchestrator still learns what is being done (93–99% intent Hit@1 when only values are removed). Over many rounds it accumulates findings.
- **More capable systems can leak more.** CI-Work found utility and violations rising together.
- **Legal.** GDPR Recital 26: pseudonymised data is personal data. In EDPS v SRB (C-413/23 P, 4 Sept 2025), the Court of Justice held that pseudonymised data stays personal data for the controller holding the key. It *may* fall outside personal data for a recipient who cannot reasonably re-identify. This is assessed case by case ([EUR-Lex case page](https://eur-lex.europa.eu/case/EN/C_413_23_P)) (unverified: paragraph-level reading taken from commentary). The EDPB's draft Guidelines 02/2026 on anonymisation (adopted July 2026, consultation closed 30 Oct 2026) say identifiability "will depend on the relevant entity's perspective" ([EDPB](https://www.edpb.europa.eu/news/edpb-sheds-light-on-anonymisation-and-web-scraping-for-generative-ai-and-adopts-final-version_en)). The pseudonymisation Guidelines 01/2025 were not final when we checked ([EDPB](https://www.edpb.europa.eu/our-work-tools/documents/public-consultations/2025/guidelines-012025-pseudonymisation_en)). The EDPB holds that the anonymity of AI models must be judged case by case ([Opinion 28/2024](https://edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf)). Trade secrets (supplier prices, client names) are not covered by GDPR at all. They need contract and NDA analysis.

---

## What already exists vs what is missing

**Exists**
- PII detectors (Presidio, GLiNER variants, LLM anonymisers); reversible placeholder libraries; gateway hooks for MCP.
- Research pipelines for each pattern: PAPILLON/GIST (rewrite), MinionS (decompose, open source), PlanTwin/PAAC/DAM-Guard/PrivScope (blind orchestrator), CaMeL/FIDES (label-enforced flows, open source).
- Benchmarks: PUPA, TAB, PrivacyLens, ConfAIde, CI-Bench, CI-Work, AgentDAM, AgentLeak, DelegateCI-Bench, LeakageBench (document images).
- Attack methods: LLM attribute inference, AIL, re-identification with background knowledge, auditor probes.

**Missing**
- A tool that *proposes several splits* from labels and constraints and scores them on one sheet.
- Leakage measured over multi-round local-to-cloud transcripts in a standard way.
- Anonymisation of engineering drawings (title block, notes, indirect location clues, text layer plus image).
- Evaluations of tool/MCP-result filtering.
- Evidence that small-model-only decomposition matches frontier models on open-ended work.

---

## What this means for our tool

**Candidate patterns the tool should offer (score all of them for every task):**
1. **Mask then send (baseline).** Local detector plus reversible placeholders. For PDFs: rebuild the text layer and redact the image at once, then generalise indirect hints ("a municipal building authority"). Fits customer-service chats and ERP documents.
2. **Local-only / small-model decomposition.** The local model does the sensitive sub-tasks, and the cloud gets only the clean sub-tasks, or nothing. Always include "all local" as a reference point so quality loss is visible. Fits scam detection (the secret is the evidence) and design-value checks.
3. **Blind orchestrator.** The cloud sees the task, schema, typed placeholders and abstracted findings, and returns a plan. The local model executes on the real data and answers narrow questions. Enforce a cumulative disclosure budget with a deterministic gate. Fits tool (MCP) records and Granlund drawing review ("check the title block is complete" needs field types, not values).
4. **(Optional) TEE-hosted model.** Same quality as the cloud model, but a trust argument rather than data minimisation. Score it on sovereignty, not leakage.

**Leak scoring in two days (synthetic only):**
- Build 10–20 synthetic cases per partner type with **planted canaries**: fake client and project names, an address, a unique number, plus *indirect* clues (a named building authority, a local street-name pattern, a supplier price).
- Log **every** cloud-bound byte per round: prompts, tool arguments, plan feedback, routing decisions.
- Score: (a) canary hit rate (exact + fuzzy); (b) an attacker LLM given the whole transcript answers "which city / which client / which project?", scored against chance, at two background-knowledge levels (none, and a candidate list); (c) the share of the direct-delegation baseline that remains (AIL-style); (d) whether the attacker can state the task intent.
- Report a range across two attacker models, never one "privacy %".

**Claims to avoid**
- "Anonymised" or "GDPR-compliant": say "reduced measured leakage on synthetic data under attacker X".
- "Zero leakage": canary zero ≠ inference zero.
- Quoting PAPILLON 85.5% as general quality: it is one benchmark's best pipeline, and an independent re-run scored much lower.
- "Minions is a privacy method": its authors say it is not.

---

## Unverified or uncertain
- REDACT (Presidio 0.07 recall) and the OpenAI Privacy Filter study numbers: from search snippets, papers not opened.
- Privacy-R1 9.5% vs 14.0% leakage: from a search summary, not the paper.
- PAPILLON's exact model pair (we believe Llama-3.1-8B local + GPT-4o-mini remote): not confirmed on the abstract page.
- The C-413/23 P holding is read through law-firm commentary; the judgment text was not opened.
- Whether EDPB pseudonymisation guidelines 01/2025 have been finalised: not found.
- FIDES venue (NeurIPS 2026 poster): from a search listing only.
- PlanTwin, PAAC, P2Skill, PrivScope, Ask Without Telling, LeakageBench: 2026 preprints or workshop papers, abstracts only, not peer reviewed or reproduced.
- The AEC drawing layout benchmark (arXiv 2607.18997): not opened.
- No evaluated work found on synthetic stand-in documents, construction-drawing anonymisation, or multi-round Minions leakage.

## Sources
- PAPILLON: https://aclanthology.org/2025.naacl-long.173 · https://arxiv.org/abs/2410.17127 · https://github.com/siyan-sylvia-li/PAPILLON
- Ren & Teo, GIST/AIL: https://aclanthology.org/2026.findings-emnlp.998.pdf
- Minions: https://proceedings.mlr.press/v267/narayan25a.html · https://arxiv.org/html/2502.15964 · https://github.com/HazyResearch/minions
- Secure Minions: https://hazyresearch.stanford.edu/blog/2025-05-12-security
- Privacy-R1: https://aclanthology.org/2026.acl-long.2130/
- Need to Know: https://arxiv.org/abs/2606.04067
- P2Skill: https://arxiv.org/abs/2608.14094
- HybridFlow: https://arxiv.org/html/2512.22137
- SLMs for agentic AI: https://arxiv.org/abs/2506.02153
- PlanTwin: https://arxiv.org/abs/2603.18377
- PAAC: https://arxiv.org/abs/2605.08646
- DAM-Guard: https://neurips.cc/virtual/2026/170678
- SLMs as interpreters: https://neurips.cc/virtual/2026/171311
- PrivScope: https://arxiv.org/abs/2605.16630
- Ask Without Telling: https://arxiv.org/abs/2609.32642
- PRISM: https://arxiv.org/abs/2511.22788
- CaMeL: https://arxiv.org/abs/2503.18813
- FIDES: https://arxiv.org/abs/2505.23643
- Progent: https://arxiv.org/abs/2504.11703 · Conseca: https://arxiv.org/abs/2501.17070
- AirGapAgent: https://arxiv.org/abs/2405.05175
- DP-Prompt: https://arxiv.org/abs/2310.16111 · Noise in DP rewriting: https://arxiv.org/abs/2501.19022 · Empirical ε calibration: https://arxiv.org/pdf/2603.22968
- Embedding inversion: https://arxiv.org/abs/2310.06816
- Beyond Memorization: https://arxiv.org/abs/2310.07298 · LMs as anonymisers: https://proceedings.iclr.cc/paper_files/paper/2025/hash/f478b2e8ad9ff0756bf5b79fb31c330f-Abstract-Conference.html
- Stronger re-identification: https://arxiv.org/abs/2510.09184
- TAB: https://arxiv.org/abs/2202.00443
- ConfAIde: https://arxiv.org/abs/2310.17884 · PrivacyLens: https://arxiv.org/abs/2409.00138 · CI-Bench: https://arxiv.org/abs/2409.13903 · CI-Work: https://arxiv.org/abs/2604.21308 · AgentDAM: https://arxiv.org/abs/2503.09780 · AgentLeak: https://arxiv.org/abs/2602.11510
- Routing metadata leakage: https://arxiv.org/abs/2610.09981
- REDACT: https://arxiv.org/pdf/2606.19881 · OpenAI Privacy Filter study: https://arxiv.org/pdf/2608.02616
- LeakageBench: https://arxiv.org/abs/2609.02207
- PDF redaction glyph leaks: https://petsymposium.org/popets/2023/popets-2023-0069.php
- Title block detection: https://arxiv.org/abs/2504.08645 · AEC layout benchmark: https://arxiv.org/pdf/2607.18997
- MCP gateway PII hooks (vendor): https://www.truefoundry.com/blog/pii-redaction-llm-gateway-vs-application
- EchoLeak: https://arxiv.org/html/2509.10540v1
- C-413/23 P: https://eur-lex.europa.eu/case/EN/C_413_23_P
- EDPB anonymisation guidelines 02/2026: https://www.edpb.europa.eu/news/edpb-sheds-light-on-anonymisation-and-web-scraping-for-generative-ai-and-adopts-final-version_en
- EDPB pseudonymisation guidelines 01/2025: https://www.edpb.europa.eu/our-work-tools/documents/public-consultations/2025/guidelines-012025-pseudonymisation_en
- EDPB Opinion 28/2024: https://edpb.europa.eu/system/files/2024-12/edpb_opinion_202428_ai-models_en.pdf
