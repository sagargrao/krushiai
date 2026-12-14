# Final Model Improvement & Audit Report (Phase 14)

1. **What was already present:** MobileNetV2 v3 (`models/plant_disease_mobilenetv2_v3_field.keras`), deterministic `inference_model()`, `dHash` deduplication, Streamlit UI (`app.py`), EN/KN `i18n.py`, retrieval-grounded `chatbot.py`, 25-entry `knowledge/karnataka_knowledge_base.json`, and 77-test `pytest` suite.
2. **Baseline & Leakage Verification:** Confirmed the 236 PlantDoc test images were held out from v3 training/validation, with 27 near-duplicate training images removed via `dHash` prior to fine-tuning.
3. **Current Active Model Performance:**
   - **PlantDoc Test (236 field images):** Top-1 `53.81%`, Top-3 `78.39%`, Macro F1 `0.5218`
   - **PlantVillage Retention (1,140 images):** `94.04%`
   - **CPU Inference Benchmark:** `15.28 MB` model file, `80.6 ms` mean inference time (`67.5 ms` min) on CPU.
4. **Why v4 was not trained locally:** This environment is CPU-only (`GPUs: []`) and raw PlantVillage/PlantDoc/Karnataka crop datasets are not stored in the repository. Per project rules, no synthetic/fabricated accuracy is claimed.
5. **Preserved Functionality:** All existing UI, chatbot, knowledge base, model registry, and 77 automated tests remain intact and passing.
