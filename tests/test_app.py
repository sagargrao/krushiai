"""End-to-end Streamlit tests (real app script, real model inference)."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from conftest import FIXTURES, image_bytes

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PAGES = ["home", "detect", "store", "performance", "about"]


def run_app(page="home", lang="en", theme="light", **state):
    at = AppTest.from_file(APP, default_timeout=180)
    at.session_state["page"] = page
    at.session_state["language"] = lang
    at.session_state["theme"] = theme
    for k, v in state.items():
        at.session_state[k] = v
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def keys(at):
    return {b.key for b in at.button}


@pytest.mark.parametrize("page", PAGES)
@pytest.mark.parametrize("lang", ["en", "kn"])
def test_every_page_renders_with_exactly_one_chat_button(page, lang):
    at = run_app(page, lang)
    fab = [b for b in at.button if b.key == "chat_fab_btn"]
    assert len(fab) == 1  # globally mounted once, never duplicated per page
    assert {"nav_home", "nav_detect", "nav_store", "nav_performance", "nav_about", "lang_toggle", "theme_toggle"} <= keys(at)


@pytest.mark.parametrize("page", PAGES)
def test_dark_theme_pages(page):
    run_app(page, theme="dark")


def test_chat_open_send_minimise_clear_close():
    at = run_app("home")
    at.button(key="chat_fab_btn").click().run()
    assert {"chat_clear", "chat_min", "chat_close_btn"} <= keys(at)
    at.text_input(key="chat_input").input("How do I control koleroga in arecanut?")
    submit = [b for b in at.button if b.label == "➤"][0]
    submit.click().run()
    texts = " ".join(m.value for m in at.markdown)
    assert "Bordeaux" in texts and "CPCRI" in texts
    at.button(key="chat_min").click().run()
    assert not at.text_input  # minimised: header only
    at.button(key="chat_min").click().run()
    at.button(key="chat_clear").click().run()
    assert at.session_state["chat_history"] == []
    at.button(key="chat_close_btn").click().run()
    assert "chat_clear" not in keys(at)
    assert "chat_fab_btn" in keys(at)


def test_chat_kannada_conversation():
    at = run_app("about", lang="kn")
    at.button(key="chat_fab_btn").click().run()
    at.text_input(key="chat_input").input("ಭತ್ತದ ಬೆಂಕಿ ರೋಗದ ಲಕ್ಷಣಗಳು ಏನು?")
    [b for b in at.button if b.label == "➤"][0].click().run()
    reply = at.session_state["chat_history"][-1]
    assert reply["role"] == "assistant" and "ಭತ್ತ" in reply["content"]


def _detect(at):
    at.button(key="btn_detect").click().run()
    assert not at.exception
    return at.session_state["prediction"]


def test_detect_flow_real_inference_and_chat_uses_scan():
    img = (FIXTURES / "plantdoc_tomato_late_blight.jpg").read_bytes()
    at = run_app("detect", uploaded_bytes=img, uploaded_name="leaf.jpg")
    pred = _detect(at)
    assert pred is not None and pred["name"] == "Tomato___Late_blight"
    assert 0.0 < pred["confidence"] <= 1.0 and len(pred["top"]) == 3
    page_text = " ".join(m.value for m in at.markdown)
    assert "Crop (from the predicted class)" in page_text
    # chat picks up the scan
    at.button(key="chat_fab_btn").click().run()
    assert "Last scan" in " ".join(m.value for m in at.markdown)


def test_detect_tiny_image_no_crash_and_warns():
    at = run_app("detect", uploaded_bytes=image_bytes(size=(8, 8)), uploaded_name="tiny.png")
    pred = _detect(at)
    assert pred is not None
    assert "small_image" in pred["warnings"]
    assert any("very small" in w.value for w in at.warning)


def test_invalid_upload_shows_error_not_traceback():
    at = run_app("detect", uploaded_bytes=b"this is not an image", uploaded_name="x.png")
    assert any("could not be read" in e.value for e in at.error)
    assert at.session_state["uploaded_bytes"] is None


def test_unsupported_format_upload():
    at = run_app("detect", uploaded_bytes=image_bytes(fmt="GIF"), uploaded_name="x.png")
    assert any("not supported" in e.value for e in at.error)


def test_selected_crop_differs_from_photo_uses_best_match_for_that_crop():
    img = (FIXTURES / "plantdoc_tomato_late_blight.jpg").read_bytes()
    at = run_app("detect", uploaded_bytes=img, uploaded_name="leaf.jpg")
    at.selectbox(key="selected_crop_label").select("Potato").run()
    pred = _detect(at)
    assert len(pred["all"]) == 38 and len(pred["top"]) == 3
    assert any("adjusted to the crop you selected" in w.value for w in at.warning)
    assert not any("Crop mismatch" in e.value for e in at.error)
    texts = " ".join(m.value for m in at.markdown)
    assert "Potato" in texts


def test_treatment_products_with_image_and_dose_for_tomato_late_blight():
    img = (FIXTURES / "plantdoc_tomato_late_blight.jpg").read_bytes()
    at = run_app("detect", uploaded_bytes=img, uploaded_name="leaf.jpg")
    _detect(at)
    texts = " ".join(m.value for m in at.markdown)
    assert "Blitox 50 Fungicide" in texts and "2.5–3.3 g per litre" in texts
    assert not any("No verified treatment product" in i.value for i in at.info)
