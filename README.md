# KrishiAI — Smart Plant Health Assistant (AI-Based Plant Leaf Disease Detection)

**Healthy Crops. Smarter Farming. Better Future.**  
**ಆರೋಗ್ಯಕರ ಬೆಳೆಗಳು. ಸ್ಮಾರ್ಟ್ ಕೃಷಿ. ಉತ್ತಮ ಭವಿಷ್ಯ.**

KrishiAI is a farmer-friendly, bilingual (**English & ಕನ್ನಡ**) plant leaf disease detection platform built with **Streamlit**, **TensorFlow/Keras**, **MobileNetV2**, and **Transfer Learning**. It enables farmers and agricultural users to upload a plant leaf photograph, receive instant AI-assisted disease predictions across **38 plant health classes (14 crops)**, and view simple symptom, cause, treatment, and prevention guidance.

> **Evaluation Scope:** This repository includes the trained field-adapted MobileNetV2 model (`models/plant_disease_mobilenetv2.keras`) and evaluation outputs (`outputs/metrics.json`, `outputs/classification_report.txt`, `outputs/confusion_matrix.png`), but not the raw PlantVillage/PlantDoc image datasets. Reported metrics cover an internal PlantVillage test set (8,146 images, **97.07%** accuracy) and a small external PlantDoc grape test set (20 images, **75.0%** accuracy). AI predictions are advisory and not a guaranteed diagnosis.

---

## Key Features

- **Bilingual Interface (English & ಕನ್ನಡ):** Full UI, navigation, instructions, disease names, symptoms, causes, treatment, prevention tips, and error messages in both English and Kannada (`Inter` + `Noto Sans Kannada`).
- **Light & Dark Mode:** Accessible forest-green Light Mode and deep-forest Dark Mode persisted across navigation and refreshes.
- **Farmer-Friendly Disease Detection:** Drag-and-drop image upload (`JPG`, `JPEG`, `PNG` up to 10 MB), image preview, clear photo tips, progress indicator, and double-submit protection.
- **Structured Prediction Results:** Health status badge (Healthy / Disease Detected / Low Confidence), confidence progress bar, 5-part guidance (Disease Information, Symptoms, Possible Causes, Recommended Treatment, Prevention Tips), Top 3 AI matches, downloadable `.txt` report, and print support.
- **Model Performance Dashboard:** Real internal vs. external evaluation metrics, grouped comparison chart, searchable per-class precision/recall/F1 table, and confusion matrix.
- **Responsive Design:** Works cleanly across desktop, tablet, and mobile screens.

---

## Working Procedure

### 1. End-to-End System Workflow (How KrishiAI Works)
1. **Image Acquisition:** The user captures or selects a clear, well-lit photograph of a single plant leaf (`JPG`, `JPEG`, or `PNG`, max 10 MB).
2. **Preprocessing:** `utils.load_rgb_image()` opens the image in RGB mode and resizes it to `224 × 224` pixels using bilinear resampling to match MobileNetV2's input shape.
3. **Deep Learning Inference:** The preprocessed image tensor `(1, 224, 224, 3)` is passed to the trained **MobileNetV2** transfer-learning model (`models/plant_disease_mobilenetv2.keras`), which outputs probability scores across all 38 classes in `models/class_names.json`.
4. **Result Interpretation & Guidance:** The top-ranked class and confidence percentage are displayed alongside Top-3 matches. If confidence is below `60%`, a low-confidence warning is shown. `i18n.py` maps the predicted class to farmer-friendly English/Kannada guidance (symptoms, possible causes, recommended treatment, and prevention tips).
5. **Report Export:** The user can download a text summary (`krishiai_plant_report.txt`), print the report, or reset to analyze another leaf.

### 2. Farmer Usage Procedure (5 Simple Steps)
1. **Take a photograph** of the plant leaf in natural daylight.
2. **Upload the photograph** on the **Disease Detection** page.
3. **Click Detect Disease** (`ರೋಗವನ್ನು ಪತ್ತೆಹಚ್ಚಿ`).
4. **View the AI prediction** and confidence score.
5. **Read the recommended treatment and prevention tips** (and consult a local agricultural specialist for severe or spreading symptoms).

---

## Local Setup & Run Instructions (Windows PowerShell)

Python **3.10 or 3.11** is recommended for TensorFlow compatibility.

```powershell
# 1. Clone the repository
git clone https://github.com/sagargrao/krushiai.git
cd krushiai

# 2. Create and activate a virtual environment
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1

# 3. Install runtime dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 4. Run the KrishiAI web application
python -m streamlit run app.py
```

Open the local URL printed by Streamlit (typically `http://localhost:8501`) in your browser.

---

## Model Training & Evaluation (Optional)

If you want to retrain or re-evaluate the model on your own PlantVillage / PlantDoc datasets:

1. Install training dependencies:
   ```powershell
   pip install -r requirements-train.txt
   ```
2. Place PlantVillage class folders under `data/plantvillage/<class_name>/image.jpg` and run:
   ```powershell
   python train.py
   ```
   Optional custom dataset path and epoch counts:
   ```powershell
   python train.py --data "D:\datasets\PlantVillage" --epochs-head 12 --epochs-fine 8
   ```
3. Evaluate on the held-out internal test split (and optionally PlantDoc):
   ```powershell
   python evaluate.py
   python evaluate.py --skip-plantdoc
   python evaluate.py --plantdoc "D:\datasets\PlantDoc"
   ```
4. Field adaptation on PlantDoc grape images + PlantVillage replay:
   ```powershell
   python adapt_plantdoc.py
   ```

---

## Project Structure

| File | Purpose |
|---|---|
| `app.py` | Main KrishiAI Streamlit application, navigation, MobileNetV2 inference & UI |
| `i18n.py` | English & Kannada translations, crop/disease formatters, and structured care guidance |
| `styles.py` | Light/Dark theme tokens, responsive CSS, and inline SVG graphics |
| `config.py` | Paths, image size (`224×224`), and training hyperparameters |
| `utils.py` | Dataset discovery, RGB image loading/resizing, and JSON helpers |
| `model.py` | MobileNetV2 transfer-learning architecture |
| `train.py` | Stratified train/val/test split, training, and fine-tuning |
| `evaluate.py` | Internal PlantVillage and external PlantDoc evaluation |
| `adapt_plantdoc.py` | Field-adaptation script for PlantDoc grape images |
| `models/` | Trained `.keras` checkpoints and `class_names.json` (38 classes) |
| `outputs/` | `metrics.json`, `classification_report.txt`, `confusion_matrix.png`, `plantdoc_adaptation.json` |
| `requirements.txt` | Runtime dependencies for the Streamlit web app |
| `requirements-train.txt` | Full training and evaluation dependencies |

---

## Limitations & Disclaimer

- The model only predicts among the 38 plant-health categories present in `models/class_names.json`.
- A confidence score is not a guaranteed diagnosis; lighting, blur, background clutter, and camera quality can affect predictions.
- Always consult a local agricultural specialist or extension officer before applying chemical treatments.
