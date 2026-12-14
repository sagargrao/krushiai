"""Shared image, dataset, and reporting helpers.

The single source of truth for image preprocessing lives here
(:func:`decode_image` + :func:`preprocess_image`). The Streamlit app,
the evaluation scripts, the field fine-tuning script and ``train.py``
all use this exact path, so inference matches training.

Note: MobileNetV2 normalisation (x / 127.5 - 1) is a ``Rescaling`` layer
*inside* the saved model, so the arrays returned here are RGB float32 in
the 0-255 range. Do not normalise them a second time.
"""
import hashlib
import io
import json
import warnings
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from config import (
    ACCEPTED_IMAGE_FORMATS,
    ALLOWED_EXTENSIONS,
    IMAGE_SIZE,
    MAX_IMAGE_PIXELS,
    MAX_UPLOAD_BYTES,
)


class ImageValidationError(ValueError):
    """Raised when an uploaded file cannot be used as a leaf photograph.

    ``code`` is a stable machine-readable reason that the UI translates.
    """

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


# ---------------------------------------------------------------------------
# Decoding & preprocessing (shared by app, evaluation and training)
# ---------------------------------------------------------------------------
def _flatten_to_rgb(image: Image.Image) -> Image.Image:
    """Convert any Pillow mode (RGBA, LA, P, CMYK, I;16, L, 1 ...) to 8-bit RGB.

    Transparent pixels are composited onto white so cut-out leaf images do
    not turn into black silhouettes.
    """
    if image.mode == "P" and "transparency" in image.info:
        image = image.convert("RGBA")
    if image.mode in ("RGBA", "LA"):
        rgba = image.convert("RGBA")
        background = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        return Image.alpha_composite(background, rgba).convert("RGB")
    if image.mode in ("I;16", "I;16B", "I;16L", "I"):
        arr = np.asarray(image, dtype=np.float64)
        span = arr.max() - arr.min()
        arr = (arr - arr.min()) / span * 255.0 if span > 0 else np.zeros_like(arr)
        return Image.fromarray(arr.astype(np.uint8)).convert("RGB")
    if image.mode == "F":
        arr = np.nan_to_num(np.asarray(image, dtype=np.float64))
        span = arr.max() - arr.min()
        arr = (arr - arr.min()) / span * 255.0 if span > 0 else np.zeros_like(arr)
        return Image.fromarray(arr.astype(np.uint8)).convert("RGB")
    return image.convert("RGB")


def decode_image(source, max_bytes: int = MAX_UPLOAD_BYTES, allowed_formats=None) -> Image.Image:
    """Open and validate an image from a path, bytes, file-like or PIL image.

    Steps: size check -> format identification -> decompression-bomb guard ->
    full decode -> EXIF orientation fix -> first frame of animations -> RGB.
    Raises :class:`ImageValidationError` with a stable ``code``.
    """
    if isinstance(source, Image.Image):
        image = source
    else:
        if isinstance(source, (bytes, bytearray)):
            data = bytes(source)
        elif isinstance(source, (str, Path)):
            data = Path(source).read_bytes()
        else:  # file-like
            data = source.read()
        if not data:
            raise ImageValidationError("empty", "The uploaded file is empty.")
        if max_bytes and len(data) > max_bytes:
            raise ImageValidationError("too_large", "The uploaded file exceeds the size limit.")
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("error", Image.DecompressionBombWarning)
                image = Image.open(io.BytesIO(data))
                width, height = image.size
                if width * height > MAX_IMAGE_PIXELS:
                    raise ImageValidationError("too_many_pixels", "The image resolution is too large.")
                fmt = (image.format or "").upper()
                if allowed_formats is not None and fmt not in allowed_formats:
                    raise ImageValidationError("unsupported_format", f"Unsupported image format: {fmt or 'unknown'}.")
                image.load()  # force full decode so truncated files fail here
        except ImageValidationError:
            raise
        except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
            raise ImageValidationError("too_many_pixels", "The image resolution is too large.") from exc
        except (UnidentifiedImageError, OSError, ValueError, SyntaxError) as exc:
            raise ImageValidationError("invalid", "The file is not a valid readable image.") from exc

    try:
        if getattr(image, "n_frames", 1) > 1:
            image.seek(0)
        image = ImageOps.exif_transpose(image)
        width, height = image.size
        if width < 1 or height < 1:
            raise ImageValidationError("invalid", "The image has no pixels.")
        return _flatten_to_rgb(image)
    except ImageValidationError:
        raise
    except (OSError, ValueError, SyntaxError) as exc:
        raise ImageValidationError("invalid", "The file is not a valid readable image.") from exc


def preprocess_image(image: Image.Image, image_size=IMAGE_SIZE) -> np.ndarray:
    """Resize an RGB PIL image to the model input. Returns float32 HxWx3 in 0-255."""
    resized = image.resize((image_size[1], image_size[0]), Image.Resampling.BILINEAR)
    array = np.asarray(resized, dtype=np.float32)
    if array.shape != (image_size[0], image_size[1], 3):  # defensive; should never trigger
        raise ImageValidationError("invalid", f"Unexpected preprocessed shape {array.shape}.")
    return array


def load_rgb_image(image_source, image_size=IMAGE_SIZE):
    """Backward-compatible helper: decode + preprocess in one call.

    Accepts a path, raw bytes, a bytes stream or a PIL image.
    Raises ``ValueError`` (``ImageValidationError``) for unreadable files.
    """
    return preprocess_image(decode_image(image_source, max_bytes=0), image_size)


# ---------------------------------------------------------------------------
# Image quality heuristics (warnings only; never used to fake a prediction)
# ---------------------------------------------------------------------------
def image_quality(image: Image.Image) -> dict:
    """Cheap, explainable quality signals for an RGB PIL image.

    - ``blur_score``: variance of a Laplacian on a 512px grayscale copy
      (low = blurry).
    - ``brightness``: mean gray level 0-255.
    - ``plant_colour_fraction``: share of pixels whose hue/saturation looks like
      green, yellow or brown plant tissue. This is a *heuristic* hint that the
      photo may not show a leaf; it is not a plant detector.
    """
    width, height = image.size
    small = image.copy()
    small.thumbnail((512, 512), Image.Resampling.BILINEAR)
    gray = np.asarray(small.convert("L"), dtype=np.float32)
    if gray.shape[0] >= 3 and gray.shape[1] >= 3:
        lap = (
            -4 * gray[1:-1, 1:-1]
            + gray[:-2, 1:-1] + gray[2:, 1:-1]
            + gray[1:-1, :-2] + gray[1:-1, 2:]
        )
        blur_score = float(lap.var())
    else:
        blur_score = 0.0
    hsv = np.asarray(small.convert("HSV"), dtype=np.float32)
    hue = hsv[..., 0] * (360.0 / 255.0)
    sat = hsv[..., 1] / 255.0
    val = hsv[..., 2] / 255.0
    plant_like = (hue >= 15) & (hue <= 170) & (sat >= 0.15) & (val >= 0.12)
    return {
        "width": int(width),
        "height": int(height),
        "blur_score": blur_score,
        "brightness": float(gray.mean()),
        "plant_colour_fraction": float(plant_like.mean()),
    }


def perceptual_hash(image: Image.Image, hash_size: int = 8) -> int:
    """64-bit difference hash used to find duplicate / near-duplicate images."""
    gray = image.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.BILINEAR)
    px = np.asarray(gray, dtype=np.int16)
    bits = (px[:, 1:] > px[:, :-1]).flatten()
    value = 0
    for bit in bits:
        value = (value << 1) | int(bit)
    return value


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def file_sha256(path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# Dataset helpers
# ---------------------------------------------------------------------------
def list_labeled_images(dataset_dir: Path):
    """Read an image-folder dataset: dataset_dir/class_name/image.ext."""
    dataset_dir = Path(dataset_dir)
    if not dataset_dir.is_dir():
        raise FileNotFoundError(
            f"Dataset folder not found: {dataset_dir}. Create one subfolder per class."
        )
    class_dirs = sorted(p for p in dataset_dir.iterdir() if p.is_dir() and not p.name.startswith("."))
    if len(class_dirs) < 2:
        raise ValueError(f"Expected at least two class folders in {dataset_dir}.")
    paths, labels = [], []
    for class_dir in class_dirs:
        for path in sorted(class_dir.rglob("*")):
            if path.is_file() and path.suffix.lower() in ALLOWED_EXTENSIONS:
                try:
                    with Image.open(path) as im:
                        im.verify()
                    paths.append(str(path))
                    labels.append(class_dir.name)
                except (UnidentifiedImageError, OSError, SyntaxError):
                    print(f"Skipping unreadable image: {path}")
    if not paths:
        raise ValueError(f"No readable images found under {dataset_dir}.")
    return np.asarray(paths), np.asarray(labels), [p.name for p in class_dirs]


def save_json(data, path: Path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_class_names(path: Path):
    with Path(path).open("r", encoding="utf-8") as f:
        names = json.load(f)
    if not isinstance(names, list) or len(names) < 2:
        raise ValueError("class_names.json must contain a list of at least two class names.")
    if len(set(names)) != len(names):
        raise ValueError("class_names.json contains duplicate class names.")
    return names


def ensure_output_dirs():
    from config import MODEL_DIR, OUTPUT_DIR
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


__all__ = [
    "ACCEPTED_IMAGE_FORMATS",
    "ImageValidationError",
    "decode_image",
    "preprocess_image",
    "load_rgb_image",
    "image_quality",
    "perceptual_hash",
    "hamming",
    "file_sha256",
    "list_labeled_images",
    "save_json",
    "load_class_names",
    "ensure_output_dirs",
]
