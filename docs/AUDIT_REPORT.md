# KrishiAI – Project Audit Report (December 2026)

This report records what was inspected, what was wrong, how it was fixed, and how each fix was verified.
All numbers below come from real model inference run during the audit.

## 1. What the project is

| Area | Finding |
|---|---|
| Frontend | Single-file **Streamlit** app (`app.py`) with custom CSS (`styles.py`), EN/KN strings (`i18n.py`), light/dark themes, 4 pages: Home, Disease Detection (upload + results), Model Performance, About |
| Backend / APIs | No separate backend or REST API. Inference runs inside the Streamlit server process |
| Database / authentication | None (session state only) |
| Model | Keras **MobileNetV2** (ImageNet) transfer learning, input 224×224×3. Augmentation layers (flip, rotation, zoom, contrast) and the `Rescaling(1/127.5, -1)` MobileNetV2 normalisation are *inside* the saved model, followed by GlobalAveragePooling2D → Dropout(0.3) → Dense(38, softmax) |
| Checkpoints | `plant_disease_mobilenetv2_plantvillage.keras` (v1, PlantVillage) and `plant_disease_mobilenetv2.keras` (v2, + grape field adaptation) |
| Classes | 38 PlantVillage classes (14 crops), `models/class_names.json`. The model output size matches the class list (verified at load time) |
| Dataset | Raw images are not in the repo; only the reported metrics are |

## 2. The "Given input size: (512x3x3). Calculated output size: (512x0x0)" error

* That message is produced by **PyTorch** pooling layers (`MaxPool2d` / `AvgPool2d`) when the feature map is smaller than the pooling kernel. Typically a fixed `AvgPool2d(7)` receives a 3×3 map because the image reached the network at about 96 px instead of 224 px, or was not resized at all.
* The repository contains **no PyTorch code at any point in its git history** (`git grep` over all revisions). The current pipeline cannot produce that error:
  every image is decoded, converted to RGB and resized to exactly 224×224 before inference, and the network uses `GlobalAveragePooling2D`, which works for any spatial size.
* The error therefore came from an earlier or different implementation, not from this code base. To make sure it cannot come back, tests feed 1×1, 3×3, 8×8, 31×17, 40×25, 96×96 and 3000–4000 px images through the full pipeline and real model (`tests/test_preprocessing.py`, `tests/test_model_inference.py`).

## 3. Real defects found and fixed

| # | Defect | Impact | Fix | Verified by |
|---|---|---|---|---|
| 1 | **Random augmentation was active at prediction time.** With the installed Keras 3.16 / TF 2.18, the `RandomFlip/Rotation/Zoom/Contrast` layers inside the saved model also ran during `model.predict()` | The same photo gave different results on every click (for example 91%, 97% and then 46% for one image). Every reported metric was measured on randomly distorted images | `model.inference_model()` rebuilds a deterministic graph that skips augmentation and dropout but shares the trained weights. It is used by the app, `evaluate.py`, `evaluate_external.py` and `adapt_plantdoc.py` | `test_predictions_are_deterministic` |
| 2 | **Very poor accuracy on real field photos.** The "75% external accuracy" covered only 20 grape images. On the full PlantDoc test split (236 field photos, 27 mappable classes) v2 scores **28.4%** | Farmers' photos are field photos, so most predictions were wrong | v3 field fine-tuning (section 4) | `outputs/external_eval_*.json` |
| 3 | **Over-confidence.** 79% of v2's field predictions were above the 60% "confident" threshold, but only 32% of those were correct | The low-confidence warning gave little protection | v3 (63% correct when confident), plus a top-1/top-2 *margin* check, blur/brightness/small-image checks and a "may not be a leaf" heuristic | `outputs/model_comparison.json`, tests |
| 4 | EXIF orientation ignored | Rotated phone photos | `ImageOps.exif_transpose` in `utils.decode_image` | `test_exif_orientation_is_applied`, `test_rotated_copy_gives_same_class` |
| 5 | Transparent PNGs became black silhouettes; 16-bit, CMYK and palette images were not handled explicitly | Wrong inputs | `_flatten_to_rgb` composites onto white and converts every Pillow mode | `test_all_colour_modes_become_rgb` |
| 6 | No decompression-bomb, truncated-file, empty-file or format checks; any decode error shown as one message | Crashes or misleading errors | `ImageValidationError` with stable codes (`empty`, `too_large`, `too_many_pixels`, `unsupported_format`, `invalid`), translated EN/KN | 15 validation tests |
| 7 | Training resized with `tf.image.resize` while the app used PIL | Slight train/inference mismatch | `train.py` now uses the exact app path (`decode_image` + `preprocess_image`) | code review, smoke run |
| 8 | `train.py` overwrote the active model and `class_names.json` | Risk of silently replacing a working model | New versioned file by default, near-duplicate-aware splits, warning if existing classes would be dropped, `--activate` required to change the class list | synthetic smoke run |
| 9 | Exceptions during prediction could surface as tracebacks | Poor UX, information leak | Errors are logged on the server; users see a translated message | `test_invalid_upload_shows_error_not_traceback` |

## 4. Model improvement (v3)

**Decision.** The existing architecture and 38-class mapping are correct, and the model is strong on PlantVillage-style images (98.4% on a 1,140-image PlantVillage sample). It does not need retraining from scratch. What it needs is **field-domain adaptation**.

**Method** (`finetune_field.py`):
1. PlantDoc *train* split mapped to the 38 classes (`plantdoc_class_map.json`, 28 folders).
2. **Leakage removal:** 78 train images that were near-duplicates (dHash Hamming ≤ 6) of test images, or duplicates within train, were dropped, leaving 2,264 (split 1,922 train / 342 validation). The 236-image test split was never used for training or model selection.
3. **Replay** of 3,040 PlantVillage images (80 per class) so the classes without PlantDoc photos are not forgotten.
4. MobileNetV2 frozen up to `block_13_project_BN`. Fine-tuned blocks 14–16, `Conv_1` and the classifier head, with BatchNorm frozen. 4 views per PlantDoc image (1 clean + 3 using the model's own augmentation), class-balanced sample weights, Adam 2e-4, EarlyStopping (patience 4, best weights restored), ReduceLROnPlateau.
5. Saved as a **new file**, `models/plant_disease_mobilenetv2_v3_field.keras`. v1 and v2 are kept and listed in `models/model_registry.json`.

**Results** (held-out PlantDoc test, 236 field photos, deterministic inference):

| Model | Field accuracy | Top-3 | Macro-F1 | Correct when ≥60% confident | PlantVillage sample* |
|---|---|---|---|---|---|
| v1 PlantVillage only | 27.5% | 44.5% | 0.27 | 29.4% | – |
| v2 grape adaptation | 28.4% | 50.0% | 0.24 | 31.6% | 98.4% |
| **v3 field fine-tuning (active)** | **53.8%** | **78.4%** | **0.52** | **62.7%** | 94.0% |

\* 1,140 public PlantVillage images that may overlap the original training data, so this is a **retention check, not an independent test**. The original 8,146-image internal test (97.07%, v2) could not be re-run because those images are not in the repository.

**Trade-off:** v3 loses about 4 points on lab-style images and gains about 25 points on field photos. Field photos are what farmers upload, so v3 is active. To switch back, set `MODEL_PATH=models/plant_disease_mobilenetv2.keras` or edit `models/model_registry.json`.

A second run with a lower learning rate and stronger replay (meant to reduce the retention loss) was started but not completed. It is listed in the README as a next step.

## 5. Crop expansion (arecanut, paddy, ragi and other Karnataka crops)

* No verified, licence-clear, expert-labelled image dataset for these crops was available to the build environment. Kaggle, Mendeley Data, Zenodo and Hugging Face could not be reached, and the arecanut sets found online are tiny, augmented object-detection sets with unknown annotators.
* Following the brief, **no classifier was trained or claimed for these crops**. Instead:
  * `datasets/registry.json` and `datasets/README.md` give an extensible structure, provenance rules and the step-by-step process to add a crop.
  * `dataset_tools.py` reports unreadable files, exact and near duplicates, conflicting labels, class imbalance and cross-split leakage.
  * The **AI assistant** covers 12 Karnataka crops (25 disease entries) from sourced extension material, and states that the image model cannot detect them.
* Arecanut-specific limitation, built into the knowledge base: fruit rot/koleroga, bud rot, foot rot (anabe) and stem bleeding are diagnosed on nuts, crown, trunk or roots, not on a leaf photo. Only leaf spot (and expert-confirmed yellow leaf disease) could ever be leaf-image classes.

## 6. Test summary

`python -m pytest tests` → **77 passed** (real model, real images, no mocked predictions except the external AI HTTP call):

* `test_preprocessing.py` (29): sizes 1 px to 12 MP, all colour modes, EXIF, transparency, GIF/BMP/TIFF/WEBP rejection, empty/garbage/PDF/truncated files, size and pixel limits, quality heuristics.
* `test_model_inference.py` (17): class mapping, single model load, 5 real PlantDoc field photos, softmax validity, tiny and huge images, unrelated image flagged as uncertain, EXIF-rotated copy, determinism, missing model.
* `test_chatbot.py` (13): KB integrity (every chemical line sourced and bilingual), missing or placeholder key, Kannada answers, 8 priority crops, scan-context follow-up, low-confidence handling, no invented answers, mocked Gemini request (key sent in a header, never logged), provider failure fallback, OpenAI model requirement, no hard-coded keys.
* `test_app.py` (18): every page × EN/KN × light/dark renders without exceptions with exactly one chat button; chat open/send/minimise/clear/close; Kannada conversation; real detect flow with chat using the scan; tiny-image warning; invalid and unsupported uploads.

Not automatically testable here: real Gemini/OpenAI responses (needs your key), pixel-level appearance in a mobile browser (CSS uses responsive rules, but this was not checked on a device).
