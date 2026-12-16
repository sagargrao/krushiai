# Rice, Maize, and Wheat Expansion Report

- **Existing Model Preserved:** `models/plant_disease_mobilenetv2_v3_field.keras` (38 classes, active).
- **Maize (Corn):** Already supported in v3 (`Healthy`, `Common Rust`, `Gray Leaf Spot`, `Northern Leaf Blight`).
- **Rice (Paddy) & Wheat:** Class mappings (`CROP_DISEASE_CLASS_MAPPING.json`) and bilingual EN/KN treatment knowledge (`CROP_TREATMENT_KNOWLEDGE.json`, grounded in IRRI, ICAR, PPQS, and ICAR-IIMR) are ready.
- **Recommended Architecture:** Shared MobileNetV2 feature extractor with crop-specific classification heads, keeping v3 as the fallback until Rice and Wheat datasets are downloaded, deduplicated, trained on GPU, and evaluated on untouched test splits.
