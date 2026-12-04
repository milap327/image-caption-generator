"""Caption many images and export the results as CSV."""
import csv
import io
import time

from captioner.images import ImageError, load_image

FIELDS = ["filename", "caption", "seconds", "error", "rating"]


def caption_many(files, captioner):
    """files is an iterable of (name, bytes). A bad file does not stop the batch."""
    for name, data in files:
        row = dict.fromkeys(FIELDS, "")
        row["filename"] = name
        try:
            image = load_image(data)
            start = time.perf_counter()
            row["caption"] = captioner.caption(image)[0]
            row["seconds"] = f"{time.perf_counter() - start:.2f}"
        except ImageError as error:
            row["error"] = str(error)
        yield row


def _safe_cell(value: str) -> str:
    """Stop spreadsheet apps from running a cell as a formula."""
    return "'" + value if value.startswith(("=", "+", "-", "@", "\t", "\r")) else value


def to_csv(rows) -> str:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({key: _safe_cell(str(row.get(key, ""))) for key in FIELDS})
    return buffer.getvalue()
