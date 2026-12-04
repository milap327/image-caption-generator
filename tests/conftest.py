import io

import pytest
from PIL import Image


class FakeCaptioner:
    """Stands in for BLIP so tests are fast and need no download."""

    def caption(self, image, num_captions=1, prompt=""):
        return [f"caption {n}" for n in range(1, num_captions + 1)]


@pytest.fixture
def fake():
    return FakeCaptioner()


@pytest.fixture
def png():
    buffer = io.BytesIO()
    Image.new("RGB", (8, 8), "red").save(buffer, "PNG")
    return buffer.getvalue()
