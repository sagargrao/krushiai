"""KrishiAI — Smart Plant Health Assistant (Streamlit Application)."""
import json
import logging
import re

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from chat_ui import render_chat_widget
from config import (
    ACCEPTED_IMAGE_FORMATS,
    CLASS_NAMES_PATH,
    CLASSIFICATION_REPORT_PATH,
    CONFIDENCE_THRESHOLD,
    CONFUSION_MATRIX_PATH,
    MAX_UPLOAD_BYTES,
    METRICS_PATH,
    MODEL_PATH,
    TRAINING_CURVES_PATH,
)
from i18n import CROPS_LIST, TRANSLATIONS, disease_label, treatment_for
from predictor import ModelUnavailableError, load_model_and_classes, predict_image, split_class_name
from styles import LEAF_LOGO_SVG, UPLOAD_LEAF_SVG, build_css, get_theme_colors
from utils import ImageValidationError, decode_image
from plant_selection import best_class_for_crop, crop_from_class, supported_crops, crop_matches
from store_ui import render_recommendations, render_store, render_treatment_products
from symptom_analysis import SYMPTOM_OPTIONS, analyze_symptoms
from verified_product_service import find_verified_products
from dosage_calculator import TANK_CAPACITIES_LITRES, calculate_tank_quantity

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("krishiai.app")

MAX_FILE_BYTES = MAX_UPLOAD_BYTES

st.set_page_config(
    page_title="KrishiAI — Smart Plant Health Assistant",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ---------------------------------------------------------------------------
# Session state initialization & URL query-param persistence
# ---------------------------------------------------------------------------
if "language" not in st.session_state:
    qp_lang = st.query_params.get("lang", "en")
    st.session_state.language = qp_lang if qp_lang in ("en", "kn") else "en"
if "theme" not in st.session_state:
    qp_theme = st.query_params.get("theme", "light")
    st.session_state.theme = qp_theme if qp_theme in ("light", "dark") else "light"
if "page" not in st.session_state:
    qp_page = st.query_params.get("page", "home")
    st.session_state.page = qp_page if qp_page in ("home", "detect", "store", "performance", "about") else "home"
if "uploaded_bytes" not in st.session_state:
    st.session_state.uploaded_bytes = None
if "uploaded_name" not in st.session_state:
    st.session_state.uploaded_name = None
if "uploader_key" not in st.session_state:
    st.session_state.uploader_key = 0
if "prediction" not in st.session_state:
    st.session_state.prediction = None
if "is_predicting" not in st.session_state:
    st.session_state.is_predicting = False
if "predict_error" not in st.session_state:
    st.session_state.predict_error = None
if "selected_crop" not in st.session_state:
    st.session_state.selected_crop = None
if "selected_symptoms" not in st.session_state:
    st.session_state.selected_symptoms = []
if "symptom_description" not in st.session_state:
    st.session_state.symptom_description = ""
if "symptom_duration" not in st.session_state:
    st.session_state.symptom_duration = None


def set_language(next_lang: str):
    st.session_state.language = next_lang
    st.query_params["lang"] = next_lang


def set_theme(next_theme: str):
    st.session_state.theme = next_theme
    st.query_params["theme"] = next_theme


def go(next_page: str):
    st.session_state.page = next_page
    st.query_params["page"] = next_page


def reset_upload():
    st.session_state.uploaded_bytes = None
    st.session_state.uploaded_name = None
    st.session_state.prediction = None
    st.session_state.predict_error = None
    st.session_state.is_predicting = False
    st.session_state.selected_crop = None
    st.session_state.selected_symptoms = []
    st.session_state.symptom_description = ""
    st.session_state.symptom_duration = None
    st.session_state.selected_crop_label = None
    st.session_state.selected_symptom_labels = []
    st.session_state.symptom_description_input = ""
    st.session_state.symptom_duration_select = ""
    st.session_state.uploader_key += 1


lang = st.session_state.language
dark = st.session_state.theme == "dark"
T = TRANSLATIONS[lang]
colors = get_theme_colors(dark)

st.markdown(build_css(dark), unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Model & artifact loading (cached)
# ---------------------------------------------------------------------------
@st.cache_resource
def load_artifacts(model_path, model_mtime, class_mtime):
    """Load the model once per process; mtimes in the cache key reload it after an update."""
    try:
        return load_model_and_classes(MODEL_PATH, CLASS_NAMES_PATH)
    except ModelUnavailableError:
        logger.exception("Model could not be loaded")
        return None, None


@st.cache_data
def load_metrics_data():
    if not METRICS_PATH.exists():
        return {}
    with METRICS_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)


@st.cache_data
def load_per_class_report():
    if not CLASSIFICATION_REPORT_PATH.exists():
        return pd.DataFrame()
    rows = []
    pattern = re.compile(r"^\s*(.+?)\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+\.\d+)\s+(\d+)\s*$")
    with CLASSIFICATION_REPORT_PATH.open("r", encoding="utf-8") as f:
        for line in f:
            if "PLANTDOC EXTERNAL SET" in line:
                break
            m = pattern.match(line)
            if m:
                cls_name, prec, rec, f1, sup = m.groups()
                if cls_name in ("macro avg", "weighted avg"):
                    continue
                rows.append({
                    "raw_class": cls_name,
                    "Precision": float(prec) * 100,
                    "Recall": float(rec) * 100,
                    "F1 Score": float(f1) * 100,
                    "Support": int(sup),
                })
    return pd.DataFrame(rows)


model_mtime = MODEL_PATH.stat().st_mtime_ns if MODEL_PATH.exists() else None
class_mtime = CLASS_NAMES_PATH.stat().st_mtime_ns if CLASS_NAMES_PATH.exists() else None
model, class_names = load_artifacts(str(MODEL_PATH), model_mtime, class_mtime)

# ---------------------------------------------------------------------------
# Top Navigation Bar (2-tier clean layout so nothing truncates in EN or KN)
# ---------------------------------------------------------------------------
top_cols = st.columns([4.5, 1.8, 1.35, 1.55], vertical_alignment="center")
with top_cols[0]:
    st.markdown(
        f'<div class="brand-wrap"><div class="brand-mark">{LEAF_LOGO_SVG}</div>'
        f'<div><div class="brand-title">{T["brand"]}</div>'
        f'<div class="brand-sub">{T["brand_sub"]}</div></div></div>',
        unsafe_allow_html=True,
    )

with top_cols[1]:
    lang_btn_label = "🇮🇳 ಕನ್ನಡ" if lang == "en" else "🇬🇧 English"
    if st.button(lang_btn_label, key="lang_toggle", use_container_width=True):
        set_language("kn" if lang == "en" else "en")
        st.rerun()

with top_cols[2]:
    theme_btn_label = f"🌙 {T['theme_dark']}" if not dark else f"☀️ {T['theme_light']}"
    if st.button(theme_btn_label, key="theme_toggle", use_container_width=True):
        set_theme("dark" if not dark else "light")
        st.rerun()

with top_cols[3]:
    if st.button(T["get_started"], key="nav_cta", type="primary", use_container_width=True):
        go("detect")
        st.rerun()

pcols = st.columns([1.05, 1.35, 1.2, 1.75, 0.95])
pages = [
    ("home", f"🏠 {T['home']}"),
    ("detect", f"🔬 {T['detect']}"),
    ("store", f"🛍️ {T['store_nav']}"),
    ("performance", f"📊 {T['performance']}"),
    ("about", f"ℹ️ {T['about']}"),
]
for col, (pid, plabel) in zip(pcols, pages):
    btn_type = "primary" if st.session_state.page == pid else "secondary"
    if col.button(plabel, key=f"nav_{pid}", type=btn_type, use_container_width=True):
        go(pid)
        st.rerun()

st.markdown('<div class="nav-divider"></div>', unsafe_allow_html=True)

# ---------------------------------------------------------------------------
# Report helper
# ---------------------------------------------------------------------------
def build_report_text(display_name: str, confidence_pct: float, status_text: str, category_text: str, guide: dict) -> str:
    return (
        f"KrishiAI - {T['brand_sub']}\n"
        f"========================================\n"
        f"{T['result']}: {display_name}\n"
        f"{T['health_status']}: {status_text}\n"
        f"{T['disease_category']}: {category_text}\n"
        f"{T['confidence']}: {confidence_pct:.2f}%\n\n"
        f"{T['symptoms']}:\n{guide['symptoms']}\n\n"
        f"{T['causes']}:\n{guide['causes']}\n\n"
        f"{T['treatment']}:\n{guide['treatment']}\n\n"
        f"{T['prevention']}:\n{guide['prevention']}\n\n"
        f"Note: {T['disclaimer']}\n"
    )


# ---------------------------------------------------------------------------
# PAGE 1: HOME
# ---------------------------------------------------------------------------
page = st.session_state.page

if page == "home":
    st.markdown(
        f"""
        <div class="hero-box">
            <div class="hero-badge">🌱 {T["hero_badge"]}</div>
            <div class="hero-title">{T["hero_title"]}</div>
            <p style="color:rgba(255,255,255,0.94) !important;">{T["hero_desc"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    cta1, cta2, _ = st.columns([1.85, 1.55, 3.6])
    if cta1.button(f"🔍 {T['start']}", key="hero_start", type="primary", use_container_width=True):
        go("detect")
        st.rerun()
    if cta2.button(T["learn"], key="hero_learn", use_container_width=True):
        go("about")
        st.rerun()

    st.markdown("<div style='height:0.85rem'></div>", unsafe_allow_html=True)
    stat_cols = st.columns(4)
    stats = [
        ("🌿", T["stat_classes"]),
        ("🎯", T["stat_accuracy"]),
        ("🗣️", T["stat_bilingual"]),
        ("⚡", T["stat_instant"]),
    ]
    for col, (icon, label) in zip(stat_cols, stats):
        col.markdown(
            f"""
            <div class="stat-strip">
                <div class="stat-icon">{icon}</div>
                <div class="stat-text">{label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown(
        f"""
        <div class="section-header">
            <h2 class="section-title">{T["how"]}</h2>
            <p class="section-sub">{T["how_sub"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    steps = [
        (T["step1_title"], T["step1"]),
        (T["step2_title"], T["step2"]),
        (T["step3_title"], T["step3"]),
        (T["step4_title"], T["step4"]),
        (T["step5_title"], T["step5"]),
    ]
    step_cols = st.columns(5)
    for idx, (col, (stitle, sdesc)) in enumerate(zip(step_cols, steps), start=1):
        col.markdown(
            f"""
            <div class="step-card">
                <div class="step-num">{idx}</div>
                <div class="step-title">{stitle}</div>
                <div class="step-desc">{sdesc}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    crops_html = "".join(f'<span class="crop-pill">🌱 {crop}</span>' for crop in CROPS_LIST[lang])
    st.markdown(
        f"""
        <div class="k-card" style="margin-top:1.5rem">
            <h3>{T["crops_title"]}</h3>
            <p class="muted">{T["crops_sub"]}</p>
            <div class="crop-pills">{crops_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ---------------------------------------------------------------------------
# PAGE 2: DISEASE DETECTION
# ---------------------------------------------------------------------------
elif page == "detect":
    st.markdown(
        f"""
        <div class="section-header" style="margin-top:0">
            <h1 class="section-title">{T["check_title"]}</h1>
            <p class="section-sub">{T["check_desc"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if model is None:
        st.warning(T["model_missing"])

    left, right = st.columns([1.2, 0.95], gap="large")

    with left:
        with st.container(border=True):
            st.markdown(f"### 📷 {T['upload_title']}")

            uploaded_file = st.file_uploader(
                T["upload_label"],
                type=["jpg", "jpeg", "png"],
                key=f"leaf_uploader_{st.session_state.uploader_key}",
                help=T["upload_formats"],
            )

            if uploaded_file is not None:
                raw_bytes = uploaded_file.getvalue()
                if len(raw_bytes) > MAX_FILE_BYTES:
                    st.error(T["file_too_large"])
                else:
                    if raw_bytes != st.session_state.uploaded_bytes:
                        st.session_state.uploaded_bytes = raw_bytes
                        st.session_state.uploaded_name = uploaded_file.name
                        st.session_state.prediction = None
                        st.session_state.predict_error = None

            if st.session_state.uploaded_bytes is not None:
                try:
                    decode_image(st.session_state.uploaded_bytes, allowed_formats=ACCEPTED_IMAGE_FORMATS)
                    st.image(
                        st.session_state.uploaded_bytes,
                        caption=f"{st.session_state.uploaded_name or ''} • {T['image_ready']}",
                        use_container_width=True,
                    )

                    st.markdown(f"#### 🌱 {T['step2_crop_title']}")
                    model_crops = supported_crops(class_names)
                    kn_crop_names = dict(zip(CROPS_LIST["en"], CROPS_LIST["kn"]))
                    if lang == "kn":
                        crop_options = [kn_crop_names.get(crop, crop) for crop in model_crops]
                        crop_reverse = {kn_crop_names.get(crop, crop): crop for crop in model_crops}
                        not_sure_label = T["crop_not_sure"]
                        options = crop_options + [not_sure_label]
                        selected_label = st.selectbox(
                            T["crop_search"], options, key="selected_crop_label", index=None,
                            placeholder=T["crop_search"])
                        if selected_label == not_sure_label:
                            st.session_state.selected_crop = "not_sure"
                        elif selected_label:
                            st.session_state.selected_crop = crop_reverse[selected_label]
                        if st.session_state.selected_crop == "not_sure":
                            st.info(T["crop_not_sure_help"])
                    else:
                        options = model_crops + [T["crop_not_sure"]]
                        selected_label = st.selectbox(
                            T["crop_search"], options, key="selected_crop_label", index=None,
                            placeholder=T["crop_search"])
                        st.session_state.selected_crop = "not_sure" if selected_label == T["crop_not_sure"] else selected_label
                        if st.session_state.selected_crop == "not_sure":
                            st.info(T["crop_not_sure_help"])

                    st.markdown(f"#### 🩺 {T['step3_symptoms_title']}")
                    symptom_labels = [(key, kn if lang == "kn" else en) for key, en, kn in SYMPTOM_OPTIONS]
                    symptom_selection = st.multiselect(
                        T["symptom_options"],
                        [label for _, label in symptom_labels],
                        key="selected_symptom_labels",
                        placeholder=T["symptom_options"],
                    )
                    label_to_key = {label: key for key, label in symptom_labels}
                    st.session_state.selected_symptoms = [label_to_key[label] for label in symptom_selection]
                    st.session_state.symptom_description = st.text_input(
                        T["symptom_other"], key="symptom_description_input")
                    duration_options = T["symptom_duration_options"]
                    st.session_state.symptom_duration = st.selectbox(
                        T["symptom_duration"], [""] + duration_options,
                        key="symptom_duration_select", index=0)

                    act1, act2 = st.columns(2)
                    if act1.button(
                        f"🗑️ {T['remove']}",
                        key="btn_remove_img",
                        use_container_width=True,
                        disabled=st.session_state.is_predicting,
                    ):
                        reset_upload()
                        st.rerun()

                    if act2.button(
                        f"🔬 {T.get('analyze_leaf', T['detect_btn'])}",
                        key="btn_detect",
                        type="primary",
                        use_container_width=True,
                        disabled=(model is None or st.session_state.is_predicting),
                    ):
                        if st.session_state.selected_crop is None:
                            st.session_state.selected_crop = "not_sure"
                        st.session_state.is_predicting = True
                        st.session_state.predict_error = None
                        progress_bar = st.progress(15, text=T["analyzing"])
                        with st.spinner(T["analyzing"]):
                            try:
                                progress_bar.progress(55, text=T["analyzing"])
                                result = predict_image(st.session_state.uploaded_bytes, model, class_names,
                                                       top_k=len(class_names))
                                pred = result.as_dict()
                                pred["all"], pred["top"] = pred["top"], pred["top"][:3]
                                st.session_state.prediction = pred
                                progress_bar.progress(100, text=T["analysis_done"])
                            except ImageValidationError as exc:
                                st.session_state.prediction = None
                                st.session_state.predict_error = exc.code
                            except Exception:  # keep tracebacks in the server log only
                                logger.exception("Prediction failed")
                                st.session_state.prediction = None
                                st.session_state.predict_error = "prediction"
                        st.session_state.is_predicting = False
                        st.rerun()

                    if st.session_state.predict_error:
                        st.error(T.get(f"err_{st.session_state.predict_error}", T["err_prediction"]))

                except ImageValidationError as exc:
                    st.error(T.get(f"err_{exc.code}", T["invalid"]))
                    st.session_state.uploaded_bytes = None
            else:
                st.markdown(
                    f'<div class="upload-empty">{UPLOAD_LEAF_SVG}'
                    f'<h4>{T["upload_empty_title"]}</h4>'
                    f'<p>{T["upload_hint"]}</p>'
                    f'<p style="margin-top:0.35rem; font-weight:600; font-size:0.84rem;">{T["upload_formats"]}</p>'
                    f'</div>',
                    unsafe_allow_html=True,
                )

    with right:
        st.markdown(f"### 💡 {T['instructions']}")
        tips = [
            ("☀️", T["tip1"]),
            ("🍃", T["tip2"]),
            ("🔍", T["tip3"]),
            ("1️⃣", T["tip4"]),
        ]
        for icon, tip_text in tips:
            st.markdown(
                f"""
                <div class="tip-item">
                    <div class="tip-badge">{icon}</div>
                    <div class="tip-text">{tip_text}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(
            f"""
            <div class="k-card" style="margin-top:0.9rem">
                <h4>🤖 {T["next_title"]}</h4>
                <p class="muted" style="font-size:0.92rem">{T["next_desc"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # Prediction Results Section
    prediction = st.session_state.prediction
    if prediction and st.session_state.uploaded_bytes is not None:
        # The farmer knows their crop: if the photo's top match is another crop, use the
        # best match within the selected crop, marked uncertain, instead of blocking advice.
        crop_note = None
        chosen_crop = st.session_state.get("selected_crop")
        if chosen_crop and chosen_crop != "not_sure" and not crop_matches(chosen_crop, prediction.get("crop", "")):
            best = best_class_for_crop(prediction.get("all", []), chosen_crop)
            if best:
                crop_note = T["crop_adjusted"].format(
                    predicted=disease_label(prediction["name"], lang=lang),
                    best=disease_label(best[0], lang=lang), conf=best[1] * 100)
                best_crop, best_disease = split_class_name(best[0])
                prediction = {**prediction, "name": best[0], "crop": best_crop, "disease": best_disease,
                              "confidence": best[1], "is_healthy": "healthy" in best[0].lower(),
                              "status": "uncertain"}
        raw_name = prediction["name"]
        conf = prediction["confidence"]
        conf_pct = conf * 100.0
        is_healthy = "healthy" in raw_name.lower()
        is_low_conf = conf < CONFIDENCE_THRESHOLD
        pred_status = prediction.get("status", "uncertain" if is_low_conf else ("healthy" if is_healthy else "disease"))

        if pred_status == "healthy":
            status_cls = "status-healthy"
            status_txt = f"✅ {T['healthy']}"
            bar_color = "#22C55E"
        elif pred_status == "uncertain":
            status_cls = "status-uncertain"
            status_txt = f"⚠️ {T['uncertain']}"
            bar_color = "#F59E0B"
        else:
            status_cls = "status-disease"
            status_txt = f"🩺 {T['disease']}"
            bar_color = "#EA580C"

        guide = treatment_for(raw_name, lang=lang, no_specific_msg=T["no_specific"])
        from treatment_module import render_treatment_and_dosage_section
        render_treatment_and_dosage_section(raw_name, lang=lang)
        category_txt = T[guide["category_key"]]
        display_disease = disease_label(raw_name, lang=lang)
        crop_txt = display_disease.split(" — ")[0]
        top_list = prediction.get("top") or []
        warning_lines = []
        for code in prediction.get("warnings", []):
            if code == "low_confidence":
                continue  # shown by the existing low-confidence banner below
            if code == "ambiguous" and len(top_list) >= 2:
                warning_lines.append(T["warn_ambiguous"].format(
                    first=disease_label(top_list[0][0], lang=lang), second=disease_label(top_list[1][0], lang=lang)))
            elif code == "small_image":
                q = prediction.get("quality", {})
                warning_lines.append(T["warn_small_image"].format(w=q.get("width", "?"), h=q.get("height", "?")))
            elif f"warn_{code}" in T:
                warning_lines.append(T[f"warn_{code}"])

        st.markdown("<div style='height:1.4rem'></div>", unsafe_allow_html=True)
        st.markdown(f"## 📋 {T['result']}")

        res_left, res_right = st.columns([0.95, 1.35], gap="large")
        with res_left:
            st.image(st.session_state.uploaded_bytes, use_container_width=True)

        with res_right:
            st.markdown(
                f"""
                <div class="k-card">
                    <span class="status-pill {status_cls}">{status_txt}</span>
                    <h2 style="margin:0.85rem 0 0.25rem 0 !important; font-size:1.55rem !important;">{display_disease}</h2>
                    <p class="muted" style="margin-bottom:0.2rem; font-weight:600;">{T["crop_label"]}: {crop_txt}</p>
                    <p class="muted" style="margin-bottom:0.9rem; font-weight:600;">{T["disease_category"]}: {category_txt}</p>
                    <div style="display:flex; justify-content:space-between; font-weight:700; font-size:0.95rem;">
                        <span>{T["confidence"]}</span>
                        <span style="color:{bar_color};">{conf_pct:.2f}%</span>
                    </div>
                    <div class="conf-track">
                        <div class="conf-fill" style="width:{min(max(conf_pct, 2), 100):.1f}%; background:{bar_color};"></div>
                    </div>
                    <p class="muted" style="font-size:0.86rem;">{T["disclaimer"]}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if is_low_conf:
                st.warning(T["low_conf"])
            if warning_lines:
                st.warning(f"**{T['warnings_title']}:**\n\n" + "\n\n".join(f"• {w}" for w in warning_lines))
            st.caption(T["closed_set_note"])

        st.markdown("<div style='height:0.9rem'></div>", unsafe_allow_html=True)
        selected_crop = st.session_state.get("selected_crop")
        mismatch = bool(selected_crop and selected_crop != "not_sure" and not crop_matches(selected_crop, prediction.get("crop", crop_txt)))
        if crop_note:
            st.warning(f"**{T['crop_adjusted_title']}**\n\n{crop_note}")
        if mismatch:
            st.error(f"**{T['crop_mismatch_title']}**\n\n{T['crop_mismatch']}")

        symptom_analysis = analyze_symptoms(
            raw_name,
            st.session_state.get("selected_symptoms", []),
            st.session_state.get("symptom_description", ""),
            lang=lang,
        )
        symptom_labels_by_key = {key: (kn if lang == "kn" else en) for key, en, kn in SYMPTOM_OPTIONS}
        reported = ", ".join(symptom_labels_by_key.get(key, key) for key in symptom_analysis["selected"]) or (
            "No symptoms selected" if lang == "en" else "ಲಕ್ಷಣಗಳನ್ನು ಆಯ್ಕೆ ಮಾಡಿಲ್ಲ"
        )
        st.markdown(
            f"""
            <div class="k-card" style="margin-bottom:0.85rem">
                <h3>🩺 {T["symptom_analysis"]}</h3>
                <p><strong>{T["farmer_symptoms"]}:</strong> {reported}</p>
                <p><strong>{T["combined_advisory"]}:</strong> {symptom_analysis["message"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        g1, g2 = st.columns(2, gap="medium")
        with g1:
            st.markdown(
                f"""
                <div class="k-card" style="margin-bottom:0.85rem">
                    <h3>ℹ️ {T["disease_info"]}</h3>
                    <p><strong>{T["health_status"]}:</strong> {status_txt}</p>
                    <p style="margin-top:0.4rem"><strong>{T["disease_category"]}:</strong> {category_txt}</p>
                    <p style="margin-top:0.55rem" class="muted">{T["disclaimer"]}</p>
                </div>
                <div class="k-card" style="margin-bottom:0.85rem">
                    <h3>🔎 {T["symptoms"]}</h3>
                    <p>{guide["symptoms"]}</p>
                </div>
                <div class="k-card">
                    <h3>🧬 {T["causes"]}</h3>
                    <p>{guide["causes"]}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with g2:
            treatment_text = T["crop_mismatch"] if mismatch else guide["treatment"]
            st.markdown(
                f"""
                <div class="k-card" style="margin-bottom:0.85rem">
                    <h3>💊 {T["treatment"]}</h3>
                    <p>{treatment_text}</p>
                </div>
                <div class="k-card">
                    <h3>🛡️ {T["prevention"]}</h3>
                    <p>{guide["prevention"]}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )

        st.markdown(f"### 🧪 {T['verified_products']}")
        if mismatch:
            st.warning(T["crop_mismatch"])
        else:
            predicted_crop = prediction.get("crop", crop_txt)
            predicted_disease = prediction.get("disease", raw_name)
            verified_products = find_verified_products(predicted_crop, predicted_disease, category_txt)
            if not verified_products:
                render_treatment_products(T, crop_from_class(raw_name), raw_name)
            else:
                for product in verified_products:
                    pcols = st.columns([0.8, 1.4])
                    with pcols[0]:
                        image_url = product.get("genuine_product_image_url")
                        if isinstance(image_url, str) and image_url.startswith(("http://", "https://")):
                            st.image(image_url, use_container_width=True)
                        else:
                            st.markdown(
                                f'<div class="k-card" style="min-height:120px;display:flex;align-items:center;justify-content:center;">📦<br>{T["verified_placeholder"]}</div>',
                                unsafe_allow_html=True,
                            )
                    with pcols[1]:
                        st.markdown(
                            f"""
                            <div class="k-card">
                                <h4>{product.get("product_name", "Information unavailable")}</h4>
                                <p><strong>Manufacturer:</strong> {product.get("manufacturer", "Information unavailable")}</p>
                                <p><strong>Formulation:</strong> {product.get("formulation", "Information unavailable")} •
                                <strong>Pack size:</strong> {product.get("pack_size", "Information unavailable")}</p>
                                <p><strong>{T["confidence"]}:</strong> Official label source required</p>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    st.markdown(f"#### 🪣 {T['tank_calculator']}")
                    tank = st.selectbox(
                        T["tank_capacity"],
                        TANK_CAPACITIES_LITRES,
                        key=f"tank_capacity_{product.get('product_id', 'unknown')}",
                        format_func=lambda value: f"{value:g} L",
                    )
                    calculation = calculate_tank_quantity(product, float(tank))
                    if calculation["verified"]:
                        st.success(
                            f"{T['product_quantity']}: **{calculation['quantity']:g} {calculation['unit']}**\n\n"
                            f"Calculation: {calculation['explanation']}"
                        )
                    else:
                        st.warning(T["dosage_unverified"])
                    source_url = product.get("official_label_source", "Information unavailable")
                    st.caption(f"Source: {source_url}")

        if not mismatch:
            render_recommendations(T, crop_from_class(raw_name), raw_name)

        st.markdown(f"### 📊 {T['top_predictions']}")
        top_df = pd.DataFrame({
            T["col_disease"]: [disease_label(name, lang=lang) for name, _ in top_list],
            T["col_probability"]: [f"{p * 100:.2f}%" for _, p in top_list],
        })
        st.dataframe(top_df, hide_index=True, use_container_width=True)

        b1, b2, b3 = st.columns(3)
        if b1.button(f"🔄 {T['another']}", key="btn_another", use_container_width=True):
            reset_upload()
            st.rerun()

        report_str = build_report_text(display_disease, conf_pct, status_txt, category_txt, guide)
        b2.download_button(
            f"⬇️ {T['download']}",
            data=report_str,
            file_name="krishiai_plant_report.txt",
            mime="text/plain",
            use_container_width=True,
        )
        if b3.button(f"🖨️ {T['print']}", key="btn_print", use_container_width=True):
            components.html("<script>window.parent.print()</script>", height=0)

# ---------------------------------------------------------------------------
# PAGE: AGRI STORE
# ---------------------------------------------------------------------------
elif page == "store":
    render_store(T)

# ---------------------------------------------------------------------------
# PAGE 3: MODEL PERFORMANCE
# ---------------------------------------------------------------------------
elif page == "performance":
    st.markdown(
        f"""
        <div class="section-header" style="margin-top:0">
            <h1 class="section-title">{T["performance_title"]}</h1>
            <p class="section-sub">{T["performance_intro"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metrics = load_metrics_data()
    internal = metrics.get("internal_test", {})
    external = metrics.get("plantdoc_external", {})

    mcols = st.columns(5)
    metric_cards = [
        (T["accuracy"], internal.get("accuracy")),
        (T["precision"], internal.get("macro_precision")),
        (T["recall"], internal.get("macro_recall")),
        (T["f1"], internal.get("macro_f1")),
        (T["classes"], len(class_names) if class_names else None),
    ]
    for col, (label, val) in zip(mcols, metric_cards):
        if isinstance(val, float):
            shown = f"{val * 100:.2f}%"
        elif val is not None:
            shown = str(val)
        else:
            shown = "—"
        col.markdown(
            f"""
            <div class="metric-card">
                <div class="metric-value">{shown}</div>
                <div class="metric-label">{label}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:1.1rem'></div>", unsafe_allow_html=True)
    d1, d2 = st.columns(2, gap="medium")
    with d1:
        n_int = internal.get("images_evaluated", "—")
        n_cls = len(class_names) if class_names else 38
        st.markdown(
            f"""
            <div class="k-card">
                <h3>🧪 {T["internal"]}</h3>
                <p>{T["internal_desc"].format(n=n_int, c=n_cls)}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with d2:
        n_ext = external.get("images_evaluated", "—")
        ext_acc = external.get("accuracy")
        ext_extra = f" • {T['accuracy']}: {ext_acc * 100:.1f}%" if isinstance(ext_acc, float) else ""
        st.markdown(
            f"""
            <div class="k-card">
                <h3>🌾 {T["external"]}</h3>
                <p>{T["external_desc"].format(n=n_ext)}{ext_extra}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    comparison_path = METRICS_PATH.parent / "model_comparison.json"
    if comparison_path.exists():
        try:
            versions = json.loads(comparison_path.read_text(encoding="utf-8")).get("models", [])
        except (OSError, ValueError):
            versions = []
        if versions:
            st.markdown(f"<h3 style='margin-top:1.2rem'>📈 {T['versions_title']}</h3>", unsafe_allow_html=True)
            st.dataframe(pd.DataFrame({
                T["col_version"]: [v["version"] for v in versions],
                T["col_field_acc"]: [f"{v['plantdoc_test_accuracy'] * 100:.1f}%" for v in versions],
                T["col_top3"]: [f"{v['plantdoc_test_top3'] * 100:.1f}%" for v in versions],
                T["col_conf_acc"]: [f"{v['accuracy_when_above_60pct'] * 100:.1f}%" for v in versions],
            }), hide_index=True, use_container_width=True)
            st.caption(T["versions_note"])

    st.markdown(
        f"""
        <div class="k-card" style="margin-top:1rem">
            <h3>⚙️ {T["training_info_title"]}</h3>
            <p>{T["training_info_body"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if internal and external and "accuracy" in external:
        st.markdown(f"### 📊 {T['benchmark_chart_title']}")
        chart_df = pd.DataFrame({
            T["internal"]: [
                internal.get("accuracy", 0) * 100,
                internal.get("macro_precision", 0) * 100,
                internal.get("macro_recall", 0) * 100,
                internal.get("macro_f1", 0) * 100,
            ],
            T["external"]: [
                external.get("accuracy", 0) * 100,
                external.get("macro_precision", 0) * 100,
                external.get("macro_recall", 0) * 100,
                external.get("macro_f1", 0) * 100,
            ],
        }, index=[T["accuracy"], T["precision"], T["recall"], T["f1"]])
        st.bar_chart(chart_df, stack=False, height=320)

    per_class_df = load_per_class_report()
    if not per_class_df.empty:
        st.markdown(f"### 📑 {T['per_class_title']}")
        query = st.text_input(T["per_class_search"], placeholder="Tomato, Grape, Potato...")
        shown_df = per_class_df.copy()
        shown_df[T["col_disease"]] = shown_df["raw_class"].apply(lambda c: disease_label(c, lang=lang))
        if query.strip():
            q = query.strip().lower()
            shown_df = shown_df[
                shown_df["raw_class"].str.lower().str.contains(q)
                | shown_df[T["col_disease"]].str.lower().str.contains(q)
            ]
        display_cols = [T["col_disease"], "Precision", "Recall", "F1 Score", "Support"]
        st.dataframe(
            shown_df[display_cols].style.format({"Precision": "{:.1f}%", "Recall": "{:.1f}%", "F1 Score": "{:.1f}%"}),
            hide_index=True,
            use_container_width=True,
        )

    if CONFUSION_MATRIX_PATH.exists():
        st.markdown(f"### 🧩 {T['confusion_title']}")
        st.image(str(CONFUSION_MATRIX_PATH), use_container_width=True)
    if TRAINING_CURVES_PATH.exists():
        st.markdown(f"### 📈 {T['curves_title']}")
        st.image(str(TRAINING_CURVES_PATH), use_container_width=True)

# ---------------------------------------------------------------------------
# PAGE 4: ABOUT
# ---------------------------------------------------------------------------
else:
    st.markdown(
        f"""
        <div class="section-header" style="margin-top:0">
            <h1 class="section-title">{T["about_title"]}</h1>
            <p class="section-sub">{T["about_sub"]}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    ab_left, ab_right = st.columns([1.2, 0.95], gap="large")
    with ab_left:
        benefits_li = "".join(f"<li style='margin-bottom:0.4rem'>{item}</li>" for item in T["about_benefits_list"])
        st.markdown(
            f"""
            <div class="k-card" style="margin-bottom:0.9rem">
                <h3>🌿 {T["about_what_title"]}</h3>
                <p>{T["about_what_body"]}</p>
            </div>
            <div class="k-card" style="margin-bottom:0.9rem">
                <h3>🧠 {T["about_how_title"]}</h3>
                <p>{T["about_how_body"]}</p>
            </div>
            <div class="k-card" style="margin-bottom:0.9rem">
                <h3>🚜 {T["about_benefits_title"]}</h3>
                <ul style="margin:0.4rem 0 0 1.1rem; padding:0;">{benefits_li}</ul>
            </div>
            <div class="k-card">
                <h3>⚙️ {T["about_tech_title"]}</h3>
                <p>{T["about_tech_body"]}</p>
                <div class="crop-pills">
                    <span class="crop-pill">Python</span>
                    <span class="crop-pill">Streamlit</span>
                    <span class="crop-pill">TensorFlow</span>
                    <span class="crop-pill">MobileNetV2</span>
                    <span class="crop-pill">Transfer Learning</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with ab_right:
        st.markdown(
            f"""
            <div style="border-radius:24px; min-height:380px; background:linear-gradient(135deg, rgba(22,101,52,0.55), rgba(34,197,94,0.22)), url('https://images.unsplash.com/photo-1625246333195-78d9c38ad449?auto=format&fit=crop&w=1000&q=80') center/cover no-repeat; box-shadow:0 16px 36px rgba(22,101,52,0.16); margin-bottom:1rem;"></div>
            <div class="k-card">
                <h3>📖 {T["how"]}</h3>
                <p style="margin-bottom:0.5rem">1. {T["step1"]}</p>
                <p style="margin-bottom:0.5rem">2. {T["step2"]}</p>
                <p style="margin-bottom:0.5rem">3. {T["step3"]}</p>
                <p style="margin-bottom:0.5rem">4. {T["step4"]}</p>
                <p>5. {T["step5"]}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

# ---------------------------------------------------------------------------
# Global floating AI assistant (mounted once for every page)
# ---------------------------------------------------------------------------
render_chat_widget(T, lang, colors, dark)

# ---------------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------------
st.markdown(
    f'<div class="k-footer"><strong>KrishiAI</strong> • {T["tagline"]}</div>',
    unsafe_allow_html=True,
)
