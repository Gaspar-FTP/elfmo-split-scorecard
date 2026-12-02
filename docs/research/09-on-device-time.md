# Research 09: Estimating on-device time, memory and energy from published numbers

Date of research: 2026-12-01. Desk research only. No models or paid APIs were run.
Marking: a number with a URL was read on the page itself. `(unverified)` means it appeared only in a search snippet or a secondary summary.

## Summary

- Published numbers are good enough to **rank** options and to place an on-device LLM in the right band (tens of ms, hundreds of ms, seconds, tens of seconds). They are not good enough to **promise** a latency on a vendor's phones.
- The best public source is Google's LiteRT-LM tables (Gemma 4 / 3n, Qwen, Phi-4-mini on S24/S25/S26 Ultra and iPhone 17 Pro). They give prefill, decode, TTFT and peak memory, but no prompt length, quantisation, run count or thermal state is stated on the page.
- Rough error band for the formula `prefill_tokens / prefill_rate + output_tokens / decode_rate`, applied to a *different* phone than the one in the table: **within 2x for the same SoC class and backend, up to 5-10x across backends, SoC families and thermal states.** This is my judgement from the spread in the sources below. No study states it as one number.
- Backend matters most. On Gemma 4 E2B, S26 Ultra GPU prefill is 3808 tok/s and CPU is 557 tok/s (6.8x). Decode is almost the same (52 vs 47 tok/s).
- Sustained load cuts speed: -15% (Galaxy S24 Ultra) and -41% (iPhone 16 Pro) after warm-up in one 2026 study (single units).
- For SMS classification the output is 1-5 tokens, so **prefill + load dominate**. A 300-token prompt on a flagship GPU is about 0.1 s. On a CPU-only mid-range phone it can be several seconds.
- Network round trip is tens to hundreds of ms and has a fat tail. Cloud TTFT for small non-reasoning models is roughly 0.4-1 s. Reasoning models add seconds.

## 1. Published on-device LLM speed

Main table. All Google rows come from the LiteRT-LM pages (undated on the page; the Gemma 4 announcement post is dated 2026-05-19). Quantisation: not stated on the page, so the "weights" column below is the model file size only.

| Model (file size) | Device / SoC | Backend | Prefill tok/s | Decode tok/s | TTFT | Peak mem | Source |
|---|---|---|---|---|---|---|---|
| Gemma 4 E2B (2.58 GB) | Galaxy S26 Ultra | CPU | 557 | 47 | 1.8 s | 1733 MB | [Gemma 4 page](https://developers.google.com/edge/litert-lm/models/gemma-4) |
| Gemma 4 E2B | Galaxy S26 Ultra | GPU | 3808 | 52 | 0.3 s | 676 MB | same |
| Gemma 4 E2B | iPhone 17 Pro | CPU | 532 | 25 | 1.9 s | 607 MB | same |
| Gemma 4 E2B | iPhone 17 Pro | GPU | 2878 | 56 | 0.3 s | 1450 MB | same |
| Gemma 4 E4B (3.65 GB) | Galaxy S26 Ultra | CPU | 195 | 18 | 5.3 s | 3283 MB | same |
| Gemma 4 E4B | Galaxy S26 Ultra | GPU | 1293 | 22 | 0.8 s | 710 MB | same |
| Gemma 4 E4B | iPhone 17 Pro | GPU | 1189 | 25 | 0.9 s | 3380 MB | same |
| Gemma 3n E2B (2.97 GB) | Galaxy S24 Ultra | CPU / GPU | 111 / 816 | 16 / 16 | n/a | n/a | [LiteRT-LM overview](https://developers.google.com/edge/litert-lm/overview) |
| Gemma 3n E4B (4.2 GB) | Galaxy S24 Ultra | CPU / GPU | 74 / 548 | 9 / 9 | n/a | n/a | same |
| Gemma 3 1B (1.0 GB) | Galaxy S24 Ultra | CPU / GPU | 177 / 1191 | 33 / 24 | n/a | n/a | same |
| Qwen2.5-1.5B (1.6 GB) | Galaxy S25 Ultra | CPU / GPU | 298 / 1668 | 34 / 31 | n/a | n/a | same |
| Qwen3-0.6B (0.59 GB) | Vivo X300 Pro | CPU / GPU | 165 / 580 | 9 / 21 | n/a | n/a | same |
| Phi-4-mini (3.9 GB) | Galaxy S24 Ultra | CPU / GPU | 67 / 314 | 7 / 10 | n/a | n/a | same |
| FunctionGemma (0.29 GB) | Galaxy S25 Ultra | CPU | 2238 | 154 | n/a | n/a | same |
| Llama 3.2 1B SpinQuant | OnePlus 12 | CPU (XNNPACK + KleidiAI) | 260 | 50.2 | n/a | 1921 MiB RSS | [ExecuTorch PR 6434](https://github.com/pytorch/executorch/pull/6434/files) via search snippet `(unverified)`, Oct 2024 |
| Qwen2.5-1.5B 4-bit (MLC) | Galaxy S24 Ultra | GPU (Adreno 750) | n/a | 12.2 peak, 10.4 sustained | n/a | n/a | [arXiv 2603.23640](https://arxiv.org/html/2603.23640), v2 June 2026 |
| Qwen2.5-1.5B 4-bit (MLX) | iPhone 16 Pro | GPU | n/a | 40.5 peak, 23.7 sustained | n/a | n/a | same |

Checks on the Google table:
- TTFT is roughly `1024 / prefill rate`: 1024/557 = 1.8 s, 1024/3808 = 0.27 s, 1024/195 = 5.3 s. So the TTFT column looks like a ~1k-token prompt. The Hugging Face card quoted in a search result says 1024 prefill, 256 decode, 2048 context `(unverified)`. The Google page itself does not say this.
- The same rate is shown as 56 and 57 tok/s in two tables for iPhone 17 Pro GPU decode. Small, but it shows the tables are hand-copied.
- Older Gemma 4 figures (S26 Ultra E4B: 18 CPU / 22 GPU) are the same as the current E4B row, not a conflict. A search tool had mixed E2B and E4B rows.
- Multi-token prediction (MTP) is said to give up to 2.2x decode on mobile GPU and 1.5x on CPU ([Google blog, 2026-05-19](https://developers.googleblog.com/en/blazing-fast-on-device-genai-with-litert-lm/)). The table figures are without MTP.
- Third-party run of the AI Edge Gallery benchmark (256 prefill / 256 decode, 3 runs): TTFT 1.65 s on a Tensor G5 phone, and 0.10 s TTFT / 51 tok/s decode for Gemma 4 E2B on an iPhone GPU ([Beebom](https://gadgets.beebom.com/stories/i-tested-on-device-ai-on-android-and-iphone-results-not-even-close), [codersera guide](https://codersera.com/blog/install-google-ai-edge-gallery-to-run-ai-models-on-your-phone)) `(unverified)`. The iPhone TTFT is 3x lower than Google's 0.3 s, probably a shorter prompt.

Other platforms, status:
- **Gemini Nano (ML Kit GenAI Prompt API / AICore).** Input must fit "under 4000 tokens, or approximately 3000 English words". Output over ~4K tokens is discouraged. English and Korean validated. No speed numbers published. Device list is not on the page (it checks `AVAILABLE`/`DOWNLOADABLE`). Needs API 26+, locked bootloader, per-app quota (no numbers), and `warmup()` to load the model. After device setup, initialisation "can take minutes to hours". Source: [Prompt API get started](https://developers.google.com/ml-kit/genai/prompt/android/get-started). Search snippets name Pixel 9, Honor Magic 7/V5, iQOO 13, Razr Ultra as supported `(unverified)`.
- **Apple Foundation Models.** 4096-token context per session, input and output together ([Apple forum, Apple engineer answer](https://developer.apple.com/forums/thread/833642)). No latency figures from Apple. No model pinning: the model changes with the OS. Device requirement "A17 Pro / M1 and later, Apple Intelligence on" is from a secondary blog `(unverified)`.
- **MLPerf.** MLPerf Client v1.0 (PC) reports TTFT and tokens/s for Llama 2 7B, Llama 3.1 8B, Phi 3.5 mini ([AMD, Aug 2025](https://www.amd.com/en/developer/resources/technical-articles/2025/unlocking-peak-ai-performance-with-mlperf-client-on-ryzen-ai-.html)). MLPerf Inference v5.1 has edge LLM scenarios but does not track throttling ([arXiv 2603.23640](https://arxiv.org/html/2603.23640)). Any LLM task in the MLPerf Mobile Android app: **not found.**
- **Qualcomm AI Hub, MediaTek, MLC chat app, llama.cpp phone tables, PalmBench, MobileAIBench:** LLM tables for these were **not read in this pass**. PalmBench is only a snippet mention `(unverified)`.
- **Academic baseline, Oct 2024 to 2025.** [Understanding LLMs in Your Pockets (arXiv 2410.03613 v5)](https://arxiv.org/html/2410.03613v5): Llama-2-7B 4-bit decode about 2-4 tok/s on Cortex-A76/A77 CPUs, about 10 tok/s on Apple M1. Dimensity 9300 reaches ~60% of M1 prefill at 64 tokens and ~20% at 512. Snapdragon 8 Gen 3 is ~80% of Dimensity 9300 throughput. Mali-G720 prefill ~10x slower than Adreno 750 despite 1.5x the FP16 peak. These are older models and runtimes, useful for the spread, not the absolute level.

## 2. Small encoder classifiers

| Model | Device / runtime | Latency | Source |
|---|---|---|---|
| MobileBERT (25.3M params, input 1x384, float) | Snapdragon 8 Gen 3, ONNX | 7.8 ms | [Qualcomm AI Hub](https://huggingface.co/qualcomm/Mobile-Bert-Uncased-Google) |
| same | Snapdragon 8 Elite Gen 5 for Galaxy, ONNX | 4.4 ms | same |
| same | Snapdragon 8 Gen 1, ONNX | 13.3 ms | same |
| same, w8a16 | Snapdragon 8 Elite Gen 5, QNN | 4.2 ms | same |
| same, w8a16 | Snapdragon 7 Gen 4 | 22.3 ms | same |
| same, w8a16 | Dragonwing QCS6490 (IoT) | 54.9 ms | same |
| MobileBERT | Pixel 4 (2019), unspecified backend | 62 ms | [Sun et al., arXiv 2004.02984](https://arxiv.org/abs/2004.02984) `(unverified)` |
| EmbeddingGemma 2 (740M, text only) | S26 Ultra CPU / GPU | 27 / 26 ms | [LiteRT-LM overview](https://developers.google.com/edge/litert-lm/overview) |
| EmbeddingGemma 2 | iPhone 18 Pro CPU / GPU | 42 / 12 ms | same |
| EmbeddingGemma 2 | Pixel 11 Pro TPU | 8.3 ms | same |

- A 25M-parameter encoder at 384 tokens runs in about 4-22 ms on Snapdragon phones with NPU, so 5-30 ms is supported. Mind two limits: Qualcomm numbers are on its own NPU and a fixed 384-token input; older or mid-range phones (7 Gen 4, QCS6490) are 3-10x slower.
- These are model-only inference times. Tokenisation, app code and first-call model load are not included.
- Not found: ModernBERT or DistilBERT numbers on phones.

## 3. Memory and size limits

- Gemma 4 E2B file is 2.58 GB, E4B 3.65 GB; Gemma 3 1B is 1.0 GB ([LiteRT-LM overview](https://developers.google.com/edge/litert-lm/overview)). Peak process memory ranges from 0.6 to 3.4 GB for the same model depending on backend and OS (see table 1). So RAM cannot be derived from file size alone. E4B CPU on S26 Ultra used 3.3 GB.
- Llama 3.2 1B SpinQuant: 1.9 GiB RSS on OnePlus 12 vs 3.2 GiB for bf16 (ExecuTorch PR, `(unverified)`).
- Older study: a 7B 4-bit model is the practical ceiling for most phones, needing at least 4 GB ([arXiv 2410.03613](https://arxiv.org/html/2410.03613v5)).
- Phone RAM mix: AnTuTu Q2 2026 sample has 8 GB at 40.0% and 12 GB at 35.8% (about 76% together). This is a benchmark-user sample of recent phones, not the installed base ([AnTuTu](https://www.antutu.com/web/news/detail?id=137092)) `(unverified)`. Global average smartphone DRAM was 8.4 GB in Dec 2025 (Counterpoint, via search snippet) `(unverified)`. Share of *active* phones that can run a 1-4B model: **not found.**
- OS gates: Gemini Nano needs a supported device plus AICore (list not published on the page I read). Apple needs Apple Intelligence hardware. iOS per-app memory limits: **not found** in this pass.

## 4. Energy, battery, thermal

- Older study: a 64-token prompt plus 128 output tokens costs about 20 mAh per round on a flagship phone, so a 4-6 Ah battery gives hundreds of rounds. GPU cut prefill energy ~88% (7.8x faster) and decode energy ~60% vs CPU ([arXiv 2410.03613](https://arxiv.org/html/2410.03613v5)). Model was Llama-2-7B scale, so a 1B model is far lower.
- [arXiv 2609.11940](https://arxiv.org/abs/2609.11940) (Sep 2026): 18 model configurations on two phones and a server. On-device is about 3x less energy-efficient per token than batched server inference. Quantisation vs energy is non-monotonic. Abstract gives no joules per token; I could not read the body.
- Thermal ([arXiv 2603.23640 v2](https://arxiv.org/html/2603.23640), June 2026; Qwen2.5-1.5B, 258-token prompt, 20 iterations, one unit per device): iPhone 16 Pro fell from 40.5 to 23.7 tok/s (-41.5%). Galaxy S24 Ultra fell from 12.2 to 10.4 tok/s (about -15%), with display off and reduced settings.
- Older study: prime-core frequency on Xiaomi 14 Pro nearly halved by round 99 of continuous CPU inference, and a concurrent YOLO workload cut decode by more than 90% at 8 threads ([arXiv 2410.03613](https://arxiv.org/html/2410.03613v5)).
- For SMS scanning (short bursts, not 100 continuous rounds) throttling should matter less than for chat. That is my inference, not a source finding.

## 5. Variance and honest error band

Evidence for spread:
- Backend: prefill GPU/CPU = 6.8x (E2B S26 Ultra), decode ~1.1x. Same table.
- OS/vendor for same model: E2B CPU decode 47 tok/s on S26 Ultra vs 25 on iPhone 17 Pro; GPU decode 52 vs 56. Same table.
- Generation: Gemma 3n E2B on S24 Ultra GPU prefill 816 vs Gemma 4 E2B on S26 Ultra 3808 (4.7x), different model and phone.
- SoC family: Mali GPU prefill ~10x slower than Adreno at similar peak FLOPs; some Mali and Huawei devices crashed (2024 study).
- Cold start: 10x slower than warm on Xiaomi 14 Pro; up to ~20 s on a Kirin device with slow `mmap`; MLC GPU load 5-9x slower than warm llama.cpp ([arXiv 2410.03613](https://arxiv.org/html/2410.03613v5)). Google's AI Edge Portal separately lists "initialization time" as a key metric ([Google Cloud blog, 2026-05-20](https://cloud.google.com/blog/products/ai-machine-learning/benchmark-llms-on-device-with-ai-edge-portal)).
- Prompt length: non-Apple devices lose over 10% prefill speed from 64 to 512 tokens; Dimensity 9300 drops from ~60% to ~20% of M1 prefill in that range.
- Thermal: -15% to -41% sustained (above).
- Run-to-run: lm-Meter repeated each experiment 3 times, and reports small jitter ([arXiv 2510.06126](https://arxiv.org/html/2510.06126v1)). Run-to-run noise is small next to the device/backend spread.
- **Published benchmark vs real app.** I found no study that compares vendor table numbers with a shipping app's latency. Google's tables give no methodology, so they are best-case lab numbers.

Proposed error band for the tool:
- Same phone model and backend as a published row, same model, prompt near 1k tokens: **about +/-30%**, plus thermal (-15% to -40% sustained).
- Different phone, same SoC generation and backend: **within 2x.**
- Different SoC family or backend, or cold start: **plan for 5-10x**, and mark it low confidence.
- This is judgement from the spread above, not a measured figure.

## 6. Network side

- Mobile RTT: a US study with 8 phones over two days found about 30% of requests over 50 ms on both 4G and 5G, ~20% of 5G requests under 25 ms and none on 4G ([arXiv 2507.18834](https://arxiv.org/html/2507.18834v1), Jul 2025). It gives no p50 or p95. A London study gives 37-150 ms average 5G latency depending on operator and server ([Song et al. 2025](https://par.nsf.gov/servlets/purl/10616440)) `(unverified)`. Opensignal/Ookla p50/p95: **not found.** Planning range: p50 40-100 ms, p95 150-400 ms (my assumption, not sourced). Add TLS and DNS cost on a cold connection (not sourced).
- Hosted LLM latency (Artificial Analysis, snapshots, pages differ by language and date):
  - Gemini 2.5 Flash-Lite non-reasoning: TTFT 0.39 s, ~202 tok/s. Claude 4.5 Haiku non-reasoning: TTFT 0.98 s ([AA comparison](https://artificialanalysis.ai/models/comparisons/claude-4-5-haiku-vs-gemini-2-5-flash-lite)) `(unverified)`. I could not open this page; it came from a snippet.
  - Reasoning variants have TTFT of 5-20 s because thinking tokens count (Gemini 3.5 Flash-Lite 6-10 s, GPT-5.4 nano medium 5-6 s, Claude 4.5 Haiku reasoning ~19 s; [AA](https://artificialanalysis.ai/models/comparisons/gemini-3-5-flash-lite-vs-gpt-5-4-nano-medium)) `(unverified)`. Same AA page shows two different values (490 vs 344 tok/s) for the same model in two language versions, so treat as +/-30%.
  - For classification, use a non-reasoning model or a minimal reasoning setting, or the TTFT will be dominated by thinking.
  - Independent: Haiku 4.5 TTFT ~597 ms ([DEV post](https://dev.to/kunal_d6a8fea2309e1571ee7/5-llm-apis-tested-for-latency-real-data-2026-3e4o)) `(unverified)`.

## 7. The latency model

- On-device: `latency = load (if cold) + prompt_tokens / prefill_rate + output_tokens / decode_rate`
- Cloud: `latency = RTT (+TLS if new) + queue + TTFT_server + output_tokens / rate`
- Example classification call, 300-token prompt, 3 output tokens, Gemma 4 E2B, S26 Ultra: GPU 300/3808 + 3/52 = 0.08 + 0.06 = **0.14 s**. CPU 300/557 + 3/47 = 0.54 + 0.06 = **0.60 s**. On E4B CPU: 300/195 + 3/18 = 1.54 + 0.17 = **1.7 s**. The Google TTFT column is consistent with this model (it equals ~1k tokens / prefill rate), but that is a self-consistency check, not a validation against separate measurements.
- Validation found:
  - [Transferable Latency Prediction (arXiv 2607.21602, May 2026)](https://arxiv.org/abs/2607.21602): a fitted predictor on Pixel 8 / 8 Pro gives R² 0.96-0.97. Moving from Pixel 8 Pro to Pixel 8 gives R² -0.97 (total) without calibration, 0.94 with a "lightweight calibration". This is a learned model, not the simple formula. Message: **the form is fine, the rates must be measured on each device.**
  - Datacenter GPU result from a search snippet: a roofline model has MAPE 57% on prefill and 35-47% on decode, while a fitted model has 9% on prefill ([arXiv 2611.28760](https://arxiv.org/pdf/2611.28760)) `(unverified)`. So do not predict rates from FLOPs and bandwidth; measure them.
  - lm-Meter shows prefill dominates on phones: Pythia 70M to 1.4B raised prefill per input token ~158x versus ~10x for decode ([arXiv 2510.06126](https://arxiv.org/html/2510.06126v1)).
- A validation of the *simple formula* against measured app latency on phones: **not found.**

## 8. How a partner can measure it cheaply

| Tool | What it gives | Notes |
|---|---|---|
| Google AI Edge Gallery (Android/iOS app) | In-app benchmark: TTFT, prefill tok/s, decode tok/s, peak memory, per model and backend | Metrics per third-party guides `(unverified)`. Export to file: not found, copy by hand. Fixed 256/256 tokens in the Beebom run. |
| LiteRT-LM CLI / benchmark | Same metric family as Google's tables | Google blog links the CLI (desktop) and the repo but gives no benchmark instructions. Check the repo. |
| Google AI Edge Portal | Initialisation time, prefill speed, decode speed, peak memory on 120+ Android device types, CPU and GPU | Private preview, allowlist only ([Google Cloud blog](https://cloud.google.com/blog/products/ai-machine-learning/benchmark-llms-on-device-with-ai-edge-portal)). Best fit if the partner can get access. |
| llama.cpp `llama-bench` | Prefill (pp) and decode (tg) tok/s at chosen lengths, CSV/JSON/markdown output | Page returned HTTP 503 here; from prior knowledge, not re-verified `(unverified)`. Runs via adb on Android. |
| ExecuTorch Llama demo / benchmark | Prefill, decode tok/s, TTFT at prompt length 64 | Per Meta/ExecuTorch docs in snippet `(unverified)`. |
| MLC LLM | Prefill/decode stats | Only a custom harness was seen in sources. Stock tooling: not verified. |
| Geekbench AI, AI Benchmark, MLPerf Mobile | General AI scores, not tied to the partner's model | Not checked in this pass. |
| Own app timing (OS clock around the real call) | Real end-to-end latency including tokenisation, load, UI thread | Not in any benchmark app. Needed for a promise. |

One-hour protocol for a partner: 3-5 phones (one low, one mid, one flagship, one iPhone), the real model file, 20 real SMS-length prompts, cold start and warm runs, 5 repeats, then again after 10 minutes of continuous load. Record the time of the first call after app start separately.

## What this means for our tool

- **Device profile from published numbers.** Rows like the Google table above (see `13-device-time-tables.md` for the demo profiles), with prefill, decode, load estimate and peak memory per model/device/backend, plus the formula for a given prompt/output length. Show every result as a range using the band in section 5, with a source link and a "published, not measured" label. It is cheap and it keeps the stand-in honest.
- **Also: a "user supplies own numbers" input on the local endpoint's fact card.** Let the user type prefill tok/s, decode tok/s, load time and RTT measured on their phones. The same formula then runs on those. This makes the tool correct as soon as data exists.
- **Real use: partner measurement first, formula second.** The only validated route is a fitted or calibrated model per device (R² 0.94 after calibration vs negative without). The practical version is: 3-5 phones, the one-hour protocol, feed into the formula, then sample real app traces in a pilot.
- Do not predict from FLOPs and bandwidth (roofline). Evidence on GPUs says it is off by 35-57%.
- Recommend the tool always compares three candidates for a scam checker: encoder classifier (5-30 ms), small LLM with 1-5 output tokens (0.1-2 s, by backend), cloud call (RTT + 0.4-1 s TTFT for non-reasoning). Prefill and cold start decide the second one, not decode.
- Flag in the output: memory (E4B CPU peaks above 3 GB), thermal (-15% to -40%), cold start (10x), Gemini Nano and Apple 4k token limits, and Apple's unpinned model version.

## Unverified or uncertain

- Google's LiteRT-LM tables have no stated prompt length, quantisation, run count or thermal state, and no date on the table pages. The ~1k-token prompt is inferred from the TTFT/prefill ratio.
- The Gemma 4 E2B GPU decode value differs by 1 tok/s between tables (iPhone 56 vs 57).
- Hosted-model numbers (Artificial Analysis) were only seen in search snippets; the AA pages I tried to open returned 404. Values differ between language versions of the same page.
- ExecuTorch Llama 3.2 numbers (OnePlus 12) are from a snippet of a 2024 PR. Arm's ">350 tok/s prefill on S24+" claim is not reconciled with 260.
- Joules per token and % battery for modern small models: not found. arXiv 2609.11940 body could not be read (the PDF fetch returned binary).
- AnTuTu RAM mix, Counterpoint average DRAM, Gemini Nano device names, Apple device requirement: snippets or secondary sources.
- Not found: MLPerf Mobile LLM task; ModernBERT/DistilBERT phone latency; iOS memory limits; Opensignal/Ookla p95 RTT; Qualcomm AI Hub, MediaTek and MLC LLM phone LLM tables; any study comparing published numbers with real-app latency.
- The error band and the RTT planning range are my judgement.

## Sources

- Google LiteRT-LM, Gemma 4: https://developers.google.com/edge/litert-lm/models/gemma-4
- Google LiteRT-LM overview (older models, EmbeddingGemma 2): https://developers.google.com/edge/litert-lm/overview
- Google blog, LiteRT-LM (2026-05-19): https://developers.googleblog.com/en/blazing-fast-on-device-genai-with-litert-lm/
- Google Cloud, AI Edge Portal (2026-05-20): https://cloud.google.com/blog/products/ai-machine-learning/benchmark-llms-on-device-with-ai-edge-portal
- ML Kit Prompt API: https://developers.google.com/ml-kit/genai/prompt/android/get-started
- Apple forum, on-device model limits: https://developer.apple.com/forums/thread/833642
- Sustained load, thermal (arXiv 2603.23640 v2, Jun 2026): https://arxiv.org/html/2603.23640
- Battery price of edge AI (arXiv 2609.11940, Sep 2026): https://arxiv.org/abs/2609.11940
- LLMs in Your Pockets (arXiv 2410.03613 v5): https://arxiv.org/html/2410.03613v5
- lm-Meter (arXiv 2510.06126, Oct 2025): https://arxiv.org/html/2510.06126v1
- Transferable latency prediction (arXiv 2607.21602, May 2026): https://arxiv.org/abs/2607.21602
- Roofline co-design (arXiv 2602.10377; no latency error reported): https://arxiv.org/abs/2602.10377
- Qualcomm AI Hub MobileBERT: https://huggingface.co/qualcomm/Mobile-Bert-Uncased-Google
- MobileBERT paper: https://arxiv.org/abs/2004.02984
- Mobile latency, third-party assessment (arXiv 2507.18834): https://arxiv.org/html/2507.18834v1
- ExecuTorch Llama PR: https://github.com/pytorch/executorch/pull/6434/files
- Artificial Analysis comparison: https://artificialanalysis.ai/models/comparisons/claude-4-5-haiku-vs-gemini-2-5-flash-lite
- AMD, MLPerf Client v1.0: https://www.amd.com/en/developer/resources/technical-articles/2025/unlocking-peak-ai-performance-with-mlperf-client-on-ryzen-ai-.html
- Beebom AI Edge Gallery test: https://gadgets.beebom.com/stories/i-tested-on-device-ai-on-android-and-iphone-results-not-even-close
- AnTuTu RAM mix: https://www.antutu.com/web/news/detail?id=137092
