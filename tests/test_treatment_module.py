from treatment_module import (
    DEMO_DISCLAIMER,
    TANK_CAPACITIES_LITRES,
    UNVERIFIED_DOSAGE_MSG,
    calculate_dosage,
    get_demo_products_for_disease,
    get_products_for_disease,
    get_treatment_by_disease,
    load_demo_catalogue,
    load_product_catalogue,
)


def test_dosage_calculator_verified_rate():
    res = calculate_dosage(2.0, "ml", 15)
    assert res["verified"] is True
    assert res["total_quantity"] == 30.0
    assert "2.0 ml/L × 15 L = 30.0 ml" in res["calculation_text"]


def test_dosage_calculator_unverified_fallback():
    res = calculate_dosage(None, "ml", 15)
    assert res["verified"] is False
    assert res["message"] == UNVERIFIED_DOSAGE_MSG


def test_supported_tank_capacities():
    assert TANK_CAPACITIES_LITRES == [1, 5, 10, 15, 16, 20, 100]


def test_treatment_lookup_en_and_kn():
    en = get_treatment_by_disease("rice_blast", lang="en")
    kn = get_treatment_by_disease("rice_blast", lang="kn")
    assert en is not None and kn is not None
    assert "Rice Blast" in en["disease"]
    assert "ರೈಸ್ ಬ್ಲಾಸ್ಟ್" in kn["disease"]
    assert en["source_url"].startswith("https://")


def test_product_catalogue_empty_default():
    assert load_product_catalogue() == []
    assert get_products_for_disease("Rice", "Rice Blast") == []


def test_product_matching_and_viral_and_url_guards():
    sample = [
        {
            "product_id": "p1",
            "crop": "Rice",
            "disease": "Rice Blast",
            "product_name": "Sample Fungicide",
            "brand": "TestBrand",
            "category": "chemical",
            "retailer": "BigHaat",
            "product_url": "https://www.bighaat.com/example",
        },
        {
            "product_id": "p2",
            "crop": "Tomato",
            "disease": "Tomato Yellow Leaf Curl Virus",
            "product_name": "Invalid Chemical For Virus",
            "brand": "TestBrand",
            "category": "chemical",
            "retailer": "BigHaat",
            "product_url": "https://www.bighaat.com/example2",
        },
        {
            "product_id": "p3",
            "crop": "Rice",
            "disease": "Rice Blast",
            "product_name": "Bad URL Product",
            "brand": "TestBrand",
            "category": "chemical",
            "retailer": "Unknown",
            "product_url": "http://insecure.example.com",
        },
    ]
    assert len(get_products_for_disease("Rice", "Rice Blast", products=sample)) == 1
    assert get_products_for_disease("Tomato", "Tomato Yellow Leaf Curl Virus", products=sample) == []


def test_demo_catalogue_and_separation():
    demo = load_demo_catalogue()
    assert len(demo) >= 10
    assert load_product_catalogue() == []  # verified catalogue remains strictly separate
    assert "DEMO DATA" in DEMO_DISCLAIMER

    tom_lb = get_demo_products_for_disease("Tomato", "Late blight")
    assert len(tom_lb) == 2
    assert get_demo_products_for_disease("Tomato", "Nonexistent Disease") == []

    # Viral disease only returns biological/IPM demo, never fungicides
    ylcv = get_demo_products_for_disease("Tomato", "Tomato Yellow Leaf Curl Virus")
    assert len(ylcv) == 1
    assert ylcv[0]["category"] == "biological"

