"""KrishiAI Agri Store: catalogue loading, search/filter/sort, cart and crop recommendations.

Product discovery and a session cart only; buying happens on the store's own site.
BigHaat has no public product API, so prices, stock and images come from the schema.org
Product data its listing pages publish. Refresh them with: python agri_store.py
Anything without a listing gets a BigHaat search link, never invented details.
"""
from __future__ import annotations

import json
import re
import time
import urllib.request
from datetime import date
from pathlib import Path
from urllib.parse import quote, urlparse

from config import DATA_DIR

CATALOGUE_PATH = DATA_DIR / "AGRI_STORE_CATALOGUE.json"
BIGHAAT = "https://www.bighaat.com"
CRAWL_DELAY_SECONDS = 10  # from bighaat.com/robots.txt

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


def search_url(term: str) -> str:
    """BigHaat's search page (the SearchAction URL its own pages declare)."""
    return f"{BIGHAAT}/search/{quote(term, safe='')}"


# Classes whose own name finds poor results on the store. Virus vectors are searched
# instead of the virus; "" = no product controls it, so no link is offered.
SEARCH_TERMS = {
    "Apple___Cedar_apple_rust": "rust",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": "leaf spot",
    "Corn_(maize)___Common_rust_": "rust",
    "Corn_(maize)___Northern_Leaf_Blight": "leaf blight",
    "Grape___Esca_(Black_Measles)": "",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": "leaf blight",
    "Orange___Haunglongbing_(Citrus_greening)": "psyllid",
    "Strawberry___Leaf_scorch": "leaf spot",
    "Tomato___Septoria_leaf_spot": "leaf spot",
    "Tomato___Spider_mites Two-spotted_spider_mite": "mites",
    "Tomato___Target_Spot": "leaf spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "whitefly",
    "Tomato___Tomato_mosaic_virus": "",
}


def disease_search_term(raw_class: str) -> str:
    disease = (raw_class or "").partition("___")[2]
    if not disease or "healthy" in disease.lower():
        return ""
    return SEARCH_TERMS.get(raw_class, disease.replace("_", " ").strip().lower())


def clean_product(raw):
    """Return a sanitised product dict, or None if the record is unusable."""
    if not isinstance(raw, dict) or any(not raw.get(k) for k in REQUIRED):
        return None
    if raw["category"] not in CATEGORIES or raw["verification_status"] != "verified":
        return None
    packs = [p for p in raw["packs"] if isinstance(p, dict) and str(p.get("size", "")).strip()]
    if not packs:
        return None
    product = dict(raw)
    # An invalid price becomes None, shown as "Price unavailable", never guessed.
    product["packs"] = [{"size": str(p["size"]).strip(),
                         "price_inr": p.get("price_inr") if _valid_price(p.get("price_inr")) else None,
                         "mrp_inr": p.get("mrp_inr") if _valid_price(p.get("mrp_inr")) else None,
                         "in_stock": p.get("in_stock") if isinstance(p.get("in_stock"), bool) else None}
                        for p in packs]
    for key in ("image_url", "retailer_url", "source_url", "official_info_url"):
        product[key] = raw.get(key) if valid_url(raw.get(key)) else ""
    product["crops"] = [str(c) for c in raw.get("crops", []) if c] if isinstance(raw.get("crops"), list) else []
    return product


def load_catalogue(path=CATALOGUE_PATH) -> list:
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    items = data.get("products", []) if isinstance(data, dict) else []
    out, seen = [], set()
    for raw in items if isinstance(items, list) else []:
        product = clean_product(raw)
        if product and product["product_id"] not in seen:
            seen.add(product["product_id"])
            out.append(product)
    return out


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
    if (pack is None or pack["price_inr"] is None or pack.get("in_stock") is False
            or not isinstance(qty, int) or qty < 1):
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
# Crop-specific recommendations
# ---------------------------------------------------------------------------
def recommend(products, crop: str, raw_class: str = "") -> dict:
    """Group products relevant to a crop.

    Disease-management products need an exact crop + model-class match in
    "label_targets" (taken from the official label). Fertilizers are listed as
    crop nutrition only, never as a disease cure.
    """
    groups = {"disease_management": [], "fertilizers": [], "micronutrients": [], "soil_health": [], "biological": []}
    key = (crop or "").casefold()
    for p in products:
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


# ---------------------------------------------------------------------------
# Catalogue refresh from the product data BigHaat publishes on each listing page
# ---------------------------------------------------------------------------
def parse_listing(html: str):
    """Return {"image_url", "packs"} from a listing's schema.org Product, or None."""
    for block in re.findall(r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>', html, re.S):
        try:
            data = json.loads(block, strict=False)
        except ValueError:
            continue
        for item in data if isinstance(data, list) else [data]:
            if not isinstance(item, dict) or item.get("@type") != "Product":
                continue
            offers = item.get("offers") or []
            packs = []
            for o in offers if isinstance(offers, list) else [offers]:
                if not o.get("sku") or o.get("priceCurrency") != "INR":
                    continue
                mrp = next((s.get("price") for s in o.get("priceSpecification") or []
                            if str(s.get("priceType", "")).endswith("StrikethroughPrice")), None)
                stock = {"InStock": True, "OutOfStock": False}.get(str(o.get("availability", "")).rsplit("/", 1)[-1])
                packs.append({"size": o["sku"], "price_inr": o.get("price"), "mrp_inr": mrp, "in_stock": stock})
            packs.sort(key=lambda k: k["price_inr"] or float("inf"))
            images = item.get("image") or []
            image = images if isinstance(images, str) else next(iter(images), "")
            return {"image_url": image, "packs": packs} if packs else None
    return None


def refresh_catalogue(path=CATALOGUE_PATH) -> None:
    """Update price, stock and image of every BigHaat listing; failed listings keep their old date."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    listings = [p for p in data["products"] if str(p.get("retailer_url", "")).startswith(f"{BIGHAAT}/products/")]
    for i, product in enumerate(listings):
        if i:
            time.sleep(CRAWL_DELAY_SECONDS)
        try:
            req = urllib.request.Request(product["retailer_url"], headers={"User-Agent": "Mozilla/5.0 (catalogue refresh)"})
            with urllib.request.urlopen(req, timeout=30) as resp:  # noqa: S310 (https://www.bighaat.com only)
                live = parse_listing(resp.read().decode("utf-8", "replace"))
        except OSError as exc:
            live = None
            print(f"{product['product_id']}: {exc}")
        if not live:
            print(f"{product['product_id']}: NOT updated")
            continue
        product.update(live, last_verified=date.today().isoformat())
        print(f"{product['product_id']}: {len(live['packs'])} packs")
    data["catalogue_version"] = date.today().isoformat()
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    refresh_catalogue()
