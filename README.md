# KrishiAI — Smart Plant Health Assistant (AI-Based Plant Leaf Disease Detection)

**Healthy Crops. Smarter Farming. Better Future.**  
**ಆರೋಗ್ಯಕರ ಬೆಳೆಗಳು. ಸ್ಮಾರ್ಟ್ ಕೃಷಿ. ಉತ್ತಮ ಭವಿಷ್ಯ.**

KrishiAI is a farmer-friendly, bilingual (**English & ಕನ್ನಡ**) plant leaf disease detection platform built with **Streamlit**, **TensorFlow/Keras** and **MobileNetV2 transfer learning**. Farmers upload a leaf photo and get an AI-assisted prediction across **38 plant health classes (14 crops)**, with symptoms, causes, treatment and prevention guidance. A floating **AI agricultural assistant** answers follow-up questions in English or Kannada, grounded in a source-linked Karnataka crop-disease knowledge base.

> **Evaluation scope (honest numbers):** The active model **v3** scores **53.8%** top-1 and **78.4%** top-3 accuracy on **236 held-out real field photos** (PlantDoc test split, 27 classes). The previous model (v2) scored 28.4% on the same photos. Its 97.07% figure applies to clean PlantVillage lab images only (8,146 images). AI predictions are advisory, not a diagnosis. See [`docs/AUDIT_REPORT.md`](docs/AUDIT_REPORT.md).

---

## Key Features

- **Bilingual interface (English & ಕನ್ನಡ)** for the UI, disease names, guidance, warnings and the assistant.
- **Light & Dark mode**, responsive layout (desktop, tablet, mobile).
- **Disease detection:** JPG/JPEG/PNG upload up to 10 MB, preview, progress indicator and double-submit protection.
- **Reliable results:** deterministic inference, crop name (from the predicted class), confidence bar, top-3 matches, and a clear *Uncertain* status when confidence < 60%, the top two classes are too close, or the photo may not show a leaf. Also warns on blurry, dark, over-exposed or very small photos.
- **AI agricultural assistant (new):** one floating 💬 button on every page. Chat window with minimise, close and clear controls, message history, typing indicator, EN/KN, and awareness of your latest scan (*"What treatment should I follow?"*). Works without an API key in knowledge-base mode.
- **Farmer crop and symptom workflow (new):** crop selection is derived from the 38-class model mapping, crop mismatch warnings prevent unrelated chemical guidance, and a transparent rule-based symptom comparison is displayed alongside (never substituted for) the image prediction.
- **Verified-product and dosage separation (new):** real products are loaded only through `data/VERIFIED_PRODUCT_CATALOGUE.json`; the current catalogue contains no unverified or fictional products, and spray-tank calculations run only for explicit verified per-litre rates.
- **Agri Store:** real BigHaat listings (`data/AGRI_STORE_CATALOGUE.json`) with image, price, stock and a direct buy link, matched to the detected crop and disease from the label table on the listing. BigHaat has no public product API, so prices and stock are dated snapshots of its published product data; update them with `python agri_store.py` (about 10 s per listing, its robots.txt crawl delay). Diseases without a matching listing get a BigHaat search link.
- **Karnataka knowledge base (new):** 25 disease entries for arecanut, paddy, ragi, coconut, black pepper, coffee, banana, mango, chilli, groundnut, sugarcane and turmeric. Every chemical recommendation is copied from a named source (ICAR-CPCRI, ICAR-IISR, Coffee Board, TNAU, NHB) and is marked for label and registration checks.
- **Model Performance dashboard:** internal vs field metrics, per-version field-accuracy table, per-class report and confusion matrix.

---

## Supported crops

| Status | Crops / classes |
|---|---|
| **Image model (38 classes, 14 crops)** | Apple (scab, black rot, cedar apple rust, healthy) · Blueberry (healthy) · Cherry (powdery mildew, healthy) · Corn/Maize (Cercospora/gray leaf spot, common rust, northern leaf blight, healthy) · Grape (black rot, esca, leaf blight, healthy) · Orange (huanglongbing) · Peach (bacterial spot, healthy) · Bell pepper (bacterial spot, healthy) · Potato (early blight, late blight, healthy) · Raspberry (healthy) · Soybean (healthy) · Squash (powdery mildew) · Strawberry (leaf scorch, healthy) · Tomato (bacterial spot, early blight, late blight, leaf mold, Septoria, spider mites, target spot, yellow leaf curl virus, mosaic virus, healthy) |
| **Assistant knowledge only (not detectable from photos yet)** | Arecanut/ಅಡಿಕೆ (fruit rot/koleroga, bud rot, yellow leaf disease, leaf spot, foot rot/anabe, stem bleeding*) · Coconut (bud rot, stem bleeding) · Paddy (blast, brown spot, bacterial leaf blight) · Ragi (blast) · Black pepper (foot rot/quick wilt) · Coffee (leaf rust, black rot) · Banana (sigatoka, Panama wilt) · Mango (powdery mildew, anthracnose) · Chilli (die-back/fruit rot, leaf curl) · Groundnut (tikka) · Sugarcane (red rot) · Turmeric (leaf blotch, rhizome rot) |

\* No verified source captured yet. The assistant says so and refers you to CPCRI, KVK or the Horticulture Department.

**Arecanut status:** no verified, licence-clear, expert-labelled arecanut image dataset was available, so **no arecanut classifier was trained or claimed**. Most arecanut diseases (fruit rot, bud rot, foot rot, stem bleeding) are diagnosed on nuts, crown, trunk or roots, not from a leaf photo. See [`datasets/README.md`](datasets/README.md) for how to add one.

---

## How it works

1. **Validation:** file size ≤ 10 MB, format JPEG or PNG, ≤ 40 MP, full decode (truncated or corrupted files rejected).
2. **Preprocessing** (`utils.decode_image` + `utils.preprocess_image`, the same code is used for training and inference): EXIF orientation fix → any colour mode to RGB (transparency on white) → PIL bilinear resize to **224×224×3**, float32 0–255. MobileNetV2 scaling (`x/127.5 − 1`) is a layer inside the model.
3. **Inference** (`predictor.py`): model loaded once per process, class mapping checked, deterministic graph without augmentation or dropout (`model.inference_model`), thread-safe.
4. **Uncertainty:** `CONFIDENCE_THRESHOLD` (0.60), `MARGIN_THRESHOLD` (0.15), blur, brightness, image size and plant-colour heuristics, all configurable in `.env`. The model is a closed-set classifier: it cannot recognise crops or diseases outside its 38 classes, and the UI says so.
5. **Guidance:** structured EN/KN guidance per class (`i18n.py`). The assistant adds sourced Karnataka knowledge.

### Model architecture & training

`Input 224×224×3 → [RandomFlip, RandomRotation, RandomZoom, RandomContrast — training only] → Rescaling → MobileNetV2 (ImageNet) → GlobalAveragePooling2D → Dropout(0.3) → Dense(38, softmax)`

| Version | File | Training | PlantDoc field test (236) |
|---|---|---|---|
| v1 | `plant_disease_mobilenetv2_plantvillage.keras` | PlantVillage: frozen-base head training, then top-layer fine-tuning | 27.5% |
| v2 | `plant_disease_mobilenetv2.keras` | v1 + 91 PlantDoc grape images + PlantVillage replay | 28.4% |
| **v3 (active)** | `plant_disease_mobilenetv2_v3_field.keras` | v2 + fine-tuning blocks 14–16, Conv_1 and head on 1,922 PlantDoc field photos (test near-duplicates removed) + 3,040 PlantVillage replay images. Augmentation, class-balanced weights, early stopping, LR schedule | **53.8%** (top-3 78.4%) |

The active version is set in `models/model_registry.json` (or override with `MODEL_PATH`). Full numbers: `outputs/model_comparison.json`, `outputs/external_eval_*.{json,txt,png}`, `outputs/field_finetune_*.json`.

### Datasets & class mapping

| Dataset | Licence | Use |
|---|---|---|
| [PlantVillage](https://github.com/spMohanty/PlantVillage-Dataset) | not stated in repo (see publication) | original training, replay, retention check |
| [PlantDoc](https://github.com/pratikkayal/PlantDoc-Dataset) | CC BY 4.0 | train split for v3 fine-tuning, test split for independent evaluation, 5 test fixtures |

PlantDoc folder → model class mapping: `plantdoc_class_map.json` (28 folders → 28 of 38 classes). Provenance register: `datasets/registry.json`. Raw images are not committed.

---

## Chatbot architecture

```
Browser ──(question)──▶ Streamlit server: chat_ui.py (floating widget, mounted once in app.py)
                           │
                           ▼
                        chatbot.py
                        1. detect language (Kannada script → kn)
                        2. retrieve knowledge-base entries (knowledge/karnataka_knowledge_base.json)
                           + guidance for the latest scan class (i18n.py)
                        3a. API key set → Gemini / OpenAI (server-side HTTPS, strict grounding prompt)
                        3b. no key / API error → deterministic answer built from the retrieved entries
```

Safety rules: answers only from retrieved context; chemicals and doses only as published by the cited source, always with a label/registration reminder; low-confidence scans trigger a request for a clearer photo or an expert; it asks which crop when a question is ambiguous; it says so honestly when no verified information exists. Keys are never sent to the browser or written to logs.

---

## ⚠️ ADD YOUR AI API KEY HERE

Image classification needs **no key**. The assistant also works without a key (knowledge-base answers). To enable AI-written answers:

1. Copy the template: `copy .env.example .env` (Windows) or `cp .env.example .env`.
2. Open `.env` and replace the placeholder:
   ```
   AI_PROVIDER=gemini
   GEMINI_API_KEY=YOUR_GEMINI_API_KEY_HERE      <-- paste your key here
   ```
   For OpenAI instead: `AI_PROVIDER=openai`, `OPENAI_API_KEY=...` and `OPENAI_MODEL=<a chat model you can use>`.
3. Restart the app. The chat header changes from *Knowledge-base mode* to *AI assistant*.

`.env` is git-ignored; never commit it. On Streamlit Cloud, put the same variables in the app's secrets/environment settings.

---

## Local setup & run (Windows PowerShell)

Python **3.10 or 3.11** is recommended for TensorFlow compatibility.

```powershell
git clone https://github.com/sagargrao/krushiai.git
cd krushiai
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python -m streamlit run app.py
```

Open `http://localhost:8501`.

### Tests

```powershell
pip install -r requirements-dev.txt
python -m pytest tests
```

77 tests: preprocessing and validation, real model inference on field photos, determinism, chatbot (EN/KN, missing key, mocked provider, safety), and every page in the real Streamlit app.

### Training & evaluation (optional)

```powershell
pip install -r requirements-train.txt
python train.py --data data\plantvillage                     # new versioned model; never overwrites the active one
python evaluate_external.py --data data\plantdoc-source\PlantDoc-Dataset-master\test --model models\<file>.keras
python finetune_field.py --plantdoc-root data\plantdoc-source\PlantDoc-Dataset-master --plantvillage-root data\plantvillage --cache data\features.npz
python dataset_tools.py report data\karnataka                 # check a new dataset before training
python evaluate.py                                            # internal PlantVillage test (needs outputs/data_split.csv)
```

---

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit app: navigation, detection UI, results, performance page |
| `predictor.py` | Validated, deterministic prediction service (model loaded once) |
| `chatbot.py` / `chat_ui.py` | Assistant backend (retrieval + providers) / floating chat widget |
| `knowledge/karnataka_knowledge_base.json` | Sourced EN/KN crop-disease knowledge |
| `i18n.py` / `styles.py` | Translations & guidance / themes, CSS, SVG |
| `config.py` | Paths, thresholds, model registry, AI provider settings (env-driven) |
| `utils.py` | Image decoding, preprocessing, validation, quality checks, hashing |
| `model.py` | MobileNetV2 architecture + deterministic `inference_model()` |
| `train.py` / `finetune_field.py` | Training (versioned, duplicate-aware) / field fine-tuning |
| `evaluate.py` / `evaluate_external.py` / `adapt_plantdoc.py` | Internal and external evaluation / legacy grape adaptation |
| `dataset_tools.py`, `datasets/` | Dataset quality reports, provenance register, how to add crops |
| `models/` | v1, v2, v3 checkpoints, `class_names.json`, `model_registry.json` |
| `outputs/` | Metrics, per-model field evaluations, confusion matrices, training reports |
| `tests/` | Pytest suite + CC BY 4.0 PlantDoc fixtures |
| `docs/AUDIT_REPORT.md` | Audit findings, fixes and verification |

---

## Feature status

**1. Fully implemented and tested**
- Image validation and preprocessing (all sizes, formats, colour modes, EXIF), deterministic MobileNetV2 inference, uncertainty and quality warnings
- v3 field model, with held-out evaluation of v1, v2 and v3
- Floating assistant on every page (open, send, minimise, clear, close; EN/KN; scan context) in knowledge-base mode
- Missing-key handling, provider error fallback, no key leakage (mocked provider calls)
- All existing pages in EN/KN and light/dark

**2. Implemented but not fully tested**
- Visual layout of the chat widget on real phones (responsive CSS present; checked only in automated tests)
- Behaviour with concurrent users on one server (model calls are lock-protected)

**3. Depends on your API key**
- AI-written assistant answers through Gemini (default) or OpenAI. The request format is tested with a mock; live responses are not

**4. Depends on additional labelled datasets**
- Image detection for arecanut, paddy, ragi, coconut, black pepper, coffee, banana, mango, chilli, groundnut, sugarcane and turmeric
- Re-running the 8,146-image internal PlantVillage test for v3 (raw images not in the repo)

**5. Not yet supported**
- Detecting diseases outside the 38 classes or recognising unknown crops (closed-set classifier; only warnings)
- Diagnosis from fruit, trunk or root photos
- User accounts or scan history database

---

## Known limitations

- 53.8% field accuracy is much better than before but still far from expert level. Treat results as a first opinion and check the top-3 list.
- v3 trades about 4 points on clean lab images for +25 points on field photos.
- The "may not be a leaf" check is a colour heuristic, not a plant detector.
- Treatment information is educational. Always follow the product label, CIB&RC registration and local Agriculture/Horticulture Department or KVK advice.

## Future improvements

- Finish the second v3 run (lower learning rate, stronger replay) to recover lab-image accuracy.
- Collect expert-labelled Karnataka field photos (CPCRI Vittal, UAHS Shivamogga, UAS Bengaluru/Dharwad, KVKs) for arecanut leaf spot, paddy and ragi blast, coffee rust and more.
- Add an out-of-distribution / crop-recognition model before disease classification.
- Calibrate confidence (temperature scaling) on a field validation set.
