"""REST API: uvicorn api.main:app --reload"""
from fastapi import Depends, FastAPI, File, Form, HTTPException, UploadFile

from captioner.images import MAX_BYTES, ImageError, ImageTooLarge, load_image
from captioner.model import MAX_CAPTIONS, get_captioner

app = FastAPI(title="Image Caption Generator API", version="2.0.0")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/caption")
def caption(
    file: UploadFile = File(...),
    num_captions: int = Form(1, ge=1, le=MAX_CAPTIONS),
    prompt: str = Form("", max_length=100),
    captioner=Depends(get_captioner),
):
    try:
        image = load_image(file.file.read(MAX_BYTES + 1))
    except ImageTooLarge as error:
        raise HTTPException(413, str(error))
    except ImageError as error:
        raise HTTPException(400, str(error))
    captions = captioner.caption(image, num_captions, prompt)
    return {"caption": captions[0], "captions": captions}
