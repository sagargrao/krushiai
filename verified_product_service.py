"""Exact-match lookup for a separate, verified agricultural product catalogue."""
from __future__ import annotations

import json
from pathlib import Path

try:
    from config import VERIFIED_PRODUCT_CATALOGUE_PATH
except ImportError:
    VERIFIED_PRODUCT_CATALOGUE_PATH = Path(__file__).resolve().parent / "data" / "VERIFIED_PRODUCT_CATALOGUE.json"

ROOT_DIR = Path(__file__).resolve().parent
DEFAULT_CATALOGUE = VERIFIED_PRODUCT_CATALOGUE_PATH


def load_catalogue(path=None) -> dict:
    catalogue_path = Path(path or DEFAULT_CATALOGUE)
    try:
        data = json.loads(catalogue_path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {"products": []}
    except (OSError, ValueError):
        return {"products": []}


def find_verified_products(crop: str, disease: str, category: str = "", path=None) -> list[dict]:
    crop_key = (crop or "").strip().casefold()
    disease_key = (disease or "").strip().casefold()
    if not crop_key or not disease_key:
        return []
    products = load_catalogue(path).get("products", [])
    matches = []
    for product in products:
        if not isinstance(product, dict):
            continue
        suitable_crops = [str(v).strip().casefold() for v in product.get("suitable_crops", product.get("suitable_crop", []))] if isinstance(product.get("suitable_crops", product.get("suitable_crop", [])), list) else [str(product.get("suitable_crops", product.get("suitable_crop", ""))).strip().casefold()]
        targets = [str(v).strip().casefold() for v in product.get("target_diseases", product.get("target_disease", []))] if isinstance(product.get("target_diseases", product.get("target_disease", [])), list) else [str(product.get("target_diseases", product.get("target_disease", ""))).strip().casefold()]
        if crop_key in suitable_crops and disease_key in targets:
            if str(product.get("product_category", "")).casefold() in ("viral", "insecticide", "pesticide"):
                continue
            matches.append(product)
    return matches
