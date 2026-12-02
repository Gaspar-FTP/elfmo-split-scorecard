# Research 13: published device speed numbers for the two demo profiles

Date of research: 2026-12-01. Desk research only; nothing was run. Companion to `09-on-device-time.md` (formula, error band, caveats), which this note extends.

Marking: a number with a URL beside it was read on that page in this pass. `(secondary)` means it came only from a search-tool summary of a page. `(anecdote)` means a user post, not a benchmark. `carried over` means the row is for another model or chip than the demo stand-in. Error band follows note 09: **2** = published, same chip class and backend; **5** = carried over to another model or chip. Time model: `load (if cold) + prompt_tokens / prefill + output_tokens / decode`.

## Summary

- Demo (a), laptop with an 8B model at 4-bit: one direct row exists for the exact stand-in (Ministral 3 8B Q4_K_M, llama.cpp, Apple M5 Max): 2139 prefill, 71.6 decode tok/s. It is a top-end laptop. For a mainstream Apple laptop and for x86 CPU-only, only 7B/8B Q4_0 rows of other models were found, so those are carried over (band 5).
- Demo (b), phones with a 3B model: no published table for Ministral 3B on a phone was found. Flagship numbers come from Google's Gemma 4 pages and from Qualcomm's Llama 3.2 3B page, both carried over. The mid-range phone has only user posts (Galaxy A35, Galaxy S24 FE), so it is band 5 and low quality.
- Load time is not published for any row below. Treat cold start as unknown and keep it `null` (note 09 section 5 has the 10x cold-start evidence).
- llama-bench excludes model load and uses a short prompt (512 tokens) and 128 generated tokens, so it is warm.

## A. Laptop, about 8B instruct at 4-bit

llama-bench `pp512` = prefill rate, `tg128` = decode rate. All warm (load excluded by the tool).

| Model, quant | Runtime / backend | Chip / device | Prefill tok/s | Decode tok/s | Size | Status | Source |
|---|---|---|---|---|---|---|---|
| Ministral 3 8B Instruct 2512, Q4_K_M (4.83 GiB, 8.49 B params) | llama.cpp, BLAS+Metal, fa on, ngl 99 (build not stated) | MacBook-class M5 Max, 36 GB, binned, 6 threads | 2138.77 | 71.55 | 4.83 GiB file | read, exact stand-in | [gist](https://gist.github.com/selfup/2702d6bbda4472ce165a1050d4d674d3) |
| same | same | M3 Ultra, 96 GB (desktop-class chip) | 1056.49 | 86.99 | same | read | same |
| same, at 4096 context depth | same | M5 Max | 1407.99 | 65.19 | same | read | same |
| llama 7B Q4_0 | llama.cpp Metal, build 8e672ef (2023-11-21) | Apple M2, 10-core GPU | 179.57 | 21.91 | not on page | read, carried over | [llama.cpp discussion 4167](https://github.com/ggml-org/llama.cpp/discussions/4167) |
| llama 7B Q4_0 | same | Apple M1, 8-core GPU | 117.96 | 14.15 | not on page | read, carried over | same |
| llama 7B Q4_0 | same | Apple M3 Pro, 18-core GPU | 341.67 | 30.74 | not on page | read, carried over | same |
| llama 7B Q4_0 | same | Apple M4, 10-core GPU | 221.29 | 24.11 | not on page | read, carried over | same |
| Llama-3.1-8B-Instruct Q4_0 | llama.cpp, CPU, AVX2 (pp: 16 threads, tg: 2 threads) | AMD Ryzen 9 7950X (desktop) | 153.52 | 11.23 | not on page | read, carried over | [ik_llama.cpp discussion 164](https://github.com/ikawrakow/ik_llama.cpp/discussions/164) |
| llama 7B Q4_0 | llama.cpp, CPU, 16 threads | "Strix Halo system" (AMD APU, not named further) | 300.27 | 27.68 | not on page | read, carried over | [llama.cpp discussion 10879](https://github.com/ggml-org/llama.cpp/discussions/10879) |
| llama 7B Q4_0 | llama.cpp, Vulkan (iGPU) | "Intel Core Ultra 200 Series" | 864.99 | 24.37 | not on page | read, carried over; iGPU, not CPU | same |
| Gemma 4 E2B (2.58 GB), quant not stated | LiteRT-LM, CPU | Windows, Intel Lunar Lake | 435 | 30 | 2.58 GB | read; different model | [Gemma 4 page](https://developers.google.com/edge/litert-lm/models/gemma-4) |
| Gemma 4 E4B (3.65 GB), quant not stated | LiteRT-LM, CPU | Windows, Intel Lunar Lake | 173 | 17 | 3.65 GB | read; different model | same |

Notes:
- The M5 Max row is the only one for the demo's own stand-in. Chips are not interchangeable: the same model on M3 Ultra has half the prefill and 20% more decode.
- The 2023 build rows (M1 to M4) are old and come from a different llama.cpp build than the M5 Max run, so do not read the two as a speed trend.
- 7B (6.7 B params) to 8B (8.5 B params) is about 25% more weight to read, so expect decode about 20% lower than the 7B rows at the same chip (my arithmetic, not a source).
- The 7950X decode figure was measured at 2 threads (the page's best-thread choice for tg) and its prefill at 16 threads. It is a desktop chip.
- Not found: a published x86 laptop CPU row for an 8B model at Q4. The Vulkan "Core Ultra 200" row is a series average on an iGPU.
- Model download size and memory: file sizes are from the gist (Ministral 3 8B Q4_K_M 4.83 GiB; 3B 1.99 GiB; 14B 7.67 GiB). Process memory was not published for these rows. `08-model-facts.md` quotes Mistral's own docs at 17 GB for the 8B at fp4, which is higher than the file.
- Load time: not published.

## B. Phones, about 2-4B model at 4-bit

| Model, quant | Runtime / backend | Device / chip | Prefill tok/s | Decode tok/s | TTFT | Peak mem | Size | Status | Source |
|---|---|---|---|---|---|---|---|---|---|
| Gemma 4 E2B, quant not stated | LiteRT-LM GPU | Galaxy S26 Ultra | 3808 | 52 | 0.3 s | 676 MB | 2.58 GB | read, flagship | [Gemma 4 page](https://developers.google.com/edge/litert-lm/models/gemma-4) |
| Gemma 4 E2B | LiteRT-LM CPU | Galaxy S26 Ultra | 557 | 47 | 1.8 s | 1733 MB | 2.58 GB | read | same |
| Gemma 4 E4B | LiteRT-LM GPU | Galaxy S26 Ultra | 1293 | 22 | 0.8 s | 710 MB | 3.65 GB | read | same |
| Gemma 4 E4B | LiteRT-LM CPU | Galaxy S26 Ultra | 195 | 18 | 5.3 s | 3283 MB | 3.65 GB | read | same |
| Gemma 4 E2B | LiteRT-LM GPU | iPhone 17 Pro | 2878 | 56 | 0.3 s | 1450 MB | 2.58 GB | read | same |
| Llama-3.2-3B-Instruct-SSD, w4a16 (self-speculative decoding), context 4096 | Qualcomm GENIE | Snapdragon 8 Elite Gen 5 for Galaxy | not on page | 55.23 | not on page | not on page | not on page | read | [Qualcomm HF](https://huggingface.co/qualcomm/Llama-v3.2-3B-Instruct-SSD) |
| same | GENIE | Snapdragon 8 Elite for Galaxy | not on page | 46.11 | not on page | not on page | not on page | read | same |
| same | GENIEX_QAIRT | Snapdragon 8 Elite for Galaxy | not on page | 44.20 | not on page | not on page | not on page | read | same |
| Llama-3.2-3B-Chat, QNN | Qualcomm QNN | Snapdragon 8 Elite QRD | not on page | about 23.5 | about 0.09 to 2.82 s by prompt length | not on page | not on page | `(secondary)` | search summary of [Qualcomm HF](https://huggingface.co/qualcomm/Llama-v3.2-3B-Chat) (page itself returned 401 here) |
| Gemma 3n E2B int4 (LiteRT) | LiteRT, CPU | Galaxy S24 FE (upper mid-range) | 57.5 | 10.59 | 4.52 s | not given | not given | `(anecdote)`, HN post | [HN item 44044199](https://news.ycombinator.com/item?id=44044199) |
| same | LiteRT, GPU | Galaxy S24 FE | 135.35 | 11.92 | 1.92 s | not given | not given | `(anecdote)` | same |
| Gemma 4 E2B Q4_K_M | PocketPal (llama.cpp), CPU | Galaxy A35 5G, Exynos 1380, 8 GB (mid-range) | not given | 5 to 7 | not given | not given | not given | `(anecdote)`, blog post | [DEV post](https://dev.to/baiju_rajyaguru_a70384dfd/i-ran-gemma-4-on-a-mid-range-android-phone-heres-what-actually-happened-40ge) |
| Gemma 4 E4B Q4_K_M (4.8 GB file) | PocketPal, CPU | Galaxy A35 5G | not given | 3.4 to 3.6 sustained; 4.10 peak | 0.87 s (peak run, short prompt) | not given | 4.8 GB | `(anecdote)` | same |
| Gemma 3n E4B | LiteRT, CPU | Galaxy Z Fold 4 (2022 flagship) | 35.55 | 7.09 | 7.37 s | not given | not given | `(anecdote)` | HN item 44044199 |
| same | LiteRT, GPU | Galaxy Z Fold 4 | 133.40 | 7.95 | 1.96 s | not given | not given | `(anecdote)` | same |
| Ministral 3 3B Instruct 2512, Q4_K_M (1.99 GiB, 3.43 B params) | llama.cpp, BLAS+Metal | M5 Max laptop (not a phone) | 4819.75 | 144.31 | n/a | n/a | 1.99 GiB | read; laptop, for scale only | [gist](https://gist.github.com/selfup/2702d6bbda4472ce165a1050d4d674d3) |

Notes:
- What note 09 already has: Google's LiteRT-LM rows (Gemma 4 E2B/E4B, Gemma 3n, Gemma 3 1B, Qwen2.5-1.5B, Phi-4-mini), the 2024 to 2026 academic baselines and the thermal numbers (-15% to -41% sustained). Qualcomm's Llama 3.2 3B rows, the Galaxy A35 and S24 FE posts, and the Ministral 3B file size are new here.
- The Qualcomm "SSD" variant uses self-speculative decoding, which Qualcomm describes as giving faster token rates, so its decode rate is not comparable with a plain build. A second search summary quoted 49.5 and 57.8 tok/s for the same page family; the values above are the ones read on the Hugging Face page.
- The Qualcomm pages for the non-SSD Llama 3.2 3B and for a Ministral 3B entry on aihub.qualcomm.com returned no rows or 404 when fetched. No Ministral 3B phone number was found.
- Qualcomm's "Response Rate" is defined on the page as the rate after the first token, so it is decode only.
- No source gives an actual mid-range phone benchmark table. Mid-range figures are user posts with one unit each, unknown thermal state, and different apps. Use them for order of magnitude only (decode 5 to 12 tok/s for a 2B-effective model, prefill 57 to 135 tok/s on the S24 FE).
- Ministral 3B (3.43 B params, 1.99 GiB at Q4_K_M) is larger than Gemma 4 E2B (about 2B effective, 2.58 GB file) and smaller than E4B in compute terms. Gemma 4 E2B rows are therefore an optimistic bound and E4B rows a conservative one for Ministral 3B. That is my judgement.
- Load time and download time: Google's pages give TTFT only; Qualcomm's give none. Not published.

## Suggested error bands

- Exact stand-in, same chip class and backend as the row (Ministral 3 8B on an Apple M5-class laptop under llama.cpp Metal): band 2.
- Any other chip, any other model, any phone row, any user post: band 5. Mark cold start unknown.
- Phones in sustained use: subtract 15% to 40% (note 09 section 4).

## Ready-to-paste `device` lists

Demo (a): local stand-in Ministral 8B on a laptop. Prefill and decode are from the cited row; `load_s` is null because no source publishes it. `download_mb` is the published GGUF file size (4.83 GiB = 4946 MB).

```json
[
  {"class": "laptop_apple_high_end", "label": "Apple M5 Max laptop, Ministral 3 8B Q4_K_M, llama.cpp Metal", "download_mb": 4946, "memory_mb": null, "prefill_tok_per_s": 2139, "decode_tok_per_s": 71.5, "load_s": null, "band": 2, "basis": "published: Ministral 3 8B Instruct 2512, Q4_K_M, llama.cpp (BLAS+Metal), Apple M5 Max 36 GB binned, warm (llama-bench pp512/tg128)", "source": "https://gist.github.com/selfup/2702d6bbda4472ce165a1050d4d674d3", "not_modelled": ["cold load time", "process memory", "battery and thermal throttling", "prompts longer than 512 tokens (prefill falls to 1408 at 4096 depth)", "other apps running"]},
  {"class": "laptop_apple_mainstream", "label": "Apple M2 laptop, 8B at 4-bit, llama.cpp Metal", "download_mb": 4946, "memory_mb": null, "prefill_tok_per_s": 180, "decode_tok_per_s": 18, "load_s": null, "band": 5, "basis": "published: llama 7B Q4_0, llama.cpp Metal build 8e672ef, Apple M2 10-core GPU, warm (pp512 179.57, tg128 21.91); carried over to Ministral 8B, decode lowered about 20% by my size arithmetic (7B to 8.5B parameters)", "source": "https://github.com/ggml-org/llama.cpp/discussions/4167", "not_modelled": ["cold load time", "process memory", "newer llama.cpp builds", "thermal throttling", "other apps running"]},
  {"class": "laptop_cpu", "label": "x86 CPU-only laptop, 8B at 4-bit, llama.cpp", "download_mb": 4946, "memory_mb": null, "prefill_tok_per_s": 153, "decode_tok_per_s": 11, "load_s": null, "band": 5, "basis": "published: Llama-3.1-8B-Instruct Q4_0, llama.cpp CPU AVX2, AMD Ryzen 9 7950X desktop, warm (pp512 153.52 at 16 threads, tg128 11.23 at 2 threads); carried over to Ministral 8B and to a laptop chip", "source": "https://github.com/ikawrakow/ik_llama.cpp/discussions/164", "not_modelled": ["laptop power and thermal limits (desktop chip used)", "cold load time", "process memory", "iGPU or NPU offload"]}
]
```

Demo (b): local stand-in Ministral 3B as a phone model. `download_mb` is the published Ministral 3 3B Q4_K_M file (1.99 GiB = 2038 MB). Flagship uses the Gemma 4 E4B GPU row as a conservative bound for a 3.4 B dense model (E2B GPU would give 3808 and 52); decode 46 is Qualcomm's Llama 3.2 3B figure, so the entry mixes two sources and says so. Mid-range rests on user posts.

```json
[
  {"class": "phone_flagship", "label": "Flagship Android phone (Snapdragon 8 Elite / Galaxy S26 class), 3B at 4-bit, GPU/NPU", "download_mb": 2038, "memory_mb": null, "prefill_tok_per_s": 1293, "decode_tok_per_s": 46, "load_s": null, "band": 5, "basis": "published, carried over to Ministral 3B: prefill from Gemma 4 E4B, LiteRT-LM GPU, Galaxy S26 Ultra (conservative bound; E2B is 3808); decode from Llama-3.2-3B-Instruct-SSD w4a16, Qualcomm GENIE, Snapdragon 8 Elite for Galaxy (46.11, self-speculative decoding); warm; no Ministral 3B phone number found", "source": "https://developers.google.com/edge/litert-lm/models/gemma-4 ; https://huggingface.co/qualcomm/Llama-v3.2-3B-Instruct-SSD", "not_modelled": ["cold load time", "process memory (Gemma 4 pages show 0.7 to 3.3 GB by backend)", "sustained-load throttling of 15% to 40%", "OS background limits on SMS handling", "battery"]},
  {"class": "phone_midrange", "label": "Mid-range Android phone (Exynos 1380 / Galaxy A35 class), 3B at 4-bit, CPU", "download_mb": 2038, "memory_mb": null, "prefill_tok_per_s": 57, "decode_tok_per_s": 5, "load_s": null, "band": 5, "basis": "user posts, carried over to Ministral 3B: decode 5 tok/s is the low end of 5 to 7 for Gemma 4 E2B Q4_K_M on Galaxy A35 (PocketPal, CPU); prefill 57.5 is Gemma 3n E2B int4 on Galaxy S24 FE CPU (upper mid-range); not benchmarks, one unit each, thermal state unknown", "source": "https://dev.to/baiju_rajyaguru_a70384dfd/i-ran-gemma-4-on-a-mid-range-android-phone-heres-what-actually-happened-40ge ; https://news.ycombinator.com/item?id=44044199", "not_modelled": ["cold load time", "process memory", "thermal throttling and RAM pressure (the A35 post says both matter)", "a 3.4 B dense model is larger than E2B, so real speed is probably lower", "OS background limits"]}
]
```

## Unverified or uncertain

- No page read gives Ministral 3B on any phone, or load time for any row.
- Mid-range numbers are single-unit user posts; the HN prefill unit is garbled in the original (marked `sec tokens/s`) and was read as tok/s.
- The 2023 Apple build (8e672ef) is old; the M5 Max gist does not state its llama.cpp build.
- The Qualcomm 3B Chat figure (23.5 tok/s, TTFT 0.09 to 2.82 s) is from a search summary only.
- The x86 laptop CPU row is a desktop chip. The "Strix Halo system" and "Core Ultra 200 Series" rows are not named laptops.
- The flagship JSON entry combines a prefill rate from one model and a decode rate from another. Band 5 is meant to cover that.

## Sources

- https://gist.github.com/selfup/2702d6bbda4472ce165a1050d4d674d3 (read)
- https://github.com/ggml-org/llama.cpp/discussions/4167 (read)
- https://github.com/ggml-org/llama.cpp/discussions/10879 (read)
- https://github.com/ikawrakow/ik_llama.cpp/discussions/164 (read)
- https://developers.google.com/edge/litert-lm/models/gemma-4 (read)
- https://huggingface.co/qualcomm/Llama-v3.2-3B-Instruct-SSD (read)
- https://huggingface.co/qualcomm/Llama-v3.2-3B-Chat (search summary only; 401 on fetch)
- https://news.ycombinator.com/item?id=44044199 (read; user posts)
- https://dev.to/baiju_rajyaguru_a70384dfd/i-ran-gemma-4-on-a-mid-range-android-phone-heres-what-actually-happened-40ge (read; blog post)
- https://arxiv.org/html/2605.27435 (read; Snapdragon 8 Gen 3, llama.cpp b7588, Q4_0 Llama-3.2-3B and 3.1-8B; the text gives operator latencies but no tok/s, so not used for numbers)
