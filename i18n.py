"""Bilingual (English / Kannada) UI strings and farmer-friendly disease guidance."""

TRANSLATIONS = {
    "en": {
        # Brand & Navigation
        "brand": "KrishiAI",
        "brand_sub": "Smart Plant Health Assistant",
        "tagline": "Healthy Crops. Smarter Farming. Better Future.",
        "home": "Home",
        "detect": "Disease Detection",
        "performance": "Model Performance",
        "about": "About",
        "get_started": "Get Started",
        "lang_label": "Language",
        "theme_light": "Light",
        "theme_dark": "Dark",

        # Hero & Home
        "hero_badge": "AI-Powered Crop Care • 38 Plant Health Classes",
        "hero_title": "Detect Plant Diseases with the Power of AI",
        "hero_desc": "Simply upload a photograph of your plant leaf and let our AI technology identify possible diseases and provide helpful treatment recommendations.",
        "start": "Start Detection",
        "learn": "Learn More",
        "stat_classes": "38 Crop & Disease Classes",
        "stat_accuracy": "Field-tested on 236 real farm photos",
        "stat_bilingual": "English & ಕನ್ನಡ Support",
        "stat_instant": "Instant Farmer Guidance",

        # How to use
        "how": "How to Use KrishiAI",
        "how_sub": "Five simple steps to check your crop's health in seconds.",
        "step1_title": "Capture Leaf Photo",
        "step1": "Take a clear photograph of the plant leaf in natural light.",
        "step2_title": "Upload Image",
        "step2": "Upload the photograph from your phone or computer.",
        "step3_title": "Run AI Scan",
        "step3": "Click Detect Disease to analyze the leaf.",
        "step4_title": "View Prediction",
        "step4": "View the AI prediction and confidence score.",
        "step5_title": "Follow Guidance",
        "step5": "Read the recommended treatment and prevention information.",

        # Supported crops
        "crops_title": "Supported Crops",
        "crops_sub": "Trained to recognize healthy leaves and common diseases across 14 crops:",

        # Disease Detection
        "check_title": "Let's Check Your Plant's Health",
        "check_desc": "Upload a clear image of a plant leaf to identify potential diseases.",
        "upload_title": "Upload a Leaf Image",
        "upload_hint": "Drag and drop a leaf photo here, or browse from your device.",
        "upload_formats": "Supports JPG, JPEG, PNG • Maximum file size: 10 MB",
        "upload_label": "Choose a JPG, JPEG, or PNG image",
        "upload_empty_title": "No leaf image selected yet",
        "upload_empty_sub": "Select a clear, well-lit photo of a single leaf to begin.",
        "detect_btn": "Detect Disease",
        "replace": "Replace Image",
        "remove": "Remove Image",
        "analyzing": "Analyzing your plant leaf...",
        "analysis_done": "Analysis complete!",
        "image_ready": "Image ready for analysis",
        "instructions": "Helpful Photo Tips",
        "tip1": "Choose a clear, well-lit photograph taken in daylight.",
        "tip2": "Make sure the whole leaf is visible in the center.",
        "tip3": "Avoid blurry, shaky, or very dark images.",
        "tip4": "Upload only one leaf image at a time for better results.",
        "next_title": "What happens after you upload?",
        "next_desc": "Our MobileNetV2 AI model examines leaf color, spots, and texture patterns in seconds to suggest the most likely condition and care steps.",

        # Results
        "result": "Disease Prediction Results",
        "confidence": "Prediction Confidence",
        "health_status": "Health Status",
        "disease_category": "Disease Category",
        "healthy": "Your Plant is Healthy",
        "healthy_short": "Healthy",
        "disease": "Disease Detected",
        "uncertain": "Uncertain / Low Confidence",
        "disease_info": "Disease Information",
        "symptoms": "Symptoms",
        "causes": "Possible Causes",
        "treatment": "Recommended Treatment",
        "prevention": "Prevention Tips",
        "top_predictions": "Top 3 AI Matches",
        "col_disease": "Condition",
        "col_probability": "Confidence",
        "another": "Analyze Another Leaf",
        "download": "Download Result",
        "print": "Print Report",
        "disclaimer": "AI predictions are not guaranteed diagnoses. Always verify with a local agricultural specialist before applying chemical treatments, especially when symptoms are severe.",
        "low_conf": "This prediction has low confidence (below 60%) and may be unreliable. Try uploading a clearer, closer photo of the leaf or consult an agricultural expert.",
        "no_specific": "Reliable class-specific treatment information is not available for this category in this project. Please consult a local agricultural specialist.",

        # Categories
        "cat_healthy": "Healthy Plant",
        "cat_fungal": "Fungal Disease",
        "cat_bacterial": "Bacterial Disease",
        "cat_viral": "Viral Disease",
        "cat_pest": "Pest / Mite Damage",
        "cat_general": "Plant Condition",

        # Errors / Warnings
        "model_missing": "The trained model file could not be found. The interface is ready, but predictions require a trained MobileNetV2 model.",
        "invalid": "This file could not be read as a valid image. Please upload a valid JPG, JPEG, or PNG file.",
        "file_too_large": "This file exceeds the 10 MB limit. Please upload a smaller image.",

        # Performance Page
        "performance_title": "Model Performance",
        "performance_intro": "Our AI system uses MobileNetV2 and Transfer Learning to analyze plant leaf images and identify possible diseases.",
        "accuracy": "Accuracy",
        "precision": "Macro Precision",
        "recall": "Macro Recall",
        "f1": "Macro F1 Score",
        "classes": "Disease Classes",
        "internal": "Internal Test Set (PlantVillage)",
        "internal_desc": "Evaluated on {n} held-out PlantVillage lab images across all {c} classes (model v2; the v3 field model keeps about 94% on a PlantVillage sample).",
        "external": "External Field Test (PlantDoc)",
        "external_desc": "Active model v3 evaluated on {n} held-out real-world field photos (PlantDoc test split, 27 classes).",
        "benchmark_chart_title": "Internal Lab vs. External Field Evaluation",
        "confusion_title": "Confusion Matrix (Internal Test)",
        "curves_title": "Training & Validation Curves",
        "training_info_title": "Training & Field Adaptation Summary",
        "training_info_body": "Base architecture: ImageNet-pretrained MobileNetV2 (224 × 224 RGB input) fine-tuned on PlantVillage across 38 classes, followed by grape field adaptation (v2). Model v3 then fine-tuned the top MobileNetV2 blocks (14–16, Conv_1) and the classifier on 1,922 PlantDoc field photos (near-duplicates of test photos removed) plus 3,040 PlantVillage replay images, with augmentation, class-balanced weights and early stopping.",
        "per_class_title": "Per-Class Test Performance",
        "per_class_search": "Filter by crop or disease name",

        # About Page
        "about_title": "Making Smart Farming Accessible to Everyone",
        "about_sub": "Empowering farmers across Karnataka and India with fast, understandable crop health insights.",
        "about_what_title": "What KrishiAI Does",
        "about_what_body": "KrishiAI is an AI-assisted plant health platform that helps farmers and gardeners inspect a leaf photograph and identify possible plant diseases within seconds, complete with simple care and prevention advice in both English and Kannada.",
        "about_how_title": "How AI Detects Plant Diseases",
        "about_how_body": "When you upload a leaf photo, the system resizes it to 224 × 224 pixels and passes it through a trained MobileNetV2 neural network. Using Transfer Learning, the model recognizes subtle visual patterns—such as spots, rust, mildew, or leaf curl—learned from thousands of labeled plant images.",
        "about_benefits_title": "Benefits of Early Identification",
        "about_benefits_list": [
            "Spot crop stress earlier before infection spreads to neighboring plants.",
            "Reduce unnecessary pesticide costs by understanding likely causes first.",
            "Access clear guidance in both English and Kannada on any phone or computer.",
        ],
        "about_tech_title": "Technology Used",
        "about_tech_body": "Built with Python, Streamlit, TensorFlow/Keras, MobileNetV2, and Transfer Learning.",
    },
    "kn": {
        # Brand & Navigation
        "brand": "KrishiAI",
        "brand_sub": "ಸ್ಮಾರ್ಟ್ ಸಸ್ಯ ಆರೋಗ್ಯ ಸಹಾಯಕ",
        "tagline": "ಆರೋಗ್ಯಕರ ಬೆಳೆಗಳು. ಸ್ಮಾರ್ಟ್ ಕೃಷಿ. ಉತ್ತಮ ಭವಿಷ್ಯ.",
        "home": "ಮುಖಪುಟ",
        "detect": "ರೋಗ ಪತ್ತೆ",
        "performance": "ಮಾದರಿ ಕಾರ್ಯಕ್ಷಮತೆ",
        "about": "ಬಗ್ಗೆ",
        "get_started": "ಪ್ರಾರಂಭಿಸಿ",
        "lang_label": "ಭಾಷೆ",
        "theme_light": "ಬೆಳಕು",
        "theme_dark": "ಕತ್ತಲೆ",

        # Hero & Home
        "hero_badge": "AI ಆಧಾರಿತ ಬೆಳೆ ಆರೈಕೆ • 38 ಸಸ್ಯ ಆರೋಗ್ಯ ವರ್ಗಗಳು",
        "hero_title": "ಕೃತಕ ಬುದ್ಧಿಮತ್ತೆಯ ಮೂಲಕ ಸಸ್ಯ ರೋಗಗಳನ್ನು ಪತ್ತೆಹಚ್ಚಿ",
        "hero_desc": "ನಿಮ್ಮ ಸಸ್ಯದ ಎಲೆಯ ಫೋಟೋವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ. ನಮ್ಮ AI ತಂತ್ರಜ್ಞಾನವು ಸಂಭವನೀಯ ರೋಗಗಳನ್ನು ಗುರುತಿಸಿ ಚಿಕಿತ್ಸೆಯ ಸಲಹೆಗಳನ್ನು ನೀಡುತ್ತದೆ.",
        "start": "ಪತ್ತೆ ಪ್ರಾರಂಭಿಸಿ",
        "learn": "ಇನ್ನಷ್ಟು ತಿಳಿಯಿರಿ",
        "stat_classes": "38 ಬೆಳೆ ಮತ್ತು ರೋಗ ವರ್ಗಗಳು",
        "stat_accuracy": "236 ನೈಜ ಕ್ಷೇತ್ರ ಫೋಟೋಗಳಲ್ಲಿ ಪರೀಕ್ಷಿಸಲಾಗಿದೆ",
        "stat_bilingual": "ಇಂಗ್ಲಿಷ್ ಮತ್ತು ಕನ್ನಡ ಬೆಂಬಲ",
        "stat_instant": "ತಕ್ಷಣದ ರೈತ ಮಾರ್ಗದರ್ಶನ",

        # How to use
        "how": "KrishiAI ಬಳಸುವ ವಿಧಾನ",
        "how_sub": "ನಿಮ್ಮ ಬೆಳೆಯ ಆರೋಗ್ಯವನ್ನು ಕೆಲವೇ ಸೆಕೆಂಡುಗಳಲ್ಲಿ ಪರಿಶೀಲಿಸಲು ಐದು ಸರಳ ಹಂತಗಳು.",
        "step1_title": "ಎಲೆಯ ಫೋಟೋ ತೆಗೆಯಿರಿ",
        "step1": "ಸಸ್ಯದ ಎಲೆಯ ಸ್ಪಷ್ಟ ಫೋಟೋವನ್ನು ಹಗಲು ಬೆಳಕಿನಲ್ಲಿ ತೆಗೆಯಿರಿ.",
        "step2_title": "ಚಿತ್ರ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
        "step2": "ನಿಮ್ಮ ಫೋನ್ ಅಥವಾ ಕಂಪ್ಯೂಟರ್‌ನಿಂದ ಫೋಟೋವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
        "step3_title": "AI ಪರಿಶೀಲನೆ ನಡೆಸಿ",
        "step3": "ರೋಗವನ್ನು ಪತ್ತೆಹಚ್ಚಿ ಬಟನ್ ಕ್ಲಿಕ್ ಮಾಡಿ.",
        "step4_title": "ಫಲಿತಾಂಶ ನೋಡಿ",
        "step4": "AI ಭವಿಷ್ಯವಾಣಿ ಮತ್ತು ವಿಶ್ವಾಸಾರ್ಹತೆಯನ್ನು ನೋಡಿ.",
        "step5_title": "ಸಲಹೆ ಅನುಸರಿಸಿ",
        "step5": "ಶಿಫಾರಸು ಮಾಡಿದ ಚಿಕಿತ್ಸೆ ಮತ್ತು ತಡೆಗಟ್ಟುವಿಕೆ ಮಾಹಿತಿಯನ್ನು ಓದಿ.",

        # Supported crops
        "crops_title": "ಬೆಂಬಲಿತ ಬೆಳೆಗಳು",
        "crops_sub": "14 ಬೆಳೆಗಳ ಆರೋಗ್ಯಕರ ಎಲೆಗಳು ಮತ್ತು ಸಾಮಾನ್ಯ ರೋಗಗಳನ್ನು ಗುರುತಿಸಲು ತರಬೇತಿ ನೀಡಲಾಗಿದೆ:",

        # Disease Detection
        "check_title": "ನಿಮ್ಮ ಸಸ್ಯದ ಆರೋಗ್ಯ ಪರಿಶೀಲಿಸೋಣ",
        "check_desc": "ಸಂಭವನೀಯ ರೋಗಗಳನ್ನು ಗುರುತಿಸಲು ಸಸ್ಯದ ಎಲೆಯ ಸ್ಪಷ್ಟ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
        "upload_title": "ಎಲೆಯ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
        "upload_hint": "ಎಲೆಯ ಫೋಟೋವನ್ನು ಇಲ್ಲಿ ಎಳೆದು ಬಿಡಿ ಅಥವಾ ನಿಮ್ಮ ಸಾಧನದಿಂದ ಆಯ್ಕೆಮಾಡಿ.",
        "upload_formats": "JPG, JPEG ಅಥವಾ PNG ಬೆಂಬಲಿತ • ಗರಿಷ್ಠ ಗಾತ್ರ: 10 MB",
        "upload_label": "JPG, JPEG ಅಥವಾ PNG ಚಿತ್ರವನ್ನು ಆಯ್ಕೆಮಾಡಿ",
        "upload_empty_title": "ಇನ್ನೂ ಯಾವುದೇ ಎಲೆಯ ಚಿತ್ರವನ್ನು ಆಯ್ಕೆ ಮಾಡಿಲ್ಲ",
        "upload_empty_sub": "ಪ್ರಾರಂಭಿಸಲು ಒಂದೇ ಎಲೆಯ ಸ್ಪಷ್ಟವಾದ, ಉತ್ತಮ ಬೆಳಕಿನ ಫೋಟೋವನ್ನು ಆಯ್ಕೆಮಾಡಿ.",
        "detect_btn": "ರೋಗವನ್ನು ಪತ್ತೆಹಚ್ಚಿ",
        "replace": "ಚಿತ್ರ ಬದಲಿಸಿ",
        "remove": "ಚಿತ್ರ ತೆಗೆದುಹಾಕಿ",
        "analyzing": "ನಿಮ್ಮ ಸಸ್ಯದ ಎಲೆಯನ್ನು ವಿಶ್ಲೇಷಿಸಲಾಗುತ್ತಿದೆ...",
        "analysis_done": "ವಿಶ್ಲೇಷಣೆ ಪೂರ್ಣಗೊಂಡಿದೆ!",
        "image_ready": "ವಿಶ್ಲೇಷಣೆಗೆ ಚಿತ್ರ ಸಿದ್ಧವಾಗಿದೆ",
        "instructions": "ಉತ್ತಮ ಫೋಟೋಗೆ ಸಲಹೆಗಳು",
        "tip1": "ಹಗಲು ಬೆಳಕಿನಲ್ಲಿ ತೆಗೆದ ಸ್ಪಷ್ಟವಾದ ಫೋಟೋವನ್ನು ಬಳಸಿ.",
        "tip2": "ಎಲೆಯು ಮಧ್ಯದಲ್ಲಿ ಸಂಪೂರ್ಣವಾಗಿ ಕಾಣುವಂತೆ ಇರಲಿ.",
        "tip3": "ಮಸುಕಾದ, ಅಲುಗಾಡಿದ ಅಥವಾ ಕತ್ತಲೆಯಾದ ಚಿತ್ರಗಳನ್ನು ತಪ್ಪಿಸಿ.",
        "tip4": "ಉತ್ತಮ ಫಲಿತಾಂಶಕ್ಕಾಗಿ ಒಂದು ಬಾರಿ ಒಂದೇ ಎಲೆಯ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
        "next_title": "ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ನಂತರ ಏನಾಗುತ್ತದೆ?",
        "next_desc": "ನಮ್ಮ MobileNetV2 AI ಮಾದರಿಯು ಎಲೆಯ ಬಣ್ಣ, ಚುಕ್ಕೆಗಳು ಮತ್ತು ವಿನ್ಯಾಸವನ್ನು ಕೆಲವೇ ಸೆಕೆಂಡುಗಳಲ್ಲಿ ಪರಿಶೀಲಿಸಿ ಸಂಭವನೀಯ ಸ್ಥಿತಿ ಮತ್ತು ಆರೈಕೆ ಕ್ರಮಗಳನ್ನು ಸೂಚಿಸುತ್ತದೆ.",

        # Results
        "result": "ರೋಗ ಪತ್ತೆ ಫಲಿತಾಂಶ",
        "confidence": "ಭವಿಷ್ಯವಾಣಿ ವಿಶ್ವಾಸ",
        "health_status": "ಆರೋಗ್ಯ ಸ್ಥಿತಿ",
        "disease_category": "ರೋಗದ ವರ್ಗ",
        "healthy": "ನಿಮ್ಮ ಸಸ್ಯ ಆರೋಗ್ಯಕರವಾಗಿದೆ",
        "healthy_short": "ಆರೋಗ್ಯಕರ",
        "disease": "ರೋಗ ಪತ್ತೆಯಾಗಿದೆ",
        "uncertain": "ಅನಿಶ್ಚಿತ / ಕಡಿಮೆ ವಿಶ್ವಾಸ",
        "disease_info": "ರೋಗದ ಮಾಹಿತಿ",
        "symptoms": "ಲಕ್ಷಣಗಳು",
        "causes": "ಸಂಭವನೀಯ ಕಾರಣಗಳು",
        "treatment": "ಶಿಫಾರಸು ಮಾಡಿದ ಚಿಕಿತ್ಸೆ",
        "prevention": "ತಡೆಗಟ್ಟುವಿಕೆ ಸಲಹೆಗಳು",
        "top_predictions": "ಅಗ್ರ 3 AI ಹೊಂದಾಣಿಕೆಗಳು",
        "col_disease": "ಸ್ಥಿತಿ / ರೋಗ",
        "col_probability": "ವಿಶ್ವಾಸ ಪ್ರಮಾಣ",
        "another": "ಮತ್ತೊಂದು ಎಲೆಯನ್ನು ಪರಿಶೀಲಿಸಿ",
        "download": "ಫಲಿತಾಂಶ ಡೌನ್‌ಲೋಡ್",
        "print": "ವರದಿ ಮುದ್ರಿಸಿ",
        "disclaimer": "AI ಭವಿಷ್ಯವಾಣಿಗಳು ಖಚಿತವಾದ ರೋಗನಿರ್ಣಯವಲ್ಲ. ರಾಸಾಯನಿಕ ಚಿಕಿತ್ಸೆ ಬಳಸುವ ಮೊದಲು ಅಥವಾ ಲಕ್ಷಣಗಳು ಗಂಭೀರವಾಗಿದ್ದರೆ ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
        "low_conf": "ಈ ಫಲಿತಾಂಶದ ವಿಶ್ವಾಸ ಕಡಿಮೆಯಿದೆ (60% ಕ್ಕಿಂತ ಕಡಿಮೆ) ಮತ್ತು ಅಸ್ಥಿರವಾಗಿರಬಹುದು. ಎಲೆಯ ಹೆಚ್ಚು ಸ್ಪಷ್ಟವಾದ ಫೋಟೋವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ಅಥವಾ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
        "no_specific": "ಈ ಯೋಜನೆಯಲ್ಲಿ ಈ ವರ್ಗಕ್ಕೆ ವಿಶ್ವಸನೀಯ ಚಿಕಿತ್ಸಾ ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",

        # Categories
        "cat_healthy": "ಆರೋಗ್ಯಕರ ಸಸ್ಯ",
        "cat_fungal": "ಶಿಲೀಂಧ್ರ ರೋಗ (Fungal)",
        "cat_bacterial": "ಬ್ಯಾಕ್ಟೀರಿಯಾ ರೋಗ (Bacterial)",
        "cat_viral": "ವೈರಸ್ ರೋಗ (Viral)",
        "cat_pest": "ಕೀಟ / ಜೇಡ ಹುಳು ಹಾನಿ",
        "cat_general": "ಸಸ್ಯ ಸ್ಥಿತಿ",

        # Errors / Warnings
        "model_missing": "ತರಬೇತಿ ಪಡೆದ ಮಾದರಿ ಫೈಲ್ ಕಂಡುಬಂದಿಲ್ಲ. ಅಪ್ಲಿಕೇಶನ್ ಸಿದ್ಧವಾಗಿದೆ, ಆದರೆ ಭವಿಷ್ಯವಾಣಿಗೆ ತರಬೇತಿ ಪಡೆದ MobileNetV2 ಮಾದರಿ ಅಗತ್ಯವಿದೆ.",
        "invalid": "ಈ ಫೈಲ್ ಅನ್ನು ಮಾನ್ಯವಾದ ಚಿತ್ರವಾಗಿ ಓದಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು JPG, JPEG ಅಥವಾ PNG ಫೈಲ್ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
        "file_too_large": "ಈ ಫೈಲ್ 10 MB ಮಿತಿಯನ್ನು ಮೀರಿದೆ. ದಯವಿಟ್ಟು ಸಣ್ಣ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",

        # Performance Page
        "performance_title": "ಮಾದರಿ ಕಾರ್ಯಕ್ಷಮತೆ",
        "performance_intro": "ನಮ್ಮ AI ವ್ಯವಸ್ಥೆಯು ಸಸ್ಯದ ಎಲೆಗಳ ಚಿತ್ರಗಳನ್ನು ವಿಶ್ಲೇಷಿಸಲು ಮತ್ತು ಸಂಭವನೀಯ ರೋಗಗಳನ್ನು ಗುರುತಿಸಲು MobileNetV2 ಮತ್ತು ಟ್ರಾನ್ಸ್‌ಫರ್ ಲರ್ನಿಂಗ್ ಅನ್ನು ಬಳಸುತ್ತದೆ.",
        "accuracy": "ನಿಖರತೆ",
        "precision": "ಮ್ಯಾಕ್ರೋ ಪ್ರಿಸಿಷನ್",
        "recall": "ಮ್ಯಾಕ್ರೋ ರಿಕಾಲ್",
        "f1": "ಮ್ಯಾಕ್ರೋ F1 ಸ್ಕೋರ್",
        "classes": "ರೋಗ ವರ್ಗಗಳು",
        "internal": "ಆಂತರಿಕ ಪರೀಕ್ಷಾ ಸೆಟ್ (PlantVillage)",
        "internal_desc": "ಎಲ್ಲಾ {c} ವರ್ಗಗಳಲ್ಲಿ {n} PlantVillage ಪ್ರಯೋಗಾಲಯ ಚಿತ್ರಗಳ ಮೇಲೆ ಮೌಲ್ಯಮಾಪನ (ಮಾದರಿ v2; v3 ಕ್ಷೇತ್ರ ಮಾದರಿ PlantVillage ಮಾದರಿಯಲ್ಲಿ ಸುಮಾರು 94% ಉಳಿಸಿಕೊಂಡಿದೆ).",
        "external": "ಬಾಹ್ಯ ಕ್ಷೇತ್ರ ಪರೀಕ್ಷೆ (PlantDoc)",
        "external_desc": "ಸಕ್ರಿಯ ಮಾದರಿ v3 ಅನ್ನು {n} ನೈಜ ಕ್ಷೇತ್ರ ಫೋಟೋಗಳ ಮೇಲೆ ಮೌಲ್ಯಮಾಪನ ಮಾಡಲಾಗಿದೆ (PlantDoc ಪರೀಕ್ಷಾ ವಿಭಾಗ, 27 ವರ್ಗಗಳು).",
        "benchmark_chart_title": "ಆಂತರಿಕ ಪ್ರಯೋಗಾಲಯ ಮತ್ತು ಬಾಹ್ಯ ಕ್ಷೇತ್ರ ಮೌಲ್ಯಮಾಪನ",
        "confusion_title": "ಕನ್ಫ್ಯೂಷನ್ ಮ್ಯಾಟ್ರಿಕ್ಸ್ (ಆಂತರಿಕ ಪರೀಕ್ಷೆ)",
        "curves_title": "ತರಬೇತಿ ಮತ್ತು ಮೌಲ್ಯೀಕರಣ ವಕ್ರರೇಖೆಗಳು",
        "training_info_title": "ತರಬೇತಿ ಮತ್ತು ಕ್ಷೇತ್ರ ಹೊಂದಾಣಿಕೆ ಸಾರಾಂಶ",
        "training_info_body": "ಮೂಲ ವಿನ್ಯಾಸ: ImageNet ಪೂರ್ವ-ತರಬೇತಿ ಪಡೆದ MobileNetV2 (224 × 224 RGB) ಅನ್ನು PlantVillage ನ 38 ವರ್ಗಗಳ ಮೇಲೆ ತರಬೇತಿ ನೀಡಲಾಗಿದೆ. ನಂತರ ದ್ರಾಕ್ಷಿ ಕ್ಷೇತ್ರ ಹೊಂದಾಣಿಕೆ (v2). ಮಾದರಿ v3 ನಲ್ಲಿ MobileNetV2 ನ ಮೇಲಿನ ಬ್ಲಾಕ್‌ಗಳು (14–16, Conv_1) ಮತ್ತು ವರ್ಗೀಕರಣ ಪದರವನ್ನು 1,922 PlantDoc ಕ್ಷೇತ್ರ ಫೋಟೋಗಳು (ಪರೀಕ್ಷಾ ಫೋಟೋಗಳ ನಕಲುಗಳನ್ನು ತೆಗೆದು) ಮತ್ತು 3,040 PlantVillage ರೀಪ್ಲೇ ಚಿತ್ರಗಳೊಂದಿಗೆ ಮರು-ತರಬೇತಿ ನೀಡಲಾಗಿದೆ.",
        "per_class_title": "ಪ್ರತಿ ವರ್ಗದ ಪರೀಕ್ಷಾ ಕಾರ್ಯಕ್ಷಮತೆ",
        "per_class_search": "ಬೆಳೆ ಅಥವಾ ರೋಗದ ಹೆಸರಿನಿಂದ ಹುಡುಕಿ",

        # About Page
        "about_title": "ಪ್ರತಿಯೊಬ್ಬರಿಗೂ ಸ್ಮಾರ್ಟ್ ಕೃಷಿಯನ್ನು ಸುಲಭಗೊಳಿಸುವುದು",
        "about_sub": "ಕರ್ನಾಟಕ ಮತ್ತು ಭಾರತದಾದ್ಯಂತ ರೈತರಿಗೆ ವೇಗದ, ಸುಲಭವಾಗಿ ಅರ್ಥವಾಗುವ ಬೆಳೆ ಆರೋಗ್ಯ ಮಾಹಿತಿಯನ್ನು ತಲುಪಿಸುವುದು.",
        "about_what_title": "KrishiAI ಏನು ಮಾಡುತ್ತದೆ",
        "about_what_body": "KrishiAI ಒಂದು AI ಆಧಾರಿತ ಸಸ್ಯ ಆರೋಗ್ಯ ವೇದಿಕೆಯಾಗಿದ್ದು, ರೈತರು ಮತ್ತು ತೋಟಗಾರರು ಎಲೆಯ ಫೋಟೋವನ್ನು ಪರಿಶೀಲಿಸಿ ಕೆಲವೇ ಸೆಕೆಂಡುಗಳಲ್ಲಿ ಸಂಭವನೀಯ ರೋಗಗಳನ್ನು ಗುರುತಿಸಲು ಸಹಾಯ ಮಾಡುತ್ತದೆ. ಇಂಗ್ಲಿಷ್ ಮತ್ತು ಕನ್ನಡ ಎರಡರಲ್ಲೂ ಸರಳ ಆರೈಕೆ ಮತ್ತು ತಡೆಗಟ್ಟುವಿಕೆ ಸಲಹೆಗಳನ್ನು ನೀಡುತ್ತದೆ.",
        "about_how_title": "AI ಸಸ್ಯ ರೋಗಗಳನ್ನು ಹೇಗೆ ಪತ್ತೆಹಚ್ಚುತ್ತದೆ",
        "about_how_body": "ನೀವು ಎಲೆಯ ಫೋಟೋವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿದಾಗ, ವ್ಯವಸ್ಥೆಯು ಅದನ್ನು 224 × 224 ಪಿಕ್ಸೆಲ್‌ಗಳಿಗೆ ಮರುಗಾತ್ರಗೊಳಿಸಿ ತರಬೇತಿ ಪಡೆದ MobileNetV2 ನರಮಂಡಲದ ಮೂಲಕ ವಿಶ್ಲೇಷಿಸುತ್ತದೆ. ಟ್ರಾನ್ಸ್‌ಫರ್ ಲರ್ನಿಂಗ್ ಬಳಸಿ, ಸಾವಿರಾರು ಚಿತ್ರಗಳಿಂದ ಕಲಿತ ಚುಕ್ಕೆಗಳು, ತುಕ್ಕು ಅಥವಾ ಬೂದಿ ಲಕ್ಷಣಗಳನ್ನು ಮಾದರಿಯು ಗುರುತಿಸುತ್ತದೆ.",
        "about_benefits_title": "ಆರಂಭಿಕ ಪತ್ತೆಯ ಪ್ರಯೋಜನಗಳು",
        "about_benefits_list": [
            "ರೋಗವು ಪಕ್ಕದ ಸಸ್ಯಗಳಿಗೆ ಹರಡುವ ಮೊದಲೇ ಬೆಳೆಯ ಒತ್ತಡವನ್ನು ಗುರುತಿಸಿ.",
            "ಸಂಭವನೀಯ ಕಾರಣಗಳನ್ನು ಮೊದಲು ತಿಳಿದು ಅನಾವಶ್ಯಕ ಕೀಟನಾಶಕ ವೆಚ್ಚವನ್ನು ಕಡಿಮೆ ಮಾಡಿ.",
            "ಯಾವುದೇ ಫೋನ್ ಅಥವಾ ಕಂಪ್ಯೂಟರ್‌ನಲ್ಲಿ ಇಂಗ್ಲಿಷ್ ಮತ್ತು ಕನ್ನಡದಲ್ಲಿ ಸ್ಪಷ್ಟ ಮಾರ್ಗದರ್ಶನ ಪಡೆಯಿರಿ.",
        ],
        "about_tech_title": "ಬಳಸಿದ ತಂತ್ರಜ್ಞಾನ",
        "about_tech_body": "Python, Streamlit, TensorFlow/Keras, MobileNetV2 ಮತ್ತು Transfer Learning ಬಳಸಿ ನಿರ್ಮಿಸಲಾಗಿದೆ.",
    },
}

CROPS_LIST = {
    "en": [
        "Apple", "Blueberry", "Cherry", "Corn (Maize)", "Grape", "Orange",
        "Peach", "Bell Pepper", "Potato", "Raspberry", "Soybean", "Squash",
        "Strawberry", "Tomato",
    ],
    "kn": [
        "ಸೇಬು", "ಬ್ಲೂಬೆರಿ", "ಚೆರ್ರಿ", "ಜೋಳ", "ದ್ರಾಕ್ಷಿ", "ಕಿತ್ತಳೆ",
        "ಪೀಚ್", "ದೊಡ್ಡ ಮೆಣಸಿನಕಾಯಿ", "ಆಲೂಗಡ್ಡೆ", "ರಾಸ್‌ಬೆರಿ", "ಸೋಯಾಬೀನ್", "ಕುಂಬಳಕಾಯಿ",
        "ಸ್ಟ್ರಾಬೆರಿ", "ಟೊಮೇಟೊ",
    ],
}


def disease_label(name: str, lang: str = "en") -> str:
    """Format a raw PlantVillage class name into a human-friendly EN or KN label."""
    if lang == "kn":
        replacements = {
            "___healthy": "___ಆರೋಗ್ಯಕರ",
            "Cedar_apple_rust": "ಸೀಡರ್ ಸೇಬು ತುಕ್ಕು ರೋಗ",
            "Apple_scab": "ಸೇಬು ಚುಕ್ಕೆ ರೋಗ",
            "Powdery_mildew": "ಪುಡಿ ಬೂದಿ ರೋಗ (Powdery Mildew)",
            "Early_blight": "ಆರಂಭಿಕ ಬ್ಲೈಟ್ (Early Blight)",
            "Late_blight": "ತಡವಾದ ಬ್ಲೈಟ್ (Late Blight)",
            "Bacterial_spot": "ಬ್ಯಾಕ್ಟೀರಿಯಾ ಚುಕ್ಕೆ ರೋಗ",
            "Leaf_scorch": "ಎಲೆ ಸುಟ್ಟುಹೋಗುವಿಕೆ",
            "Black_rot": "ಕಪ್ಪು ಕೊಳೆತ ರೋಗ",
            "Cercospora_leaf_spot Gray_leaf_spot": "ಬೂದು ಎಲೆ ಚುಕ್ಕೆ ರೋಗ",
            "Cercospora_leaf_spot": "ಸೆರ್ಕೊಸ್ಪೊರಾ ಎಲೆ ಚುಕ್ಕೆ",
            "Common_rust_": "ಸಾಮಾನ್ಯ ತುಕ್ಕು ರೋಗ",
            "Common_rust": "ಸಾಮಾನ್ಯ ತುಕ್ಕು ರೋಗ",
            "Northern_Leaf_Blight": "ಉತ್ತರ ಎಲೆ ಬ್ಲೈಟ್",
            "Leaf_blight_(Isariopsis_Leaf_Spot)": "ಎಲೆ ಬ್ಲೈಟ್ (Isariopsis ಚುಕ್ಕೆ)",
            "Leaf_blight": "ಎಲೆ ಬ್ಲೈಟ್",
            "Esca_(Black_Measles)": "ಎಸ್ಕಾ (ಕಪ್ಪು ಮೀಸಲ್ಸ್)",
            "Haunglongbing_(Citrus_greening)": "ಸಿಟ್ರಸ್ ಗ್ರೀನಿಂಗ್ (ಹಳದಿ ರೋಗ)",
            "Leaf_Mold": "ಎಲೆ ಬೂದಿ ರೋಗ",
            "Septoria_leaf_spot": "ಸೆಪ್ಟೋರಿಯಾ ಎಲೆ ಚುಕ್ಕೆ",
            "Spider_mites Two-spotted_spider_mite": "ಜೇಡ ಹುಳುಗಳ ಹಾನಿ",
            "Target_Spot": "ಟಾರ್ಗೆಟ್ ಚುಕ್ಕೆ ರೋಗ",
            "Tomato_Yellow_Leaf_Curl_Virus": "ಟೊಮೇಟೊ ಹಳದಿ ಎಲೆ ಸುರುಳಿ ವೈರಸ್",
            "Tomato_mosaic_virus": "ಟೊಮೇಟೊ ಮೊಸಾಯಿಕ್ ವೈರಸ್",
            "Cherry_(including_sour)": "ಚೆರ್ರಿ",
            "Corn_(maize)": "ಜೋಳ",
            "Pepper,_bell": "ದೊಡ್ಡ ಮೆಣಸಿನಕಾಯಿ",
            "Apple": "ಸೇಬು",
            "Blueberry": "ಬ್ಲೂಬೆರಿ",
            "Grape": "ದ್ರಾಕ್ಷಿ",
            "Orange": "ಕಿತ್ತಳೆ",
            "Peach": "ಪೀಚ್",
            "Potato": "ಆಲೂಗಡ್ಡೆ",
            "Raspberry": "ರಾಸ್‌ಬೆರಿ",
            "Soybean": "ಸೋಯಾಬೀನ್",
            "Squash": "ಕುಂಬಳಕಾಯಿ",
            "Strawberry": "ಸ್ಟ್ರಾಬೆರಿ",
            "Tomato": "ಟೊಮೇಟೊ",
        }
        result = name
        for source, target in replacements.items():
            result = result.replace(source, target)
        return result.replace("___", " — ").replace("__", " ").replace("_", " ").strip()

    cleaned = name.replace("___", " — ").replace("__", " ").replace("_", " ")
    return " ".join(cleaned.split())


# Structured guidance keyed by substring match on the raw class name.
# Each entry provides: category_key, symptoms, causes, treatment, prevention in both EN and KN.
_GUIDANCE_DB = {
    "powdery_mildew": {
        "cat": "cat_fungal",
        "en": (
            "White or gray powdery patches appear on the upper leaf surface, stems, or buds.",
            "Caused by fungal spores that thrive in warm days, cool nights, and crowded foliage.",
            "Improve airflow around plants, prune heavily coated leaves, and consult a local agri-officer for an approved sulfur or bio-fungicide.",
            "Space plants properly, water at the soil base instead of overhead, and remove plant debris after harvest.",
        ),
        "kn": (
            "ಎಲೆಯ ಮೇಲ್ಭಾಗ, ಕಾಂಡ ಅಥವಾ ಮೊಗ್ಗುಗಳ ಮೇಲೆ ಬಿಳಿ ಅಥವಾ ಬೂದು ಬಣ್ಣದ ಪುಡಿಯಂತಹ ಪದರ ಕಾಣಿಸುತ್ತದೆ.",
            "ಬೆಚ್ಚಗಿನ ಹಗಲು, ತಂಪಾದ ರಾತ್ರಿ ಮತ್ತು ದಟ್ಟವಾದ ಎಲೆಗಳ ನಡುವೆ ಬೆಳೆಯುವ ಶಿಲೀಂಧ್ರದಿಂದ ಬರುತ್ತದೆ.",
            "ಸಸ್ಯಗಳ ಸುತ್ತ ಗಾಳಿಯಾಡುವಂತೆ ಮಾಡಿ, ಹೆಚ್ಚು ಬಾಧಿತ ಎಲೆಗಳನ್ನು ಕತ್ತರಿಸಿ, ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿಯ ಸಲಹೆಯಂತೆ ಶಿಲೀಂಧ್ರನಾಶಕ ಬಳಸಿ.",
            "ಸಸ್ಯಗಳ ನಡುವೆ ಸರಿಯಾದ ಅಂತರ ಇಡಿ, ಎಲೆಗಳ ಮೇಲೆ ನೀರು ಹಾಕದೆ ಬೇರಿಗೆ ನೀರು ಕೊಡಿ.",
        ),
    },
    "early_blight": {
        "cat": "cat_fungal",
        "en": (
            "Dark brown spots with concentric target-like rings on older lower leaves, often with a yellow halo.",
            "Fungal pathogen (Alternaria) surviving in soil debris and spreading via rain splash or wind.",
            "Remove severely affected lower leaves, keep foliage dry, and ask a local crop specialist about an approved protective fungicide.",
            "Rotate crops each season, mulch soil to stop splash, and avoid overhead irrigation.",
        ),
        "kn": (
            "ಹಳೆಯ ಕೆಳಗಿನ ಎಲೆಗಳ ಮೇಲೆ ವೃತ್ತಾಕಾರದ ಉಂಗುರಗಳಂತಹ ಕಡು ಕಂದು ಚುಕ್ಕೆಗಳು ಮತ್ತು ಸುತ್ತಲೂ ಹಳದಿ ಬಣ್ಣ ಕಾಣಿಸುತ್ತದೆ.",
            "ಮಣ್ಣಿನ ಅವಶೇಷಗಳಲ್ಲಿ ಉಳಿಯುವ ಶಿಲೀಂಧ್ರ (Alternaria) ಮಳೆ ಹನಿ ಮತ್ತು ಗಾಳಿಯಿಂದ ಹರಡುತ್ತದೆ.",
            "ಹೆಚ್ಚು ಬಾಧಿತ ಕೆಳಗಿನ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ, ಎಲೆಗಳನ್ನು ಒಣಗಿಸಿ ಮತ್ತು ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆಯಂತೆ ಶಿಲೀಂಧ್ರನಾಶಕ ಬಳಸಿ.",
            "ಪ್ರತಿ ಋತುವಿನಲ್ಲಿ ಬೆಳೆ ಬದಲಾವಣೆ ಮಾಡಿ, ಮಣ್ಣಿಗೆ ಹೊದಿಕೆ (mulch) ಹಾಕಿ ಮತ್ತು ಮೇಲಿನಿಂದ ನೀರು ಸಿಂಪಡಿಸುವುದನ್ನು ತಪ್ಪಿಸಿ.",
        ),
    },
    "late_blight": {
        "cat": "cat_fungal",
        "en": (
            "Water-soaked dark green or brown blotches on leaves and stems, sometimes with white mold underneath in damp weather.",
            "Oomycete pathogen (Phytophthora) that spreads rapidly in cool, wet, and humid conditions.",
            "Promptly remove and destroy infected leaves away from the field and consult an agricultural extension officer immediately.",
            "Use disease-free seed/tubers, ensure good drainage and air circulation, and avoid evening overhead watering.",
        ),
        "kn": (
            "ಎಲೆಗಳು ಮತ್ತು ಕಾಂಡಗಳ ಮೇಲೆ ನೀರಿನಲ್ಲಿ ನೆನೆದಂತಹ ಕಪ್ಪು-ಕಂದು ಕಲೆಗಳು, ತೇವಾಂಶದಲ್ಲಿ ಎಲೆಯ ಕೆಳಗೆ ಬಿಳಿ ಬೂದಿ ಕಾಣಿಸುತ್ತದೆ.",
            "ತಂಪಾದ ಮತ್ತು ತೇವಾಂಶವುಳ್ಳ ಹವಾಮಾನದಲ್ಲಿ ವೇಗವಾಗಿ ಹರಡುವ ರೋಗಕಾರಕ (Phytophthora).",
            "ಸೋಂಕಿತ ಎಲೆಗಳನ್ನು ತಕ್ಷಣವೇ ಹೊಲದಿಂದ ದೂರ ತೆಗೆದು ನಾಶಪಡಿಸಿ ಮತ್ತು ತಕ್ಷಣ ಕೃಷಿ ವಿಸ್ತರಣಾ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            "ರೋಗಮುಕ್ತ ಬೀಜಗಳನ್ನು ಬಳಸಿ, ಉತ್ತಮ ನೀರು ಬಸಿದುಹೋಗುವ ವ್ಯವಸ್ಥೆ ಮಾಡಿ ಮತ್ತು ಸಂಜೆ ನೀರು ಹಾಯಿಸುವುದನ್ನು ತಪ್ಪಿಸಿ.",
        ),
    },
    "bacterial_spot": {
        "cat": "cat_bacterial",
        "en": (
            "Small, dark, water-soaked spots on leaves that may turn brown/black with yellow borders or tear out.",
            "Bacteria spread by splashing rain, overhead irrigation, contaminated tools, or infected seeds.",
            "Avoid working among wet plants, remove severely infected leaves, and use copper-based sprays only if locally advised.",
            "Use certified clean seeds, sanitize pruning tools, and water at the base of plants.",
        ),
        "kn": (
            "ಎಲೆಗಳ ಮೇಲೆ ಸಣ್ಣ, ಕಪ್ಪು, ನೀರಿನಂತಹ ಚುಕ್ಕೆಗಳು ಕಾಣಿಸಿಕೊಂಡು ಹಳದಿ ಅಂಚಿನೊಂದಿಗೆ ಕಂದು/ಕಪ್ಪು ಬಣ್ಣಕ್ಕೆ ತಿರುಗುತ್ತವೆ.",
            "ಮಳೆ ಹನಿ, ಮೇಲಿನಿಂದ ನೀರು ಹಾಯಿಸುವಿಕೆ, ಕಲುಷಿತ ಉಪಕರಣಗಳು ಅಥವಾ ಬೀಜಗಳಿಂದ ಹರಡುವ ಬ್ಯಾಕ್ಟೀರಿಯಾ.",
            "ಒದ್ದೆಯಾದ ಸಸ್ಯಗಳ ನಡುವೆ ಕೆಲಸ ಮಾಡಬೇಡಿ, ಬಾಧಿತ ಎಲೆಗಳನ್ನು ತೆಗೆಯಿರಿ ಮತ್ತು ತಜ್ಞರ ಸಲಹೆಯಂತೆ ಮಾತ್ರ ತಾಮ್ರ ಆಧಾರಿತ ಸಿಂಪಡಣೆ ಬಳಸಿ.",
            "ಪ್ರಮಾಣೀಕೃತ ಶುದ್ಧ ಬೀಜಗಳನ್ನು ಬಳಸಿ, ಕತ್ತರಿಸುವ ಉಪಕರಣಗಳನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ ಮತ್ತು ಬೇರಿಗೆ ನೀರು ಹಾಕಿ.",
        ),
    },
    "black_rot": {
        "cat": "cat_fungal",
        "en": (
            "Reddish-brown circular spots on leaves with dark borders, or V-shaped yellowing along leaf edges.",
            "Fungal infection overwintering in mummified fruit, dead canes, and fallen leaves.",
            "Prune and dispose of infected leaves and fruit away from the crop; use a locally approved fungicide per label.",
            "Clear fallen leaves and mummified fruit after harvest and prune for open airflow.",
        ),
        "kn": (
            "ಎಲೆಗಳ ಮೇಲೆ ಕಡು ಅಂಚಿನ ಕೆಂಪು-ಕಂದು ವೃತ್ತಾಕಾರದ ಚುಕ್ಕೆಗಳು ಅಥವಾ ಎಲೆಯ ಅಂಚಿನಲ್ಲಿ ಹಳದಿ ಬಣ್ಣ ಕಾಣಿಸುತ್ತದೆ.",
            "ಒಣಗಿದ ಹಣ್ಣುಗಳು, ಸತ್ತ ಬಳ್ಳಿಗಳು ಮತ್ತು ಬಿದ್ದ ಎಲೆಗಳಲ್ಲಿ ಉಳಿಯುವ ಶಿಲೀಂಧ್ರ ಸೋಂಕು.",
            "ಸೋಂಕಿತ ಎಲೆಗಳು ಮತ್ತು ಹಣ್ಣುಗಳನ್ನು ಕತ್ತರಿಸಿ ಬೆಳೆಯಿಂದ ದೂರ ಎಸೆಯಿರಿ; ಸ್ಥಳೀಯವಾಗಿ ಅನುಮೋದಿತ ಶಿಲೀಂಧ್ರನಾಶಕ ಬಳಸಿ.",
            "ಕೊಯ್ಲಿನ ನಂತರ ಬಿದ್ದ ಎಲೆಗಳನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ ಮತ್ತು ಗಾಳಿಯಾಡುವಂತೆ ಕತ್ತರಿಸಿ.",
        ),
    },
    "apple_scab": {
        "cat": "cat_fungal",
        "en": (
            "Olive-green to dark velvety spots on leaves and fruit, causing curling or premature leaf drop.",
            "Fungal spores overwintering in fallen apple leaves and spreading during spring rains.",
            "Rake and remove fallen leaves and consult an orchard specialist on timely protective sprays.",
            "Prune trees to open the canopy and clear leaf litter every autumn.",
        ),
        "kn": (
            "ಎಲೆಗಳು ಮತ್ತು ಹಣ್ಣುಗಳ ಮೇಲೆ ಆಲಿವ್-ಹಸಿರು ಅಥವಾ ಕಪ್ಪು ಮಖಮಲ್ ಚುಕ್ಕೆಗಳು ಕಾಣಿಸಿ ಎಲೆಗಳು ಉದುರಬಹುದು.",
            "ಬಿದ್ದ ಸೇಬಿನ ಎಲೆಗಳಲ್ಲಿ ಉಳಿದು ಮಳೆಯ ಸಮಯದಲ್ಲಿ ಹರಡುವ ಶಿಲೀಂಧ್ರ ಬೀಜಕಗಳು.",
            "ಬಿದ್ದ ಎಲೆಗಳನ್ನು ಸಂಗ್ರಹಿಸಿ ತೆಗೆದುಹಾಕಿ ಮತ್ತು ತೋಟಗಾರಿಕೆ ತಜ್ಞರ ಸಲಹೆಯಂತೆ ರಕ್ಷಣಾತ್ಮಕ ಸಿಂಪಡಣೆ ಮಾಡಿ.",
            "ಮರಗಳ ಒಳಗೆ ಗಾಳಿ ಬೆಳಕು ಬರುವಂತೆ ಕತ್ತರಿಸಿ ಮತ್ತು ಪ್ರತಿ ಋತುವಿನಲ್ಲಿ ಬಿದ್ದ ಎಲೆಗಳನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ.",
        ),
    },
    "rust": {
        "cat": "cat_fungal",
        "en": (
            "Raised orange, yellow, or rust-brown pustules on leaf surfaces.",
            "Wind-borne fungal spores favored by mild temperatures and moist leaf surfaces.",
            "Remove heavily rusted leaves where practical and seek local agronomy advice if spreading rapidly.",
            "Plant resistant varieties when available and avoid crowding plants.",
        ),
        "kn": (
            "ಎಲೆಗಳ ಮೇಲೆ ಕಿತ್ತಳೆ, ಹಳದಿ ಅಥವಾ ತುಕ್ಕು-ಕಂದು ಬಣ್ಣದ ಉಬ್ಬಿದ ಚುಕ್ಕೆಗಳು ಕಾಣಿಸುತ್ತವೆ.",
            "ಗಾಳಿಯ ಮೂಲಕ ಹರಡುವ ಶಿಲೀಂಧ್ರ ಬೀಜಕಗಳು ತೇವಾಂಶವುಳ್ಳ ಎಲೆಗಳ ಮೇಲೆ ಬೆಳೆಯುತ್ತವೆ.",
            "ಸಾಧ್ಯವಾದಷ್ಟು ಹೆಚ್ಚು ಬಾಧಿತ ಎಲೆಗಳನ್ನು ತೆಗೆಯಿರಿ ಮತ್ತು ವೇಗವಾಗಿ ಹರಡುತ್ತಿದ್ದರೆ ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
            "ರೋಗ ನಿರೋಧಕ ತಳಿಗಳನ್ನು ಬೆಳೆಯಿರಿ ಮತ್ತು ಸಸ್ಯಗಳನ್ನು ಒತ್ತಾಗಿ ನೆಡಬೇಡಿ.",
        ),
    },
    "leaf_scorch": {
        "cat": "cat_fungal",
        "en": (
            "Irregular purplish-red blotches on leaves that merge, turning edges dry and scorched.",
            "Fungal infection combined with moisture stress or poor airflow in dense beds.",
            "Remove severely scorched leaves, water evenly at soil level, and consult a local specialist if widespread.",
            "Maintain good spacing, mulch beds, and replace old infected foliage after harvest.",
        ),
        "kn": (
            "ಎಲೆಗಳ ಮೇಲೆ ನೇರಳೆ-ಕೆಂಪು ಕಲೆಗಳು ಕಾಣಿಸಿ ಅಂಚುಗಳು ಒಣಗಿ ಸುಟ್ಟಂತೆ ಕಾಣುತ್ತವೆ.",
            "ಶಿಲೀಂಧ್ರ ಸೋಂಕು, ನೀರಿನ ಕೊರತೆ ಅಥವಾ ದಟ್ಟವಾದ ಸಸ್ಯಗಳಲ್ಲಿ ಗಾಳಿಯ ಕೊರತೆಯಿಂದ ಉಂಟಾಗುತ್ತದೆ.",
            "ಹೆಚ್ಚು ಸುಟ್ಟ ಎಲೆಗಳನ್ನು ತೆಗೆದುಹಾಕಿ, ಬೇರಿಗೆ ಸಮನಾಗಿ ನೀರು ಕೊಡಿ ಮತ್ತು ಹರಡಿದರೆ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            "ಸರಿಯಾದ ಅಂತರ ಕಾಪಾಡಿ, ಹೊದಿಕೆ ಬಳಸಿ ಮತ್ತು ಕೊಯ್ಲಿನ ನಂತರ ಹಳೆಯ ಎಲೆಗಳನ್ನು ತೆಗೆಯಿರಿ.",
        ),
    },
    "citrus_greening": {
        "cat": "cat_bacterial",
        "en": (
            "Asymmetrical blotchy yellowing on leaves, stunted shoots, and small, bitter, lopsided fruit.",
            "Bacterial disease (Huanglongbing) transmitted by citrus psyllid insects.",
            "No guaranteed home cure exists. Contact your local agriculture or horticulture department for confirmation and psyllid control.",
            "Use certified disease-free nursery saplings and monitor regularly for citrus psyllid pests.",
        ),
        "kn": (
            "ಎಲೆಗಳ ಮೇಲೆ ಅಸಮ ಹಳದಿ ಕಲೆಗಳು, ಕುಂಠಿತ ಬೆಳವಣಿಗೆ ಮತ್ತು ಸಣ್ಣ, ಕಹಿ ಹಣ್ಣುಗಳು ಕಾಣಿಸುತ್ತವೆ.",
            "ಸಿಟ್ರಸ್ ಸೈಲಿಡ್ ಕೀಟಗಳಿಂದ ಹರಡುವ ಬ್ಯಾಕ್ಟೀರಿಯಾ ರೋಗ (ಹುವಾಂಗ್‌ಲಾಂಗ್‌ಬಿಂಗ್).",
            "ಇದಕ್ಕೆ ಮನೆಯಲ್ಲಿ ಖಚಿತ ಚಿಕಿತ್ಸೆ ಇಲ್ಲ. ದೃಢೀಕರಣ ಮತ್ತು ಕೀಟ ನಿಯಂತ್ರಣಕ್ಕಾಗಿ ತಕ್ಷಣ ಕೃಷಿ ಅಥವಾ ತೋಟಗಾರಿಕೆ ಇಲಾಖೆಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            "ಪ್ರಮಾಣೀಕೃತ ರೋಗಮುಕ್ತ ಸಸಿಗಳನ್ನು ಮಾತ್ರ ನೆಡಿ ಮತ್ತು ಸೈಲಿಡ್ ಕೀಟಗಳ ಬಗ್ಗೆ ನಿಗಾ ಇಡಿ.",
        ),
    },
    "northern_leaf_blight": {
        "cat": "cat_fungal",
        "en": (
            "Long, cigar-shaped gray-green to tan lesions running parallel to leaf veins.",
            "Fungal pathogen surviving in corn residue and spreading in humid weather.",
            "Consult a local agronomy advisor if lesions appear on upper leaves before tasseling.",
            "Rotate corn with non-host crops, manage residue, and choose resistant hybrids.",
        ),
        "kn": (
            "ಎಲೆಯ ನರಗಳಿಗೆ ಸಮಾನಾಂತರವಾಗಿ ಉದ್ದನೆಯ ಸಿಗಾರ್ ಆಕಾರದ ಬೂದು-ಹಸಿರು ಅಥವಾ ಕಂದು ಕಲೆಗಳು ಕಾಣಿಸುತ್ತವೆ.",
            "ಜೋಳದ ಅವಶೇಷಗಳಲ್ಲಿ ಉಳಿದು ತೇವಾಂಶದ ಹವಾಮಾನದಲ್ಲಿ ಹರಡುವ ಶಿಲೀಂಧ್ರ.",
            "ಹೂವು ಬಿಡುವ ಮುನ್ನವೇ ಮೇಲಿನ ಎಲೆಗಳಲ್ಲಿ ಕಾಣಿಸಿದರೆ ಸ್ಥಳೀಯ ಕೃಷಿ ಸಲಹೆಗಾರರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            "ಬೆಳೆ ಬದಲಾವಣೆ ಮಾಡಿ, ಹೊಲದ ಅವಶೇಷಗಳನ್ನು ನಿರ್ವಹಿಸಿ ಮತ್ತು ರೋಗ ನಿರೋಧಕ ತಳಿಗಳನ್ನು ಆಯ್ಕೆಮಾಡಿ.",
        ),
    },
    "cercospora": {
        "cat": "cat_fungal",
        "en": (
            "Rectangular gray-to-tan lesions bounded by leaf veins (Gray Leaf Spot).",
            "Fungal spores thriving in warm, humid, cloudy weather and crop residue.",
            "Monitor lower leaves and consult a local extension officer for threshold-based management.",
            "Practice crop rotation and select tolerant hybrids.",
        ),
        "kn": (
            "ಎಲೆಯ ನರಗಳ ನಡುವೆ ಆಯತಾಕಾರದ ಬೂದು-ಕಂದು ಬಣ್ಣದ ಚುಕ್ಕೆಗಳು ಕಾಣಿಸುತ್ತವೆ.",
            "ಬೆಚ್ಚಗಿನ, ತೇವಾಂಶವುಳ್ಳ ಮೋಡ ಕವಿದ ವಾತಾವರಣದಲ್ಲಿ ಬೆಳೆಯುವ ಶಿಲೀಂಧ್ರ.",
            "ಕೆಳಗಿನ ಎಲೆಗಳನ್ನು ಗಮನಿಸಿ ಮತ್ತು ನಿರ್ವಹಣೆಗಾಗಿ ಸ್ಥಳೀಯ ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            "ಬೆಳೆ ಬದಲಾವಣೆ ಮಾಡಿ ಮತ್ತು ರೋಗ ಸಹಿಷ್ಣು ತಳಿಗಳನ್ನು ಬೆಳೆಯಿರಿ.",
        ),
    },
    "esca": {
        "cat": "cat_fungal",
        "en": (
            "Tiger-stripe yellowing or reddish bands between leaf veins; sudden wilting in hot weather.",
            "Complex of wood-rotting fungi entering through pruning wounds in grapevines.",
            "Remove dead wood, protect large pruning cuts, and consult a viticulture specialist.",
            "Prune in dry weather, disinfect pruning shears, and avoid large unnecessary wounds.",
        ),
        "kn": (
            "ಎಲೆಯ ನರಗಳ ನಡುವೆ ಹುಲಿ ಪಟ್ಟಿಯಂತಹ ಹಳದಿ ಅಥವಾ ಕೆಂಪು ಗೆರೆಗಳು ಮತ್ತು ಬಿಸಿಲಿನಲ್ಲಿ ಹಠಾತ್ ಬಾಡುವಿಕೆ.",
            "ದ್ರಾಕ್ಷಿ ಬಳ್ಳಿ ಕತ್ತರಿಸಿದ ಗಾಯಗಳ ಮೂಲಕ ಪ್ರವೇಶಿಸುವ ಶಿಲೀಂಧ್ರಗಳ ಗುಂಪು.",
            "ಒಣಗಿದ ಕಾಂಡವನ್ನು ತೆಗೆಯಿರಿ, ಕತ್ತರಿಸಿದ ಭಾಗವನ್ನು ರಕ್ಷಿಸಿ ಮತ್ತು ದ್ರಾಕ್ಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            "ಒಣ ಹವಾಮಾನದಲ್ಲಿ ಕತ್ತರಿಸಿ ಮತ್ತು ಕತ್ತರಿಸುವ ಕತ್ತರಿಗಳನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಿ.",
        ),
    },
    "leaf_blight": {
        "cat": "cat_fungal",
        "en": (
            "Irregular brown lesions with dark borders spreading across the leaf blade.",
            "Fungal infection favored by prolonged leaf wetness and warm temperatures.",
            "Remove affected leaves, improve canopy ventilation, and check with a local specialist for approved treatment.",
            "Avoid overhead watering and clear fallen leaf debris.",
        ),
        "kn": (
            "ಎಲೆಯ ಮೇಲೆ ಕಡು ಅಂಚಿನ ಅನಿಯಮಿತ ಕಂದು ಬಣ್ಣದ ಕಲೆಗಳು ಹರಡುತ್ತವೆ.",
            "ದೀರ್ಘಕಾಲ ಎಲೆ ಒದ್ದೆಯಾಗಿರುವುದು ಮತ್ತು ಬೆಚ್ಚಗಿನ ಹವಾಮಾನದಿಂದ ಬರುವ ಶಿಲೀಂಧ್ರ.",
            "ಬಾಧಿತ ಎಲೆಗಳನ್ನು ತೆಗೆಯಿರಿ, ಗಾಳಿಯಾಡುವಂತೆ ಮಾಡಿ ಮತ್ತು ಅನುಮೋದಿತ ಚಿಕಿತ್ಸೆಗಾಗಿ ತಜ್ಞರನ್ನು ಕೇಳಿ.",
            "ಮೇಲಿನಿಂದ ನೀರು ಸಿಂಪಡಿಸಬೇಡಿ ಮತ್ತು ಬಿದ್ದ ಎಲೆಗಳನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ.",
        ),
    },
    "leaf_mold": {
        "cat": "cat_fungal",
        "en": (
            "Pale green-yellow spots on upper leaf surfaces with olive-green velvety mold underneath.",
            "Fungal disease common in humid greenhouses or tightly spaced, poorly ventilated crops.",
            "Increase ventilation, reduce humidity, remove lower infected leaves, and consult an agri-advisor.",
            "Space plants well, water early in the day, and keep air moving.",
        ),
        "kn": (
            "ಎಲೆಯ ಮೇಲ್ಭಾಗದಲ್ಲಿ ತಿಳಿ ಹಸಿರು-ಹಳದಿ ಚುಕ್ಕೆಗಳು ಮತ್ತು ಕೆಳಭಾಗದಲ್ಲಿ ಆಲಿವ್-ಹಸಿರು ಬೂದಿ ಕಾಣಿಸುತ್ತದೆ.",
            "ಹೆಚ್ಚು ತೇವಾಂಶ ಮತ್ತು ಗಾಳಿಯ ಕೊರತೆ ಇರುವ ಪಾಲಿಹೌಸ್ ಅಥವಾ ದಟ್ಟ ಬೆಳೆಗಳಲ್ಲಿ ಕಾಣಿಸುತ್ತದೆ.",
            "ಗಾಳಿಯಾಡುವಿಕೆಯನ್ನು ಹೆಚ್ಚಿಸಿ, ತೇವಾಂಶ ಕಡಿಮೆ ಮಾಡಿ, ಕೆಳಗಿನ ಎಲೆಗಳನ್ನು ತೆಗೆದು ತಜ್ಞರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
            "ಸಸ್ಯಗಳ ನಡುವೆ ಅಂತರ ಕಾಪಾಡಿ ಮತ್ತು ಬೆಳಗಿನ ಸಮಯದಲ್ಲಿ ನೀರು ಕೊಡಿ.",
        ),
    },
    "septoria": {
        "cat": "cat_fungal",
        "en": (
            "Numerous small circular spots with dark brown margins and gray centers on lower leaves.",
            "Fungal spores splashing from soil onto lower foliage during rain or watering.",
            "Remove infected lower leaves, mulch soil, and ask a local specialist about protective sprays.",
            "Stake plants off the ground, mulch well, and rotate crops.",
        ),
        "kn": (
            "ಕೆಳಗಿನ ಎಲೆಗಳ ಮೇಲೆ ಕಡು ಕಂದು ಅಂಚು ಮತ್ತು ಬೂದು ಮಧ್ಯಭಾಗದ ಸಣ್ಣ ವೃತ್ತಾಕಾರದ ಚುಕ್ಕೆಗಳು ಕಾಣಿಸುತ್ತವೆ.",
            "ಮಳೆ ಅಥವಾ ನೀರು ಹಾಯಿಸುವಾಗ ಮಣ್ಣಿನಿಂದ ಎಲೆಗಳಿಗೆ ಸಿಡಿಯುವ ಶಿಲೀಂಧ್ರ ಬೀಜಕಗಳು.",
            "ಸೋಂಕಿತ ಕೆಳಗಿನ ಎಲೆಗಳನ್ನು ತೆಗೆಯಿರಿ, ಮಣ್ಣಿಗೆ ಹೊದಿಕೆ ಹಾಕಿ ಮತ್ತು ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
            "ಸಸ್ಯಗಳಿಗೆ ಆಧಾರ (stake) ಕೊಡಿ, ಹೊದಿಕೆ ಹಾಕಿ ಮತ್ತು ಬೆಳೆ ಬದಲಾವಣೆ ಮಾಡಿ.",
        ),
    },
    "spider_mites": {
        "cat": "cat_pest",
        "en": (
            "Tiny yellow or white stippling dots on leaves, fine webbing underneath, and bronzed curling foliage.",
            "Tiny sap-sucking mites that multiply rapidly in hot, dry, dusty conditions.",
            "Wash undersides of leaves with gentle water spray or consult a local specialist for neem-based or approved miticides.",
            "Keep plants adequately watered, reduce dust, and inspect leaf undersides weekly.",
        ),
        "kn": (
            "ಎಲೆಗಳ ಮೇಲೆ ಸಣ್ಣ ಹಳದಿ/ಬಿಳಿ ಚುಕ್ಕೆಗಳು, ಎಲೆಯ ಕೆಳಗೆ ಸಣ್ಣ ಬಲೆ ಮತ್ತು ಎಲೆಗಳು ಕಂದು ಬಣ್ಣಕ್ಕೆ ತಿರುಗುತ್ತವೆ.",
            "ಬಿಸಿ, ಒಣ ಮತ್ತು ಧೂಳಿನ ವಾತಾವರಣದಲ್ಲಿ ವೇಗವಾಗಿ ಹೆಚ್ಚಾಗುವ ಸಣ್ಣ ಜೇಡ ಹುಳುಗಳು.",
            "ಎಲೆಯ ಕೆಳಭಾಗವನ್ನು ನೀರಿನಿಂದ ತೊಳೆಯಿರಿ ಅಥವಾ ತಜ್ಞರ ಸಲಹೆಯಂತೆ ಬೇವಿನ ಎಣ್ಣೆ / ಅನುಮೋದಿತ ಔಷಧ ಬಳಸಿ.",
            "ಸಸ್ಯಗಳಿಗೆ ಸಮರ್ಪಕ ನೀರು ಕೊಡಿ, ಧೂಳು ತಪ್ಪಿಸಿ ಮತ್ತು ವಾರಕ್ಕೊಮ್ಮೆ ಎಲೆಯ ಕೆಳಭಾಗ ಪರೀಕ್ಷಿಸಿ.",
        ),
    },
    "target_spot": {
        "cat": "cat_fungal",
        "en": (
            "Small pinpoint spots enlarging into brown necrotic lesions with concentric rings.",
            "Fungal pathogen thriving in warm, humid weather and dense canopies.",
            "Remove heavily damaged leaves, improve airflow, and consult a local crop specialist.",
            "Avoid overhead irrigation and clear crop residues after harvest.",
        ),
        "kn": (
            "ಸಣ್ಣ ಚುಕ್ಕೆಗಳು ಬೆಳೆದು ವೃತ್ತಾಕಾರದ ಉಂಗುರಗಳೊಂದಿಗೆ ಕಂದು ಬಣ್ಣದ ಕಲೆಗಳಾಗುತ್ತವೆ.",
            "ಬೆಚ್ಚಗಿನ, ತೇವಾಂಶವುಳ್ಳ ಹವಾಮಾನ ಮತ್ತು ದಟ್ಟವಾದ ಎಲೆಗಳಲ್ಲಿ ಬೆಳೆಯುವ ಶಿಲೀಂಧ್ರ.",
            "ಹೆಚ್ಚು ಹಾನಿಗೊಳಗಾದ ಎಲೆಗಳನ್ನು ತೆಗೆಯಿರಿ, ಗಾಳಿಯಾಡುವಂತೆ ಮಾಡಿ ಮತ್ತು ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
            "ಮೇಲಿನಿಂದ ನೀರು ಹಾಕುವುದನ್ನು ತಪ್ಪಿಸಿ ಮತ್ತು ಕೊಯ್ಲಿನ ನಂತರ ಅವಶೇಷಗಳನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ.",
        ),
    },
    "yellow_leaf_curl": {
        "cat": "cat_viral",
        "en": (
            "Upward curling of leaves, yellowing along margins, and severely stunted plant growth.",
            "Viral disease transmitted primarily by whiteflies.",
            "No chemical cure exists for infected plants; remove severely stunted plants and manage whiteflies with local agri-guidance.",
            "Use insect-proof netting for seedlings, yellow sticky traps, and resistant varieties.",
        ),
        "kn": (
            "ಎಲೆಗಳು ಮೇಲ್ಮುಖವಾಗಿ ಸುರುಳಿಯಾಗಿ, ಅಂಚುಗಳು ಹಳದಿಯಾಗಿ ಸಸ್ಯದ ಬೆಳವಣಿಗೆ ಕುಂಠಿತವಾಗುತ್ತದೆ.",
            "ಮುಖ್ಯವಾಗಿ ಬಿಳಿ ನೊಣಗಳಿಂದ (whiteflies) ಹರಡುವ ವೈರಸ್ ರೋಗ.",
            "ಸೋಂಕಿತ ಸಸ್ಯಗಳಿಗೆ ರಾಸಾಯನಿಕ ಚಿಕಿತ್ಸೆ ಇಲ್ಲ; ತೀವ್ರ ಬಾಧಿತ ಸಸ್ಯಗಳನ್ನು ತೆಗೆಯಿರಿ ಮತ್ತು ಬಿಳಿ ನೊಣಗಳನ್ನು ನಿಯಂತ್ರಿಸಿ.",
            "ಸಸಿಗಳಿಗೆ ಕೀಟ-ನಿರೋಧಕ ಬಲೆ, ಹಳದಿ ಅಂಟು ಬಲೆಗಳು ಮತ್ತು ರೋಗ ನಿರೋಧಕ ತಳಿಗಳನ್ನು ಬಳಸಿ.",
        ),
    },
    "mosaic_virus": {
        "cat": "cat_viral",
        "en": (
            "Mottled light-green and dark-green mosaic patterns on leaves, with mild curling or distortion.",
            "Highly contagious virus spread through handling, tools, or infected plant sap.",
            "No chemical cure exists; isolate or remove affected plants and wash hands/tools thoroughly with soap.",
            "Use virus-free seeds, avoid smoking/handling tobacco near crops, and sanitize tools.",
        ),
        "kn": (
            "ಎಲೆಗಳ ಮೇಲೆ ತಿಳಿ ಹಸಿರು ಮತ್ತು ಕಡು ಹಸಿರು ಬಣ್ಣದ ಮೋಸಾಯಿಕ್ ಮಾದರಿ ಮತ್ತು ಸ್ವಲ್ಪ ಸುರುಳಿ ಕಾಣಿಸುತ್ತದೆ.",
            "ಸಂಪರ್ಕ, ಉಪಕರಣಗಳು ಅಥವಾ ಸೋಂಕಿತ ಸಸ್ಯದ ರಸದಿಂದ ವೇಗವಾಗಿ ಹರಡುವ ವೈರಸ್.",
            "ಇದಕ್ಕೆ ರಾಸಾಯನಿಕ ಔಷಧವಿಲ್ಲ; ಬಾಧಿತ ಸಸ್ಯಗಳನ್ನು ಬೇರ್ಪಡಿಸಿ ಅಥವಾ ತೆಗೆಯಿರಿ ಮತ್ತು ಕೈ/ಉಪಕರಣಗಳನ್ನು ಸೋಪಿನಿಂದ ತೊಳೆಯಿರಿ.",
            "ವೈರಸ್ ಮುಕ್ತ ಬೀಜಗಳನ್ನು ಬಳಸಿ ಮತ್ತು ಉಪಕರಣಗಳನ್ನು ಸ್ವಚ್ಛಗೊಳಿಸಿ.",
        ),
    },
}


def treatment_for(name: str, lang: str = "en", no_specific_msg: str = "") -> dict:
    """Return structured guidance dict: category_key, symptoms, causes, treatment, prevention."""
    lower = name.lower()
    if "healthy" in lower:
        if lang == "kn":
            return {
                "category_key": "cat_healthy",
                "symptoms": "ಎಲೆಯ ಮೇಲೆ ಯಾವುದೇ ಗೋಚರ ರೋಗದ ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದಿಲ್ಲ.",
                "causes": "ಸಸ್ಯವು ಆರೋಗ್ಯಕರವಾಗಿ ಬೆಳೆಯುತ್ತಿದೆ.",
                "treatment": "ಯಾವುದೇ ರಾಸಾಯನಿಕ ಚಿಕಿತ್ಸೆ ಅಗತ್ಯವಿಲ್ಲ. ಒಣಗಿದ ಅಥವಾ ಹಳೆಯ ಎಲೆಗಳನ್ನು ಮಾತ್ರ ತೆಗೆಯಿರಿ.",
                "prevention": "ಸಮತೋಲಿತ ನೀರು, ಪೋಷಕಾಂಶಗಳು ಮತ್ತು ಉತ್ತಮ ಗಾಳಿಯಾಡುವಿಕೆಯನ್ನು ಮುಂದುವರಿಸಿ.",
            }
        return {
            "category_key": "cat_healthy",
            "symptoms": "No visible spots, mold, or disease symptoms were detected on this leaf.",
            "causes": "The plant appears to be in healthy condition.",
            "treatment": "No treatment is needed. Simply remove any naturally aging or dry leaves.",
            "prevention": "Continue balanced watering, proper nutrition, and regular weekly crop checks.",
        }

    for key, data in _GUIDANCE_DB.items():
        if key in lower:
            sym, cause, treat, prev = data["kn" if lang == "kn" else "en"]
            return {
                "category_key": data["cat"],
                "symptoms": sym,
                "causes": cause,
                "treatment": treat,
                "prevention": prev,
            }

    if lang == "kn":
        return {
            "category_key": "cat_general",
            "symptoms": "ಈ ವರ್ಗಕ್ಕೆ ನಿರ್ದಿಷ್ಟ ಲಕ್ಷಣಗಳ ವಿವರಣೆ ಲಭ್ಯವಿಲ್ಲ.",
            "causes": "ನಿಖರ ಕಾರಣವನ್ನು ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರು ಪರಿಶೀಲಿಸಬೇಕಾಗುತ್ತದೆ.",
            "treatment": no_specific_msg,
            "prevention": "ಬಾಧಿತ ಸಸ್ಯಗಳನ್ನು ಪ್ರತ್ಯೇಕವಾಗಿ ಗಮನಿಸಿ ಮತ್ತು ತಜ್ಞರ ಸಲಹೆಯ ನಂತರವೇ ಔಷಧ ಬಳಸಿ.",
        }
    return {
        "category_key": "cat_general",
        "symptoms": "Class-specific symptom details are not confirmed in this interface.",
        "causes": "Exact cause should be verified by a local agricultural specialist.",
        "treatment": no_specific_msg,
        "prevention": "Monitor nearby plants closely and verify the issue before applying any pesticide.",
    }


# ---------------------------------------------------------------------------
# Additional strings: prediction warnings, upload validation and AI assistant
# (added without changing any existing key)
# ---------------------------------------------------------------------------
TRANSLATIONS["en"].update({
    "crop_label": "Crop (from the predicted class)",
    "warnings_title": "Please note",
    "warn_low_confidence": "Confidence is below the {threshold:.0f}% threshold, so this result may be wrong.",
    "warn_ambiguous": "The top two possibilities are very close ({first} vs {second}). The AI cannot clearly separate them.",
    "warn_blurry": "The photo looks blurry. A sharper, focused photo gives more reliable results.",
    "warn_small_image": "The image is very small ({w}×{h} px). Use a closer, higher-resolution photo of the leaf.",
    "warn_too_dark": "The photo is very dark. Take the photo in daylight.",
    "warn_too_bright": "The photo is over-exposed. Avoid direct glare on the leaf.",
    "warn_maybe_not_leaf": "Very little leaf-coloured area was found. This may not be a leaf photo, or the leaf fills only a small part of the image.",
    "closed_set_note": "KrishiAI recognises only the 38 trained classes (14 crops). Leaves of other crops or other diseases (for example arecanut, paddy or coconut) will still be matched to the closest trained class, so treat such results with caution.",
    "err_empty": "The uploaded file is empty.",
    "err_too_large": "The file is larger than 10 MB. Please upload a smaller image.",
    "err_too_many_pixels": "The image resolution is too large to process. Please upload a smaller photo.",
    "err_unsupported_format": "This image format is not supported. Please upload a JPG, JPEG or PNG photo.",
    "err_invalid": "This file could not be read as a valid image. Please upload a valid JPG, JPEG, or PNG file.",
    "err_prediction": "Prediction could not be completed because of an internal error. Please try again; if it continues, contact the administrator.",
    "model_version": "Active model",
    "chat_title": "KrishiAI Assistant",
    "chat_open": "Open the KrishiAI assistant",
    "chat_close": "Close the assistant",
    "chat_minimize": "Minimise",
    "chat_restore": "Restore",
    "chat_clear": "Clear conversation",
    "chat_send": "Send",
    "chat_placeholder": "Ask about your crop (English or ಕನ್ನಡ)...",
    "chat_welcome": "Namaskara! 🙏 Ask me about crop diseases, symptoms, prevention or treatment. After a scan, you can ask: *What treatment should I follow?*",
    "chat_mode_ai": "AI assistant • answers grounded in verified sources",
    "chat_mode_kb": "Knowledge-base mode • verified sources only",
    "chat_setup_hint": "The AI provider is not configured, so answers come directly from the KrishiAI knowledge base. To enable AI answers, add GEMINI_API_KEY (see README: “ADD YOUR AI API KEY HERE”).",
    "chat_error": "Sorry, I could not answer that right now. Please try again.",
    "chat_scan_ctx": "Last scan",
    "versions_title": "Field-photo accuracy by model version",
    "versions_note": "Held-out PlantDoc field test set (236 photos). \"Correct when confident\" = accuracy of predictions above the 60% confidence threshold.",
    "col_version": "Model version",
    "col_field_acc": "Field accuracy",
    "col_top3": "Top-3 accuracy",
    "col_conf_acc": "Correct when confident",
})

TRANSLATIONS["kn"].update({
    "crop_label": "ಬೆಳೆ (ಊಹಿಸಿದ ವರ್ಗದಿಂದ)",
    "warnings_title": "ದಯವಿಟ್ಟು ಗಮನಿಸಿ",
    "warn_low_confidence": "ವಿಶ್ವಾಸ {threshold:.0f}% ಮಿತಿಗಿಂತ ಕಡಿಮೆ ಇದೆ, ಆದ್ದರಿಂದ ಈ ಫಲಿತಾಂಶ ತಪ್ಪಾಗಿರಬಹುದು.",
    "warn_ambiguous": "ಮೊದಲ ಎರಡು ಸಾಧ್ಯತೆಗಳು ತುಂಬಾ ಹತ್ತಿರವಿವೆ ({first} ಮತ್ತು {second}). AI ಇವುಗಳನ್ನು ಸ್ಪಷ್ಟವಾಗಿ ಬೇರ್ಪಡಿಸಲು ಸಾಧ್ಯವಾಗುತ್ತಿಲ್ಲ.",
    "warn_blurry": "ಫೋಟೋ ಮಸುಕಾಗಿದೆ. ಸ್ಪಷ್ಟವಾದ ಫೋಟೋ ಹೆಚ್ಚು ವಿಶ್ವಾಸಾರ್ಹ ಫಲಿತಾಂಶ ನೀಡುತ್ತದೆ.",
    "warn_small_image": "ಚಿತ್ರ ತುಂಬಾ ಚಿಕ್ಕದಾಗಿದೆ ({w}×{h} px). ಎಲೆಯ ಹತ್ತಿರದ, ಹೆಚ್ಚು ರೆಸಲ್ಯೂಶನ್ ಫೋಟೋ ಬಳಸಿ.",
    "warn_too_dark": "ಫೋಟೋ ತುಂಬಾ ಕತ್ತಲಾಗಿದೆ. ಹಗಲು ಬೆಳಕಿನಲ್ಲಿ ಫೋಟೋ ತೆಗೆಯಿರಿ.",
    "warn_too_bright": "ಫೋಟೋದಲ್ಲಿ ಬೆಳಕು ಅತಿಯಾಗಿದೆ. ಎಲೆಯ ಮೇಲೆ ನೇರ ಹೊಳಪು ತಪ್ಪಿಸಿ.",
    "warn_maybe_not_leaf": "ಎಲೆಯ ಬಣ್ಣದ ಭಾಗ ತುಂಬಾ ಕಡಿಮೆ ಕಂಡುಬಂದಿದೆ. ಇದು ಎಲೆಯ ಫೋಟೋ ಅಲ್ಲದಿರಬಹುದು, ಅಥವಾ ಎಲೆ ಚಿತ್ರದ ಸಣ್ಣ ಭಾಗದಲ್ಲಿ ಮಾತ್ರ ಇದೆ.",
    "closed_set_note": "KrishiAI ತರಬೇತಿ ಪಡೆದ 38 ವರ್ಗಗಳನ್ನು (14 ಬೆಳೆಗಳು) ಮಾತ್ರ ಗುರುತಿಸುತ್ತದೆ. ಬೇರೆ ಬೆಳೆಗಳ (ಉದಾ: ಅಡಿಕೆ, ಭತ್ತ, ತೆಂಗು) ಎಲೆಗಳನ್ನೂ ಹತ್ತಿರದ ವರ್ಗಕ್ಕೆ ಹೊಂದಿಸುತ್ತದೆ, ಆದ್ದರಿಂದ ಅಂತಹ ಫಲಿತಾಂಶಗಳನ್ನು ಎಚ್ಚರಿಕೆಯಿಂದ ನೋಡಿ.",
    "err_empty": "ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಫೈಲ್ ಖಾಲಿಯಾಗಿದೆ.",
    "err_too_large": "ಫೈಲ್ 10 MB ಗಿಂತ ದೊಡ್ಡದಾಗಿದೆ. ದಯವಿಟ್ಟು ಚಿಕ್ಕ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    "err_too_many_pixels": "ಚಿತ್ರದ ರೆಸಲ್ಯೂಶನ್ ತುಂಬಾ ದೊಡ್ಡದಾಗಿದೆ. ದಯವಿಟ್ಟು ಚಿಕ್ಕ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    "err_unsupported_format": "ಈ ಚಿತ್ರ ಸ್ವರೂಪ ಬೆಂಬಲಿತವಲ್ಲ. ದಯವಿಟ್ಟು JPG, JPEG ಅಥವಾ PNG ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    "err_invalid": "ಈ ಫೈಲ್ ಅನ್ನು ಮಾನ್ಯವಾದ ಚಿತ್ರವಾಗಿ ಓದಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು JPG, JPEG ಅಥವಾ PNG ಫೈಲ್ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    "err_prediction": "ಆಂತರಿಕ ದೋಷದಿಂದ ಫಲಿತಾಂಶ ಪೂರ್ಣಗೊಳ್ಳಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ; ಮುಂದುವರಿದರೆ ನಿರ್ವಾಹಕರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    "model_version": "ಸಕ್ರಿಯ ಮಾದರಿ",
    "chat_title": "KrishiAI ಸಹಾಯಕ",
    "chat_open": "KrishiAI ಸಹಾಯಕವನ್ನು ತೆರೆಯಿರಿ",
    "chat_close": "ಸಹಾಯಕವನ್ನು ಮುಚ್ಚಿ",
    "chat_minimize": "ಚಿಕ್ಕದಾಗಿಸಿ",
    "chat_restore": "ಮರುಸ್ಥಾಪಿಸಿ",
    "chat_clear": "ಸಂಭಾಷಣೆ ಅಳಿಸಿ",
    "chat_send": "ಕಳುಹಿಸಿ",
    "chat_placeholder": "ನಿಮ್ಮ ಬೆಳೆಯ ಬಗ್ಗೆ ಕೇಳಿ (ಕನ್ನಡ ಅಥವಾ English)...",
    "chat_welcome": "ನಮಸ್ಕಾರ! 🙏 ಬೆಳೆ ರೋಗಗಳು, ಲಕ್ಷಣಗಳು, ತಡೆಗಟ್ಟುವಿಕೆ ಅಥವಾ ಚಿಕಿತ್ಸೆಯ ಬಗ್ಗೆ ಕೇಳಿ. ಸ್ಕ್ಯಾನ್ ನಂತರ ಹೀಗೆ ಕೇಳಬಹುದು: *ನಾನು ಯಾವ ಚಿಕಿತ್ಸೆ ಅನುಸರಿಸಬೇಕು?*",
    "chat_mode_ai": "AI ಸಹಾಯಕ • ದೃಢೀಕೃತ ಮೂಲಗಳ ಆಧಾರದ ಉತ್ತರಗಳು",
    "chat_mode_kb": "ಮಾಹಿತಿ ಭಂಡಾರ ಮೋಡ್ • ದೃಢೀಕೃತ ಮೂಲಗಳು ಮಾತ್ರ",
    "chat_setup_hint": "AI ಸೇವೆಯನ್ನು ಹೊಂದಿಸಿಲ್ಲ, ಆದ್ದರಿಂದ ಉತ್ತರಗಳು ನೇರವಾಗಿ KrishiAI ಮಾಹಿತಿ ಭಂಡಾರದಿಂದ ಬರುತ್ತವೆ. AI ಉತ್ತರಗಳಿಗಾಗಿ GEMINI_API_KEY ಸೇರಿಸಿ (README: “ADD YOUR AI API KEY HERE” ನೋಡಿ).",
    "chat_error": "ಕ್ಷಮಿಸಿ, ಈಗ ಉತ್ತರಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಮತ್ತೆ ಪ್ರಯತ್ನಿಸಿ.",
    "chat_scan_ctx": "ಕೊನೆಯ ಸ್ಕ್ಯಾನ್",
    "versions_title": "ಮಾದರಿ ಆವೃತ್ತಿವಾರು ಕ್ಷೇತ್ರ ಫೋಟೋ ನಿಖರತೆ",
    "versions_note": "ಪ್ರತ್ಯೇಕವಾಗಿ ಇಟ್ಟ PlantDoc ಕ್ಷೇತ್ರ ಪರೀಕ್ಷಾ ಸೆಟ್ (236 ಫೋಟೋಗಳು). \"ವಿಶ್ವಾಸವಿದ್ದಾಗ ಸರಿ\" = 60% ಕ್ಕಿಂತ ಹೆಚ್ಚು ವಿಶ್ವಾಸದ ಫಲಿತಾಂಶಗಳ ನಿಖರತೆ.",
    "col_version": "ಮಾದರಿ ಆವೃತ್ತಿ",
    "col_field_acc": "ಕ್ಷೇತ್ರ ನಿಖರತೆ",
    "col_top3": "ಟಾಪ್-3 ನಿಖರತೆ",
    "col_conf_acc": "ವಿಶ್ವಾಸವಿದ್ದಾಗ ಸರಿ",
})
