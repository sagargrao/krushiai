# Krushi AI — Model Audit (Phase 1)

- **Git Commit (baseline):** `8ddcdb9ca479798dd1111fc068d6b12c65f51c72`
- **Audit Branch:** `feature/v4-audit-and-expansion`
- **Environment:** Windows, Python 3.11.9, TensorFlow 2.18.1, CPU-only (`GPUs: []`)
- **Existing Test Suite:** `python -m pytest -q tests` -> **77 passed in 53.33s**

## Active Model Architecture
- **File:** `models/plant_disease_mobilenetv2_v3_field.keras`
- **Model Name:** `plant_disease_mobilenetv2`
- **Backbone:** MobileNetV2 (ImageNet pretrained, `GlobalAveragePooling2D` + classification head)
- **Input Shape:** `(None, 224, 224, 3)` (RGB, uint8/float32 scaled inside model)
- **Output Shape:** `(None, 38)` (38 PlantVillage classes in `models/class_names.json`)
- **Parameters:** `2,306,662`
- **Layers:** `10` in full graph; `5` in deterministic `model.inference_model()` (strips training-time augmentation/dropout)

## Preprocessing & Inference
- `utils.decode_image()`: EXIF transpose, RGB conversion, validation against corrupt/empty/unsupported files.
- `utils.preprocess_image()`: PIL bilinear resize to `224x224`, float32 array; MobileNetV2 rescaling is inside the Keras graph.
- `predictor.py`: Loads active model from `models/model_registry.json`, validates class mapping, applies `config.py` confidence/quality thresholds, and surfaces uncertainty warnings.

## Training & Fine-Tuning Pipeline
- `train.py`: Uses the same `utils.py` preprocessing as inference, duplicate-aware splitting (`dHash`), and versioned model outputs.
- `finetune_field.py`: Partial fine-tuning of MobileNetV2 blocks 14–16 + `Conv_1` + head on PlantDoc train + PlantVillage replay samples, caching features at `block_13_project_BN`.
- **Observed Limitation:** Severe class imbalance in PlantDoc fine-tuning (e.g., `Tomato___Spider_mites Two-spotted_spider_mite` has 2 training images vs. `Corn_(maize)___Northern_Leaf_Blight` with 148).
