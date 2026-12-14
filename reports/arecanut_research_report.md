# Arecanut (ಅಡಿಕೆ) Disease Research & Dataset Plan (Phase 5)

## Status
- **Trained Classifier:** Not yet trained (no verified labelled arecanut image dataset is present in this repository).
- **Advisory Support:** Arecanut disease entries are documented in `knowledge/karnataka_knowledge_base.json` (sourced from CPCRI).

## Biological Distinction by Image Type
Arecanut diseases cannot be reliably diagnosed from leaf photos alone:
1. **Arecanut Fruit:** Fruit rot / Mahali (*Phytophthora meadii*) — water-soaked lesions, nut shedding, white mycelial growth.
2. **Arecanut Bud / Crown:** Bud rot (*Phytophthora palmivora*) — yellowing of spindle leaf, rotting of growing point.
3. **Arecanut Stem:** Stem bleeding (*Thielaviopsis paradoxa*) — dark reddish-brown ooze from trunk cracks.
4. **Arecanut Leaf / Whole Palm:** Yellow Leaf Disease (YLD) and leaf spot diseases.

## Recommended Collection & Verification Pipeline
- **Target Sources:** ICAR-CPCRI (Kasaragod / Vittal), UAS Bengaluru, UAS Shivamogga, Karnataka Department of Horticulture.
- **Metadata Schema:** Record `image_source`, `disease_label`, `image_type` (`leaf`/`fruit`/`bud`/`stem`), `licence`, `collection_conditions`, and `verification_status`.
- **Gate:** Do not enable arecanut classification in `models/model_registry.json` until each `image_type` class has sufficient verified, deduplicated field images and passes held-out evaluation.
