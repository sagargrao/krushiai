import json
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

import agri_store as store
from dosage_calculator import calculate_tank_quantity
from i18n import TRANSLATIONS

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def product(pid="P1", category="fertilizers", packs=None, crops=("Tomato",), status="verified", **extra):
    return {"product_id": pid, "product_name": f"Name {pid}", "brand": "B", "category": category,
            "packs": packs if packs is not None else [{"size": "1 kg", "price_inr": 100}],
            "crops": list(crops), "verification_status": status, **extra}


def write(tmp_path, products, name="c.json"):
    path = tmp_path / name
    path.write_text(json.dumps({"products": products}), encoding="utf-8")
    return path


def test_real_catalogues_load_and_stay_separate():
    data = store.load_store()
    assert data["genuine"] and data["demo"]
    assert all(p["verification_status"] == "verified" for p in data["genuine"])
    assert all(p["verification_status"] == "illustrative" for p in data["demo"])
    assert not {p["product_id"] for p in data["genuine"]} & {p["product_id"] for p in data["demo"]}
    assert {p["category"] for p in data["demo"]} == set(store.CATEGORIES)


def test_wrong_status_never_crosses_catalogues(tmp_path):
    path = write(tmp_path, [product("D", status="illustrative")])
    assert store.load_catalogue(path, "verified") == []


def test_empty_missing_and_invalid_records(tmp_path):
    assert store.load_catalogue(tmp_path / "missing.json", "verified") == []
    assert store.load_catalogue(write(tmp_path, []), "verified") == []
    bad = [product("A", category="toys"), product("B", packs=[]), {"product_id": "C"}, "junk",
           product("OK"), product("OK")]  # duplicate id dropped
    assert [p["product_id"] for p in store.load_catalogue(write(tmp_path, bad), "verified")] == ["OK"]


def test_invalid_prices_and_urls_are_neutralised(tmp_path):
    raw = product("X", packs=[{"size": "1 kg", "price_inr": -5}, {"size": "5 kg", "price_inr": "cheap"},
                             {"size": "10 kg", "price_inr": True}],
                  image_url="javascript:alert(1)", retailer_url="ftp://x", source_url="")
    p = store.load_catalogue(write(tmp_path, [raw]), "verified")[0]
    assert all(pack["price_inr"] is None for pack in p["packs"])
    assert p["image_url"] == p["retailer_url"] == ""
    assert store.min_price(p) is None
    assert not store.cart_add({}, p, "1 kg")  # unpriced packs cannot enter the cart


def test_search_filter_and_sort():
    items = [product("A", packs=[{"size": "1 kg", "price_inr": 300}], nutrients="Zinc 21%"),
             product("B", category="fungicides", packs=[{"size": "1 l", "price_inr": 100}], crops=("Potato",)),
             product("C", packs=[{"size": "1 kg", "price_inr": None}])]
    assert [p["product_id"] for p in store.search(items, "zinc")] == ["A"]
    assert [p["product_id"] for p in store.search(items, category="fungicides")] == ["B"]
    assert [p["product_id"] for p in store.search(items, crop="tomato")] == ["A", "C"]
    assert [p["product_id"] for p in store.search(items, sort="price_asc")] == ["B", "A", "C"]
    assert [p["product_id"] for p in store.search(items, sort="price_desc")] == ["A", "B", "C"]
    assert [p["product_id"] for p in store.search(items, "name", crop="Tomato", sort="price_desc")] == ["A", "C"]
    assert [p["product_id"] for p in store.search(items, sort="category")] == ["A", "C", "B"]


def test_cart_add_change_remove_and_total():
    a = product("A", packs=[{"size": "1 kg", "price_inr": 250}, {"size": "5 kg", "price_inr": 1000}])
    b = product("B", packs=[{"size": "1 l", "price_inr": 350}])
    cart = {}
    assert store.cart_add(cart, a, "1 kg", 2) and store.cart_add(cart, b, "1 l")
    assert not store.cart_add(cart, a, "2 kg") and not store.cart_add(cart, a, "1 kg", 0)
    lines = store.cart_lines(cart, [a, b])
    assert [(l["unit_price"], l["qty"], l["line_total"]) for l in lines] == [(250, 2, 500), (350, 1, 350)]
    assert store.cart_total(lines) == 850 and store.cart_count(cart) == 3
    store.cart_set(cart, "A|1 kg", 500)
    assert cart["A|1 kg"] == store.MAX_QTY
    store.cart_set(cart, "A|1 kg", 0)
    assert "A|1 kg" not in cart
    assert store.cart_total(store.cart_lines(cart, [a, b])) == 350
    assert store.cart_lines({"GONE|1 kg": 1}, [a, b]) == []


def test_recommendations_are_genuine_label_matched_and_grouped():
    genuine = [product("F"), product("M", category="micronutrients"),
               product("FU", category="fungicides", label_targets=["Tomato___Late_blight"]),
               product("FU2", category="fungicides"), product("O", category="organic")]
    groups = store.recommend(genuine, "Tomato", "Tomato___Late_blight")
    assert [p["product_id"] for p in groups["disease_management"]] == ["FU"]
    assert [p["product_id"] for p in groups["fertilizers"]] == ["F"]
    assert [p["product_id"] for p in groups["biological"]] == ["O"]
    assert not store.recommend(genuine, "Tomato", "Tomato___Early_blight")["disease_management"]
    assert not any(store.recommend(genuine, "Apple", "Apple___Apple_scab").values())
    demo = [product("D", status="illustrative")]
    assert not any(store.recommend(demo, "Tomato").values())


def test_demo_products_never_give_a_dosage():
    for p in store.load_store()["demo"]:
        assert calculate_tank_quantity(p, 15)["verified"] is False


def test_store_labels_exist_in_both_languages():
    en = {k for k in TRANSLATIONS["en"] if k.startswith("store_")}
    kn = {k for k in TRANSLATIONS["kn"] if k.startswith("store_")}
    assert en == kn and len(en) > 50
    assert {f"store_cat_{c}" for c in store.CATEGORIES} <= en


@pytest.mark.parametrize("lang", ["en", "kn"])
def test_store_page_cart_and_details(lang):
    at = AppTest.from_file(APP, default_timeout=180)
    at.session_state["page"] = "store"
    at.session_state["language"] = lang
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    T = TRANSLATIONS[lang]
    assert any(T["store_title"] in m.value for m in at.markdown)
    at.button(key="g_add_GEN-FERT-DAP-50").click().run()
    at.button(key="g_add_GEN-FERT-DAP-50").click().run()
    assert at.session_state["cart"] == {"GEN-FERT-DAP-50|50 kg": 2}
    assert any("₹2,700" in m.value for m in at.markdown)
    at.button(key="rm_GEN-FERT-DAP-50|50 kg").click().run()
    assert at.session_state["cart"] == {}
    at.button(key="g_view_GEN-FERT-IFFCO-NANOUREA-500").click().run()
    assert not at.exception
    assert any("IFFCO Nano Urea Plus" in m.value for m in at.markdown)
    at.button(key="store_back").click().run()
    assert at.session_state["store_product"] is None


def test_best_class_for_selected_crop():
    from plant_selection import best_class_for_crop
    scored = [("Tomato___Late_blight", 0.6), ("Potato___Early_blight", 0.1), ("Potato___Late_blight", 0.3)]
    assert best_class_for_crop(scored, "Potato") == ("Potato___Late_blight", 0.3)
    assert best_class_for_crop(scored, "Apple") is None


def test_genuine_treatment_products_have_images_label_targets_and_safe_doses():
    genuine = store.load_store()["genuine"]
    covered = {t for p in genuine for t in p.get("label_targets", [])}
    assert {"Tomato___Early_blight", "Tomato___Late_blight", "Potato___Late_blight",
            "Corn_(maize)___Northern_Leaf_Blight", "Apple___Apple_scab"} <= covered
    for p in genuine:
        if p["category"] in store.DISEASE_CATEGORIES:
            assert p["image_url"].startswith("https://cdn.shopify.com/")
            assert set(p.get("label_doses", {})) <= set(p.get("label_targets", []))
    saaf = store.find(genuine, "GEN-FUNG-SAAF")
    calc = calculate_tank_quantity(saaf["label_doses"]["Potato___Late_blight"], 15)
    assert calc["verified"] and calc["quantity"] == 52.5
    blitox = store.find(genuine, "GEN-FUNG-BLITOX")
    assert not calculate_tank_quantity(blitox["label_doses"]["Tomato___Late_blight"], 15)["verified"]  # range only
    assert store.recommend(genuine, "Grape", "Grape___Black_rot")["disease_management"] == []
