# Krushi AI — Dataset & Data Leakage Audit (Phase 1 & 2)

## Local Dataset Availability
- `datasets/` contains `README.md` and `registry.json`.
- Raw PlantVillage and PlantDoc image folders are **not** stored in this repository (only 4 CC BY 4.0 PlantDoc test fixtures in `tests/fixtures/`).
- Therefore, full retraining or new-crop image training cannot be executed locally without downloading/mounting external datasets.

## Data Leakage Investigation (236 PlantDoc Test Images)
Based on `outputs/field_finetune_plant_disease_mobilenetv2_v3_field.json`:
- **Held-out Test Set:** `plantdoc_test_held_out = 236` images.
- **Deduplication:** 64-bit perceptual `dHash` was run prior to v3 fine-tuning:
  - `2,342` raw PlantDoc train images -> `27` removed as near-duplicates of test images (Hamming <= 6) -> `51` removed as within-train duplicates (Hamming <= 2) -> `2,264` clean train+val images (`1,922` train, `342` val).
- **Conclusion:** The 236 PlantDoc test images were **held out** from v3 training/validation, and near-duplicates were actively filtered. One near-duplicate pair was noted within the test set itself.
- **PlantVillage Retention Check:** `1,140` public PlantVillage images were used as a retention check (`94.04%` on v3); these may overlap the original v1 training data and are documented as a retention check only, not an independent test.
