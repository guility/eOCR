# DocLayNet candidate selection

This is a pre-registered selection for the full-pipeline evaluation in [issue #26](https://github.com/guility/eOCR/issues/26). It contains **24 provisional pages** from the pinned DocLayNet-v1.1 `test` split. The machine-readable source of truth, including row offsets, page hashes, language hypotheses, and provider label counts, is [doclaynet-candidates.json](doclaynet-candidates.json).

Each of the six provider document categories has one pilot source document and a different holdout source document, with two pages from each document:

| Category | Pilot source pages | Holdout source pages |
|---|---|---|
| Financial reports | `ASX_MRM_2000.pdf`: 57, 48 | `ASX_STO_2004.pdf`: 75, 72 |
| Scientific articles | `1001.2023.pdf`: 41, 26 | `1001.1584.pdf`: 1, 8 |
| Laws and regulations | `00-80T-80.pdf`: 158, 316 | `cug-complete.pdf`: 65, 26 |
| Government tenders | `EN-ECHA2020_666_Tender Specifications_002.pdf`: 26, 5 | `EN-01. Invitation to Tender e-submission_F-COD-20-T03.pdf`: 1, 4 |
| Manuals | `Microscope_Manual.pdf`: 3, 4 | `Excel Training Manual 1.pdf`: 20, 18 |
| Patents | `CN100339781C.pdf`: 10, 0 | `EP3800018A1.pdf`: 4, 0 |

Page numbers are zero-based as reported by the dataset. Rows were queried from the pinned revision `5e89392376049f4d589ea339ed64468310ed5c3f` using the [Hugging Face rows API](https://huggingface.co/docs/dataset-viewer/en/rows). The selection uses only row metadata and provider layout-class counts. It was made without downloading page assets, viewing images or source PDFs, or inspecting model outputs. Pages were picked to include a mix of text and structures such as formulas, tables, figures, lists, and headings where provider metadata made those available.

## Status and limits

- These are **candidates**, not gold references. No image, source PDF, text cell, coordinate, formula, or reading order has been manually audited. The provider’s geometric order remains provisional.
- The pilot/holdout split is by source document: a document cannot appear in both. The source split for every page remains the provider's `test` split. The split is frozen before model comparisons, but the holdout is not blind: provider layout labels were consulted while choosing pages to balance available structures.
- Language values in the JSON are source-name hypotheses only. They are unverified and must not be used as language ground truth. The public pages do not replace the authored exact-text fixtures for Russian, English, Simplified and Traditional Chinese, formulas, scan/mixed modes, technical graphics, or synthetic signatures.
- Provider boxes/classes are useful for layout review. Their text cells do not establish exact transcription or eOCR reading order; the pages still require visual comparison against the image and source PDF before scoring.
- The selected documents overlap the existing two-page starter seed at the tender and Chinese-patent source-document level. Those seed copies remain diagnostic. Each page hash occurs only once in this 24-page candidate manifest, and each source document is assigned to only one evaluation split.
- DocLayNet and derived assets retain the owner-declared **CDLA-Permissive-1.0** terms. Preserve attribution and mark modified data; do not publish extracted source assets without carrying the license and provenance forward.

The source audit, selective archive retrieval method, and license references are in [corpus-source-readiness.md](../research/corpus-source-readiness.md). The owner’s license is [DS4SD/DocLayNet](https://github.com/DS4SD/DocLayNet/blob/main/LICENSE); the pinned dataset card is [DocLayNet-v1.1](https://huggingface.co/datasets/docling-project/DocLayNet-v1.1/tree/5e89392376049f4d589ea339ed64468310ed5c3f).

## Fetch and build provisional annotations

Run these only in the corpus container when it is available. They write selected assets under ignored `.delta/corpus/doclaynet-candidates/`; the existing 8-page starter seed remains separate.

```powershell
docker run --rm -v "${PWD}:/workspace" -w /workspace eocr-corpus:local python scripts/corpus/fetch_doclaynet_candidates.py
docker run --rm -v "${PWD}:/workspace" -w /workspace eocr-corpus:local python scripts/corpus/build_doclaynet_candidate_annotations.py
```

The fetcher checks the pinned dataset revision, row offsets, filenames, category, zero-based page number, and page hashes before retrieving a page image and the matching source PDF/JSON ZIP members. The resulting PAGE XML and manifest remain provisional until the manual audit is performed. Add reviewed corrections and annotation evidence before running the model comparison; do not promote provider text/order labels to truth automatically.
