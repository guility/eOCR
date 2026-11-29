# Starter corpus

**Starter seed prepared 2026-11-04; multipage sources prepared 2026-11-30 (generation and audit pending).** This is a reproducible seed for bringing up and checking the annotation path. It is not large or diverse enough to rank OCR models or set the product's quality score.

## Contents

The generated payload lives under `.delta/corpus/`, which is ignored locally. The repository contains the selection, generation, and validation tools; no private or proprietary PDFs were used.

| Pages | Inputs and language | Expected elements | Annotation state |
|---|---|---|---|
| 1 | DocLayNet English tender page, born-digital | 58 source text cells, 1 picture, 1 table | Provider text/layout labels retained; text truth and reading order unverified |
| 1 | DocLayNet Chinese patent page, Simplified Chinese, born-digital | 59 source text cells, 2 pictures, 1 table | Provider text/layout labels retained; text truth and reading order unverified |
| 4 | Original DOCX exports: English, Russian, Simplified Chinese, Traditional Chinese | Editable text in the source files, a vector flow table, one formula region on each page | Generated from authored source and PDF text boxes; visually reviewed and XSD validated |
| 1 | English DOCX export with a synthetic raster signature | Text, vector flow table, formula, 1 `GraphicRegion type="signature"` | Signature count and box visually reviewed; XSD validated |
| 1 | Image-only scan rendered from the signed synthetic DOCX export | Same expected text/layout/formula/signature as its source | Transcription and boxes transferred from the source page; pixel match visually reviewed; XSD validated |
| 4 | Multipage multilingual handbook DOCX export: one page each in English, Russian, Simplified Chinese, Traditional Chinese | Authored text and formula references; flow tables; document-level page order | Generator is prepared; rendered page geometry and order await container audit |
| 3 | Multipage engineering report DOCX export | Authored text/formula references, flow tables, a second synthetic raster signature on page 3 | Generator is prepared; rendered page geometry and signature box await container audit |
| 3 | Image-only scan of the multipage engineering report | Same source-page references and signature as its born-digital version | Generator is prepared; image alignment and transferred boxes await container audit |

The existing starter payload has **8 page assets**: 2 public born-digital pages and 6 synthetic pages. The expanded generator will produce **18 starter assets**: 2 public pages and 16 synthetic pages, including two authored multipage DOCX documents and a three-page scan variant. The signed mixed PDFs have a digital text layer plus a raster signature; the scan PDFs are image-only (`pdftotext` yields no text). The new multipage outputs are not generated or visually checked yet because container execution is pending.

Synthetic text and graphics are fictional and marked **CC0-1.0**. Rendered PDFs use Noto fonts under **SIL OFL 1.1**; the fonts are not bundled in the DOCX. DocLayNet pages and derived annotations retain **CDLA-Permissive-1.0** and should be attributed to IBM/DS4SD with changes identified. See the [DocLayNet source repository and license](https://github.com/DS4SD/DocLayNet) and its [license file](https://github.com/DS4SD/DocLayNet/blob/main/LICENSE). Source pages and annotations are fetched into the ignored local data directory, not copied into a public issue.

## Annotation contract

- PAGE XML 2019-07-15 is the page annotation format. Text, lines, words, formula regions, picture regions, tables, reading order, and signature boxes are represented in PAGE. Formula expressions and per-page provenance/status live in `eocr.json` sidecars.
- Synthetic fixtures have explicit expected text, formula (`x + y = z`), element counts, reading order, coordinates, provenance, and license in the generated PAGE files and `manifest.json`.
- Signatures are abstract generated raster marks with no real name or person. The expanded generator defines two unique specimens; each is reused in a born-digital/mixed page and its scan-derived page, so those variants do not count as four independent signatures.
- Public DocLayNet layout is useful as a real technical-document seed. Its provided cells and geometric-order approximation are **not** treated as verified eOCR gold text or reading order. The Chinese source row visibly contains text-extraction errors. DocLayNet supplies no exact mathematical transcription and no signature annotation for these selected pages.

## Authored multipage references

- `multilingual-handbook` is assigned to the **pilot** split and has four pages in this order: English, Russian, Simplified Chinese, Traditional Chinese. Each page has authored text and a formula; each has a flow table. Text and formula values are exact source references, while rendered page count, geometry, and reading order still need container audit.
- `engineering-report` is assigned to the **holdout** split and has three English pages. Page 3 contains a second synthetic signature specimen. Its 3-page image-only scan is a derived input variant in the same holdout split; it is not an independent source document.
- The signature specimens are generated abstract marks, with no real name or person. Each is reused in one born-digital/mixed PDF and the corresponding scan-derived variant. Synthetic language results are diagnostic only.

The fixtures and document-level split assignments are defined in [fixtures.py](../../scripts/corpus/seed/fixtures.py); page XML, sidecars, and checksums are generated from those inputs by [build.py](../../scripts/corpus/seed/build.py).

## Reproduce and validate in the corpus container

Run these commands from the repository root in PowerShell:

```powershell
docker build -t eocr-corpus:local -f deploy/Dockerfiles/corpus/Dockerfile .
docker run --rm -v "${PWD}:/workspace" -w /workspace eocr-corpus:local python scripts/corpus/fetch_doclaynet.py
docker run --rm -v "${PWD}:/workspace" -w /workspace eocr-corpus:local python scripts/corpus/build_doclaynet_annotations.py
docker run --rm -v "${PWD}:/workspace" -w /workspace eocr-corpus:local python scripts/corpus/prepare_seed.py
docker run --rm -v "${PWD}:/workspace" -w /workspace eocr-corpus:local python scripts/corpus/validate_page_xml.py
```

The official PAGE XSD is fetched from PRImA and pinned by SHA-256 in the validator. Validation checks the XSD, referenced image and dimensions, reading-order references, coordinate bounds, and formula/signature counts against sidecars.

## Gaps before model acceptance

- This seed is deliberately small; it does not support a weighted quality score or speed/memory comparisons.
- The public sample has no verified Russian or Traditional Chinese truth, and the selected patent's provided Chinese text is noisy.
- The scan is a clean synthetic rendering, not a degraded or camera-captured scan. Mixed-content coverage is one text-plus-signature page.
- The formula is intentionally simple. Complex math, tables with merged cells, multi-column reading order, difficult graphics, low-quality scans, and independent signature specimens still need representative samples and review.
- DOCX-generated fixtures are exact for their authored content, but they are not evidence of real-world OCR quality or product fidelity.

The public-source comparison and conditional dataset leads are recorded in [corpus-candidates.md](../research/corpus-candidates.md). PAGE format research is in [annotation-formats.md](../research/annotation-formats.md).

The pre-registered 24-page DocLayNet selection for the full-pipeline evaluation is documented in [doclaynet-candidates.md](doclaynet-candidates.md). It is separate from the starter seed and remains unaudited until its images and source PDFs are visually reviewed. The synthetic page generator records document-level `pilot`/`holdout` assignments and marks language-only results as diagnostic.
