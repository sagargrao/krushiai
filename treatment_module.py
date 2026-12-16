"""Disease treatment, verified dosage calculator, and product catalogue module for Krushi AI.

Follows strict agricultural safety rules:
- Never invents pesticide dosages or mixing ratios.
- Returns 'Dosage not verified – consult an agricultural expert.' when no verified label rate exists.
- Never recommends fungicides as a cure for viral diseases.
- Never fabricates product prices, images, or checkout flows.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

TANK_CAPACITIES_LITRES: List[int] = [1, 5, 10, 15, 16, 20, 100]

UNVERIFIED_DOSAGE_MSG = "Dosage not verified – consult an agricultural expert."
UNVERIFIED_DOSAGE_MSG_KN = "ಪ್ರಮಾಣ ದೃಢೀಕರಿಸಲ್ಪಟ್ಟಿಲ್ಲ – ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ."
NO_PRODUCT_MSG = "No verified product recommendation available. Consult your local KVK or agricultural expert."
NO_PRODUCT_MSG_KN = "ದೃಢೀಕೃತ ಉತ್ಪನ್ನ ಶಿಫಾರಸು ಲಭ್ಯವಿಲ್ಲ. ನಿಮ್ಮ ಸ್ಥಳೀಯ ಕೆವಿಕೆ ಅಥವಾ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ."
DEMO_DISCLAIMER = "DEMO DATA — Product names, images, prices and availability are illustrative and are not verified for purchase."
DEMO_DISCLAIMER_KN = "ಡೆಮೊ ಮಾಹಿತಿ — ಉತ್ಪನ್ನದ ಹೆಸರು, ಚಿತ್ರಗಳು, ಬೆಲೆಗಳು ಮತ್ತು ಲಭ್ಯತೆ ಕೇವಲ ಪ್ರದರ್ಶನಕ್ಕಾಗಿ ಮಾತ್ರ, ಖರೀದಿಗೆ ದೃಢೀಕರಿಸಲ್ಪಟ್ಟಿಲ್ಲ."


def load_treatment_knowledge(
    path: Path = Path("CROP_TREATMENT_KNOWLEDGE.json"),
) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("entries", [])


def calculate_dosage(
    rate_per_litre: Optional[float],
    unit: str,
    tank_litres: int,
) -> Dict[str, Any]:
    """Calculate total product quantity for a given spray tank capacity."""
    if tank_litres not in TANK_CAPACITIES_LITRES:
        raise ValueError(f"Unsupported tank capacity: {tank_litres}L. Choose from {TANK_CAPACITIES_LITRES}.")
    if rate_per_litre is None or rate_per_litre <= 0:
        return {
            "verified": False,
            "message": UNVERIFIED_DOSAGE_MSG,
            "message_kn": UNVERIFIED_DOSAGE_MSG_KN,
            "tank_litres": tank_litres,
            "total_quantity": None,
            "unit": unit,
        }
    total = round(rate_per_litre * tank_litres, 3)
    return {
        "verified": True,
        "rate_per_litre": rate_per_litre,
        "tank_litres": tank_litres,
        "total_quantity": total,
        "unit": unit,
        "calculation_text": f"{rate_per_litre} {unit}/L × {tank_litres} L = {total} {unit}",
    }


def get_treatment_by_disease(
    disease_query: str,
    lang: str = "en",
    entries: Optional[List[Dict[str, Any]]] = None,
) -> Optional[Dict[str, Any]]:
    """Retrieve verified treatment entry by disease id or name."""
    if entries is None:
        entries = load_treatment_knowledge()
    q = disease_query.strip().lower()
    for entry in entries:
        if q in (
            entry.get("id", "").lower(),
            entry.get("disease_en", "").lower(),
        ):
            is_kn = lang.lower().startswith("kn")
            return {
                "id": entry["id"],
                "crop": entry["crop"],
                "disease": entry["disease_kn"] if is_kn else entry["disease_en"],
                "causal_organism": entry.get("causal_organism", ""),
                "symptoms": entry["symptoms_kn"] if is_kn else entry["symptoms_en"],
                "management": entry["management_kn"] if is_kn else entry["management_en"],
                "source_name": entry.get("source_name", ""),
                "source_url": entry.get("source_url", ""),
            }
    return None


def render_treatment_and_dosage_section(raw_name: str, lang: str = "en") -> None:
    """Render interactive spray tank dosage calculator & verified treatment lookup in Streamlit."""
    import streamlit as st

    is_kn = lang.lower().startswith("kn")
    title = "🧪 ಸಿಂಪಡಣೆ ಟ್ಯಾಂಕ್ ಪ್ರಮಾಣ ಕ್ಯಾಲ್ಕುಲೇಟರ್ ಮತ್ತು ದೃಢೀಕೃತ ಮಾಹಿತಿ" if is_kn else "🧪 Spray Tank Dosage Calculator & Verified Treatment"
    with st.expander(title, expanded=False):
        kb_entry = get_treatment_by_disease(raw_name.replace("___", " ").replace("_", " "), lang=lang)
        if kb_entry:
            st.markdown(f"**{kb_entry['crop']} — {kb_entry['disease']}**")
            st.write(kb_entry["symptoms"])
            st.write(kb_entry["management"])
            if kb_entry.get("source_url"):
                st.markdown(f"[{kb_entry['source_name']}]({kb_entry['source_url']})")

        tank_label = "ಸಿಂಪಡಣೆ ಟ್ಯಾಂಕ್ ಸಾಮರ್ಥ್ಯ (ಲೀಟರ್)" if is_kn else "Spray Tank Capacity (Litres)"
        tank_litres = st.selectbox(tank_label, TANK_CAPACITIES_LITRES, index=3, key="dosage_tank_select")
        res = calculate_dosage(None, "ml", tank_litres)
        st.info(res["message_kn"] if is_kn else res["message"])

        st.markdown("---")
        prod_hdr = "🛒 ಕೃಷಿ ಉತ್ಪನ್ನ ಶಿಫಾರಸುಗಳು — ಡೆಮೊ" if is_kn else "🛒 Agricultural Product Recommendations — Demo"
        st.markdown(f"**{prod_hdr}**")
        st.warning(DEMO_DISCLAIMER_KN if is_kn else DEMO_DISCLAIMER)
        crop_guess = raw_name.split("___")[0].replace("_", " ").strip()
        dis_guess = raw_name.split("___")[-1].replace("_", " ").strip()
        verified_prods = get_products_for_disease(crop_guess, dis_guess)
        demo_prods = get_demo_products_for_disease(crop_guess, dis_guess)
        if not verified_prods and not demo_prods:
            st.caption(NO_PRODUCT_MSG_KN if is_kn else NO_PRODUCT_MSG)
        else:
            cols = st.columns(min(len(demo_prods), 3)) if demo_prods else []
            for idx, p in enumerate(demo_prods[:3]):
                with cols[idx]:
                    img_path = p.get("image_path")
                    if img_path and Path(img_path).exists():
                        st.image(img_path, use_container_width=True)
                    st.caption("🏷️ Demo Product")
                    st.markdown(f"**{p['product_name']}**")
                    st.write(f"₹{p['price_inr']} • {p['pack_size']}")
                    st.caption(p.get("description", ""))
                    with st.expander("View Demo Details" if not is_kn else "ಡೆಮೊ ವಿವರಗಳನ್ನು ನೋಡಿ"):
                        st.write(f"**Brand:** {p['brand']}")
                        st.write(f"**Formulation:** {p['formulation']}")
                        st.write(f"**Active Ingredient:** {p['active_ingredient']}")
                        st.write(f"**Demo Retailer:** {p['retailer']}")
                        st.caption(DEMO_DISCLAIMER_KN if is_kn else DEMO_DISCLAIMER)


def load_demo_catalogue(
    path: Path = Path("DEMO_PRODUCT_CATALOGUE.json"),
) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("products", [])


def get_demo_products_for_disease(
    crop: str,
    disease: str,
    products: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Return illustrative demo products matching exact crop & disease, respecting viral safety guard."""
    if products is None:
        products = load_demo_catalogue()
    c_q = crop.strip().lower()
    d_q = disease.strip().lower()
    is_viral = "virus" in d_q or "viral" in d_q or "tungro" in d_q or "curl" in d_q
    matched: List[Dict[str, Any]] = []
    for p in products:
        if p.get("crop", "").strip().lower() != c_q:
            continue
        if p.get("disease", "").strip().lower() != d_q:
            continue
        if is_viral and "chemical" in p.get("category", "").strip().lower():
            continue
        if is_viral and p.get("category", "").strip().lower() in {"demo_fungicide", "demo_bactericide"}:
            continue
        matched.append(p)
    return matched


def load_product_catalogue(
    path: Path = Path("CROP_PRODUCT_CATALOGUE.json"),
) -> List[Dict[str, Any]]:
    if not path.exists():
        return []
    data = json.loads(path.read_text(encoding="utf-8"))
    return data.get("products", [])


def get_products_for_disease(
    crop: str,
    disease: str,
    products: Optional[List[Dict[str, Any]]] = None,
) -> List[Dict[str, Any]]:
    """Return verified products matching exact crop & disease, excluding chemical fungicides for viral diseases."""
    if products is None:
        products = load_product_catalogue()
    c_q = crop.strip().lower()
    d_q = disease.strip().lower()
    is_viral = "virus" in d_q or "viral" in d_q or "tungro" in d_q or "curl" in d_q
    matched: List[Dict[str, Any]] = []
    for p in products:
        if p.get("crop", "").strip().lower() != c_q:
            continue
        if p.get("disease", "").strip().lower() != d_q:
            continue
        if is_viral and p.get("category", "").strip().lower() == "chemical":
            continue
        url = p.get("product_url", "")
        if not url.startswith("https://"):
            continue
        matched.append(p)
    return matched

