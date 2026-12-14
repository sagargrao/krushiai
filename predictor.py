"""Prediction service: one validated path from uploaded bytes to a result dict.

Used by the Streamlit app, the tests and the evaluation scripts. The model is
loaded once per process (thread-safe) and every prediction uses the same
preprocessing as training (utils.decode_image + utils.preprocess_image).

The classifier is a closed-set softmax model over the classes in
models/class_names.json. It cannot recognise crops or diseases outside those
classes; the uncertainty checks below only make that limitation visible.
"""
from __future__ import annotations

import logging
import threading
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from config import (
    ACCEPTED_IMAGE_FORMATS,
    BLUR_THRESHOLD,
    CLASS_NAMES_PATH,
    CONFIDENCE_THRESHOLD,
    IMAGE_SIZE,
    MARGIN_THRESHOLD,
    MAX_UPLOAD_BYTES,
    MIN_IMAGE_SIDE,
    MODEL_PATH,
    PLANT_COLOUR_MIN_FRACTION,
)
from utils import ImageValidationError, decode_image, image_quality, load_class_names, preprocess_image

logger = logging.getLogger("krishiai.predictor")

_lock = threading.Lock()
_cache: dict = {}


class ModelUnavailableError(RuntimeError):
    """The model file or class mapping is missing or inconsistent."""


def split_class_name(raw: str) -> tuple[str, str]:
    """'Tomato___Late_blight' -> ('Tomato', 'Late blight'). Crop comes from the predicted class."""
    crop, _, disease = raw.partition("___")
    crop = crop.replace("_", " ").replace(",", "").strip()
    disease = " ".join(disease.replace("_", " ").split()) or raw
    return crop, disease


@dataclass
class Prediction:
    raw_class: str
    crop: str
    disease: str
    confidence: float
    margin: float
    is_healthy: bool
    status: str  # "healthy" | "disease" | "uncertain"
    top: list = field(default_factory=list)  # [(raw_class, prob), ...]
    warnings: list = field(default_factory=list)  # stable codes, translated by the UI
    quality: dict = field(default_factory=dict)

    def as_dict(self) -> dict:
        return {
            "name": self.raw_class,
            "crop": self.crop,
            "disease": self.disease,
            "confidence": self.confidence,
            "margin": self.margin,
            "is_healthy": self.is_healthy,
            "status": self.status,
            "top": [[n, float(p)] for n, p in self.top],
            "warnings": list(self.warnings),
            "quality": dict(self.quality),
        }


def load_model_and_classes(model_path: Path = MODEL_PATH, class_names_path: Path = CLASS_NAMES_PATH):
    """Load (and cache) the Keras model and class names, validating that they match."""
    key = (str(model_path), str(class_names_path))
    with _lock:
        if key in _cache:
            return _cache[key]
        if not Path(model_path).exists() or not Path(class_names_path).exists():
            raise ModelUnavailableError(f"Model or class names not found ({model_path}).")
        import tensorflow as tf  # imported lazily so non-ML code/tests stay light

        from model import inference_model

        model = inference_model(tf.keras.models.load_model(model_path, compile=False))
        names = load_class_names(class_names_path)
        n_out = int(model.output_shape[-1])
        if n_out != len(names):
            raise ModelUnavailableError(
                f"Model has {n_out} outputs but class_names.json lists {len(names)} classes."
            )
        expected_input = (IMAGE_SIZE[0], IMAGE_SIZE[1], 3)
        if tuple(model.input_shape[1:]) != expected_input:
            raise ModelUnavailableError(f"Model input {model.input_shape} != {expected_input}.")
        logger.info("Loaded model %s with %d classes", Path(model_path).name, n_out)
        _cache[key] = (model, names)
        return model, names


def predict_image(
    data,
    model=None,
    class_names=None,
    confidence_threshold: float = CONFIDENCE_THRESHOLD,
    margin_threshold: float = MARGIN_THRESHOLD,
    top_k: int = 3,
) -> Prediction:
    """Validate, preprocess and classify one image (bytes, path, stream or PIL image).

    Raises ImageValidationError for unusable files and ModelUnavailableError if
    the model cannot be loaded. Never returns a fabricated result.
    """
    if model is None or class_names is None:
        model, class_names = load_model_and_classes()

    image = decode_image(data, max_bytes=MAX_UPLOAD_BYTES, allowed_formats=ACCEPTED_IMAGE_FORMATS)
    quality = image_quality(image)
    batch = np.expand_dims(preprocess_image(image), axis=0)
    with _lock:  # Keras predict is not guaranteed re-entrant across Streamlit threads
        probs = np.asarray(model(batch, training=False).numpy()[0], dtype=np.float64)
    if probs.shape != (len(class_names),) or not np.all(np.isfinite(probs)):
        raise ModelUnavailableError("Model returned an unexpected output.")

    order = np.argsort(probs)[::-1]
    best = int(order[0])
    confidence = float(probs[best])
    margin = float(probs[best] - probs[int(order[1])]) if len(order) > 1 else confidence
    raw = class_names[best]
    crop, disease = split_class_name(raw)
    is_healthy = "healthy" in raw.lower()

    warnings = []
    if min(quality["width"], quality["height"]) < MIN_IMAGE_SIDE:
        warnings.append("small_image")
    if quality["blur_score"] < BLUR_THRESHOLD:
        warnings.append("blurry")
    if quality["brightness"] < 35:
        warnings.append("too_dark")
    elif quality["brightness"] > 240:
        warnings.append("too_bright")
    if quality["plant_colour_fraction"] < PLANT_COLOUR_MIN_FRACTION:
        warnings.append("maybe_not_leaf")
    low_conf = confidence < confidence_threshold
    ambiguous = margin < margin_threshold
    if low_conf:
        warnings.append("low_confidence")
    if ambiguous:
        warnings.append("ambiguous")

    uncertain = low_conf or ambiguous or "maybe_not_leaf" in warnings
    status = "uncertain" if uncertain else ("healthy" if is_healthy else "disease")
    top = [(class_names[int(i)], float(probs[int(i)])) for i in order[:top_k]]
    logger.info("prediction=%s conf=%.3f margin=%.3f status=%s warnings=%s", raw, confidence, margin, status, warnings)
    return Prediction(raw, crop, disease, confidence, margin, is_healthy, status, top, warnings, quality)


__all__ = [
    "ImageValidationError",
    "ModelUnavailableError",
    "Prediction",
    "load_model_and_classes",
    "predict_image",
    "split_class_name",
]
