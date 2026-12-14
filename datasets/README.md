# Datasets: structure, provenance and how to add a crop

Raw images are **not** committed (they live in `data/`, which is git-ignored).
`registry.json` records where every image source comes from, its licence and what it was used for.

## Folder layout

```
data/
  plantvillage/<Crop>___<Disease>/*.jpg          # original training data (38 classes)
  plantdoc-source/PlantDoc-Dataset-master/{train,test}/<folder>/*.jpg
  karnataka/<Crop>___<Disease>/*.jpg             # new crops, e.g. Arecanut___Leaf_spot
```

Class folder names use the same `Crop___Disease` format as `models/class_names.json`.
Name healthy classes `<Crop>___healthy`.

## Adding a new crop or disease (for example arecanut)

1. **Collect only reliably labelled images.** Labels should come from, or be confirmed by, a plant pathologist (CPCRI, UAHS, UAS or KVK). Do not use images whose label you cannot trace. Never label images yourself from guesses.
2. **Register the source** in `registry.json`, with URL, licence, collection place/date, annotator and the class names.
3. **Check quality and duplicates**:
   `python dataset_tools.py report data/karnataka`
   Fix unreadable files, images with conflicting labels and duplicates, and look at the class balance.
4. **Check the plant part.** Many arecanut and coconut diseases (fruit rot/koleroga, bud rot, foot rot/anabe, stem bleeding) show on nuts, the crown, the trunk or the roots, not on leaves. A leaf classifier must not claim to detect them. Only leaf-visible diseases (for example arecanut leaf spot, or yellow leaf disease confirmed by experts) belong in a leaf model.
5. **Split without leakage.** `train.py` groups near-duplicates before splitting. For an external test set run
   `python dataset_tools.py leakage data/karnataka_train data/karnataka_test`.
6. **Train a new version.** Merge the new class folders with the PlantVillage folders, so no existing class is removed, then run `python train.py --data <merged>`. The model is saved as a new versioned file.
7. **Evaluate on field photos** with `python evaluate_external.py`, then add the version to `models/model_registry.json`. Activate it only if it beats the current model.

## Current status (December 2026)

| Crop | Trained in the image model? | Reason |
|---|---|---|
| Apple, Blueberry, Cherry, Corn/Maize, Grape, Orange, Peach, Bell pepper, Potato, Raspberry, Soybean, Squash, Strawberry, Tomato | Yes (38 classes) | PlantVillage. Field-adapted with PlantDoc in v3 |
| Arecanut, Paddy, Ragi, Coconut, Black pepper, Coffee, Banana, Mango, Chilli, Groundnut, Sugarcane, Turmeric | **No** | No verified, licence-clear labelled dataset was available. Dataset hosts (Kaggle, Mendeley, Zenodo, Hugging Face) could not be reached from the build environment. The chatbot covers these crops with sourced knowledge only |
