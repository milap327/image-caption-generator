import csv
import io

import pytest

from captioner.__main__ import main
from captioner.batch import caption_many, to_csv
from captioner.evaluate import report, summarise
from captioner.images import MAX_BYTES, ImageError, ImageTooLarge, load_image


def test_valid_image(png):
    assert load_image(png).mode == "RGB"


@pytest.mark.parametrize("data", [b"", b"not an image"])
def test_invalid_image(data):
    with pytest.raises(ImageError):
        load_image(data)


def test_large_image():
    with pytest.raises(ImageTooLarge):
        load_image(b"0" * (MAX_BYTES + 1))


def test_batch_continues_after_bad_file(png, fake):
    rows = list(caption_many([("bad.png", b"x"), ("good.png", png)], fake))
    assert rows[0]["error"] and not rows[0]["caption"]
    assert rows[1]["caption"] == "caption 1"


def test_csv_blocks_formulas():
    text = to_csv([{"filename": "=1+1.png", "caption": "a dog"}])
    assert next(csv.DictReader(io.StringIO(text)))["filename"] == "'=1+1.png"


def test_summary():
    result = summarise([{"rating": "Correct", "seconds": "1"},
                        {"rating": "wrong", "seconds": "3"},
                        {"rating": ""}])
    assert result["rated"] == 2
    assert result["median_seconds"] == 2
    assert "50%" in report(result)


def test_summary_rejects_typo():
    with pytest.raises(ValueError):
        summarise([{"rating": "corect"}])


def test_cli(tmp_path, png, fake):
    (tmp_path / "a.png").write_bytes(png)
    (tmp_path / "notes.txt").write_text("ignore me")
    output = tmp_path / "out.csv"
    main([str(tmp_path), "-o", str(output)], captioner=fake)
    assert "caption 1" in output.read_text()
    assert "notes.txt" not in output.read_text()
    with pytest.raises(SystemExit):  # never overwrite existing ratings
        main([str(tmp_path), "-o", str(output)], captioner=fake)
