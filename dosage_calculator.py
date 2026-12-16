"""Validated spray-tank calculations for explicitly verified label rates."""
from __future__ import annotations


TANK_CAPACITIES_LITRES = [1, 5, 10, 15, 16, 20, 100]


def calculate_tank_quantity(product: dict, tank_capacity_litres: float) -> dict:
    result = {"verified": False, "quantity": None, "unit": "", "explanation": "Dosage not verified. Please consult the official product label or an agricultural expert."}
    if not isinstance(product, dict) or tank_capacity_litres not in TANK_CAPACITIES_LITRES:
        return result
    rate = product.get("label_rate")
    unit = str(product.get("dosage_unit", "")).strip().lower()
    rate_type = str(product.get("dosage_type", "")).strip().lower()
    try:
        numeric_rate = float(rate)
    except (TypeError, ValueError):
        return result
    if numeric_rate <= 0:
        return result
    if rate_type not in ("per_litre", "per_liter"):
        result["explanation"] = "This dosage is area-based or otherwise not suitable for per-tank conversion. Consult the official label."
        return result
    if unit not in ("ml", "g", "gram", "grams", "liter", "litre", "l"):
        return result
    quantity = numeric_rate * float(tank_capacity_litres)
    display_unit = "ml" if unit == "ml" else ("g" if unit.startswith("g") else unit)
    return {
        "verified": True,
        "quantity": round(quantity, 3),
        "unit": display_unit,
        "explanation": f"{numeric_rate:g} {display_unit} per litre × {tank_capacity_litres:g} litres",
    }
