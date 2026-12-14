# Krushi AI v4 — GPU Training Guide (Google Colab / Kaggle)

Because the local audit environment is CPU-only and does not store raw image datasets, use Google Colab or Kaggle (T4/P100 GPU) to run v4 training.

## 1. Setup & GPU Verification
```bash
git clone https://github.com/sagargrao/krushiai.git
cd krushiai
git checkout feature/v4-audit-and-expansion
pip install -r requirements-train.txt
python -c "import tensorflow as tf; print(tf.config.list_physical_devices('GPU'))"
```

## 2. Mount & Audit Datasets
Place PlantVillage, PlantDoc, and any newly acquired Karnataka crop datasets (e.g. Arecanut, Coffee, Black Pepper, Paddy) in `../data_src/` and run:
```bash
python scripts/prepare_v4_datasets.py --data-root ../data_src/plantdoc/train --inventory-csv reports/crop_dataset_inventory.csv
```

## 3. Train v4 (Starting from v3)
```bash
python scripts/train_v4_gpu.py --base-model models/plant_disease_mobilenetv2_v3_field.keras --output-model models/plant_disease_mobilenetv2_v4_field.keras --dry-run
python finetune_field.py --plantdoc-root ../data_src/plantdoc --plantvillage-root ../data_src/plantvillage/raw/color --output-model models/plant_disease_mobilenetv2_v4_field.keras
```

## 4. Evaluate v3 vs v4 on Untouched Test Sets
```bash
python evaluate_external.py --model models/plant_disease_mobilenetv2_v4_field.keras --data-root ../data_src/plantdoc/test
```
Only promote `v4` in `models/model_registry.json` if it improves PlantDoc field accuracy/Macro F1 without unacceptable regression on PlantVillage retention.
