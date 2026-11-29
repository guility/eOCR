"""Build provisional PAGE annotations for the pre-registered DocLayNet pages."""

from pathlib import Path

from doclaynet.annotations import main


if __name__ == "__main__":
    main(Path(".delta/corpus/doclaynet-candidates"))
