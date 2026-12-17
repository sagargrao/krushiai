import json

from dosage_calculator import TANK_CAPACITIES_LITRES, calculate_tank_quantity
from plant_selection import crop_matches, supported_crops
from symptom_analysis import analyze_symptoms
from verified_product_service import find_verified_products, load_catalogue


def test_supported_crops_derived_from_model_mapping():
    classes = [
        "Tomato___Late_blight",
        "Tomato___healthy",
        "Pepper,_bell___Bacterial_spot",
        "Apple___Apple_scab",
    ]
    assert supported_crops(classes) == ["Apple", "Bell Pepper", "Tomato"]


def test_crop_match_and_mismatch():
    assert crop_matches("Tomato", "Tomato")
    assert not crop_matches("Apple", "Tomato")
    assert crop_matches("not_sure", "Tomato")


def test_symptom_consistency_and_conflict():
    consistent = analyze_symptoms(
        "Tomato___Late_blight",
        ["brown_spots", "water_soaked"],
    )
    conflicting = analyze_symptoms(
        "Tomato___Late_blight",
        ["mosaic", "leaf_curl"],
    )
    assert consistent["consistent"] is True
    assert conflicting["consistent"] is False
    assert "do not fully match" in conflicting["message"]


def test_empty_symptoms_do_not_create_diagnosis():
    result = analyze_symptoms("Tomato___healthy", [])
    assert result["consistent"] is None
    assert result["status"] == "not_reported"


def test_catalogue_has_no_fake_records_and_exact_lookup_falls_back():
    catalogue = load_catalogue()
    assert catalogue["products"] == []
    assert find_verified_products("Tomato", "Late blight") == []


def test_verified_product_exact_matching(tmp_path):
    path = tmp_path / "catalogue.json"
    path.write_text(json.dumps({"products": [
        {
            "product_id": "one",
            "product_name": "Test Record",
            "suitable_crops": ["Tomato"],
            "target_diseases": ["Early blight"],
            "product_category": "fungicide",
        },
        {
            "product_id": "two",
            "product_name": "Wrong crop",
            "suitable_crops": ["Apple"],
            "target_diseases": ["Early blight"],
            "product_category": "fungicide",
        },
    ]}), encoding="utf-8")
    assert [p["product_id"] for p in find_verified_products("Tomato", "Early blight", path=path)] == ["one"]
    assert find_verified_products("Tomato", "Mosaic virus", path=path) == []


def test_per_litre_dosage_calculation():
    product = {"dosage_type": "per_litre", "dosage_unit": "ml", "label_rate": 2.5}
    result = calculate_tank_quantity(product, 10)
    assert result["verified"] is True
    assert result["quantity"] == 25
    assert result["unit"] == "ml"


def test_area_dosage_and_missing_dosage_are_not_converted():
    area = {"dosage_type": "per_hectare", "dosage_unit": "ml", "label_rate": 500}
    missing = {"dosage_type": "per_litre", "dosage_unit": "ml", "label_rate": None}
    assert calculate_tank_quantity(area, 10)["verified"] is False
    assert calculate_tank_quantity(missing, 10)["verified"] is False


def test_supported_tank_sizes():
    assert TANK_CAPACITIES_LITRES == [1, 5, 10, 15, 16, 20, 100]


def test_symptom_ui_removed_and_plant_selection_retained():
    from pathlib import Path

    app_src = Path("app.py").read_text(encoding="utf-8")
    assert "step3_symptoms_title" not in app_src
    assert "selected_symptom_labels" not in app_src
    assert "symptom_description_input" not in app_src
    assert "symptom_duration_select" not in app_src
    assert "selected_crop_label" in app_src
