import pytest

pytest.importorskip("fastapi")
from fastapi.testclient import TestClient

from api.main import app
from captioner.model import get_captioner


@pytest.fixture
def client(fake):
    app.dependency_overrides[get_captioner] = lambda: fake
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_caption(client, png):
    response = client.post("/caption", files={"file": ("a.png", png)}, data={"num_captions": 2})
    assert response.json()["captions"] == ["caption 1", "caption 2"]


def test_rejects_bad_file(client):
    assert client.post("/caption", files={"file": ("a.png", b"x")}).status_code == 400


def test_rejects_bad_count(client, png):
    response = client.post("/caption", files={"file": ("a.png", png)}, data={"num_captions": 99})
    assert response.status_code == 422
