"""Central configuration for the KrishiAI plant disease detection project.

Every value can be overridden with an environment variable. Secrets (AI API
keys) are read from the environment only and are never stored in code.
A local ``.env`` file is loaded automatically when ``python-dotenv`` is
installed; see ``.env.example``.
"""
import json
import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent

# Optional .env support (never required, never committed).
try:  # pragma: no cover - depends on optional package
    from dotenv import load_dotenv

    load_dotenv(ROOT_DIR / ".env", override=False)
except ImportError:  # pragma: no cover
    pass

DATA_DIR = Path(os.getenv("DATA_DIR", ROOT_DIR / "data"))
TRAIN_DATA_DIR = Path(os.getenv("TRAIN_DATA_DIR", DATA_DIR / "plantvillage"))
PLANTDOC_DIR = Path(os.getenv("PLANTDOC_DIR", DATA_DIR / "plantdoc"))
MODEL_DIR = Path(os.getenv("MODEL_DIR", ROOT_DIR / "models"))
OUTPUT_DIR = Path(os.getenv("OUTPUT_DIR", ROOT_DIR / "outputs"))
KNOWLEDGE_DIR = Path(os.getenv("KNOWLEDGE_DIR", ROOT_DIR / "knowledge"))

MODEL_REGISTRY_PATH = MODEL_DIR / "model_registry.json"
LEGACY_MODEL_FILE = "plant_disease_mobilenetv2.keras"


def _active_model_path() -> Path:
    """Resolve the model file: MODEL_PATH env > registry 'active' entry > legacy file."""
    env_path = os.getenv("MODEL_PATH")
    if env_path:
        return Path(env_path)
    try:
        with MODEL_REGISTRY_PATH.open(encoding="utf-8") as f:
            active = json.load(f).get("active")
        if active and (MODEL_DIR / active).exists():
            return MODEL_DIR / active
    except (OSError, ValueError):
        pass
    return MODEL_DIR / LEGACY_MODEL_FILE


MODEL_PATH = _active_model_path()
CLASS_NAMES_PATH = MODEL_DIR / "class_names.json"
SPLIT_FILE = OUTPUT_DIR / "data_split.csv"
METRICS_PATH = OUTPUT_DIR / "metrics.json"
CLASSIFICATION_REPORT_PATH = OUTPUT_DIR / "classification_report.txt"
CONFUSION_MATRIX_PATH = OUTPUT_DIR / "confusion_matrix.png"
TRAINING_CURVES_PATH = OUTPUT_DIR / "training_curves.png"
PLANTDOC_CLASS_MAP_PATH = ROOT_DIR / "plantdoc_class_map.json"
KNOWLEDGE_BASE_PATH = KNOWLEDGE_DIR / "karnataka_knowledge_base.json"
VERIFIED_PRODUCT_CATALOGUE_PATH = DATA_DIR / "VERIFIED_PRODUCT_CATALOGUE.json"

IMAGE_SIZE = (224, 224)
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "32"))
SEED = int(os.getenv("SEED", "42"))
EPOCHS_HEAD = int(os.getenv("EPOCHS_HEAD", "12"))
EPOCHS_FINE = int(os.getenv("EPOCHS_FINE", "8"))
LEARNING_RATE = float(os.getenv("LEARNING_RATE", "0.001"))
FINE_TUNE_LEARNING_RATE = float(os.getenv("FINE_TUNE_LEARNING_RATE", "0.00001"))
VALIDATION_FRACTION = 0.15
TEST_FRACTION = 0.15
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp"}

# ---------------------------------------------------------------------------
# Upload validation & prediction uncertainty (all configurable)
# ---------------------------------------------------------------------------
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", str(10 * 1024 * 1024)))
MAX_IMAGE_PIXELS = int(os.getenv("MAX_IMAGE_PIXELS", str(40_000_000)))  # ~40 MP
MIN_IMAGE_SIDE = int(os.getenv("MIN_IMAGE_SIDE", "64"))  # smaller still runs, with a warning
ACCEPTED_IMAGE_FORMATS = {"JPEG", "PNG"}
CONFIDENCE_THRESHOLD = float(os.getenv("CONFIDENCE_THRESHOLD", "0.60"))
MARGIN_THRESHOLD = float(os.getenv("MARGIN_THRESHOLD", "0.15"))
BLUR_THRESHOLD = float(os.getenv("BLUR_THRESHOLD", "60.0"))
PLANT_COLOUR_MIN_FRACTION = float(os.getenv("PLANT_COLOUR_MIN_FRACTION", "0.10"))

# ---------------------------------------------------------------------------
# AI chatbot provider (keys come ONLY from environment variables)
# ---------------------------------------------------------------------------
AI_PROVIDER = os.getenv("AI_PROVIDER", "gemini").strip().lower()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "")  # must be set explicitly when AI_PROVIDER=openai
AI_TIMEOUT_SECONDS = float(os.getenv("AI_TIMEOUT_SECONDS", "30"))
KEY_PLACEHOLDERS = {"", "YOUR_GEMINI_API_KEY_HERE", "YOUR_OPENAI_API_KEY_HERE"}
