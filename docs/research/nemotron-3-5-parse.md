# NVIDIA Nemotron 3.5 Parse: capability and runtime review

**Research snapshot:** 2026-11-30

**Scope:** public-source review only. No model weights were downloaded and no local inference or GPU benchmark was run.

## Assessment

Keep Nemotron 3.5 Parse in the local quality-test cohort, but do not select it from public evidence alone. Its useful combination is a small 0.631B-parameter image parser, structured block classes and coordinates, multilingual tokenization, and documented multi-pass and speculative-inference paths. The ParseBench-2 paper snapshot reports 73.5 and seventh place among nine open-weight configurations; the current benchmark-owner leaderboard lists 73.44 at position 8 in its displayed ranking. Its table/chart results are weaker than its text and formatting results. These rankings are benchmark-specific snapshots, and neither ParseBench version measures our complete PDF→DOCX contract.

It is a good candidate for a controlled comparison where runtime efficiency matters. The remaining gaps are substantial for eOCR: no real-document Russian/English/Simplified-Chinese/Traditional-Chinese comparison, no formula accuracy score or documented OMML output, no signature-specific detection evidence, no technical-drawing benchmark, no source-vector retention, and no RTX 5090 measurements.

## Model and inference contract

Nemotron is a page-image parser, not a PDF parser. The application renders each PDF page to RGB and sends the page image with task-control tokens. NVIDIA's sample renderer uses 150 DPI, while the model card recommends at most 1664×2048 pixels. The model does not consume a PDF text layer, page objects, or embedded vectors. The sample helper returns one result per page and explicitly leaves cross-page table continuation and document-wide reading order to downstream code. [Model card and PDF example](https://huggingface.co/nvidia/Nemotron-3.5-Parse)

The documented architecture is:

1. Dynamic rectangular NaViT image preprocessing.
2. C-RADIOv4-SO400M vision encoder.
3. A 1D-convolution and normalization adapter that compresses the visual sequence.
4. A 10-layer mBART causal visual-prefix decoder, with 16 query heads and 8 key/value heads.
5. A multilingual 72,505-entry tokenizer that serializes text, semantic classes, and normalized bounding boxes.

The model card lists 630,800,496 unique trainable parameters, including the bundled one-step MTP head. The target checkpoint file is 2.52 GB in the Hub repository. The optional DFlash2 drafter is 89.3M parameters. [Architecture, inputs and outputs](https://huggingface.co/nvidia/Nemotron-3.5-Parse)

The published training-data disclosure describes millions of image/text items from document, table, and layout datasets, including rendered digital documents, scientific papers, PDFs, Wikipedia-style pages, and synthetic renders. Labels combine automated OCR/layout annotation, third-party OCR, synthetic generation, and human labeling. The model card warns that performance can vary on low-resolution or blurred scans, handwriting, decorative fonts, dense tables, unusual layouts, unsupported scripts, and heavy compression artifacts. The dataset inventory is broad but not a complete source-by-source accounting.

The default task prefix requests boxes, semantic classes, Markdown-style formatting, and text inside pictures. The resulting token stream is postprocessed into blocks with class, normalized box, pixel box, text, and rendered content. HTML table output preserves merged cells; alternate postprocessing can emit hierarchical JSON or CSV. The pipeline must keep class and coordinate tokens intact until postprocessing.

### Fine-tuning and public training assets

NVIDIA has published a NeMo-based SFT/RLVR adaptation recipe and three synthetic datasets: 9.98M charts, 1M tables, and 7.9M multilingual OCR pages. The datasets are tagged CC-BY-4.0; the reference training workflow uses Linux/GPU containers and reports one H200 per stage. This creates a credible follow-up route if the base model underperforms on eOCR terminology, layouts, or scripts, but the examples are synthetic and do not establish Russian technical-document quality. Any adapted weights would be a new pinned artifact that needs the same representative quality comparison; the adaptation recipe's reported gains are not transferable evidence. [NVIDIA release and fine-tuning guide](https://huggingface.co/blog/nvidia/building-on-nemotron-35-parse-open-data-fine-tunin) · [NeMo adaptation workflow](https://github.com/NVIDIA-NeMo/Nemotron/blob/main/docs/nemotron/parse/index.md) · [multilingual dataset](https://huggingface.co/datasets/nvidia/OCR-Synthetic-Multilingual-v2) · [table dataset](https://huggingface.co/datasets/nvidia/Synthetic-Tables-V1) · [chart dataset](https://huggingface.co/datasets/nvidia/Synthetic-Charts-V1)

### Passes and accuracy/throughput tradeoff

| Mode | Work | ParseBench-1 score | H200 DFlash2 pages/s |
|---|---|---:|---:|
| Single | Parse the full page once | 72.74 | 18.57 |
| Double | Parse, then re-read predicted table/chart crops | 74.92 | 14.60 |
| Triple | Add a separate detection request; refine the union of detector and parser table/chart crops | 75.20 | 13.49 |

The scores use NVIDIA's ParseBench-1 pipeline and are not newly measured by the H200 timing run. The timing run uses one H200, BF16, 2,078 prepared page images, three full-set trials, and high concurrency (512/128/256 for single/double/triple). It includes HTTP, queueing, and dependent crop preparation; it excludes PDF rendering, startup, warmup, output writing, and final rendering. It is therefore not a single-document latency result or PDF→DOCX throughput. [NVIDIA timing protocol and completion counts](https://huggingface.co/nvidia/Nemotron-3.5-Parse/blob/main/reference/dflash2-passes/README.md)

The H200 run also distinguishes processed from fully completed pages: 18.57/14.60/13.49 processed pages/s correspond to 18.29/14.33/13.24 fully completed pages/s. Only 2,047–2,051 of 2,078 single-pass pages, 2,039–2,041 double-pass pages, and 2,038–2,043 triple-pass pages completed under the output cap. Token-limited pages must be treated as incomplete and retried or surfaced to the caller; a pages/s headline alone hides this failure mode. The chosen profile uses native vLLM TP1, FlashAttention-3, async scheduling, chunked prefill, and full-decode CUDA graphs, with 16,384 maximum context. These serving choices are part of the measured implementation and matter for an exhaustive runtime proof.

A separate NVIDIA native single-pass benchmark, published on 2026-11-26, exposes the base-versus-DFlash2 tradeoff at low and high concurrency:

| Concurrent page requests | Base, pages/s | DFlash2, pages/s | Reported gain |
|---:|---:|---:|---:|
| 1 | 0.5385 | 4.1042 | 7.62× |
| 512 | 13.4802 | 20.4409 | 1.52× |

This is a vendor H200/BF16 measurement on the same 2,078 prepared ParseBench images with an 8,744-token cap. The timer includes preprocessing, prefill, decode, refill and drain, but excludes model startup, image loading, warmup, output serialization and HTTP; token-capped outputs remain in the result. Nemotron 3.5 uses the median of three trials, while Parse 2.0 uses one trial. This is single-pass inference, separate from the HTTP single/double/triple-pass table above, and cannot be treated as RTX 5090, PDF-ingestion, or PDF→DOCX performance. The large low-concurrency speedup makes DFlash2 particularly worth measuring for local interactive use, while adding speculative proposal/verification behavior to the proof perimeter. [NVIDIA measurement notes](https://huggingface.co/datasets/nvidia/Nemotron-Parse-Blog-Assets/blob/main/measurement-notes.md) · [NVIDIA announcement](https://huggingface.co/blog/nvidia/building-on-nemotron-35-parse-open-data-fine-tunin)

The published crop merge may retain differing whole-page and crop hypotheses, so duplicate or overlapping table/chart candidates can appear. NVIDIA documents a guarded merge policy that selects one hypothesis at a possible accuracy cost. This interaction should be made explicit in our structural validation and DOCX-placement rules.

## Public quality evidence

### ParseBench-1: model-author result

NVIDIA reports 75.20 for triple-pass with detector/parser region union on 2,078 pages: Table 84.67, Charts 64.40, Content Faithfulness 87.96, Semantic Formatting 68.28, and Visual Grounding 70.67. The model card compares this to LightOnOCR-3-4B at 75.10, LightOnOCR-3-0.8B at 74.60, MinerU2.5-Pro-2605 at 72.78, and PaddleOCR-VL-1.6 at 67.43. The values were not all produced in a shared independent rerun; each model's published score and throughput source/configuration must remain distinct. [NVIDIA ParseBench results and category scores](https://huggingface.co/nvidia/Nemotron-3.5-Parse)

### ParseBench-2: newer benchmark-owner comparison

The ParseBench-2 paper was submitted to arXiv on 2026-11-12. The benchmark evaluates 4,317 pages from 2,645 source documents in 13 collections across text, formatting, tables, charts, visual grounding, and forms. It adds targeted difficult cases for changed table values/header associations, strikethrough, and empty form fields. The benchmark uses the same evaluation pipeline/scoring code across systems; open-weight models use their own prompt or pipeline. Its 95% confidence intervals resample source-document groups and describe document-sampling variation, not repeated-run variance; each configuration was run once. [Paper](https://arxiv.org/abs/2611.17400) · [published per-document results and replay instructions](https://huggingface.co/datasets/llamaindex/ParseBench-2-results)

| Open-weight rank | Model/configuration | Overall | Text | Formatting | Tables | Charts | Visual grounding | Forms |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | Infinity-Parser2 Pro | 77.1 | 85.6 | 78.8 | 86.2 | 55.6 | 82.4 | 74.0 |
| 2 | LightOnOCR-3 4B | 77.0 | 84.1 | 81.6 | 78.2 | 62.9 | 80.5 | 75.0 |
| 3 | Chandra 2 | 76.2* | 77.2 | 88.8 | 85.5 | 62.5 | 69.6 | 73.7* |
| 4 | LightOnOCR-3 0.8B | 75.9 | 81.0 | 80.9 | 78.6 | 61.2 | 79.2 | 74.4 |
| 5 | MinerU2.5-Pro | 75.6* | 76.6 | 79.0 | 80.6* | 64.0 | 82.2 | 71.1 |
| 6 | Infinity-Parser2 Flash | 74.4 | 80.8 | 78.3 | 75.4 | 56.6 | 81.4 | 73.8 |
| **7** | **Nemotron Parse 3.5** | **73.5** | **81.2** | **82.1** | **69.5** | **60.1** | **76.4** | **71.4** |
| 8 | PaddleOCR-VL 1.6 | 70.3 | 73.5 | 79.4 | 73.0 | 57.5 | 70.1 | 68.1 |
| 9 | Qwen3.8 27B | 61.6 | 81.6 | 77.3 | 36.7 | 41.3 | 63.5 | 69.0 |

The paper's Table 20 reports Nemotron at 73.5, seventh among nine open-weight configurations in that paper snapshot; the model's submitted evaluation record gives 73.44 before rounding. The current benchmark-owner Hugging Face leaderboard displays 73.44 at rank 8 in its current listing (checked 2026-11-30), following several later submissions. Do not use the paper's 7/9 as the current leaderboard position. The result output bundle is published at revision 23bfeda85210ab620b6302562aaa83c4927bff9e. Do not compare this score numerically with ParseBench-1's 75.20: the benchmark version, pages, dimensions, annotations, and severity-aware scoring differ. In the paper snapshot, Nemotron's text and formatting are competitive. Its table score (69.5) is second-lowest, above only Qwen3.8's 36.7, and its chart score is below four of the six higher-ranked systems. Confidence bounds and one-run evaluation prevent treating small rank gaps as definitive. [ParseBench-2 Table 20](https://www.parsebench.ai/parsebench-2.pdf) · [current official leaderboard](https://huggingface.co/datasets/llamaindex/ParseBench-2) · [pinned Nemotron result bundle](https://huggingface.co/datasets/llamaindex/ParseBench-2-results/tree/23bfeda85210ab620b6302562aaa83c4927bff9e/results/nemotron_parse_3_5_sdk)

The asterisks on Chandra 2 and MinerU2.5-Pro in the table mean their scores include pages that failed operationally and were scored as zero.

ParseBench-2 covers forms and document structure but not the eOCR acceptance targets as a complete set. It does not score editable DOCX/OMML, source-vector reuse, raster signature inclusion, or our full reading-order/layout invariants.

### Other public parsing evaluations

| Source | Nemotron result | What it adds | Limits |
|---|---|---|---|
| Datalab Omni Parse Bench | Headline 82.3; Text 73.7; Tables 82.7; Layout 90.5 | 16,288 yes/no tests on 2,937 pages, with public test provenance and a code-only scorer. The high layout score is another signal that its block/box output can be useful. | It is a different score family and cannot be compared with ParseBench. The benchmark says most rows regrade saved predictions; Nemotron is not listed among its fresh re-runs, so treat this row as a re-score of stored output unless the run notes say otherwise. It measures recall of tested claims, is English-heavy, has no multi-page structure, and says differences under one point are not meaningful. Some tests are tagged as math, but tags only slice results and do not define a formula-accuracy metric. |
| NVIDIA full500 release regression | After released table postprocessing: 74.49 overall, 83.38 table quality, 66.10 layout-class F1, 93.36 table recall, 74.01 picture recall | A fixed 500-page subset of OmniDocBench v1.5 with 250 table and 250 picture/figure pages; raw predictions, termination reasons, and per-page results are published. This helps reveal layout and picture-detection weaknesses. | NVIDIA explicitly labels this a portable layout_lite harness, not official OmniDocBench TEDS or ParseBench. The 74.49 score changes table serialization after inference; raw model predictions are unchanged. The underlying model is pinned to revision dca5b2df89d00a671509204501d8f1f379d5e94f (weights SHA-256 81dd7609c589f3694ce75520c25af5010953231358de6aec4d03e8c6aac787e9). The one H100 80GB BF16 MTP run used concurrency 128 and 16 warmups; 19/500 pages hit the 8,744-token cap and two Table bodies were malformed. Do not compare its aggregate with official OmniDocBench. |

The current MDPBench owner leaderboard includes the target languages and reports Russian and Traditional-Chinese breakdowns for several models, but does not list Nemotron 3.5 Parse. Therefore its synthetic MOSCAR coverage is the only located script-specific Russian/Chinese result, and that evidence remains weak for real pages. [Datalab leaderboard and scoring notes](https://github.com/datalab-to/omni_parse_bench/blob/main/README.md) · [NVIDIA full500 protocol and artifacts](https://huggingface.co/nvidia/Nemotron-3.5-Parse/blob/main/reference/parse_3_5/README.md) · [MDPBench owner leaderboard](https://github.com/Yuliang-Liu/MultimodalOCR/blob/main/MDPBench/README.md)

### Russian, English, and Chinese evidence

NVIDIA reports MOSCAR results across synthetic, simply rendered text pages:

| Script group | Pages | Character-bag F1 | CER |
|---|---:|---:|---:|
| Cyrillic | 597 | 99.69 | 0.89 |
| Latin | 5,040 | 99.53 | 0.79 |
| Han (Simplified) | 50 | 99.50 | 1.05 |
| Han (Traditional) | 100 | 99.68 | 0.54 |

This establishes basic script coverage, not real-document Russian/English/Chinese performance. Character-bag F1 ignores character order, and the Chinese samples are small. These figures should be treated as a capability signal only, not as target-language acceptance data. The multilingual benchmark page itself cautions that the scores do not predict quality on complex scans or degraded pages. [MOSCAR script results and caveats](https://huggingface.co/nvidia/Nemotron-3.5-Parse)

No model-specific MDPBench row with Russian and Traditional-Chinese scores was found in the reviewed public sources. ParseBench-2 describes its collection as including scanned, multi-column, multilingual, and handwritten pages, but does not publish Nemotron's language-specific quality on our target scripts in its main comparison.

## Fit to the eOCR output contract

| eOCR requirement | Public evidence | Assessment |
|---|---|---|
| Russian and English printed text | Cyrillic and Latin synthetic MOSCAR rows; ParseBench-2 has general text scores | Promising script coverage; real technical-document accuracy is unverified |
| Simplified and Traditional Chinese | Han script MOSCAR rows with 50/100 synthetic pages | Coverage is demonstrated; robust document quality is unverified |
| Mathematical formulas editable in Word | Tokenizer includes a Formula class; no dedicated formula score or documented formula-to-LaTeX/OMML guarantee was found | Do not infer formula fidelity from region detection; a formula quality test and fallback crop are required |
| Reading order and layout | Serialized output has semantic classes and coordinate boxes; benchmark includes visual grounding | Useful structured interface, but cross-page reading order/table continuation is explicitly outside the sample helper |
| Technical graphics | Table/chart crop refinement and text-in-picture option; ParseBench-2 charts 60.1 | No engineering drawing or schematic benchmark; visual content remains an image region unless another stage handles it |
| Preserve original vectors | Input is an RGB page image | Cannot preserve vector/source objects by itself; the PDF layer must extract and reuse original objects before/alongside raster OCR |
| Detect signatures and insert as raster | No Signature class or signature-specific score found in the published model-card token/class inventory and benchmarks | Unproven; a separate detector or a controlled eOCR validation is needed |
| All PDF types | Supports rendered page images, including scan-like pages; no PDF-native input contract | Pair with PDF text/object extraction for born-digital pages and source graphics; use the model as the visual recovery path |

## GPU and deployment evidence

NVIDIA documents Linux, BF16, Transformers and vLLM as reference routes, with H100/H200 benchmark hardware. The repository documents native vLLM DFlash2 support: the drafter is bundled as a separate model directory and the documented server command selects it with `--speculative-config`; the recipe does not require installing the earlier model-specific serving plugin. MTP is bundled in the target checkpoint. The Transformers path loads upstream custom model code with remote-code execution enabled, and the vLLM command also requests `--trust-remote-code`; pin an immutable repository revision and audit the source before deployment. [Model card and serving recipe](https://huggingface.co/nvidia/Nemotron-3.5-Parse) · [DFlash2 profiles](https://huggingface.co/nvidia/Nemotron-3.5-Parse/blob/main/reference/dflash2-passes/README.md)

NVIDIA's separate NIM documentation reports BF16 memory after startup and warmup of roughly 4.3–5.18 GiB at batch capacity 1 across A10G/A100/H100 NVL/L40S/RTX PRO 6000 Blackwell/GB200. At batch 128 it reports about 34.6–35.3 GiB on most of those devices; A10G batch 64 uses 19.37 GiB. The docs caution that inference-time memory may exceed the startup/warmup measurement. These are NIM-only measurements and must not be substituted for vLLM or Transformers timings.
For context on that same NIM service, its current performance page reports the exact H100 NVL profile as 1.58 completed pages/s at concurrency 1 (P50 0.47 s) and 12.44 pages/s at concurrency 128 (P50 7.61 s). The separate Build.NVIDIA Photon Engine model card reports 14.21 pages/s without identifying the exact GPU/configuration on that result row. The difference is not explained by the cited docs, so retain both as distinct vendor profiles and do not treat 14.21 as the NIM service's reproducible H100 result. ([NIM benchmark settings](https://docs.nvidia.com/nim/ingestion/parse/latest/performance.html) · [Photon Engine model card](https://build.nvidia.com/nvidia/nemotron-3.5-parse/modelcard))

NVIDIA's current NIM support matrix does **not** list GeForce RTX 5090; it lists A100 80GB, A10G, GB200, H100 NVL, L40S and RTX PRO 6000 Blackwell Server Edition. The official NIM package therefore has no declared support for our GeForce 5090 profile. The upstream vLLM route may still run there, but the model card only names H100/H200 benchmark hardware and publishes no RTX 5090 run; treat that route as an experiment, not a supported deployment claim. [NIM support matrix](https://docs.nvidia.com/nim/ingestion/parse/latest/support-matrix.html) · [NIM memory/performance measurements](https://docs.nvidia.com/nim/ingestion/parse/latest/performance.html)

**RTX 5090 status:** no official RTX 5090 latency, throughput, VRAM, or full-run evidence was found, and the current NVIDIA NIM support matrix omits this GPU. NIM's small-batch memory numbers on other GPUs do not establish 5090 compatibility or headroom. Its documented batch-128 profile exceeds 32 GB on comparable NIM configurations. The upstream vLLM path, memory headroom, concurrency behavior and full page route on a 5090 remain a required local GPU test.

The H200 multi-pass headline is high-concurrency prepared-page throughput, not expected single-document latency. The separate native single-pass H200 table gives a more relevant low-concurrency signal (DFlash2 4.1042 pages/s at concurrency 1), but still excludes HTTP and PDF→DOCX work and is not measured on a 5090. A separate NIM single-request result reports H100 NVL P50 0.47 s and RTX PRO 6000 Blackwell P50 0.46 s; this is another serving stack and does not measure PDF rendering or triple-pass full-document work. None supplies reliable RTX 5090 P50/P95 or eOCR full-pipeline performance.

### License

The model weights, NVIDIA source code, and documentation use the custom OpenMDW-1.1 terms; the tokenizer is separately MIT-licensed. OpenMDW grants free rights to use and redistribute the Model Materials and does not restrict generated outputs, but redistributions must retain the license and applicable notices. It includes a termination clause for certain patent/copyright suits, supplies the materials without warranty, and assigns third-party-rights diligence to the user. This is not an Apache/MIT model-weight license, so product distribution should preserve the exact license and notices and receive the project's usual legal review. Separately installed dependencies and NVIDIA's portable ParseBench pipeline have their own notices/licenses. [OpenMDW-1.1](https://openmdw.ai/license/1-1/) · [model/tokenizer terms](https://huggingface.co/nvidia/Nemotron-3.5-Parse)

## Lean→Rust and full-runtime proof feasibility

### Helpful properties

- Architecture, model weights, tokenizer, reference parser, postprocessing, and documented serving examples are publicly downloadable.
- The output has an explicit serialized boundary with block classes and normalized coordinates, making parsing, coordinate range checks, block counting, and PDF↔DOCX geometric validation good candidates for a Lean specification.
- The parameter count and published resolution/output caps give useful inputs for a resource model once exact batch, pass, crop, and generation configurations are frozen.
- Current vLLM DFlash2 serving no longer depends on the earlier model-specific plugin path described by older deployment notes.

### Main proof barrier

The requested proof perimeter includes the whole inference runtime and GPU kernels. The public source is not a Lean-authored or Rust-native runtime: model execution is through custom Transformers/PyTorch or vLLM code, with CUDA kernels selected by backend and hardware. NVIDIA also advertises a native CUDA Photon Engine in its Build/NIM model card; the reviewed public documents do not enumerate that engine's kernel dispatch or provide a verified implementation artifact. The path includes dynamic image preprocessing, a SO400M vision encoder, convolution/normalization adapter, mBART attention/MLP layers, tokenization and autoregressive decoding; optional MTP/DFlash2 changes the generation path. The multi-pass parser adds asynchronous requests, detection, crop generation, merging, and partial-output handling.

To prove that entire path, the team would need to pin model revision, framework/runtime versions, BF16 behavior, image shapes, concurrency, pass mode, token cap, crop schedule, and kernel dispatch; then either formally verify the exact kernels against a Lean execution model or implement the kernels and orchestration in the proof-producing Lean→Rust path. A wrapper proof around an HTTP/vLLM call would not prove these kernels or their resource use. No public Lean proof or Rust inference implementation was found.

For tight time/memory bounds and a proof of no unnecessary work, static architecture alone is insufficient. The bounds must include dynamic visual-token count, generated output length (up to the configured cap), selected crops, speculative acceptance, batch/concurrency, and backend memory allocator behavior. DFlash2 adds the drafter, proposal acceptance/rejection, and fallback path to that proof; omitting speculation from an initial verified implementation would reduce this surface, at the cost of the measured acceleration. A useful prototype would first fix one page shape and single-pass/non-speculative path, enumerate the selected kernels, prove the model-level operation schedule, and separately validate the refinement from that schedule to the pinned runtime. This is a high-risk, substantial verification project; its smaller parameter count does not make the GPU proof boundary small.

This is a static feasibility assessment, not the post-quality comparison requested by issue #24. It must not be used to choose Nemotron over a model that performs better on the representative eOCR corpus.

This review is not an exhaustive kernel inventory: public documentation does not enumerate every vLLM/PyTorch kernel selected for the target GPU and every dynamic shape. That inventory requires a frozen software/hardware profile and source/dispatch tracing before any proof plan can claim complete inference-runtime coverage.

## Recommendation and unresolved evidence

1. Keep Nemotron 3.5 Parse as a local comparison candidate because it has a strong structured output contract, small parameter count, and published optimized inference paths.
2. Do not rank it as a quality leader from its ParseBench-1 75.20 headline. The newer ParseBench-2 result is 73.5 and places it seventh of nine open-weight configurations, with notably weaker table quality; still, its results are not statistically decisive across every close pair.
3. Do not use the MOSCAR synthetic script results as evidence that Russian, English, or Chinese technical PDFs meet product thresholds.
4. Score it only in the full eOCR pipeline after local quality testing: PDF-native text/vector extraction, OCR routing, signature detection/raster reuse, formula-to-OMML plus fallback, cross-page reading order, DOCX layout validation, and GPU/host memory.
5. If quality survives the local comparison, assess the frozen vLLM/Transformers kernel path against the full Lean proof requirement before considering it for production.

The public evidence cannot supply the accepted eOCR weighted score: formulas, signatures, source-graphics preservation, full PDF→DOCX geometry, and actual RTX 5090 latency/memory are not covered by a common dataset/protocol.

## Sources

- [Nemotron 3.5 Parse model card, code inventory, output schema and benchmarks](https://huggingface.co/nvidia/Nemotron-3.5-Parse)
- [Nemotron 3.5 Parse vLLM serving guide](https://huggingface.co/nvidia/Nemotron-3.5-Parse/blob/main/docs/serving.md)
- [Nemotron tokenizer/class inventory](https://huggingface.co/nvidia/Nemotron-3.5-Parse/blob/main/tokenizer_config.json)
- [Nemotron DFlash2 pass-mode throughput protocol](https://huggingface.co/nvidia/Nemotron-3.5-Parse/blob/main/reference/dflash2-passes/README.md)
- [NVIDIA native single-pass DFlash2 measurement notes](https://huggingface.co/datasets/nvidia/Nemotron-Parse-Blog-Assets/blob/main/measurement-notes.md)
- [NVIDIA fine-tuning release and NeMo adaptation recipe](https://huggingface.co/blog/nvidia/building-on-nemotron-35-parse-open-data-fine-tunin) · [NeMo Parse adaptation workflow](https://github.com/NVIDIA-NeMo/Nemotron/blob/main/docs/nemotron/parse/index.md)
- [NVIDIA NIM performance and memory](https://docs.nvidia.com/nim/ingestion/parse/latest/performance.html)
- [NVIDIA NIM GPU support matrix](https://docs.nvidia.com/nim/ingestion/parse/latest/support-matrix.html)
- [ParseBench-2 paper](https://arxiv.org/abs/2611.17400) and [publisher PDF](https://www.parsebench.ai/parsebench-2.pdf)
- [ParseBench-2 published inference outputs](https://huggingface.co/datasets/llamaindex/ParseBench-2-results)
- [OpenMDW-1.1 license](https://openmdw.ai/license/1-1/)
- [NVIDIA Build model card: Photon Engine results](https://build.nvidia.com/nvidia/nemotron-3.5-parse/modelcard)
- [Current ParseBench-2 leaderboard](https://huggingface.co/datasets/llamaindex/ParseBench-2)
