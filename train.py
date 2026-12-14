"""Train MobileNetV2 on an image-folder dataset (new model version).

- Preprocessing is identical to inference (utils.decode_image + preprocess_image).
- Near-duplicate images are grouped (dHash) so they never straddle train/val/test.
- Class imbalance is handled with balanced class weights.
- Output is written to a NEW versioned file (default models/plant_disease_mobilenetv2_<timestamp>.keras);
  the active model and models/class_names.json are never overwritten unless --activate is given.
"""
import argparse
import csv
import time
from pathlib import Path

import numpy as np
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight
import matplotlib.pyplot as plt

from config import (
    TRAIN_DATA_DIR, MODEL_DIR, CLASS_NAMES_PATH, SPLIT_FILE, TRAINING_CURVES_PATH,
    IMAGE_SIZE, BATCH_SIZE, SEED, EPOCHS_HEAD, EPOCHS_FINE,
    LEARNING_RATE, FINE_TUNE_LEARNING_RATE, VALIDATION_FRACTION, TEST_FRACTION
)
from utils import (
    decode_image, ensure_output_dirs, hamming, list_labeled_images, load_class_names, perceptual_hash,
    preprocess_image, save_json,
)
from model import build_model, unfreeze_top_layers

AUTOTUNE = tf.data.AUTOTUNE

def make_dataset(paths, labels, class_to_index, training=False):
    numeric = np.asarray([class_to_index[x] for x in labels], dtype=np.int32)
    ds = tf.data.Dataset.from_tensor_slices((paths, numeric))
    def _py_load(path):
        # Same decode/resize path as the Streamlit app (EXIF fix, RGB, PIL bilinear 224x224).
        return preprocess_image(decode_image(path.decode("utf-8"), max_bytes=0))

    def load(path, label):
        image = tf.numpy_function(_py_load, [path], tf.float32)
        image.set_shape([*IMAGE_SIZE, 3])
        return image, tf.one_hot(label, depth=len(class_to_index))
    ds = ds.map(load, num_parallel_calls=AUTOTUNE)
    if training:
        ds = ds.shuffle(min(len(paths), 2000), seed=SEED, reshuffle_each_iteration=True)
    return ds.batch(BATCH_SIZE).prefetch(AUTOTUNE)

def duplicate_groups(paths, threshold=4):
    """Assign a group id per image; images within `threshold` dHash bits share a group."""
    hashes, groups = [], []
    for p in paths:
        try:
            h = perceptual_hash(decode_image(p, max_bytes=0))
        except ValueError:
            h = None
        gid = None
        if h is not None:
            for j, other in enumerate(hashes):
                if other is not None and hamming(h, other) <= threshold:
                    gid = groups[j]
                    break
        hashes.append(h)
        groups.append(gid if gid is not None else len(groups))
    return np.asarray(groups)


def grouped_split(paths, labels, groups, test_size, seed):
    """Stratified split on one representative per duplicate group, then expand groups."""
    first = {}
    for i, g in enumerate(groups):
        first.setdefault(g, i)
    reps = np.asarray(sorted(first.values()))
    rep_train, rep_test = train_test_split(reps, test_size=test_size, random_state=seed, stratify=labels[reps])
    test_groups = set(groups[rep_test])
    mask = np.asarray([g in test_groups for g in groups])
    return paths[~mask], paths[mask], labels[~mask], labels[mask], groups[~mask]


def plot_history(history1, history2, output_path):
    hist = {}
    for key in ("accuracy", "val_accuracy", "loss", "val_loss"):
        hist[key] = list(history1.history.get(key, [])) + list(history2.history.get(key, []))
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].plot(hist["accuracy"], label="Training")
    axes[0].plot(hist["val_accuracy"], label="Validation")
    axes[0].set_title("Accuracy"); axes[0].set_xlabel("Epoch"); axes[0].legend()
    axes[1].plot(hist["loss"], label="Training")
    axes[1].plot(hist["val_loss"], label="Validation")
    axes[1].set_title("Loss"); axes[1].set_xlabel("Epoch"); axes[1].legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=160)
    plt.close(fig)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", default=str(TRAIN_DATA_DIR), help="Training dataset folder; one subfolder per class.")
    parser.add_argument("--epochs-head", type=int, default=EPOCHS_HEAD)
    parser.add_argument("--epochs-fine", type=int, default=EPOCHS_FINE)
    parser.add_argument("--no-pretrained", action="store_true", help="Do not download ImageNet weights.")
    parser.add_argument("--model-out", default=None, help="Output .keras file (default: new timestamped file).")
    parser.add_argument("--activate", action="store_true",
                        help="Also overwrite models/class_names.json (only when the class list really changed).")
    args = parser.parse_args()
    model_out = Path(args.model_out) if args.model_out else MODEL_DIR / f"plant_disease_mobilenetv2_{time.strftime('%Y%m%d_%H%M%S')}.keras"

    ensure_output_dirs()
    tf.keras.utils.set_random_seed(SEED)
    paths, labels, discovered_classes = list_labeled_images(args.data)
    classes = sorted(set(labels.tolist()))
    if len(classes) < 2:
        raise ValueError("Training requires at least two classes.")
    class_to_index = {name: i for i, name in enumerate(classes)}

    if CLASS_NAMES_PATH.exists() and not args.activate:
        existing = load_class_names(CLASS_NAMES_PATH)
        missing = sorted(set(existing) - set(classes))
        if missing:
            print(f"WARNING: {len(missing)} existing classes are absent from this dataset (e.g. {missing[:3]}). "
                  "The new model would drop them; it is saved as a separate version and not activated.")
    groups = duplicate_groups(paths)
    print(f"Duplicate grouping: {len(paths)} images in {len(set(groups))} groups")
    train_paths, temp_paths, train_labels, temp_labels, _ = grouped_split(
        paths, labels, groups, VALIDATION_FRACTION + TEST_FRACTION, SEED)
    temp_groups = groups[np.isin(paths, temp_paths)]
    relative_test = TEST_FRACTION / (VALIDATION_FRACTION + TEST_FRACTION)
    val_paths, test_paths, val_labels, test_labels, _ = grouped_split(
        temp_paths, temp_labels, temp_groups, relative_test, SEED)

    with open(SPLIT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["path", "label", "split"])
        for split_name, ps, ls in [
            ("train", train_paths, train_labels), ("validation", val_paths, val_labels),
            ("test", test_paths, test_labels)
        ]:
            writer.writerows((p, label, split_name) for p, label in zip(ps, ls))

    class_names_out = CLASS_NAMES_PATH if args.activate else model_out.with_suffix(".classes.json")
    save_json(classes, class_names_out)
    train_ds = make_dataset(train_paths, train_labels, class_to_index, training=True)
    val_ds = make_dataset(val_paths, val_labels, class_to_index)
    test_ds = make_dataset(test_paths, test_labels, class_to_index)

    weights = compute_class_weight(class_weight="balanced", classes=np.asarray(classes), y=train_labels)
    class_weights = {class_to_index[name]: float(weight) for name, weight in zip(classes, weights)}

    model, base = build_model(len(classes), pretrained=not args.no_pretrained)
    model.compile(optimizer=tf.keras.optimizers.Adam(LEARNING_RATE),
                  loss="categorical_crossentropy", metrics=["accuracy"])
    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.3, patience=2, min_lr=1e-7),
        tf.keras.callbacks.ModelCheckpoint(str(model_out), monitor="val_loss", save_best_only=True)
    ]
    h1 = model.fit(train_ds, validation_data=val_ds, epochs=args.epochs_head,
                   class_weight=class_weights, callbacks=callbacks)

    unfreeze_top_layers(base, trainable_layers=30)
    model.compile(optimizer=tf.keras.optimizers.Adam(FINE_TUNE_LEARNING_RATE),
                  loss="categorical_crossentropy", metrics=["accuracy"])
    h2 = model.fit(train_ds, validation_data=val_ds, epochs=args.epochs_fine,
                   class_weight=class_weights, callbacks=callbacks)

    model = tf.keras.models.load_model(model_out)
    loss, accuracy = model.evaluate(test_ds, verbose=0)
    print(f"Internal test loss: {loss:.4f}")
    print(f"Internal test accuracy: {accuracy:.4f}")
    plot_history(h1, h2, TRAINING_CURVES_PATH)
    print(f"Saved model: {model_out}")
    print(f"Saved class names: {class_names_out}")
    print("To activate it, add it to models/model_registry.json (or set MODEL_PATH) after evaluation.")
    print(f"Saved split file: {SPLIT_FILE}")
    print("For detailed metrics, run: python evaluate.py")

if __name__ == "__main__":
    main()
