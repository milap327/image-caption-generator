"""Wrapper around the pretrained BLIP captioning model."""
from functools import lru_cache

MODEL_NAME = "Salesforce/blip-image-captioning-base"
MAX_CAPTIONS = 5


class BlipCaptioner:
    def __init__(self, model_name: str = MODEL_NAME):
        # Imported here so that tests can run without installing torch.
        import torch
        from transformers import BlipForConditionalGeneration, BlipProcessor

        self.torch = torch
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.processor = BlipProcessor.from_pretrained(model_name)
        self.model = BlipForConditionalGeneration.from_pretrained(model_name)
        self.model.to(self.device).eval()

    def caption(self, image, num_captions: int = 1, prompt: str = "") -> list[str]:
        """Return up to num_captions captions. A prompt sets the opening words."""
        if not 1 <= num_captions <= MAX_CAPTIONS:
            raise ValueError(f"num_captions must be between 1 and {MAX_CAPTIONS}.")
        args = {"images": image, "return_tensors": "pt"}
        if prompt.strip():
            args["text"] = prompt.strip()
        inputs = self.processor(**args).to(self.device)
        with self.torch.no_grad():
            output = self.model.generate(
                **inputs,
                max_new_tokens=50,
                num_beams=max(3, num_captions),
                num_return_sequences=num_captions,
            )
        texts = self.processor.batch_decode(output, skip_special_tokens=True)
        return list(dict.fromkeys(text.strip() for text in texts))


@lru_cache(maxsize=1)
def get_captioner() -> BlipCaptioner:
    """Load the model once and reuse it."""
    return BlipCaptioner()
