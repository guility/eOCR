# eOCR

eOCR converts PDF documents into editable DOCX files while preserving recognized content, reading order, page layout, and source graphics.

## Product scope

- Accept born-digital, scanned, and mixed-content PDFs, prioritizing DOCX exports with technical graphics.
- Produce editable text and Word equations. Preserve source vectors when available; otherwise insert a raster crop from the source page.
- Detect handwritten signatures and insert them as raster images. Handwritten notes are outside v1.
- Support Russian, English, Simplified Chinese, Traditional Chinese, and printed formulas. Other languages are optional.
- Deliver a local CLI and Rust library, with GPU acceleration required. Development and execution use containers.

## Current status

The OCR model and inference backend are not selected. The reference comparison must use complete PDF-to-DOCX pipelines and the representative corpus before a production decision is made. The open decision map and its current evidence are tracked in [GitHub issue #1](https://github.com/guility/eOCR/issues/1); model selection is in [issue #14](https://github.com/guility/eOCR/issues/14), and the representative pipeline comparison is in [issue #26](https://github.com/guility/eOCR/issues/26).

The intended Lean proof boundary covers the structural validator and complete inference runtime, including GPU kernels, under the explicit trusted computing base recorded in the decision map. Proofs do not establish OCR truth or annotation truth.

## Project guidance

- Read [AGENTS.md](AGENTS.md) for repository and agent requirements.
- Read [GLOSSARY.md](GLOSSARY.md) for domain terminology.
- Read [docs/agents/resources.md](docs/agents/resources.md) for skills, tools, and resource setup.
- Read [docs/corpus/README.md](docs/corpus/README.md) for the corpus seed and its limitations.
