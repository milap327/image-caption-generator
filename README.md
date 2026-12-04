# 🖼️ Image Caption Generator

Generate image descriptions (alt text) one at a time or for a whole folder,
using the pretrained
[BLIP base model](https://huggingface.co/Salesforce/blip-image-captioning-base).

Alt text lets screen reader users understand images, and writing it by hand for
many images is slow. This tool produces drafts for a person to review.

## Demo

<img src="docs/app-screenshot.png" alt="Image Caption Generator showing three captions for a photo of a pond" width="500">

## Features

- **Web app:** several caption suggestions per image, with optional opening words
- **Batch mode:** caption many images and export a CSV
- **REST API:** FastAPI service with input validation
- **Command line:** process a folder in one command
- **Evaluation:** rate captions by hand and get a summary table
- **Tests:** run with a fake model, so no download is needed

## Architecture

```mermaid
flowchart LR
    UI[Streamlit app] --> Core[captioner package]
    API[FastAPI] --> Core
    CLI[Command line] --> Core
    Core --> BLIP[Pretrained BLIP model]
```

## Quick start

```bash
git clone https://github.com/milap327/image-caption-generator.git
cd image-caption-generator
python -m venv venv

# Activate: run only the line for your system
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux

pip install -r requirements.txt
streamlit run streamlit_app.py
```

Python 3.10 or newer. The first run downloads the model.

## Command line

Put images in `sample_images/`, then:

```bash
python -m captioner sample_images -o captions.csv
```

## API

```bash
uvicorn api.main:app --reload
curl -F "file=@photo.jpg" -F "num_captions=3" http://127.0.0.1:8000/caption
```

| Endpoint | Method | Description |
| --- | --- | --- |
| `/health` | GET | Service check |
| `/caption` | POST | Fields: `file`, `num_captions` (1-5), `prompt` |

Interactive docs are at `http://127.0.0.1:8000/docs`.

## Evaluation

1. Caption a folder of your own images.
2. Fill the `rating` column of the CSV with `correct`, `partial` or `wrong`.
3. Run `python -m captioner.evaluate captions.csv`.

## Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Project structure

```
api/              FastAPI service
captioner/        model wrapper, image checks, batch, evaluation, CLI
tests/            automated tests
streamlit_app.py  web interface
```

## Limitations

- The model is used as released. It is not trained or fine-tuned in this project.
- Captions are in English, can be wrong, and should be reviewed before use.
- Files over 10 MB are rejected.

## License

MIT for the code in this repository. The model has its own license, listed on
its Hugging Face page.
