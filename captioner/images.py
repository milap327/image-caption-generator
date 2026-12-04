"""Safe image loading."""
import io

from PIL import Image, ImageOps

MAX_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_SUFFIXES = {".jpg", ".jpeg", ".png"}


class ImageError(ValueError):
    """The input cannot be used as an image."""


class ImageTooLarge(ImageError):
    """The input is over the size limit."""


def load_image(data: bytes) -> Image.Image:
    """Decode bytes into an upright RGB image."""
    if len(data) > MAX_BYTES:
        raise ImageTooLarge("Image is larger than 10 MB.")
    try:
        image = Image.open(io.BytesIO(data))
        image.load()
        # Phone photos store rotation in metadata, so apply it before captioning.
        return ImageOps.exif_transpose(image).convert("RGB")
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
        raise ImageError("File is not a valid image.") from error
