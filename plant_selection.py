"""Crop selection helpers derived from the model class mapping."""
from __future__ import annotations

import json
from pathlib import Path


CANONICAL_CROPS = {
    "Apple": "Apple",
    "Blueberry": "Blueberry",
    "Cherry (including sour)": "Cherry",
    "Cherry": "Cherry",
    "Corn (maize)": "Corn / Maize",
    "Corn maize": "Corn / Maize",
    "Grape": "Grape",
    "Orange": "Orange",
    "Peach": "Peach",
    "Pepper bell": "Bell Pepper",
    "Bell Pepper": "Bell Pepper",
    "Potato": "Potato",
    "Raspberry": "Raspberry",
    "Soybean": "Soybean",
    "Squash": "Squash",
    "Strawberry": "Strawberry",
    "Tomato": "Tomato",
}


def normalize_crop(value: str) -> str:
    if not value:
        return ""
    cleaned = " ".join(value.replace("_", " ").replace(",", "").replace("___", " ").split()).strip()
    for alias, canonical in CANONICAL_CROPS.items():
        if cleaned.casefold() == alias.casefold():
            return canonical
    return cleaned


def crop_from_class(raw_class: str) -> str:
    crop = raw_class.partition("___")[0]
    return normalize_crop(crop)


def supported_crops(class_names=None, class_names_path=None) -> list[str]:
    if class_names is None:
        path = Path(class_names_path or "models/class_names.json")
        try:
            class_names = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return []
    crops = []
    for raw in class_names:
        crop = crop_from_class(raw)
        if crop and crop not in crops:
            crops.append(crop)
    return sorted(crops)


def crop_matches(selected_crop: str, predicted_crop: str) -> bool:
    if not selected_crop or selected_crop == "not_sure":
        return True
    return normalize_crop(selected_crop).casefold() == normalize_crop(predicted_crop).casefold()


def best_class_for_crop(scored, selected_crop: str):
    """Highest-probability (class, prob) among classes of the farmer's crop, or None.

    scored: [(raw_class, prob), ...] over all model classes.
    """
    matches = [(name, prob) for name, prob in scored if crop_matches(selected_crop, crop_from_class(name))]
    return max(matches, key=lambda item: item[1]) if matches else None
