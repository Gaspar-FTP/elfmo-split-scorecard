# Automatic architecture design and evaluation: prior art and gaps

Date: 2026-12-01. Desk research for the ELFMo hackathon concept.

## Summary

**Does this already exist?** Not as one tool. The parts exist in separate places:

- Automatic searchers design multi-model pipelines and optimise them for quality, and some also for cost and latency. Examples: syftr, Archon, AFlow, MaAS, LLMSelector, SCOPE, MoFlow.
- Eval harnesses run variants side by side and report cost and latency. Examples: Inspect, promptfoo, Langfuse, Phoenix, MLflow.
- Research prototypes split work between a local and a cloud model and measure leakage. Examples: PAPILLON, Minions, LLM-Redactor, PrivScope, P2Skill, EC2-Bench.

I found no tool or paper that does all three of the following:

1. takes a task with sensitivity-labelled data and a constraint such as "field X must not reach provider Y";
2. builds or picks several split architectures, including task-level decompositions (cloud plans, local works on the data);
3. scores each one on quality, leakage (including what the orchestrator sees), cost, latency and portability, and keeps an audit record.

The closest pieces are EC2-Bench (performance, resources and privacy for edge-cloud agent strategies) and LLM-Redactor (eight privacy techniques compared on leak rates). Neither one designs architectures, enforces policy, or keeps governance records. Privacy as a search objective or hard constraint is a real gap. The parts needed to fill it all exist, so the hackathon can be about combining them.

---

## 1. Automatic design and search of agentic and multi-model architectures

What the field does:

- **Search over code or graphs of LLM calls.** ADAS, AFlow, GPTSwarm, AgentSquare, EvoAgentX and MaAS do this. The objective is usually one quality metric on a benchmark. Cost appears as a side result or a penalty term.
- **Search over model choice per module and over inference-time techniques.** Archon, LLMSelector and SCOPE do this. Archon works under a compute budget. SCOPE finds the cheapest setup that meets a quality floor.
- **Multi-objective Pareto search.** syftr covers accuracy and cost. MoFlow (Sep 2026) covers accuracy, cost, latency, robustness and consistency.
- **Prompt and weight optimisers over a fixed pipeline.** DSPy (MIPROv2, GEPA, BootstrapFinetune, BetterTogether), TextGrad, Trace/OptoPrime and Optimas. They tune prompts or weights. They do not change the shape of the pipeline.
- **None of the search systems below treats privacy, data flow or residency as an objective or constraint.** I checked each paper's abstract or README for this.

Search cost is not trivial:

- On MATH, AFlow's optimisation cost $22.50 and MaAS's cost $3.38 (53 min) in the MaAS paper's table ([MaAS](https://arxiv.org/abs/2502.04180)).
- syftr evaluates about 500 workflows per run ([DataRobot blog](https://datarobot.com/blog/pareto-optimized-ai-workflows-syftr)).
- "Inefficiencies of Meta Agents" finds that automated design pays back against human-designed agents on only two datasets, when deployed on more than 15,000 examples; on the other datasets the gains do not justify the design cost at any scale. Designs found by meta-agents also show low behavioural diversity ([El, Yuksekgonul, Zou 2025](https://arxiv.org/abs/2510.06711)).
- DSPy's docs say a simple optimiser run costs about $2 and 10 minutes. They suggest about 200 examples before running long MIPROv2 runs, and BootstrapFewShot when you have about 10 ([DSPy docs](https://github.com/stanfordnlp/dspy/blob/main/docs/docs/learn/optimization/optimizers.md)).

| System | Searches over | Objective(s) | Privacy-aware? | Search cost (reported) | Code |
|---|---|---|---|---|---|
| [ADAS](https://arxiv.org/abs/2408.08435) (ICLR 2025) | Agent code written by a meta agent | Quality | No | Not given; see "Inefficiencies" paper | [GitHub](https://github.com/ShengranHu/ADAS) |
| [AFlow](https://arxiv.org/abs/2410.10762) | Code workflows, MCTS | Quality (cost reported only) | No | $22.50 on MATH (from MaAS table) | [GitHub](https://github.com/FoundationAgents/AFlow) |
| [MaAS](https://arxiv.org/abs/2502.04180) (ICML 2025) | Distribution over multi-agent designs, chosen per query | Quality + inference cost | No | $3.38, 53 min on MATH | Yes (unverified link) |
| [AgentSquare](https://arxiv.org/abs/2410.06153) | Plan/reason/tool/memory modules | Quality | No | Not given | [GitHub](https://github.com/tsinghua-fib-lab/AgentSquare) |
| [GPTSwarm](https://arxiv.org/abs/2402.16823) (ICML 2024) | Graph nodes (prompts) and edges | Quality | No | Not given | [GitHub](https://github.com/metauto-ai/gptswarm) |
| [EvoAgentX](https://arxiv.org/abs/2507.03616) (EMNLP 2025 demo) | Prompts, tools, topology (wraps TextGrad, AFlow, MIPRO) | Quality | No | Not given | [GitHub](https://github.com/EvoAgentX/EvoAgentX) |
| [Archon](https://arxiv.org/abs/2409.15254) (ICML 2025) | Inference-time techniques + model choice, Bayesian optimisation | Quality under a compute budget | No | Not given | [GitHub](https://github.com/ScalingIntelligence/Archon) |
| [Trace/OptoPrime](https://arxiv.org/abs/2406.16218) (NeurIPS 2024) | Any parameters in a traced workflow | Any feedback signal | No | 1 LLM call per step | Yes (Microsoft) |
| [TextGrad](https://www.nature.com/articles/s41586-025-08661-4) (Nature 2025) | Text variables (prompts, outputs) | Quality | No | Not given | [GitHub](https://github.com/zou-group/textgrad) |
| DSPy [MIPROv2](https://arxiv.org/abs/2406.11695) / [GEPA](https://arxiv.org/abs/2507.19457) / BootstrapFinetune / BetterTogether | Instructions, demos, weights | One metric (GEPA keeps a Pareto set over instances) | No | About $2 for a simple run; GEPA uses up to 35x fewer rollouts than GRPO | [GitHub](https://github.com/stanfordnlp/dspy) |
| [Optimas](https://arxiv.org/abs/2507.03041) (ICLR 2026) | Per-component config via local rewards | Quality | No | Claims fewer full-system runs | Not confirmed |
| [LLMSelector](https://arxiv.org/abs/2502.14815) | Which LLM per module | Quality | No | API calls grow linearly with modules | [GitHub](https://github.com/LLMSELECTOR/LLMSELECTOR) |
| [SCOPE](https://arxiv.org/abs/2606.00774) (KDD 2026) | Which LLM per module (23 LLMs) | Minimum cost subject to a quality floor | No | Up to 20x cheaper search than baselines (aggregator figure, unverified) | Not confirmed |
| [syftr](https://arxiv.org/abs/2505.20266) (DataRobot) | More than 10^23 RAG and agentic flows, Bayesian optimisation | Pareto over accuracy and cost | No | About 500 flows per run | Open source, pip |
| [MoFlow](https://arxiv.org/abs/2609.38294) (Sep 2026) | Workflows, convex-hull MCTS | Pareto over accuracy, cost, latency, robustness, consistency | No | Not given | None linked |
| [MasRouter](https://arxiv.org/abs/2502.11133) | Collaboration mode, roles, LLM per agent | Quality + cost | No | Trained router | [GitHub](https://github.com/yanweiyue/masrouter) |

Surveys: [Lee et al. 2025 (EMNLP)](https://arxiv.org/abs/2506.08234) and [Lin et al. 2024/25](https://arxiv.org/abs/2410.16392). Neither treats privacy as an objective, judging from the abstracts.

### 1b. Splitting the task across models (added scope)

The question: can a task be split so that many small models replace one big one, or so that a big model plans without seeing sensitive data while a local model abstracts that data, talks to the planner and does the work? Prior art falls into four groups.

**Planner-generated task graphs.** No privacy constraint in any of these.
- [LLMCompiler](https://arxiv.org/abs/2312.04511) (ICML 2024): a planner emits a DAG of calls and an executor runs them in parallel. Reports up to 3.7x lower latency and 6.7x lower cost than ReAct.
- TDAG ([2402.10178](https://arxiv.org/abs/2402.10178)) and DyLAN ([2310.02170](https://arxiv.org/abs/2310.02170)) do dynamic decomposition and agent-team selection (not opened, unverified).
- [MAS-GPT](https://arxiv.org/abs/2503.03686) trains a mid-size LLM to write a whole multi-agent system as code in one call per query.

**Which sub-task goes to which model.**
- [LLMSelector](https://arxiv.org/abs/2502.14815) assigns a model per module and reports 5 to 70% gains over one model everywhere.
- [SCOPE](https://arxiv.org/abs/2606.00774) does the same under a quality floor.
- [MasRouter](https://arxiv.org/abs/2502.11133) also picks the collaboration mode and roles.
- NVIDIA's position paper argues small models should be the default for most agent sub-tasks, with large models used only where needed ([Belcak et al. 2025](https://arxiv.org/abs/2506.02153)). It is an argument, not a measured result.

**Local/cloud splits with a privacy goal.** This is the "cloud plans, local executes" pattern. It is the closest prior art for the added scope.
- [Minions](https://arxiv.org/abs/2502.15964) (Stanford Hazy Research): the remote model breaks the task into sub-tasks over chunks, and the local model runs them on the full data. Reports about 5.7x lower remote cost while recovering 97.9% of remote-model quality. The goal is cost, not privacy, but the data-flow shape is the one we want.
- [PAPILLON](https://arxiv.org/abs/2410.17127) (NAACL 2025; Khattab is a co-author): a local model rewrites the query for the API model and then composes the answer. Keeps quality on 85.5% of queries with 7.5% leakage on the PUPA benchmark. It uses prompt optimisation (the abstract does not say whether that is DSPy).
- [PrivScope](https://arxiv.org/abs/2605.16630) (May 2026): a local controller plans and hands only capability-heavy sub-tasks to the cloud, after minimising the payload. Profile leakage drops from 17.7% to 0.0% on 100 medical-booking workflows with task success close to baseline.
- [P2Skill](https://arxiv.org/abs/2608.14094) (Aug 2026): a local small model decomposes, routes PII-bearing sub-tasks locally, paraphrases what goes to the cloud and reconstructs the result. It also reports that fully local answering still preserves quality more often. Reviewers note the privacy guarantee rests on how well the decomposition step catches sensitive items ([summary](https://arxiv.org/html/2608.14094v1)).
- [PriCon "Ask Without Telling"](https://arxiv.org/abs/2609.32642) (Sep 2026): hiding values is not enough, because the cloud can still infer task intent. Sensitive-value removal still lets the cloud guess the intent with 93 to 99% Hit@1. PriCon's reformulation brings this to nearly 0% across 100 tasks.
- [Privacy Guard](https://arxiv.org/abs/2603.28972) (Mar 2026): a local SLM splits prompts into sub-tasks and reroutes risky ones. Claims 45% lower cost and 100% redaction of personal secrets. Single author; numbers from the abstract.

**Hard data-flow constraints (information-flow control).**
- [CaMeL](https://arxiv.org/abs/2503.18813) (Google DeepMind) pulls the control flow out of the trusted query and uses capabilities to block private data from leaving through unauthorised flows. Solves 77% of AgentDojo tasks with provable security, against 84% undefended.
- [FIDES](https://arxiv.org/abs/2505.23643) (Microsoft) tracks confidentiality and integrity labels in the planner and enforces policy deterministically ([tutorial repo](https://github.com/microsoft/fides)).
- Both enforce policy at run time for one fixed design. **I found nothing that combines information-flow control or taint tracking with architecture search.** No searcher or optimiser takes "field X must not reach model Y" as a hard constraint. The closest, [ComplianceGate](https://arxiv.org/abs/2606.31163), is a fixed classifier gate that routes PII queries to local endpoints. It does not search.

**Leakage through the orchestrator's view is measured in a few places, all outside search tools.**
- [AgentSCOPE](https://arxiv.org/abs/2603.04902) checks every intermediate information flow. It finds violations in more than 80% of 62 scenarios. In 24% of scenarios the final output was clean even though the pipeline leaked, so checking only outputs misses leaks.
- [PrivacyFlow](https://arxiv.org/abs/2610.40714) finds that most leaks happen on steps where the agent completes its task but shares more than needed.
- [Topology Matters](https://arxiv.org/abs/2512.04668) (Findings of ACL 2026) plants labelled PII and shows that leakage grows with denser connections and with hub positions.
- [Routing-metadata leakage](https://arxiv.org/abs/2610.09981) (Oct 2026) shows that the routing decision alone leaks topic. 20 RouteLLM decisions separate frequent medical askers with AUC 0.71. A cascade gate is therefore itself a leakage channel.

**Three options for the tool:**

- **(a) Fixed catalogue of split patterns, set up by a human for each task.** Examples: all-cloud, all-local, mask-and-restore, cloud-plans/local-executes (Minions-like), local-reads/cloud-advises (PAPILLON-like), cascade with gate. Every pattern has published precedent, so results are explainable and auditable. It cannot find a new decomposition.
- **(b) LLM "architect".** It reads the task plus sensitivity labels and proposes 3 to 5 candidate task graphs with a model per node. The harness then runs and scores them.
  - Evidence that LLMs can write workable systems: MAS-GPT, ADAS, AFlow, LLMCompiler planners, and Minions' remote decomposition (97.9% quality recovery).
  - Evidence of weakness: low design diversity and poor payback ([Inefficiencies](https://arxiv.org/abs/2510.06711)), and P2Skill's dependence on decomposition recall.
  - No evidence I found that an architect makes privacy-correct splits from labels. A deterministic data-flow check is therefore needed before running a proposal: reject any graph where a node with a labelled input runs on a disallowed model.
- **(c) Full automatic search** (syftr, MaAS, AFlow, MoFlow style). It needs hundreds of runs and more than 20 to 30 cases, and with that few cases it will overfit. Not credible in two days.
- **My view:** (a) as the backbone. (b) as a stretch goal that proposes extra graphs, checked by a label-propagation pass (a light version of FIDES-style labels), then run through the same harness. (b) is "new" only if the constraint check and the leakage scoring are built in. Present (c) as future work.

**Capturing the orchestrator's view for scoring:**
- Use per-span tracing to log every node's inputs and outputs, then scan the cloud-bound spans (plan, abstractions, every feedback round) for planted canaries and labelled values.
- Tools that do this per span: Inspect (transcripts record every model event; unverified detail), Langfuse, Phoenix and MLflow (OpenTelemetry-style traces with token counts), and promptfoo (per-call outputs).
- Add an intent-inference probe in the style of PriCon: ask a model to guess the task from only the cloud-visible text.

## 2. Evaluation frameworks

| Framework | Quality scoring | Cost | Latency | Variants side by side | Leakage / red team | Fully offline |
|---|---|---|---|---|---|---|
| [Inspect](https://inspect.aisi.org.uk/) (UK AISI) | Scorers, model-graded | Token usage; `cost_limit` per sample ([docs](https://inspect.aisi.org.uk/setting-limits.html)) | Time limits; per-sample timing (unverified) | Eval sets across models ([docs](https://inspect.aisi.org.uk/eval-sets.html)) | Sandboxed agent evals; Inspect Evals has safety suites | Yes. Ollama, vLLM, llama-cpp, HF ([providers](https://inspect.aisi.org.uk/providers.html)) |
| [promptfoo](https://www.promptfoo.dev/) | Assertions, LLM rubric | `cost` assertion ([docs](https://www.promptfoo.dev/docs/configuration/expected-outputs/)) | `latency` assertion | Yes, provider × test matrix | Red team incl. [PII plugins](https://www.promptfoo.dev/docs/red-team/plugins/pii/) | Mostly. Some red-team strategies need the hosted service ([FAQ](https://www.promptfoo.dev/docs/faq/)). Acquired by [OpenAI, Mar 2026](https://openai.com/index/openai-to-acquire-promptfoo/); stays open source |
| [MLflow GenAI](https://mlflow.org/docs/latest/genai/tracing/token-usage-cost/) | Judges and scorers | Yes (3.10+) | Yes (traces) | Run comparison | No | Yes, self-host |
| [Langfuse](https://langfuse.com/docs/token-usage) | Datasets and experiments | Yes, when usage is sent | Yes | Yes | No | Yes, MIT core. Now part of [ClickHouse (Jan 2026)](https://clickhouse.com/blog/clickhouse-acquires-langfuse-open-source-llm-observability) |
| [Arize Phoenix](https://github.com/arize-ai/phoenix) | Evals, experiments | Yes (11.0+) | Yes | Yes | No | Yes (licence: check, possibly ELv2) |
| [DeepEval](https://deepeval.com/docs/metrics-pii-leakage) / [DeepTeam](https://github.com/confident-ai/deepteam) | Many metrics | Via Confident AI (unverified) | Partly | Via platform | PII leakage metric (LLM judge); red team | Local, with a custom judge model |
| Ragas | RAG metrics | Token-usage cost (unverified) | No | Manual | No | Yes |
| OpenAI Evals | Graders | Platform only (unverified) | Unverified | Platform | No | Open-source repo only |
| HELM | Standard benchmarks | Efficiency metric | Yes | Yes (model leaderboard) | Some safety | Yes, but benchmark-centred |
| LangSmith | Experiments | [Yes](https://docs.langchain.com/langsmith/cost-tracking) | Yes | Yes | No | Self-host is enterprise only (unverified) |
| Braintrust | Experiments | Yes | Yes | Yes | No | Hybrid data plane (unverified) |
| W&B Weave | Evaluations | Yes | Yes | Comparison view | No | Self-managed enterprise (unverified) |
| Azure AI Foundry | Built-in evaluators | Leaderboard cost estimates | Throughput | Yes | [AI Red Teaming Agent](https://learn.microsoft.com/en-us/azure/foundry/concepts/ai-red-teaming-agent) (PyRIT) | No (cloud, limited regions) |
| [garak](https://github.com/NVIDIA/garak) / [PyRIT](https://github.com/azure/pyrit) | Not task quality | No | No | No | Yes: probes incl. data leakage / training-data replay | Yes |

Takeaways:

- Cost and latency next to quality, plus side-by-side variants on one case set, is standard. promptfoo, Langfuse, Phoenix, MLflow, LangSmith, Braintrust and Weave all do it.
- Leakage scoring exists only as red-team attacks on a single endpoint (promptfoo, DeepTeam, garak, PyRIT). None of them counts which labelled fields crossed a boundary inside a multi-model pipeline during normal use. That needs a custom scorer.
- Best fits for running fully offline in a partner's own environment: Inspect (sandboxes, local providers, structured logs) and promptfoo (fast matrix comparison, assertions on cost and latency).

## 3. Model and architecture selection advisors

- **Leaderboards with trade-off charts.** Azure Foundry ranks models on quality, safety, cost and throughput and draws quality-vs-cost charts. Its own docs say to evaluate on your own data ([MS docs](https://learn.microsoft.com/azure/ai-studio/how-to/model-benchmarks)).
- **Per-prompt routers.** Examples: Foundry [model router](https://learn.microsoft.com/azure/foundry/openai/concepts/model-router) (cost, quality and balanced modes), Not Diamond custom routers trained on your eval scores ([Weave cookbook](https://docs.wandb.ai/weave/cookbooks/notdiamond_custom_routing)), RouteLLM.
  - Reliability is modest. [LLMRouterBench](https://arxiv.org/abs/2601.07206) (Jan 2026; 400K instances, 33 models) finds that many routers perform about the same and that several recent and commercial routers do not reliably beat a simple baseline.
  - Routers pick a model. They do not pick an architecture, and none is residency-aware except ComplianceGate.
- **Architect models.** MAS-GPT generates a system from a query. [AgentRec](https://arxiv.org/abs/2501.13333) picks an agent from text. Neither is validated against our kind of constraints.
- **Bottom line:** no advisor I found reliably recommends an architecture from a task description. Treat any architect output as a hypothesis to test, never as the answer.

## 4. Multi-objective and constraint-aware work (the suspected gap)

- **Confirmed, with a nuance.** Privacy-aware routing and splitting is an active 2025 to 2026 research area: PRISM (AAAI 2026), PAPILLON, PrivScope, P2Skill, PriCon, LLM-Redactor, ComplianceGate and EC2-Bench.
- **Evaluation matrices that already combine privacy with cost and quality:**
  - [LLM-Redactor](https://arxiv.org/abs/2604.12064) compares 8 techniques on leak rates (the abstract does not mention cost or latency; whether the full paper covers them is unverified). "No single technique dominates." Local + redaction + rephrasing reaches 0.6% PII leak but 31.3% on proprietary code. [Code](https://github.com/jayluxferro/llm-redactor).
  - [EC2-Bench](https://arxiv.org/abs/2610.17816) (Oct 2026) scores edge-only, cloud-only and collaborative agent strategies on performance, resources and privacy exposure. It finds that exposure depends on the strategy, not just on where the model runs. [Code](https://github.com/OpenBMB/EC2-Bench).
  - [PRISM](https://arxiv.org/abs/2511.22788) gates prompts to cloud, edge or collaborative paths by sensitivity.
- **What none of them do:**
  - take a user's own task, cases and constraint policy as input;
  - put privacy into a search or optimiser's objective or constraints;
  - score sovereignty or portability (can we swap provider or region?);
  - produce a governance record per run.
- Governance-side papers note that residency is "largely absent" from agent-security taxonomies ([2606.29142](https://arxiv.org/abs/2606.29142), from search snippet, unverified).

## 5. Sample efficiency: what 20 to 30 cases can and cannot tell us

- **Standard error with 25 pass/fail cases.** At 70% accuracy the standard error is about 9 points, so the 95% interval is about ±18 points. Absolute scores will be rough.
- **Use paired comparisons.** Run every architecture on the same cases and analyse the per-case differences. Anthropic's [Adding Error Bars to Evals](https://arxiv.org/abs/2411.00640) calls this a "free" variance reduction, because models tend to fail the same items. Clustered standard errors can be more than 3x the naive ones when items are grouped ([Anthropic post](https://www.anthropic.com/research/statistical-approach-to-model-evals)). With 25 cases, expect to separate only large gaps, for example all-local vs cloud. Close calls will be ties.
- **Repeat each case 3 to 5 times** to measure within-case noise, and report standard errors.
- **tinyBenchmarks** gets within about 2% of full MMLU from 100 IRT-chosen items ([Polo et al.](https://arxiv.org/abs/2402.14992)). That needs a large calibration population, so it does not transfer to 25 partner-specific cases. Borrow the idea of choosing diverse, discriminating cases instead.
- **Judge noise.** Calibrate the LLM judge against the expert labels on the same 20 to 30 cases and report agreement. Prefer per-case pass/fail rubrics over 1 to 10 scales.
- **Leakage is cheaper to measure than quality.** Planted canaries and labelled fields are scored exactly, with no judge needed. Synthetic variants of each case (new fake names and IDs) can multiply the leakage sample size without any extra expert work.
- **Recommended report format:** paired bootstrap confidence intervals on quality differences against the baseline, exact counts for leakage, and median and p90 latency. Label results as "indicative" at this n.

## 6. A realistic novelty claim

What we can claim:

- An offline, constraint-aware comparison harness. Inputs: a task, 20 to 30 expert-checked cases, data with sensitivity labels, and a data-flow policy. It evaluates a catalogue of named split architectures (each with published precedent), optionally adds 3 to 5 architect-proposed task graphs, and statically rejects any architecture that breaks the policy.
- Each architecture gets quality (with confidence intervals) and a **leakage score** from planted canaries. The leakage score covers every cloud-bound message, including plans, abstractions and feedback rounds, plus a probe for whether the task's intent leaks.
- It also reports cost, latency and a portability score (how many allowed providers and regions it runs on), and writes a governance record per run.
- To my knowledge, no public tool combines these. EC2-Bench and LLM-Redactor are the closest research benchmarks, but they use fixed tasks and fixed techniques.

What we should NOT claim:

- That we invented automatic architecture search, multi-objective agent optimisation, or local/cloud splitting. syftr, MoFlow, Minions, PAPILLON and PrivScope precede us.
- That results from 20 to 30 cases rank close architectures reliably.
- That canary leakage proves privacy. It is a lower bound: no planted secret crossed. Intent and metadata can still leak (PriCon, routing-metadata paper).
- That it gives GDPR or EU AI Act compliance. It produces evidence for governance, not certification.
- "Provably secure" splits. That needs IFC enforcement at run time, as in CaMeL or FIDES, not just evaluation.

---

## What already exists

- Search and optimisers for quality and cost: syftr, Archon, AFlow, MaAS, MoFlow, LLMSelector, SCOPE, DSPy/GEPA, TextGrad, Trace.
- Eval harnesses with side-by-side variants plus cost and latency: Inspect, promptfoo, Langfuse, Phoenix, MLflow, LangSmith, Braintrust, Weave.
- Red-team leakage probes for single endpoints: promptfoo, DeepTeam, garak, PyRIT.
- Research prototypes for local/cloud splits with leakage numbers: Minions, PAPILLON, PrivScope, P2Skill, PriCon, PRISM, Privacy Guard.
- Benchmarks scoring privacy with utility and cost: LLM-Redactor, EC2-Bench, AgentSCOPE, PrivacyBench.
- Run-time IFC for agents: CaMeL, FIDES.

## What is missing

- One harness that takes **your** task, cases, labels and policy and compares split architectures on all five axes.
- Privacy or residency as a **hard constraint or objective** inside architecture design or search. Nothing found.
- Leakage measured across **all** cloud-bound messages of a multi-model pipeline (plan, abstractions, feedback rounds, routing metadata) as a standard eval metric.
- Portability and sovereignty as a scored axis.
- A per-run governance record linking architecture, models, regions, data labels and what crossed the boundary.
- Small-n statistics built into the report.

## What this means for our tool

- **Build on Inspect** as the runner: offline, local providers, sandboxes, structured logs, `cost_limit`, eval sets across models. **Optionally use promptfoo** for a quick matrix view and red-team plugins. Use Langfuse or Phoenix only if partners want a UI with traces.
- **Catalogue first.** Implement 5 to 6 split patterns as parameterised solvers: all-cloud, all-local, mask-and-restore, local-reads/cloud-advises (PAPILLON-like), cloud-plans/local-executes (Minions-like), cascade with gate. Reuse PAPILLON, Minions and LLM-Redactor code where licences allow.
- **Policy check before running.** Propagate labels through each architecture's graph and reject any architecture where a labelled field can reach a disallowed model. This is a static check, inspired by FIDES and CaMeL but much lighter.
- **Leakage scorer.** Plant canaries in the data. Scan every cloud-bound span for canaries and labelled values. Add an intent-guess probe and note routing-metadata exposure for cascades.
- **Stretch goal: LLM architect** that proposes 3 to 5 task graphs from the task and labels, filtered by the policy check and scored in the same harness. Present it as "proposals, tested", not "optimal design".
- **Reports.** Paired bootstrap CIs for quality, exact leakage counts, cost, median and p90 latency, portability, and a JSON governance record per run.
- **Smallest thing that is still new:** catalogue + policy check + canary leakage across all cloud-bound messages + paired-statistics report, on one real partner task. Search is not needed for novelty.

## Unverified or uncertain

- MaAS code link; Optimas and SCOPE code; SCOPE's "20x search cost" figure (from an aggregator); its KDD Best Student Paper status (authors' blog only).
- TDAG and DyLAN details (abstracts not opened).
- Inspect per-sample timing and transcript event detail; exact Inspect cost-tracking version.
- DeepEval/Confident AI cost tracking; Ragas cost; OpenAI Evals; LangSmith, Braintrust and Weave self-hosting terms (from memory of vendor docs, not re-checked today).
- Phoenix licence (ELv2 or OSS; sources disagree).
- Whether PAPILLON's prompt optimisation uses DSPy (likely, given the authors; not confirmed from the abstract).
- 2026 single-author or recent preprints (Privacy Guard, ComplianceGate, routing-metadata leakage, PriCon, P2Skill, MoFlow): numbers are from abstracts only. Not peer-reviewed as far as I could see.
- Spot-check on 2026-12-01 (abstract pages opened): EC2-Bench is the benchmark name inside the paper "Empowering Edge Agents: A Systematic Analysis of Edge-Cloud Collaboration in LLM Agent Execution"; PlanTwin (2603.18377) and PriCon (2609.32642) abstracts support the numbers quoted; the 93 to 99% intent figure is the sensitive-value-removal baseline in the PriCon paper.
- EC2-Bench: how it measures privacy exposure, and the "9B edge model reaches about 73% of cloud at about 15% API cost" figure (from a secondary summary). Not confirmed in the abstract.
- The search found no 2026 survey of compound-AI optimisation and no tool combining IFC with architecture search. Absence of evidence, not proof.

## Sources

- ADAS https://arxiv.org/abs/2408.08435 · Inefficiencies of Meta Agents https://arxiv.org/abs/2510.06711
- AFlow https://arxiv.org/abs/2410.10762 · MaAS https://arxiv.org/abs/2502.04180 · AgentSquare https://arxiv.org/abs/2410.06153
- GPTSwarm https://arxiv.org/abs/2402.16823 · EvoAgentX https://arxiv.org/abs/2507.03616 · Archon https://arxiv.org/abs/2409.15254
- Trace https://arxiv.org/abs/2406.16218 · TextGrad (Nature) https://www.nature.com/articles/s41586-025-08661-4
- GEPA https://arxiv.org/abs/2507.19457 · DSPy optimizers https://github.com/stanfordnlp/dspy/blob/main/docs/docs/learn/optimization/optimizers.md
- Optimas https://arxiv.org/abs/2507.03041 · LLMSelector https://arxiv.org/abs/2502.14815 · SCOPE https://arxiv.org/abs/2606.00774
- syftr https://arxiv.org/abs/2505.20266 · MoFlow https://arxiv.org/abs/2609.38294 · MasRouter https://arxiv.org/abs/2502.11133 · MAS-GPT https://arxiv.org/abs/2503.03686
- Surveys https://arxiv.org/abs/2506.08234 · https://arxiv.org/abs/2410.16392
- LLMCompiler https://arxiv.org/abs/2312.04511 · SLM agents (NVIDIA) https://arxiv.org/abs/2506.02153
- Minions https://arxiv.org/abs/2502.15964 · PAPILLON https://arxiv.org/abs/2410.17127 · PrivScope https://arxiv.org/abs/2605.16630
- P2Skill https://arxiv.org/abs/2608.14094 · PriCon https://arxiv.org/abs/2609.32642 · Privacy Guard https://arxiv.org/abs/2603.28972
- PRISM https://arxiv.org/abs/2511.22788 · LLM-Redactor https://arxiv.org/abs/2604.12064 · EC2-Bench https://arxiv.org/abs/2610.17816
- ComplianceGate https://arxiv.org/abs/2606.31163 · Routing-metadata leakage https://arxiv.org/abs/2610.09981
- AgentSCOPE https://arxiv.org/abs/2603.04902 · PrivacyFlow https://arxiv.org/abs/2610.40714 · Topology Matters https://arxiv.org/abs/2512.04668
- CaMeL https://arxiv.org/abs/2503.18813 · FIDES https://arxiv.org/abs/2505.23643
- LLMRouterBench https://arxiv.org/abs/2601.07206 · AgentRec https://arxiv.org/abs/2501.13333
- Inspect https://inspect.aisi.org.uk/ (limits, eval sets, providers pages)
- promptfoo assertions https://www.promptfoo.dev/docs/configuration/expected-outputs/ · PII plugin https://www.promptfoo.dev/docs/red-team/plugins/pii/ · FAQ https://www.promptfoo.dev/docs/faq/
- OpenAI–promptfoo https://openai.com/index/openai-to-acquire-promptfoo/ · ClickHouse–Langfuse https://clickhouse.com/blog/clickhouse-acquires-langfuse-open-source-llm-observability
- MLflow cost tracking https://mlflow.org/docs/latest/genai/tracing/token-usage-cost/ · Langfuse token usage https://langfuse.com/docs/token-usage · LangSmith cost https://docs.langchain.com/langsmith/cost-tracking
- Phoenix https://github.com/arize-ai/phoenix · DeepEval PII https://deepeval.com/docs/metrics-pii-leakage · DeepTeam https://github.com/confident-ai/deepteam
- garak https://github.com/NVIDIA/garak · PyRIT https://github.com/azure/pyrit · Azure AI Red Teaming Agent https://learn.microsoft.com/en-us/azure/foundry/concepts/ai-red-teaming-agent
- Azure model benchmarks https://learn.microsoft.com/azure/ai-studio/how-to/model-benchmarks · model router https://learn.microsoft.com/azure/foundry/openai/concepts/model-router
- Adding Error Bars to Evals https://arxiv.org/abs/2411.00640 · Anthropic post https://www.anthropic.com/research/statistical-approach-to-model-evals · tinyBenchmarks https://arxiv.org/abs/2402.14992
