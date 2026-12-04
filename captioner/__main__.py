"""Command line use: python -m captioner FOLDER -o captions.csv"""
import argparse
from pathlib import Path

from captioner.batch import caption_many, to_csv
from captioner.images import ALLOWED_SUFFIXES, MAX_BYTES
from captioner.model import get_captioner


def read_folder(folder: Path):
    for path in sorted(folder.iterdir()):
        if path.is_file() and path.suffix.lower() in ALLOWED_SUFFIXES:
            with path.open("rb") as handle:
                yield path.name, handle.read(MAX_BYTES + 1)


def main(argv=None, captioner=None):
    parser = argparse.ArgumentParser(description="Generate alt text for a folder of images.")
    parser.add_argument("folder", type=Path)
    parser.add_argument("-o", "--output", type=Path, default=Path("captions.csv"))
    args = parser.parse_args(argv)

    if not args.folder.is_dir():
        parser.error(f"{args.folder} is not a folder.")
    if args.output.exists():
        parser.error(f"{args.output} already exists. Choose another name to keep your ratings.")
    files = list(read_folder(args.folder))
    if not files:
        parser.error("No .jpg, .jpeg or .png files found.")

    rows = list(caption_many(files, captioner or get_captioner()))
    args.output.write_text(to_csv(rows), encoding="utf-8")
    failed = sum(bool(row["error"]) for row in rows)
    print(f"Wrote {len(rows)} rows to {args.output} ({failed} failed).")


if __name__ == "__main__":
    main()
