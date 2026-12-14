"""Upload validation and preprocessing. These run without TensorFlow."""
import io

import numpy as np
import pytest
from PIL import Image

from conftest import image_bytes
from utils import ImageValidationError, decode_image, image_quality, load_rgb_image, preprocess_image

FORMATS = {"JPEG", "PNG"}


@pytest.mark.parametrize("size", [(1, 1), (3, 3), (8, 8), (31, 17), (96, 96), (224, 224), (4000, 3000)])
def test_any_image_size_is_resized_to_model_input(size):
    """Regression for 'Given input size (512x3x3) ... output size too small': tiny or odd images
    must always reach the model as exactly 224x224x3."""
    big = size[0] * size[1] > 1_000_000
    data = image_bytes(size=size, fmt="JPEG", color=(40, 150, 60)) if big else image_bytes(size=size)
    arr = preprocess_image(decode_image(data, allowed_formats=FORMATS))
    assert arr.shape == (224, 224, 3)
    assert arr.dtype == np.float32
    assert 0.0 <= arr.min() and arr.max() <= 255.0


@pytest.mark.parametrize("mode", ["RGBA", "LA", "L", "P", "1", "CMYK", "I;16"])
def test_all_colour_modes_become_rgb(mode):
    fmt = "JPEG" if mode == "CMYK" else "PNG"
    img = decode_image(image_bytes(mode=mode, fmt=fmt), allowed_formats=FORMATS)
    assert img.mode == "RGB"
    assert preprocess_image(img).shape == (224, 224, 3)


def test_transparent_pixels_become_white_not_black():
    data = image_bytes(mode="RGBA", size=(50, 50), color=(0, 0, 0, 0))
    arr = preprocess_image(decode_image(data, allowed_formats=FORMATS))
    assert arr.mean() > 250


def test_exif_orientation_is_applied():
    img = Image.new("RGB", (200, 100), (0, 200, 0))
    exif = Image.Exif()
    exif[0x0112] = 6  # rotate 90 CW on display
    buf = io.BytesIO()
    img.save(buf, format="JPEG", exif=exif)
    assert decode_image(buf.getvalue(), allowed_formats=FORMATS).size == (100, 200)


def test_animated_gif_rejected_as_unsupported_but_decodable_without_format_filter():
    frames = [Image.new("RGB", (40, 40), c) for c in [(255, 0, 0), (0, 255, 0)]]
    buf = io.BytesIO()
    frames[0].save(buf, format="GIF", save_all=True, append_images=frames[1:])
    with pytest.raises(ImageValidationError) as exc:
        decode_image(buf.getvalue(), allowed_formats=FORMATS)
    assert exc.value.code == "unsupported_format"
    assert decode_image(buf.getvalue()).mode == "RGB"  # first frame used by offline tools


@pytest.mark.parametrize("fmt", ["BMP", "GIF", "TIFF", "WEBP"])
def test_unsupported_formats_are_rejected(fmt):
    with pytest.raises(ImageValidationError) as exc:
        decode_image(image_bytes(fmt=fmt), allowed_formats=FORMATS)
    assert exc.value.code == "unsupported_format"


@pytest.mark.parametrize("data,code", [
    (b"", "empty"),
    (b"not an image at all", "invalid"),
    (b"%PDF-1.4\n%fake pdf", "invalid"),
])
def test_invalid_files(data, code):
    with pytest.raises(ImageValidationError) as exc:
        decode_image(data, allowed_formats=FORMATS)
    assert exc.value.code == code


def test_truncated_jpeg_is_rejected():
    data = image_bytes(fmt="JPEG", size=(400, 400))
    with pytest.raises(ImageValidationError) as exc:
        decode_image(data[: len(data) // 2], allowed_formats=FORMATS)
    assert exc.value.code == "invalid"


def test_file_size_limit():
    with pytest.raises(ImageValidationError) as exc:
        decode_image(image_bytes(), max_bytes=100, allowed_formats=FORMATS)
    assert exc.value.code == "too_large"


def test_decompression_bomb_guard(monkeypatch):
    import utils

    monkeypatch.setattr(utils, "MAX_IMAGE_PIXELS", 1000)
    with pytest.raises(ImageValidationError) as exc:
        decode_image(image_bytes(size=(100, 100)), allowed_formats=FORMATS)
    assert exc.value.code == "too_many_pixels"


def test_load_rgb_image_backward_compatible_with_streams():
    arr = load_rgb_image(io.BytesIO(image_bytes()))
    assert arr.shape == (224, 224, 3)
    with pytest.raises(ValueError):
        load_rgb_image(io.BytesIO(b"garbage"))


def test_quality_signals():
    flat = decode_image(image_bytes(size=(300, 300), color=(30, 140, 40)))
    noisy = decode_image(image_bytes(size=(300, 300)))
    q_flat, q_noisy = image_quality(flat), image_quality(noisy)
    assert q_flat["blur_score"] < q_noisy["blur_score"]
    assert q_flat["plant_colour_fraction"] > 0.9  # pure green
    blue = image_quality(decode_image(image_bytes(size=(100, 100), color=(20, 40, 220))))
    assert blue["plant_colour_fraction"] < 0.05
