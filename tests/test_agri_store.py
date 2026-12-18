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


def test_catalogue_is_real_listings_only():
    products = store.load_catalogue()
    assert {p["category"] for p in products} == set(store.CATEGORIES)
    for p in products:
        assert p["verification_status"] == "verified" and p["source_url"].startswith("https://")
        assert not p["retailer_url"] or p["retailer_url"].startswith("https://www.bighaat.com/products/")
    raw = store.CATALOGUE_PATH.read_text(encoding="utf-8").lower()
    assert "demo" not in raw and "illustrative" not in raw
    assert not (store.DATA_DIR / "DEMO_AGRI_STORE_CATALOGUE.json").exists()


def test_unverified_records_are_rejected(tmp_path):
    assert store.load_catalogue(write(tmp_path, [product("D", status="illustrative")])) == []


def listing(offers, **extra):
    data = [{"@type": "Product", "name": "X", "image": ["https://cdn.shopify.com/x.webp"], "offers": offers, **extra}]
    return f'<script type="application/ld+json">{{bad</script><script type="application/ld+json">{json.dumps(data)}</script>'


def test_parse_listing_reads_price_mrp_stock_and_image():
    offers = [{"sku": "100 ml", "price": 593, "priceCurrency": "INR", "availability": "InStock",
               "priceSpecification": [{"priceType": "https://schema.org/StrikethroughPrice", "price": 749}]},
              {"sku": "1 ltr", "price": 4396, "priceCurrency": "INR", "availability": "https://schema.org/OutOfStock"},
              {"sku": "2 ltr", "price": 50, "priceCurrency": "USD"}]
    live = store.parse_listing(listing(offers))
    assert live == {"image_url": "https://cdn.shopify.com/x.webp", "packs": [
        {"size": "100 ml", "price_inr": 593, "mrp_inr": 749, "in_stock": True},
        {"size": "1 ltr", "price_inr": 4396, "mrp_inr": None, "in_stock": False}]}
    assert store.parse_listing(listing([])) is None and store.parse_listing("<html></html>") is None


def test_refresh_keeps_old_record_when_listing_fails(tmp_path, monkeypatch):
    old = product("A", retailer_url="https://www.bighaat.com/products/a", last_verified="2020-01-01")
    path = write(tmp_path, [old, product("B", retailer_url="")])

    def offline(*args, **kwargs):
        raise OSError("offline")
    monkeypatch.setattr(store.urllib.request, "urlopen", offline)
    store.refresh_catalogue(path)
    assert json.loads(path.read_text(encoding="utf-8"))["products"][0] == old


def test_search_links_for_diseases_without_a_listing():
    assert store.search_url("a/b spot") == "https://www.bighaat.com/search/a%2Fb%20spot"
    assert store.disease_search_term("Peach___Bacterial_spot") == "bacterial spot"
    assert store.disease_search_term("Tomato___Tomato_Yellow_Leaf_Curl_Virus") == "whitefly"
    assert store.disease_search_term("Tomato___Tomato_mosaic_virus") == ""  # nothing to buy cures it
    assert store.disease_search_term("Apple___healthy") == store.disease_search_term("") == ""
    classes = json.loads((store.DATA_DIR.parent / "models" / "class_names.json").read_text(encoding="utf-8"))
    assert set(store.SEARCH_TERMS) <= set(classes)


def test_out_of_stock_pack_cannot_enter_cart():
    p = product("A", packs=[{"size": "1 l", "price_inr": 10, "in_stock": False}])
    assert not store.cart_add({}, p, "1 l")


def test_empty_missing_and_invalid_records(tmp_path):
    assert store.load_catalogue(tmp_path / "missing.json") == []
    assert store.load_catalogue(write(tmp_path, [])) == []
    bad = [product("A", category="toys"), product("B", packs=[]), {"product_id": "C"}, "junk",
           product("OK"), product("OK")]  # duplicate id dropped
    assert [p["product_id"] for p in store.load_catalogue(write(tmp_path, bad))] == ["OK"]


def test_invalid_prices_and_urls_are_neutralised(tmp_path):
    raw = product("X", packs=[{"size": "1 kg", "price_inr": -5}, {"size": "5 kg", "price_inr": "cheap"},
                             {"size": "10 kg", "price_inr": True}],
                  image_url="javascript:alert(1)", retailer_url="ftp://x", source_url="")
    p = store.load_catalogue(write(tmp_path, [raw]))[0]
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
    unverified = [product("D", status="illustrative")]
    assert not any(store.recommend(unverified, "Tomato").values())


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
    genuine = store.load_catalogue()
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


@pytest.mark.parametrize("lang", ["en", "kn"])
def test_detection_blocks_render_for_every_class(lang):
    def blocks(lang):
        import json

        import streamlit as st
        import agri_store as store
        from i18n import TRANSLATIONS
        from plant_selection import crop_from_class
        from store_ui import render_recommendations, render_treatment_products
        T = TRANSLATIONS[lang]
        names = json.loads((store.DATA_DIR.parent / "models" / "class_names.json").read_text(encoding="utf-8"))
        raw = st.selectbox("class", names, key="raw")
        render_treatment_products(T, crop_from_class(raw), raw)
        render_recommendations(T, crop_from_class(raw), raw)

    at = AppTest.from_function(blocks, kwargs={"lang": lang}, default_timeout=60).run()
    for raw in at.selectbox(key="raw").options:
        at.selectbox(key="raw").select(raw).run()
        assert not at.exception, raw
        urls = [e.proto.url for e in at.get("link_button")]
        assert urls and all(u.startswith("https://www.bighaat.com/") for u in urls)
        matched = any(raw in p.get("label_targets", []) for p in store.load_catalogue())
        term = store.disease_search_term(raw)
        assert (store.search_url(term) in urls) == (not matched and bool(term)), raw
