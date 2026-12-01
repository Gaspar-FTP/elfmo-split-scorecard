# Federated vs Server: terms, evidence and a fair scoresheet

Research note, 1 December 2026.

**Summary.** A common sketch shows two families. In **Federated**, each host keeps its data and runs its own local model, and one cloud model coordinates without seeing personal data. In **Server**, data goes to the cloud model and is protected there. The literature has no settled name for the federated side when no training happens. "Federated learning" means shared training and will confuse partners. The closest terms in use are *federated in-context learning*, *federated RAG*, *federated inference* and *device-cloud collaboration*. Multi-host work at inference time exists, but it is thin: a few protocols with small benchmarks, and leakage work showing that aggregated messages still leak. On the server side, confidential-GPU inference is real and cheap in overhead (a few percent). In late 2026, though, you can buy it with a verifiable guarantee only for **open-weight** models (Privatemode in the EU, Tinfoil, Phala, NEAR AI) or for Gemini on Google's on-prem Distributed Cloud. OpenAI's "Private Inference" is in preview. Anthropic has research and the Opaque acquisition but no product. A leak percentage cannot compare the two families fairly. Score both on **who can read the data in clear, where, and whether that is proven by attestation or only promised by contract.**

---

## 1. Terms, so we do not confuse partners

- **Federated learning (FL).** Hosts train a shared model, and only weights or gradients leave. This is training, not our case. Leakage through updates is well studied, for example PromptMIA: a malicious server injects crafted soft prompts and infers whether a record was in a client's data. Existing defences were "often ineffective" ([arXiv 2601.06641](https://arxiv.org/abs/2601.06641)).
- **Split learning / split inference.** One model is cut at a layer and hidden activations cross the network. The activations can be inverted back to text. One 2026 system reports attack token recovery falling from about 59% with 2 local layers to about 35% with 8 ([arXiv 2602.16760](https://arxiv.org/html/2602.16760v1), unverified: snippet only). This is not our case either.
- **Our task-splitting patterns** (note 01): whole sub-tasks go to different models, and what crosses is text such as placeholders, plans and findings.
- **The inference-time multi-host case (the sketch's "Federated")** goes by several names:
  - *Federated in-context learning.* Fed-ICL (ICML 2025): the server sends its questions with current answers. Each client answers them using its own local examples and returns only the answers. The server aggregates by vote or fusion and repeats. "Clients never transmit their local data." ([arXiv 2506.07440](https://arxiv.org/html/2506.07440))
  - *Federated inference.* FedRefine, a 6-page AAAI 2026 workshop position paper. It shares KV caches between on-device models ([arXiv 2603.28772](https://arxiv.org/abs/2603.28772)).
  - *Federated RAG.* Retrieval stays in each silo and generation is central. A 2025 mapping study covers 2020–2025 work ([arXiv 2505.18906](https://arxiv.org/abs/2505.18906)).
  - *Collaborative intelligence / device-cloud collaboration.* An IEEE Communications Magazine survey names "vertical device-cloud" and "horizontal multi-agent" collaboration, combinable into "a cloud LLM coordinating a fleet of on-device agents" ([arXiv 2605.08626](https://arxiv.org/abs/2605.08626)).
- **"Federated agents"** did not turn up as an established term.
- **Recommendation.** Say **"federated inference (no training)"** and give a one-line definition. Never say "federated learning" for our case.

## 2. Multi-host coordination without data sharing

**What the server does in published work**
- **Aggregates answers.** Fed-ICL refines answers across rounds. It beats single-round and debate baselines, with a smaller gain on GPT-4o-mini than on Llama. Quality drops as clients grow more heterogeneous. Only 3 clients were tested, on TruthfulQA and MMLU ([Fed-ICL](https://arxiv.org/html/2506.07440)).
- **Routes and relays.** In a clinic–insurer–specialist prototype, only short natural-language summaries and an HMAC pseudonym cross organisations. The authors call it feasibility only, with no evaluation ([arXiv 2511.16292](https://arxiv.org/abs/2511.16292)).
- **Matches peers.** In KNEXA-FL, a central matchmaker pairs agents that then exchange knowledge peer-to-peer through a guardrail ([arXiv 2601.17133](https://www.arxiv.org/pdf/2601.17133), unverified: snippet).
- **Two-party versions are more mature.** These are Minions, PlanTwin and PAAC (see note 01). I found **no published multi-host Minions-style protocol** in which one cloud model plans for several hosts at once.

**What leaks through aggregated messages**
- **Composition.** Harmless answers from several agents can combine into a disclosure. Chain-of-thought alone blocked about 39% of sensitive queries. A theory-of-mind defence blocked up to 97% but hurt benign tasks ([arXiv 2509.14284](https://arxiv.org/abs/2509.14284)).
- **Topology.** Denser, more centralised topologies leak more PII, and inter-agent messages leak more than final outputs. These are the AgentLeak and MAMA results as cited in [arXiv 2610.16039](https://arxiv.org/pdf/2610.16039) (unverified: secondary citation). A coordinator is exactly the centralised node.
- **Malicious server.** In prompt tuning, a server that injects crafted inputs can run membership inference ([PromptMIA](https://arxiv.org/abs/2601.06641)). The same move applies to a coordinator that asks crafted questions.
- **Server–host collusion.** I found no LLM paper that measures it directly. Treat it as an open threat.

**What a cross-partner demo could show.** Each partner runs a local model on its own data in its own environment. Only answers, findings or scores travel to a shared coordinator. This matches MedPerf-style federated evaluation (note 05) and Fed-ICL's message pattern, so no new infrastructure is needed beyond a message format.

## 3. The "server" family in late 2026

**(a) Contracts and settings.** Covered in note 04: ZDR, no-training terms, EU residency. New since then is OpenAI's "Private Intelligence" (DevDay, 29 Sep 2026). It has ZDR with Private Safety Processing, which uses automated safety review on a "hardware-attested safety runtime" so that no staff see the content. Its rollout to API customers is phased ([OpenAI](https://openai.com/index/offering-zero-data-retention-for-frontier-models/), [VentureBeat](https://venturebeat.com/ai/openais-new-private-intelligence-targets-a-growing-enterprise-concern-who-can-see-your-ai-data/)).

**(b) Confidential computing for LLM inference**
- **Hardware.** NVIDIA H100/H200/Blackwell confidential computing, anchored in a CPU confidential VM (AMD SEV-SNP or Intel TDX).
- **Overhead.** H100 throughput overhead is 4–8%, shrinking with batch size ([ETH, arXiv 2509.18886](https://arxiv.org/abs/2509.18886)). It is under 1% for models of 10B or more, 4.6% at 8B and 28.5% at 3B, plus 2–6 s of attestation per chat ([Hazy Research](https://hazyresearch.stanford.edu/blog/2025-05-12-security)). NVIDIA's own Blackwell figure is ">96% of CC-off throughput" on one DeepSeek-R1 setup ([NVIDIA blog](https://developer.nvidia.com/blog/enabling-private-high-performance-production-ai-inference-with-nvidia-confidential-computing/), unverified: snippet only).
- **Remaining trust.** You still trust the chip vendors, the cloud's VM stack and physical security. TEE.fail (Oct 2025) used an interposer costing under $1,000 on the DDR5 memory bus. It extracted TDX and SEV-SNP attestation keys and forged attestations. Because NVIDIA reports are not bound to a specific VM, GPU attestations can be "borrowed". Intel and AMD call physical attacks out of scope, and the page lists "no mitigations from the Nvidia CC side" ([tee.fail](https://tee.fail/)).

Status by offer:

- **Azure.** Confidential H100 VMs are GA. Confidential inferencing covers only **Whisper, in private preview**. No GPT chat models are listed ([Microsoft Learn, updated Nov 2026](https://learn.microsoft.com/azure/confidential-computing/overview-azure-products)).
- **Google Cloud (June 2026).** Confidential Space on H100 is GA. Confidential G4 (RTX PRO 6000 Blackwell) is in preview in all G4 regions. There is an open-source Prompt Encryption SDK. Google also announced Apple PCC running on Google Cloud. No Gemini in confidential mode on public Cloud is mentioned ([Google Cloud](https://cloud.google.com/blog/products/identity-security/verifiable-trust-in-the-ai-era-whats-new-in-confidential-computing)).
- **Gemini on Google Distributed Cloud.** This runs on-prem. The air-gapped version is **GA** (Aug 2025) with confidential CPU and GPU, Gemini 2.5 Flash/Pro and Gemma ([Google](https://cloud.google.com/blog/topics/hybrid-cloud/gemini-is-now-available-anywhere)). It is the only frontier closed model we found under confidential computing, and the customer runs it in its own data centre.
- **Google Private AI Compute.** TPUs with Titanium enclaves, for consumer Pixel features only. No developer access is mentioned ([Google](https://blog.google/technology/ai/google-private-ai-compute/)).
- **Apple PCC.** Consumer only. There is a research VRE and quarterly SOC 3 reports, but no third-party API ([Apple SOC 3](https://help.apple.com/pdf/certifications/en_US/2026-Apple-PCC-SOC-3-Report-08-01-25-to-07-31-26.pdf); API point from [arXiv 2605.24239](https://arxiv.org/html/2605.24239), unverified: snippet).
- **Anthropic.** There is a research design with a trusted loader. The post says "too soon to forecast" any product ([Anthropic, Jun 2025](https://www.anthropic.com/research/confidential-inference-trusted-vms)). Anthropic acquired Opaque Systems in Oct 2026. No product was announced and no Anthropic statement is in the coverage ([SecurityWeek](https://www.securityweek.com/anthropic-acquires-confidential-ai-startup-opaque-systems)).
- **OpenAI.** "Private Inference" with confidential computing was announced as a preview for fall 2026. No hardware, models or regions were disclosed ([VentureBeat](https://venturebeat.com/ai/openais-new-private-intelligence-targets-a-growing-enterprise-concern-who-can-see-your-ai-data/)).
- **Privatemode (Edgeless, Germany).** Hosted in the EU, with an OpenAI-compatible API. Serves open models (GLM, GPT-OSS, Qwen, Mistral, DeepSeek). Open source with reproducible builds, and claims BSI C5 attestation criteria ([privatemode.ai](https://www.privatemode.ai/)).
- **Tinfoil (US).** Hopper and Blackwell CC, with an open, Sigstore-logged stack. Open models only (GPT-OSS 120B, Kimi K2.5, DeepSeek R1, Llama 3.3 70B …), "closed-source models … not supported". No regions listed ([tinfoil.sh](https://tinfoil.sh/llms.txt)).
- **Phala / NEAR AI.** Run on H100/H200/B300 GPU TEEs, and Phala serves confidential models on OpenRouter ([Phala](https://phala.network/posts/GPU-TEEs-is-Alive-on-OpenRouter)). NEAR AI was reported to run closed models in TEEs, but I could not confirm this (unverified).
- **Secure Minions.** The local-remote Minions protocol with the remote model in an H100 enclave. The authors call it an "academic demo rather than hardened infrastructure" ([Hazy Research](https://hazyresearch.stanford.edu/blog/2025-05-12-security)).

**(c) Cryptographic options**
- **FHE.** Not practical for LLM chat. One ePrint reports secure transformer inference taking over 5 hours for 32 inputs ([ePrint 2025/956](https://eprint.iacr.org/2025/956), unverified: snippet). A community CKKS run reports about 1 s/token for partly encrypted inference and about 6 min/token when every layer is encrypted ([NVIDIA forum](https://forums.developer.nvidia.com/t/llm-inference-under-ckks-fhe-on-one-dgx-spark-1-s-token-interactive-and-a-full-every-layer-encrypted-run/381842), unreviewed).
- **MPC.** Bound by network traffic, and benchmarks are mostly small transformers ([arXiv 2604.00169](https://arxiv.org/abs/2604.00169), unverified: snippet). Mention MPC and FHE on the sheet only as "not viable at frontier scale".

## 4. How to score both families on one sheet

- **The problem.** A leak score based on what the cloud model saw is 100% for every server option. Leakage still applies to the federated family. For the server family, the question moves to *who else can read it*.
- **Columns that work for both:**
  1. **Readers in clear.** List each party that can read sensitive content in plaintext (host, coordinator, provider staff, sub-processors) with its jurisdiction. A TEE removes the provider operator. Federated removes the coordinator, except for whatever leaks through messages.
  2. **Breach or subpoena at the provider.** What a breach or subpoena could expose: nothing, abstractions, ciphertext, logs within the retention window, or full prompts.
  3. **Assurance type.** *Verified* (attestation or open reproducible builds), *Audited* (SOC 2/3, C5) or *Contract only* (DPA, ZDR).
  4. **Residual inference risk.** For federated, our leak and inference scorer applied to the outbound messages. For server, mark it "n/a: full data at the endpoint".
  5. **Quality, measured against the best server baseline.**
  6. **Cost and latency**, including TEE overhead and attestation time.
  7. **Models available** under that protection (frontier closed, or open-weight only).
- **Prior frameworks.** I found **no paper or framework that compares data minimisation and confidential computing for LLMs on common criteria**. General PET taxonomies (ENISA, OECD) list TEEs alongside federated analytics without scoring them against each other. The ICO notes that PETs relying on a trusted processor get their assurance partly from organisational and legal controls ([ICO PETs guidance](https://ico.org.uk/media/for-organisations/uk-gdpr-guidance-and-resources/data-sharing/privacy-enhancing-technologies-1-0.pdf), unverified: 403, from snippet). Our sheet would be new.

## 5. Honest limits

**Federated is the wrong choice when:**
- the task needs the data together, for example cross-host joins or a rule that compares two partners' values. Composition leakage also grows with each extra host.
- the local models are too weak (note 01: Llama-3B local scored 0.213 against 0.724 for GPT-4o on Minions tasks).
- each round adds a slow host. Fed-ICL quality drops as clients diverge.
- one party colludes with the coordinator, a risk nobody has measured.

**Server is the wrong choice when:**
- a contract or law bans any transfer. A TEE is still a transfer and still processing.
- the trade secret is the payload and the customer will not trust a chip vendor.
- jurisdiction matters, for example a US operator. Note 04 covers the CLOUD Act.
- the confidential option you need does not exist: no frontier closed model is offered with attestation on a public cloud today.

---

## Comparison table

| Approach | Where data is in clear | What protects it | Models available | Maturity (Dec 2026) |
|---|---|---|---|---|
| Federated inference (local per host + coordinator) | Each host only; coordinator sees abstractions | Data minimisation; leak scorer on messages | Any local open model + any cloud model as coordinator | Research prototypes (Fed-ICL, 3 clients) |
| Server, contract only (ZDR, EU region) | Provider infrastructure, transiently | DPA, ZDR, no-training terms | All frontier models | GA |
| Server, provider-run TEE (frontier) | Inside attested enclave | Hardware TEE + attestation | OpenAI preview; Azure Whisper only; Anthropic none | Preview or none |
| Server, third-party TEE (open weights) | Inside attested enclave | TEE, open builds, transparency log | GLM, Qwen, DeepSeek, GPT-OSS, Llama | GA (Privatemode EU, Tinfoil, Phala) |
| On-prem frontier (Gemini on GDC air-gapped) | Customer data centre | Physical control + CC | Gemini 2.5 Flash/Pro, Gemma | GA (Aug 2025), cost and region unknown |
| FHE / MPC | Nowhere in clear | Cryptography | Small models | Research; seconds to minutes per token |

## What already exists vs what is missing

**Exists**
- Two-party local-cloud protocols (Minions, PlanTwin) and Fed-ICL for many clients.
- Confidential-GPU inference for open-weight models, including an EU-hosted service.
- Attestation SDKs such as Google's Prompt Encryption SDK.
- Leakage studies of multi-agent messages.

**Missing**
- A multi-host protocol where one frontier model plans for several hosts.
- Any measurement of coordinator–host collusion.
- Attested inference for Claude, or for GPT on a public cloud at GA.
- A scoresheet that puts minimisation and TEE options on the same columns.

## What this means for our tool

- **Present the families as three, not two.** (1) Federated inference: data never leaves. (2) Server, protected by contract. (3) Server, protected by attested hardware. Contract and hardware differ exactly on the "verified vs promised" column, which partners will care about. On-prem frontier (GDC) can sit as a footnote under (3).
- **Name the baseline.** The quality reference is "frontier server, contract only". Every other row reports quality as a percentage of it.
- **Use the section 4 columns.** Replace the server's leak % with "readers in clear" and "assurance type". Keep the leak scorer for federated messages.
- **Cross-partner demo.** Each partner runs a local model on its own cases at home. A shared coordinator, a cloud model, sends the same questions, collects only answers or findings, aggregates them and returns a refined result, as in Fed-ICL. The tool logs every message and runs the leak scorer on it. Compare against a server row (frontier, contract only) and a TEE row (open weights on Privatemode). It fits a two-day event if the message format is fixed beforehand and each partner can run a local model in its own environment. A simulated multi-host run on one machine is the fallback if a partner cannot.

## Unverified or uncertain

- NEAR AI running closed models in TEEs.
- NVIDIA's ">96%" Blackwell figure (snippet only).
- Split-inference numbers from arXiv 2602.16760 (snippet).
- AgentLeak and MAMA findings (secondary citation).
- ICO PET guidance (page returned 403).
- Apple PCC "no third-party API" (secondary paper).
- KNEXA-FL details.
- FHE and MPC figures (snippets, one forum post).
- OpenAI Private Inference scope, models and EU regions are undisclosed.
- Whether Gemini on GDC is offered to EU customers, and at what price.
- Azure confidential-GPU regions in the EU.
- Anthropic's plans after the Opaque deal.

## Sources

- Fed-ICL: https://arxiv.org/abs/2506.07440 ; https://arxiv.org/html/2506.07440
- FedRefine: https://arxiv.org/abs/2603.28772
- Federated RAG mapping study: https://arxiv.org/abs/2505.18906
- LLMs over Networks survey: https://arxiv.org/abs/2605.08626
- Strict data locality agents: https://arxiv.org/abs/2511.16292
- KNEXA-FL: https://www.arxiv.org/pdf/2601.17133
- Compositional leakage: https://arxiv.org/abs/2509.14284
- Topology leakage: https://arxiv.org/pdf/2610.16039
- PromptMIA: https://arxiv.org/abs/2601.06641
- Split inference: https://arxiv.org/html/2602.16760v1
- TEE overhead (ETH): https://arxiv.org/abs/2509.18886
- Secure Minions: https://hazyresearch.stanford.edu/blog/2025-05-12-security
- NVIDIA CC on Blackwell: https://developer.nvidia.com/blog/enabling-private-high-performance-production-ai-inference-with-nvidia-confidential-computing/
- TEE.fail: https://tee.fail/
- Azure confidential products: https://learn.microsoft.com/azure/confidential-computing/overview-azure-products
- Google Cloud confidential computing (Jun 2026): https://cloud.google.com/blog/products/identity-security/verifiable-trust-in-the-ai-era-whats-new-in-confidential-computing
- Gemini on GDC: https://cloud.google.com/blog/topics/hybrid-cloud/gemini-is-now-available-anywhere
- Google Private AI Compute: https://blog.google/technology/ai/google-private-ai-compute/
- Apple PCC SOC 3: https://help.apple.com/pdf/certifications/en_US/2026-Apple-PCC-SOC-3-Report-08-01-25-to-07-31-26.pdf ; https://arxiv.org/html/2605.24239
- Anthropic confidential inference: https://www.anthropic.com/research/confidential-inference-trusted-vms
- Anthropic and Opaque: https://www.securityweek.com/anthropic-acquires-confidential-ai-startup-opaque-systems
- OpenAI ZDR / PSP: https://openai.com/index/offering-zero-data-retention-for-frontier-models/
- OpenAI Private Intelligence: https://venturebeat.com/ai/openais-new-private-intelligence-targets-a-growing-enterprise-concern-who-can-see-your-ai-data/
- Privatemode: https://www.privatemode.ai/
- Tinfoil: https://tinfoil.sh/llms.txt
- Phala on OpenRouter: https://phala.network/posts/GPU-TEEs-is-Alive-on-OpenRouter
- FHE/MPC: https://eprint.iacr.org/2025/956 ; https://arxiv.org/abs/2604.00169 ; https://forums.developer.nvidia.com/t/llm-inference-under-ckks-fhe-on-one-dgx-spark-1-s-token-interactive-and-a-full-every-layer-encrypted-run/381842
- ICO PETs guidance: https://ico.org.uk/media/for-organisations/uk-gdpr-guidance-and-resources/data-sharing/privacy-enhancing-technologies-1-0.pdf
