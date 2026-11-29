"""Fetch selected DocLayNet source assets and record their provenance."""

import json
import urllib.parse
from pathlib import Path

from remotezip import RemoteZip

from doclaynet.source import ARCHIVE_URL, DATASET, REVISION, ROWS_API, SAMPLES
from doclaynet.source import download_url, sha256, viewer_row


def fetch(output_dir: Path, selection_path: Path | None = None) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    selection = _load_selection(selection_path) if selection_path else None
    if selection:
        candidates = selection["candidates"]
    else:
        candidates = [
            {"sample_id": sample_id, "row_offset": offset, "source_filename": expected_name}
            for sample_id, (offset, expected_name) in SAMPLES.items()
        ]

    with RemoteZip(ARCHIVE_URL) as archive:
        names = set(archive.namelist())
        for candidate in candidates:
            sample_id = candidate["sample_id"]
            offset = candidate["row_offset"]
            expected_name = candidate["source_filename"]
            row = viewer_row(offset)
            meta = row["metadata"]
            expected = {
                "original_filename": expected_name,
                "doc_category": candidate.get("category"),
                "page_no": candidate.get("page_no_zero_based"),
                "page_hash": candidate.get("page_hash"),
            }
            for field, value in expected.items():
                if value is not None and meta.get(field) != value:
                    raise RuntimeError(
                        f"Dataset row changed at offset {offset}: "
                        f"{field} expected {value!r}, got {meta.get(field)!r}"
                    )
            page_hash = meta["page_hash"]
            folder = output_dir / sample_id
            folder.mkdir(parents=True, exist_ok=True)
            image_path = folder / "page.jpg"
            download_url(row["image"]["src"], image_path)
            _extract(archive, names, page_hash, folder)
            row_path = folder / "viewer-row.json"
            row_path.write_text(json.dumps(row, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            candidate_metadata = _candidate_metadata(candidate, selection)
            provenance = _provenance(meta, offset, page_hash, image_path, folder, row_path,
                                     candidate_metadata)
            (folder / "provenance.json").write_text(
                json.dumps(provenance, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(f"Fetched {sample_id}: {expected_name} page {meta['page_no']} hash {page_hash}", flush=True)


def _load_selection(selection_path: Path) -> dict:
    selection = json.loads(selection_path.read_text(encoding="utf-8"))
    if (selection.get("dataset") != DATASET or selection.get("revision") != REVISION
            or selection.get("source_split") != "test"):
        raise RuntimeError("Candidate selection must use the dataset and revision pinned by this fetcher")
    candidates = selection.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise RuntimeError("Candidate selection must contain a non-empty candidates list")
    ids = [candidate.get("sample_id") for candidate in candidates]
    hashes = [candidate.get("page_hash") for candidate in candidates]
    if any(not value for value in ids + hashes) or len(set(ids)) != len(ids) or len(set(hashes)) != len(hashes):
        raise RuntimeError("Candidate selection must have unique sample ids and page hashes")
    required = ("evaluation_split", "category", "source_filename", "row_offset", "page_no_zero_based")
    document_splits = {}
    for candidate in candidates:
        if any(candidate.get(field) is None for field in required):
            raise RuntimeError(f"Candidate is missing one of the required fields: {candidate}")
        source = candidate["source_filename"]
        evaluation_split = candidate["evaluation_split"]
        previous_split = document_splits.setdefault(source, evaluation_split)
        if previous_split != evaluation_split:
            raise RuntimeError(f"Source document {source!r} appears in both evaluation splits")
    return selection


def _candidate_metadata(candidate: dict, selection: dict | None) -> dict:
    if selection is None:
        # Preserve explicit, reviewable language hypotheses for the original seed.
        language_hint = "zh-Hans" if candidate["source_filename"].startswith("CN") else "en"
        return {
            "sample_id": candidate["sample_id"],
            "language_hint": language_hint,
            "language_status": "inferred_from_source_name_unverified",
            "selection_status": "starter_seed_unverified",
        }
    return {
        **candidate,
        "selection_status": selection.get("selection_status"),
        "selection_method": selection.get("selection_method"),
    }


def _extract(archive, names: set[str], page_hash: str, folder: Path) -> None:
    for extension in ("pdf", "json"):
        entry = f"{extension.upper()}/{page_hash}.{extension}"
        if entry not in names:
            raise RuntimeError(f"Missing expected ZIP entry: {entry}")
        with archive.open(entry) as member, (folder / f"source.{extension}").open("wb") as target:
            for chunk in iter(lambda: member.read(1024 * 1024), b""):
                target.write(chunk)


def _provenance(meta: dict, offset: int, page_hash: str, image: Path,
                folder: Path, row: Path, candidate: dict) -> dict:
    row_url = f"{ROWS_API}?{urllib.parse.urlencode({'dataset': DATASET, 'revision': REVISION, 'config': 'default', 'split': 'test', 'offset': offset, 'length': 1})}"
    return {
        "dataset": DATASET, "revision": REVISION, "split": "test", "row_offset": offset,
        "license": "CDLA-Permissive-1.0", "source_filename": meta["original_filename"],
        "document_category": meta["doc_category"], "collection": meta["collection"],
        "page_no_zero_based": meta["page_no"], "page_hash": page_hash,
        "candidate": candidate,
        "source_urls": {
            "dataset_card": f"https://huggingface.co/datasets/{DATASET}/commit/{REVISION}",
            "owner_license": "https://github.com/DS4SD/DocLayNet/blob/main/LICENSE",
            "owner_readme": "https://github.com/DS4SD/DocLayNet/blob/main/README.md",
            "viewer_rows": row_url,
        },
        "artifacts_sha256": {"image": sha256(image), "pdf": sha256(folder / "source.pdf"),
                             "json": sha256(folder / "source.json"), "viewer_row": sha256(row)},
    }
