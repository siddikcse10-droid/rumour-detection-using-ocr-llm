"""OCR helpers for uploaded image bytes."""

from io import BytesIO

from PIL import Image, UnidentifiedImageError
import pytesseract


class OCRProcessingError(Exception):
    """Raised when an image cannot be decoded or processed."""


class OCRConfigurationError(Exception):
    """Raised when the local Tesseract executable is unavailable."""


def extract_text_from_image_bytes(image_bytes: bytes) -> str:
    """Extract text from image bytes using the locally installed Tesseract binary."""
    try:
        with Image.open(BytesIO(image_bytes)) as image:
            image.verify()
        with Image.open(BytesIO(image_bytes)) as image:
            image = image.convert("RGB")
            return pytesseract.image_to_string(image).strip()
    except pytesseract.TesseractNotFoundError as exc:
        raise OCRConfigurationError(
            "Tesseract OCR is not installed or is not on PATH. Install Tesseract and restart the API."
        ) from exc
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise OCRProcessingError("The uploaded file is not a valid or readable image.") from exc
    except pytesseract.TesseractError as exc:
        raise OCRProcessingError("Tesseract could not process this image.") from exc
