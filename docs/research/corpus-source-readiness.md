# Corpus source readiness: DocLayNet and eOCR fixtures

**Checked 2026-11-30.** This is a metadata and source audit only. No dataset images or archives were downloaded for this note; no container, model, GPU, or tests were run.

## Finding

DocLayNet can supply the real-document layout portion of the proposed 20–30-page corpus, but that selection is not ready yet. The current seed contains 8 page assets: 2 DocLayNet pages and 6 eOCR-authored pages. The source fetcher is pinned to two DocLayNet test rows (offsets 2512 and 4000), while the authored fixtures provide the target-language and scan/mixed cases. The existing seed documentation correctly says this is not enough to rank models or set acceptance scores.

The public dataset is a good layout supplement: its owner describes 80,863 human-annotated pages across six categories and 11 layout classes, with fixed train/validation/test splits. The v1.1 Hugging Face rows expose page images, layout boxes/classes, `pdf_cells`, and document/page metadata. The source PDF and per-page JSON text cells are in the owner’s “extra files” archive; there is no documented per-page PDF URL. However, the current eOCR fetcher already selects PDF/JSON ZIP members by `page_hash` through `RemoteZip`. That library fetches individual members without downloading the whole archive when the host supports HTTP range requests. Thus a 20–30-page selection does not require a 7.5 GiB full archive download; the actual source-artifact retrieval should still record and verify checksums.

On 2026-11-30, a **24-page candidate selection** was pre-registered at [doclaynet-candidates.json](../corpus/doclaynet-candidates.json), with a human-readable summary at [doclaynet-candidates.md](../corpus/doclaynet-candidates.md). It covers six categories, with two source documents and two pages per document in document-stratified pilot and holdout splits. The page choices use only pinned row metadata and provider layout counts; assets and model outputs were not inspected. The fetcher now has a separate optional path for this selection, leaving the starter seed path untouched. Exact row offsets and page hashes are recorded for reproducible selective retrieval.

## Pinned source and candidate rows

The current fetcher pins `docling-project/DocLayNet-v1.1` to revision `5e89392376049f4d589ea339ed64468310ed5c3f`, uses the `test` split, and records row offset, page hash, and SHA-256 checksums for each retrieved asset. The Hugging Face rows API supports sliced row access; the eOCR fetcher also passes the dataset revision explicitly. The following metadata-only queries returned candidate pages at this pinned revision. These are **provisional candidates**, not visually audited corpus entries.

| Test row offset | Category | Source PDF | Page number | `page_hash` |
|---:|---|---|---:|---|
| [0](https://datasets-server.huggingface.co/rows?dataset=docling-project%2FDocLayNet-v1.1&revision=5e89392376049f4d589ea339ed64468310ed5c3f&config=default&split=test&offset=0&length=1) | financial_reports | `NASDAQ_FFIN_2002.pdf` | 9 | `132a855ee8b23533d8ae69af0049c038171a06ddfcac892c3c6d7e6b4091c642` |
| [2000](https://datasets-server.huggingface.co/rows?dataset=docling-project%2FDocLayNet-v1.1&revision=5e89392376049f4d589ea339ed64468310ed5c3f&config=default&split=test&offset=2000&length=1) | scientific_articles | `1002.1045.pdf` | 22 | `bdeca6fedf2ce119dd0118a07e0d3a12830047fc3335081bffc3fe3550a9e33d` |
| [2512](https://datasets-server.huggingface.co/rows?dataset=docling-project%2FDocLayNet-v1.1&revision=5e89392376049f4d589ea339ed64468310ed5c3f&config=default&split=test&offset=2512&length=1) | government_tenders | `EN-ECHA2020_666_Tender Specifications_002.pdf` | 26 | `2542b094a5da8b58a678d7a8bb7c90bfd3b53edbab58a351d6623b98e3d6181f` |
| [3000](https://datasets-server.huggingface.co/rows?dataset=docling-project%2FDocLayNet-v1.1&revision=5e89392376049f4d589ea339ed64468310ed5c3f&config=default&split=test&offset=3000&length=1) | laws_and_regulations | `00-80T-80.pdf` | 224 | `f897ae5b1a115123b3e55528fbfb35596b2c88088334620284e4caa331aba04d` |
| [3500](https://datasets-server.huggingface.co/rows?dataset=docling-project%2FDocLayNet-v1.1&revision=5e89392376049f4d589ea339ed64468310ed5c3f&config=default&split=test&offset=3500&length=1) | manuals | `IBM-i-s5445349.pdf` | 125 | `c9f0651980fa0744b88172416a3e8457fd1bfc8aa32670ece7df955f286c8d41` |
| [4000](https://datasets-server.huggingface.co/rows?dataset=docling-project%2FDocLayNet-v1.1&revision=5e89392376049f4d589ea339ed64468310ed5c3f&config=default&split=test&offset=4000&length=1) | patents | `CN100339781C.pdf` | 0 | `b60da9d26f488cb133e47d101d35fda1bdca2671ade60764d1cd569590270327` |
| [4500](https://datasets-server.huggingface.co/rows?dataset=docling-project%2FDocLayNet-v1.1&revision=5e89392376049f4d589ea339ed64468310ed5c3f&config=default&split=test&offset=4500&length=1) | manuals | `sg247938.pdf` | 748 | `6895cf643fca7cba928ea1fd564a930794579783c3b2838db56066d2a92f8ab6` |

The row metadata can be reproduced against the [pinned dataset snapshot](https://huggingface.co/datasets/docling-project/DocLayNet-v1.1/tree/5e89392376049f4d589ea339ed64468310ed5c3f) with the rows API parameters `dataset=docling-project/DocLayNet-v1.1`, `revision=5e89392376049f4d589ea339ed64468310ed5c3f`, `config=default`, `split=test`, the listed `offset`, and `length=1`. The public [rows API guide](https://huggingface.co/docs/dataset-viewer/en/rows) documents sliced access. The page-fetch and checksum behavior is implemented in [source.py](../../scripts/corpus/doclaynet/source.py) and [fetch.py](../../scripts/corpus/doclaynet/fetch.py).

## What the public labels do and do not establish

- **Useful truth:** human-annotated layout boxes/classes for `Caption`, `Footnote`, `Formula`, `List-item`, `Page-footer`, `Page-header`, `Picture`, `Section-header`, `Table`, `Text`, and `Title`; the v1.1 rows additionally expose digital PDF text cells with coordinates.
- **Still requires audit:** `pdf_cells` are extracted text/layout evidence, not verified eOCR transcription or reading order. The current PAGE builder labels the generated text/order provisional. Each selected page needs a visual comparison against its image and source PDF before it can be treated as reference truth.
- **Not covered reliably:** the category labels describe document subject, not language. The six categories and selected Chinese patent prove useful variety, not Russian or Traditional Chinese coverage. Formula boxes do not provide exact equation transcription. The dataset does not label DOCX-export provenance, raster scans, mixed text/image PDF mode, or signatures. Keep authored fixtures for exact Russian/English/Simplified/Traditional Chinese text, formulas, scan/mixed variants, technical graphics, and synthetic signature crops.

## Rights and provenance

The dataset card and the owner repository declare **CDLA-Permissive-1.0**. The license grants use and publication subject to its conditions: when redistributing source or enhanced data, pass on the agreement or a link to it, preserve available provider credit, and mark modified data files as changed. The owner repository should be treated as the authoritative license source, not the Hub’s generic `other` license badge. Keep the exact dataset revision, split/row offset, page hash, source filename/page number, license, owner links, and SHA-256 of the downloaded image/PDF/JSON/row in each manifest entry. The existing fetcher already records these fields for its two samples.

## Remaining work

No further source discovery is needed to begin this preparatory selection. Two authored multipage DOCX source fixtures are now defined in the seed generator: a four-page multilingual pilot and a three-page engineering holdout, plus a derived three-page image-only scan in the same holdout split. They carry exact source text/formula references and document/page assignment in the manifest and sidecars when generated. The generator has not been run, so their PDFs, page images, and PAGE coordinates do not yet exist.

The next corpus step is to run the generators in the project container, fetch only the 24 selected public pages, visually compare every page image and source PDF with the provider boxes/text/order, and record corrections. Audit every synthetic page's rendered geometry, formula boxes, page order, signature regions, and scan alignment as well. Until those checks are complete, the public manifest is only a candidate list and the generated text/formula references do not establish layout truth. Synthetic-only language results remain diagnostic. Model acceptance still needs the agreed full-pipeline run and calibrated score thresholds.

## Primary sources

- [DocLayNet owner repository and dataset description](https://github.com/DS4SD/DocLayNet)
- [DocLayNet owner license file](https://github.com/DS4SD/DocLayNet/blob/main/LICENSE) and [license text](https://raw.githubusercontent.com/DS4SD/DocLayNet/main/LICENSE)
- [Pinned DocLayNet v1.1 dataset card](https://huggingface.co/datasets/docling-project/DocLayNet-v1.1/resolve/5e89392376049f4d589ea339ed64468310ed5c3f/README.md)
- [DocLayNet extra-files archive](https://codait-cos-dax.s3.us.cloud-object-storage.appdomain.cloud/dax-doclaynet/1.0.0/DocLayNet_extra.zip) (7.5 GiB; fetch only selected members through the existing range reader)
- [Hugging Face Dataset Viewer rows API guide](https://huggingface.co/docs/dataset-viewer/en/rows)
- [RemoteZip source and HTTP Range requirement](https://github.com/gtsystem/python-remotezip)
