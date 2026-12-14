"""Evaluate a model on an external image-folder test set (default: PlantDoc test split).

Unlike evaluate.py this does not need the original PlantVillage split file, so it
can be run on any machine. Folder names are mapped to model classes through
plantdoc_class_map.json (folders already named like a model class are used as-is).
Images are preprocessed with the exact app path (utils.decode_image +
utils.preprocess_image).

Usage:
    python evaluate_external.py --data data/plantdoc-source/PlantDoc-Dataset-master/test
    python evaluate_external.py --data <dir> --model models/plant_disease_mobilenetv2.keras --tag v2
"""
import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import tensorflow as tf  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    ConfusionMatrixDisplay, accuracy_score, classification_report, confusion_matrix,
    precision_recall_fscore_support,
)

from config import CLASS_NAMES_PATH, CONFIDENCE_THRESHOLD, MODEL_PATH, OUTPUT_DIR, PLANTDOC_CLASS_MAP_PATH  # noqa: E402
from utils import decode_image, load_class_names, preprocess_image, save_json  # noqa: E402

EXTS = {".jpg", ".jpeg", ".png", ".bmp"}


def collect(root: Path, class_names):
    mapping = json.loads(Path(PLANTDOC_CLASS_MAP_PATH).read_text(encoding="utf-8"))
    idx = {n: i for i, n in enumerate(class_names)}
    paths, labels, skipped = [], [], []
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        target = mapping.get(folder.name, folder.name if folder.name in idx else None)
        if target not in idx:
            skipped.append(folder.name)
            continue
        for p in sorted(folder.rglob("*")):
            if p.is_file() and p.suffix.lower() in EXTS:
                paths.append(p)
                labels.append(idx[target])
    return paths, np.asarray(labels), skipped


def evaluate(model, class_names, paths, labels, batch=32):
    arrays, keep = [], []
    unreadable = 0
    for i, p in enumerate(paths):
        try:
            arrays.append(preprocess_image(decode_image(p, max_bytes=0)))
            keep.append(i)
        except ValueError:
            unreadable += 1
    probs = model.predict(np.stack(arrays), batch_size=batch, verbose=0)
    y_true = labels[keep]
    y_pred = probs.argmax(1)
    conf = probs.max(1)
    present = np.unique(y_true)
    p, r, f1, _ = precision_recall_fscore_support(y_true, y_pred, labels=present, average="macro", zero_division=0)
    confident = conf >= CONFIDENCE_THRESHOLD
    top3 = np.argsort(probs, axis=1)[:, ::-1][:, :3]
    metrics = {
        "images_evaluated": int(len(y_true)),
        "unreadable_skipped": unreadable,
        "classes_present": int(len(present)),
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "top3_accuracy": float(np.mean([y in t for y, t in zip(y_true, top3)])),
        "macro_precision": float(p),
        "macro_recall": float(r),
        "macro_f1": float(f1),
        "confidence_threshold": CONFIDENCE_THRESHOLD,
        "share_above_threshold": float(confident.mean()),
        "accuracy_above_threshold": float((y_pred[confident] == y_true[confident]).mean()) if confident.any() else None,
        "accuracy_below_threshold": float((y_pred[~confident] == y_true[~confident]).mean()) if (~confident).any() else None,
    }
    return metrics, y_true, y_pred


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", required=True)
    parser.add_argument("--model", default=str(MODEL_PATH))
    parser.add_argument("--tag", default=None, help="Name used for the output files.")
    parser.add_argument("--dataset-name", default="PlantDoc test split (field photos)")
    args = parser.parse_args()

    class_names = load_class_names(CLASS_NAMES_PATH)
    from model import inference_model

    model = inference_model(tf.keras.models.load_model(args.model, compile=False))
    paths, labels, skipped = collect(Path(args.data), class_names)
    metrics, y_true, y_pred = evaluate(model, class_names, paths, labels)
    metrics["dataset"] = args.dataset_name
    metrics["model"] = Path(args.model).name
    metrics["unmapped_folders"] = skipped
    tag = args.tag or Path(args.model).stem
    present = np.unique(y_true)
    report = classification_report(
        y_true, y_pred, labels=present, target_names=[class_names[i] for i in present], zero_division=0
    )
    save_json(metrics, OUTPUT_DIR / f"external_eval_{tag}.json")
    (OUTPUT_DIR / f"external_eval_{tag}.txt").write_text(
        f"{args.dataset_name} - model {Path(args.model).name}\n\n{report}", encoding="utf-8"
    )
    cm = confusion_matrix(y_true, y_pred, labels=present)
    fig, ax = plt.subplots(figsize=(16, 14))
    ConfusionMatrixDisplay(cm, display_labels=[class_names[i].replace("___", "\n") for i in present]).plot(
        ax=ax, xticks_rotation=90, cmap="Greens", colorbar=False
    )
    ax.set_title(f"{args.dataset_name} - {Path(args.model).name}")
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / f"external_eval_{tag}_confusion.png", dpi=110)
    plt.close(fig)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
