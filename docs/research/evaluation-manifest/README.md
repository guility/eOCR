# Full-pipeline evaluation run manifest

This folder contains the pre-registration template for issue [#26](https://github.com/guility/eOCR/issues/26). It is preparation only: no images were fetched or reviewed here, and no container, GPU, model, or DOCX renderer was run.

## Before any scored run

1. Follow the fetch and build steps in [corpus README](../../corpus/README.md) and [DocLayNet candidate notes](../../corpus/doclaynet-candidates.md). Review every selected source page and annotation; record corrections and evidence before scoring.
2. Generate and audit the authored multipage PDF/PAGE fixtures in the corpus container. Preserve document-level pilot/holdout assignments and do not treat derived scan pages as independent source documents.
3. Copy `run-template.yaml` to an immutable run record. Resolve every `null` field, pin model/runtime/container revisions by immutable digest, and store the fully resolved configuration with raw outputs.
4. Keep model-specific prompts, preprocessing, and backend settings as explicit route configuration. Do not change them after the pilot calibration is frozen. Treat each precision, speculative decoding, or backend choice as a separate route.
5. Use the pilot split to calibrate latency/memory budgets and the absolute cutoff. Freeze these before holdout evaluation. A missing required metric means no weighted total; never renormalize weights.

## Evidence labels

- `source_confirmed`: documented by the pinned upstream source cited in the template; it still needs to be recorded in the actual run.
- `measure_or_pin`: must be resolved from the exact image, downloaded model revision, container, or runtime trace used for a run.
- `experiment_required`: cannot be settled by source inspection; requires the corpus/container/GPU or renderer.

The initial scored cohort follows the current eligibility memo: PaddleOCR-VL-1.6 baseline, MiniCPM-OCR 1.0, and GLM-OCR. This supplies two local challengers. The template keeps LightOnOCR-3 and Xiaomi-OCR-0 as reserves, MonkeyOCRv2 as a runtime-gated reserve, and Nemotron 3.5 Parse as a page-adapter plus RTX 5090 diagnostic gate. A reserve can enter the score only after its gate is documented and the route is frozen before scoring.

## Shared comparison boundary

Use the same audited source documents, PAGE references, source-aware digital text/vector extraction, signature detector and NMS policy, formula-to-OMML conversion with visual fallback, DOCX builder, and pinned LibreOffice render/editability check for every scored route. Record each upstream route's own PDF renderer and raster settings; upstream pipelines do not all consume one shared page raster. Preserve vector PDF objects when extractable and otherwise use a source crop.

Measure the accepted #17 dimensions separately: text 25%, formulas 15%, layout 15%, reading order 10%, graphics 10%, signatures 5%, end-to-end p95 latency 10%, and peak host/GPU memory 10%. Store raw per-page and per-document values by language and PDF stratum. The aggregate is valid only when all eight dimensions are present.
