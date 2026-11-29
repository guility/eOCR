"""Fetch the pre-registered DocLayNet pages into the ignored candidate tree."""

from pathlib import Path

from doclaynet.fetch import fetch


if __name__ == "__main__":
    fetch(
        Path(".delta/corpus/doclaynet-candidates"),
        Path("docs/corpus/doclaynet-candidates.json"),
    )
