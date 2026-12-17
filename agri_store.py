"""KrishiAI Agri Store: catalogue loading, search/filter/sort, cart and crop recommendations.

Product discovery and a session cart only. No orders, payments or live retailer APIs.
Genuine (source-checked) and illustrative products live in separate files and are
never merged without their verification_status, which the UI always shows.
"""
from __future__ import annotations

import json
from pathlib import Path
from urllib.parse import urlparse

from config import DATA_DIR

GENUINE_PATH = DATA_DIR / "AGRI_STORE_CATALOGUE.json"
DEMO_PATH = DATA_DIR / "DEMO_AGRI_STORE_CATALOGUE.json"

CATEGORIES = ["fertilizers", "micronutrients", "fungicides", "insecticides", "herbicides",
              "organic", "seeds", "soil_health"]
DISEASE_CATEGORIES = {"fungicides", "insecticides", "herbicides"}
REQUIRED = ("product_id", "product_name", "brand", "category", "packs", "verification_status")
SORTS = ("price_asc", "price_desc", "name", "category")
MAX_QTY = 99


def valid_url(value) -> bool:
    if not isinstance(value, str) or not value:
        return False
    parsed = urlparse(value)
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def _valid_price(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and 0 < value < 10_000_000


def clean_product(raw, expected_status: str):
    """Return a sanitised product dict, or None if the record is unusable."""
    if not isinstance(raw, dict) or any(not raw.get(k) for k in REQUIRED):
        return None
    if raw["category"] not in CATEGORIES or raw["verification_status"] != expected_status:
        return None
    packs = [p for p in raw["packs"] if isinstance(p, dict) and str(p.get("size", "")).strip()]
    if not packs:
        return None
    product = dict(raw)
    # An invalid price becomes None, shown as "Price unavailable", never guessed.
    product["packs"] = [{"size": str(p["size"]).strip(),
                         "price_inr": p.get("price_inr") if _valid_price(p.get("price_inr")) else None}
                        for p in packs]
    for key in ("image_url", "retailer_url", "source_url", "official_info_url"):
        product[key] = raw.get(key) if valid_url(raw.get(key)) else ""
    product["crops"] = [str(c) for c in raw.get("crops", []) if c] if isinstance(raw.get("crops"), list) else []
    return product


def load_catalogue(path, expected_status: str) -> list:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    items = data.get("products", []) if isinstance(data, dict) else []
    out, seen = [], set()
    for raw in items if isinstance(items, list) else []:
        product = clean_product(raw, expected_status)
        if product and product["product_id"] not in seen:
            seen.add(product["product_id"])
            out.append(product)
    return out


def load_store(genuine_path=GENUINE_PATH, demo_path=DEMO_PATH) -> dict:
    return {"genuine": load_catalogue(genuine_path, "verified"),
            "demo": load_catalogue(demo_path, "illustrative")}


def min_price(product):
    prices = [p["price_inr"] for p in product["packs"] if p["price_inr"] is not None]
    return min(prices) if prices else None


def search(products, query="", category=None, crop=None, sort="name") -> list:
    q = (query or "").strip().casefold()
    fields = ("product_name", "brand", "category", "subcategory", "nutrients", "active_ingredient",
              "intended_use", "description")
    result = []
    for p in products:
        if category and p["category"] != category:
            continue
        if crop and crop.casefold() not in (c.casefold() for c in p["crops"]):
            continue
        haystack = " ".join([str(p.get(f, "")) for f in fields] + p["crops"]).casefold()
        if q and q not in haystack:
            continue
        result.append(p)
    if sort in ("price_asc", "price_desc"):
        priced = [p for p in result if min_price(p) is not None]
        unpriced = [p for p in result if min_price(p) is None]  # always last
        priced.sort(key=min_price, reverse=sort == "price_desc")
        return priced + unpriced
    if sort == "category":
        return sorted(result, key=lambda p: (CATEGORIES.index(p["category"]), p["product_name"].casefold()))
    return sorted(result, key=lambda p: p["product_name"].casefold())


def find(products, product_id):
    return next((p for p in products if p["product_id"] == product_id), None)


# ---------------------------------------------------------------------------
# Cart: {"<product_id>|<pack size>": quantity} kept in st.session_state
# ---------------------------------------------------------------------------
def cart_add(cart: dict, product, size: str, qty: int = 1) -> bool:
    pack = next((p for p in product["packs"] if p["size"] == size), None)
    if pack is None or pack["price_inr"] is None or not isinstance(qty, int) or qty < 1:
        return False
    key = f"{product['product_id']}|{size}"
    cart[key] = min(MAX_QTY, cart.get(key, 0) + qty)
    return True


def cart_set(cart: dict, key: str, qty) -> None:
    if not isinstance(qty, int) or qty < 1:
        cart.pop(key, None)
    else:
        cart[key] = min(MAX_QTY, qty)


def cart_lines(cart: dict, products) -> list:
    """Priced cart lines; entries whose product or price disappeared are skipped."""
    lines = []
    for key, qty in cart.items():
        pid, _, size = key.partition("|")
        product = find(products, pid)
        pack = next((p for p in product["packs"] if p["size"] == size), None) if product else None
        if pack is None or pack["price_inr"] is None:
            continue
        lines.append({"key": key, "product": product, "size": size, "qty": qty,
                      "unit_price": pack["price_inr"], "line_total": pack["price_inr"] * qty})
    return lines


def cart_total(lines) -> float:
    return sum(line["line_total"] for line in lines)


def cart_count(cart: dict) -> int:
    return sum(cart.values())


# ---------------------------------------------------------------------------
# Crop-specific recommendations (genuine catalogue only)
# ---------------------------------------------------------------------------
def recommend(genuine, crop: str, raw_class: str = "") -> dict:
    """Group genuine products relevant to a crop.

    Disease-management products need an exact crop + model-class match in
    "label_targets" (taken from the official label). Fertilizers are listed as
    crop nutrition only, never as a disease cure. Illustrative products are never used.
    """
    groups = {"disease_management": [], "fertilizers": [], "micronutrients": [], "soil_health": [], "biological": []}
    key = (crop or "").casefold()
    for p in genuine:
        if p["verification_status"] != "verified" or key not in (c.casefold() for c in p["crops"]):
            continue
        if p["category"] in DISEASE_CATEGORIES:
            if raw_class and raw_class in p.get("label_targets", []):
                groups["disease_management"].append(p)
        elif p["category"] == "organic":
            groups["biological"].append(p)
        elif p["category"] in groups:
            groups[p["category"]].append(p)
    return groups
