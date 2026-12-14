# Karnataka Crop Expansion & Architecture Strategy (Phase 4 & 7)

## Priority 1 – Karnataka Plantation & Horticultural Crops
1. Arecanut (ಅಡಿಕೆ) — *Requires multi-part dataset (fruit/bud/stem/leaf); not yet in model.*
2. Coffee (ಕಾಫಿ) — *Covered in knowledge base; needs field image dataset for classifier.*
3. Black pepper (ಕಾಳು ಮೆಣಸು) — *Covered in knowledge base; needs field image dataset.*
4. Coconut (ತೆಂಗು) — *Covered in knowledge base; needs field image dataset.*
5. Banana (ಬಾಳೆ), 6. Mango (ಮಾವು), 7. Grapes (ದ್ರಾಕ್ಷಿ — **currently in v3**), 8. Pomegranate (ದಾಳಿಂಬೆ), 9. Cashew (ಗೇರು), 10. Cardamom (ಏಲಕ್ಕಿ).

## Priority 2 – Important Karnataka Field Crops
- Currently represented in v3 (via PlantVillage/PlantDoc): **Tomato**, **Maize (Corn)**, **Soybean**, **Bell Pepper**, **Potato**, **Apple**, **Blueberry**, **Cherry**, **Peach**, **Raspberry**, **Squash**, **Strawberry**.
- Planned additions (pending verified datasets): Paddy/Rice (ಭತ್ತ), Ragi (ರಾಗಿ), Sugarcane (ಕಬ್ಬು), Groundnut (ಶೇಂಗಾ), Turmeric (ಅರಿಶಿನ), Ginger (ಶುಂಠಿ), Chilli (ಮೆಣಸಿನಕಾಯಿ), Onion (ಈರುಳ್ಳಿ), Cotton (ಹತ್ತಿ), Sunflower (ಸೂರ್ಯಕಾಂತಿ), Red gram/Toor (ತೊಗರಿ).

## Recommended Expansion Architecture
- **Selected Strategy:** **Shared MobileNetV2 Feature Extractor + Crop-Specific Heads (or Hierarchical Crop -> Disease Routing)**.
- **Rationale:** Adding 20+ new crops into a single flat 100+ class softmax increases class imbalance and cross-crop confusion. A shared MobileNetV2 backbone (`15.28 MB`, `80.6 ms` CPU inference) with crop-specific heads preserves existing 38-class performance while allowing independent expansion as verified datasets become available.
