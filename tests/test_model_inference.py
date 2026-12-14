"""Real model loading and inference (no mocked predictions)."""
import numpy as np
import pytest

from conftest import FIXTURES, image_bytes
from predictor import ModelUnavailableError, load_model_and_classes, predict_image, split_class_name

CASES = [
    ("plantdoc_tomato_late_blight.jpg", "Tomato___Late_blight", False),
    ("plantdoc_corn_common_rust.jpg", "Corn_(maize)___Common_rust_", False),
    ("plantdoc_apple_scab.jpg", "Apple___Apple_scab", False),
    ("plantdoc_potato_early_blight.jpg", "Potato___Early_blight", False),
    ("plantdoc_bell_pepper_healthy.jpg", "Pepper,_bell___healthy", True),
]


def test_model_matches_class_mapping(model_and_classes):
    model, names = model_and_classes
    assert model.input_shape[1:] == (224, 224, 3)
    assert model.output_shape[-1] == len(names) == 38
    assert len(set(names)) == 38


def test_model_loaded_once(model_and_classes):
    assert load_model_and_classes()[0] is model_and_classes[0]


@pytest.mark.parametrize("fname,expected,healthy", CASES)
def test_field_photos(model_and_classes, fname, expected, healthy):
    model, names = model_and_classes
    pred = predict_image((FIXTURES / fname).read_bytes(), model, names)
    assert pred.raw_class == expected
    assert pred.is_healthy is healthy
    assert pred.status == ("healthy" if healthy else "disease")
    assert pred.confidence > 0.6
    assert [n for n, _ in pred.top][0] == expected
    probs = [p for _, p in pred.top]
    assert probs == sorted(probs, reverse=True)


def test_probabilities_are_a_distribution(model_and_classes):
    model, names = model_and_classes
    from utils import decode_image, preprocess_image

    arr = preprocess_image(decode_image((FIXTURES / CASES[0][0]).read_bytes()))
    probs = model.predict(arr[None], verbose=0)[0]
    assert np.isclose(probs.sum(), 1.0, atol=1e-4) and (probs >= 0).all()


@pytest.mark.parametrize("size", [(1, 1), (8, 8), (40, 25), (3000, 2000)])
def test_any_size_runs_inference(model_and_classes, size):
    """Regression for the old 'Given input size (512x3x3) ... output size too small' failure."""
    model, names = model_and_classes
    data = image_bytes(size=size, fmt="JPEG", color=(60, 140, 50)) if size[0] > 1000 else image_bytes(size=size)
    pred = predict_image(data, model, names)
    assert 0 <= pred.confidence <= 1
    if min(size) < 64:
        assert "small_image" in pred.warnings


def test_unrelated_image_is_flagged_uncertain(model_and_classes):
    model, names = model_and_classes
    pred = predict_image(image_bytes(size=(300, 300), color=(20, 40, 220)), model, names)  # plain blue
    assert "maybe_not_leaf" in pred.warnings
    assert pred.status == "uncertain"


def test_rotated_copy_gives_same_class(model_and_classes):
    import io

    from PIL import Image

    model, names = model_and_classes
    img = Image.open(FIXTURES / CASES[1][0])
    exif = Image.Exif()
    exif[0x0112] = 8
    buf = io.BytesIO()
    img.rotate(-90, expand=True).save(buf, format="JPEG", exif=exif, quality=92)
    assert predict_image(buf.getvalue(), model, names).raw_class == CASES[1][1]


def test_missing_model_raises(tmp_path):
    with pytest.raises(ModelUnavailableError):
        load_model_and_classes(tmp_path / "nope.keras", tmp_path / "nope.json")


def test_split_class_name():
    assert split_class_name("Corn_(maize)___Common_rust_") == ("Corn (maize)", "Common rust")
    assert split_class_name("Pepper,_bell___healthy") == ("Pepper bell", "healthy")


def test_predictions_are_deterministic(model_and_classes):
    """Regression: Keras Random* augmentation layers used to stay active in predict(),
    so the same photo got different results on each click."""
    model, names = model_and_classes
    data = (FIXTURES / CASES[3][0]).read_bytes()
    results = {(p.raw_class, round(p.confidence, 6)) for p in (predict_image(data, model, names) for _ in range(5))}
    assert len(results) == 1
