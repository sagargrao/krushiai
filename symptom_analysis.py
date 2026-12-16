"""Transparent rule-based comparison of farmer symptoms and a model prediction."""
from __future__ import annotations


SYMPTOM_OPTIONS = [
    ("yellow_spots", "Yellow spots on leaves", "ಎಲೆಯ ಮೇಲೆ ಹಳದಿ ಚುಕ್ಕೆಗಳು"),
    ("brown_spots", "Brown spots on leaves", "ಎಲೆಯ ಮೇಲೆ ಕಂದು ಚುಕ್ಕೆಗಳು"),
    ("black_spots", "Black spots on leaves", "ಎಲೆಯ ಮೇಲೆ ಕಪ್ಪು ಚುಕ್ಕೆಗಳು"),
    ("white_powder", "White powder-like coating", "ಬಿಳಿ ಪುಡಿ ರೀತಿಯ ಪದರ"),
    ("yellow_leaf", "Yellowing of the complete leaf", "ಸಂಪೂರ್ಣ ಎಲೆ ಹಳದಿಯಾಗುವುದು"),
    ("leaf_curl", "Leaf curling", "ಎಲೆ ಸುರುಳಿಯಾಗುವುದು"),
    ("dry_edges", "Dry or burnt leaf edges", "ಎಲೆಯ ಅಂಚು ಒಣಗುವುದು ಅಥವಾ ಸುಡುತ್ತಿರುವುದು"),
    ("holes", "Holes in leaves", "ಎಲೆಗಳಲ್ಲಿ ರಂಧ್ರಗಳು"),
    ("fungal_growth", "White or grey fungal growth", "ಬಿಳಿ ಅಥವಾ ಬೂದು ಶಿಲೀಂಧ್ರ ಬೆಳವಣಿಗೆ"),
    ("water_soaked", "Water-soaked patches", "ನೀರಿನಿಂದ ನೆನೆದ ಕಲೆಗಳು"),
    ("wilting", "Leaf wilting", "ಎಲೆ ಬಾಡುವುದು"),
    ("mosaic", "Mosaic patterns", "ಮೊಸಾಯಿಕ್ ಮಾದರಿ"),
    ("rust_spots", "Rust-coloured spots", "ತುಕ್ಕು ಬಣ್ಣದ ಚುಕ್ಕೆಗಳು"),
    ("deformation", "Unusual leaf deformation", "ಎಲೆಯ ಅಸಾಮಾನ್ಯ ರೂಪಾಂತರ"),
    ("stem_lesions", "Stem lesions", "ಕಾಂಡದ ಮೇಲೆ ಗಾಯಗಳು"),
    ("other", "Other symptoms", "ಇತರ ಲಕ್ಷಣಗಳು"),
]


def _prediction_signals(raw_name: str) -> set[str]:
    name = raw_name.lower()
    signals = set()
    if "healthy" in name:
        return {"healthy"}
    if "powdery" in name or "mildew" in name:
        signals.update({"white_powder", "fungal_growth", "yellow_leaf"})
    if "rust" in name:
        signals.update({"rust_spots", "yellow_spots"})
    if "bacterial" in name:
        signals.update({"brown_spots", "black_spots", "yellow_spots", "water_soaked"})
    if any(word in name for word in ("blight", "scab", "rot", "spot", "scorch")):
        signals.update({"brown_spots", "black_spots", "yellow_spots", "dry_edges", "water_soaked"})
    if "mosaic" in name or "curl" in name:
        signals.update({"mosaic", "leaf_curl", "yellow_leaf", "deformation"})
    if "mite" in name:
        signals.update({"yellow_spots", "dry_edges", "leaf_curl", "deformation"})
    if "mold" in name:
        signals.update({"fungal_growth", "white_powder", "yellow_leaf"})
    if "septoria" in name:
        signals.update({"brown_spots", "black_spots", "yellow_spots"})
    return signals


def analyze_symptoms(raw_name: str, selected: list[str], additional_text: str = "", lang: str = "en") -> dict:
    """Compare selected symptoms with known visual patterns; never change the model result."""
    selected_set = set(selected)
    expected = _prediction_signals(raw_name)
    if not selected_set:
        return {
            "status": "not_reported",
            "consistent": None,
            "selected": [],
            "message": ("ರೋಗಿಯ ಲಕ್ಷಣಗಳನ್ನು ನೀಡಲಾಗಿಲ್ಲ." if lang == "kn"
                        else "No farmer-reported symptoms were provided."),
        }
    if "healthy" in expected:
        consistent = "yellow_spots" not in selected_set and "brown_spots" not in selected_set and "black_spots" not in selected_set
        status = "consistent" if consistent else "conflicting"
    else:
        matches = len(selected_set & expected)
        consistent = matches > 0
        status = "consistent" if consistent else ("partial" if "other" in selected_set else "conflicting")

    text = (additional_text or "").strip().lower()
    if text:
        for symptom_id, en_label, kn_label in SYMPTOM_OPTIONS:
            label = kn_label if lang == "kn" else en_label
            if label.lower() in text:
                selected_set.add(symptom_id)
        if consistent is not None:
            consistent = consistent or len(selected_set & expected) > 0
            if not consistent:
                status = "conflicting"

    if lang == "kn":
        message = ("ರೋಗಿಯ ಲಕ್ಷಣಗಳು ಚಿತ್ರ-ಆಧಾರಿತ ಭವಿಷ್ಯವಾಣಿಗೆ ಹೊಂದಿಕೊಂಡಿವೆ."
                   if consistent else
                   "ನಿಮ್ಮ ವರದಿಯಾದ ಲಕ್ಷಣಗಳು ಚಿತ್ರ-ಆಧಾರಿತ ಭವಿಷ್ಯವಾಣಿಗೆ ಪೂರ್ಣವಾಗಿ ಹೊಂದಿಕೆಯಾಗುತ್ತಿಲ್ಲ. "
                   "ಲಕ್ಷಣಗಳನ್ನು ಪರಿಶೀಲಿಸಿ ಮತ್ತು ಚಿಕಿತ್ಸೆಗೆ ಮುನ್ನ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.")
    else:
        message = ("The reported symptoms are consistent with the image-based prediction."
                   if consistent else
                   "Your reported symptoms do not fully match the image-based prediction. "
                   "Please verify the symptoms and consult an agricultural expert before applying treatment.")
    return {
        "status": status,
        "consistent": consistent,
        "selected": sorted(selected_set),
        "message": message,
    }
