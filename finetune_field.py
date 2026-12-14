"""Field-image fine-tuning of the existing MobileNetV2 classifier (model v3).

Why: the PlantVillage-trained model scores ~97% on PlantVillage-style photos
but only ~26% on the 236 real field photos of the PlantDoc test split
(see docs/AUDIT_REPORT.md). This script adapts the *existing* model to field
conditions without changing its architecture, input size or class mapping.

Method (CPU-friendly, reproducible):
1. Load the active model and verify its class mapping (38 classes).
2. Collect PlantDoc *train* images mapped to model classes
   (plantdoc_class_map.json) and PlantDoc *test* images (kept held-out).
3. Remove train images that are exact or near duplicates (dHash Hamming <= 6)
   of any test image to prevent leakage; also de-duplicate within train.
4. Stratified split of PlantDoc train into train / validation.
5. Add a balanced PlantVillage "replay" set so the model does not forget
   PlantVillage classes (incl. the 10 classes that PlantDoc does not cover).
6. Freeze MobileNetV2 up to ``block_13_project_BN``; cache those features for
   several augmented views of every training image (the model's own
   augmentation layers), then fine-tune blocks 14-16, ``Conv_1`` and the
   classification head. BatchNorm layers stay frozen (inference mode).
   Class-balanced sample weights, EarlyStopping, ReduceLROnPlateau and best-
   checkpoint restore are used.
7. Save a NEW versioned model file; the previous model files are untouched.

Preprocessing is exactly the app's path: utils.decode_image + preprocess_image.

Usage:
    python finetune_field.py --plantdoc-root data/plantdoc-source/PlantDoc-Dataset-master \
        --plantvillage-root data/plantvillage --out models/plant_disease_mobilenetv2_v3_field.keras
"""
import argparse
import json
import random
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import tensorflow as tf

from config import CLASS_NAMES_PATH, MODEL_PATH, OUTPUT_DIR, PLANTDOC_CLASS_MAP_PATH, SEED
from utils import decode_image, hamming, load_class_names, perceptual_hash, preprocess_image, save_json

CUT_LAYER = "block_13_project_BN"
BASE_NAME = "mobilenetv2_1.00_224"
EXTS = {".jpg", ".jpeg", ".png", ".bmp"}


def list_images(folder: Path):
    return sorted(p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() in EXTS)


def load_items(root: Path, mapping: dict, class_to_index: dict):
    items = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir()):
        target = mapping.get(folder.name, folder.name if folder.name in class_to_index else None)
        if target not in class_to_index:
            continue
        for path in list_images(folder):
            items.append((str(path), class_to_index[target]))
    return items


def safe_decode(path):
    try:
        return decode_image(path, max_bytes=0)
    except ValueError:
        return None


def dedupe(train_items, test_items, threshold=6):
    """Drop train images near-duplicating any test image, then within-train duplicates."""
    def hashes(items):
        out = []
        for path, label in items:
            img = safe_decode(path)
            if img is not None:
                out.append((path, label, perceptual_hash(img)))
        return out

    test_h = hashes(test_items)
    train_h = hashes(train_items)
    corrupt = len(train_items) - len(train_h)
    leaked, kept, seen = [], [], []
    test_hashes = [h for _, _, h in test_h]
    within = 0
    for path, label, h in train_h:
        if any(hamming(h, t) <= threshold for t in test_hashes):
            leaked.append(path)
            continue
        if any(hamming(h, s) <= 2 for s in seen):
            within += 1
            continue
        seen.append(h)
        kept.append((path, label))
    test_dups = 0
    for i in range(len(test_hashes)):
        for j in range(i + 1, len(test_hashes)):
            if hamming(test_hashes[i], test_hashes[j]) <= 2:
                test_dups += 1
    report = {
        "train_images_before": len(train_items),
        "train_unreadable_removed": corrupt,
        "train_removed_as_near_duplicate_of_test": len(leaked),
        "train_removed_as_within_train_duplicate": within,
        "train_images_after": len(kept),
        "test_images": len(test_items),
        "test_near_duplicate_pairs_within_test": test_dups,
        "hash": "64-bit dHash; test-leak threshold Hamming<=6, within-train threshold <=2",
        "leaked_examples": leaked[:20],
    }
    return kept, report


def stratified_split(items, val_fraction, rng):
    by_class = defaultdict(list)
    for item in items:
        by_class[item[1]].append(item)
    train, val = [], []
    for label, group in sorted(by_class.items()):
        rng.shuffle(group)
        n_val = max(1, int(round(len(group) * val_fraction))) if len(group) >= 4 else 0
        val.extend(group[:n_val])
        train.extend(group[n_val:])
    return train, val


def build_parts(model):
    base = model.get_layer(BASE_NAME)
    augment = tf.keras.Sequential(
        [model.get_layer(n) for n in ("random_flip", "random_rotation", "random_zoom", "random_contrast")],
        name="augment",
    )
    rescale = model.get_layer("mobilenetv2_preprocessing")
    bottom = tf.keras.Model(base.input, base.get_layer(CUT_LAYER).output, name="bottom")

    # Re-execute the base graph from the cut layer onward with the SAME layer objects,
    # so training the top model updates the original model's weights in place.
    layer_names = [layer.name for layer in base.layers]
    start = layer_names.index(CUT_LAYER) + 1
    cut_shape = base.get_layer(CUT_LAYER).output.shape[1:]
    top_in = tf.keras.Input(shape=cut_shape, name="cut_features")
    tensors = {CUT_LAYER: top_in}
    for layer in base.layers[start:]:
        parents = [p.operation.name for p in layer._inbound_nodes[0].parent_nodes]
        args = [tensors[p] for p in parents]
        tensors[layer.name] = layer(args if len(args) > 1 else args[0])
    x = tensors[base.layers[-1].name]
    x = model.get_layer("global_average_pooling")(x)
    x = model.get_layer("dropout")(x)
    out = model.get_layer("class_probabilities")(x)
    top = tf.keras.Model(top_in, out, name="top")

    for layer in base.layers:
        layer.trainable = False
    for layer in base.layers[start:]:
        if not isinstance(layer, tf.keras.layers.BatchNormalization):
            layer.trainable = True
    model.get_layer("class_probabilities").trainable = True
    return augment, rescale, bottom, top


def extract(items, augment, rescale, bottom, views, batch=32, desc=""):
    """Decode with the app's preprocessing, optionally augment, run the frozen bottom."""
    feats, labels = [], []
    t0 = time.time()
    for v in range(views):
        for i in range(0, len(items), batch):
            chunk = items[i:i + batch]
            arrays, labs = [], []
            for path, label in chunk:
                img = safe_decode(path)
                if img is None:
                    continue
                arrays.append(preprocess_image(img))
                labs.append(label)
            if not arrays:
                continue
            x = tf.convert_to_tensor(np.stack(arrays))
            if v > 0:  # view 0 is the clean image; others are augmented
                x = augment(x, training=True)
            f = bottom(rescale(x), training=False).numpy().astype(np.float16)
            feats.append(f)
            labels.extend(labs)
        print(f"  {desc} view {v + 1}/{views} done ({time.time() - t0:.0f}s)", flush=True)
    return np.concatenate(feats), np.asarray(labels, dtype=np.int32)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--plantdoc-root", required=True, help="Folder containing PlantDoc 'train' and 'test'.")
    parser.add_argument("--plantvillage-root", required=True, help="PlantVillage folder with one subfolder per class.")
    parser.add_argument("--base-model", default=str(MODEL_PATH))
    parser.add_argument("--out", default="models/plant_disease_mobilenetv2_v3_field.keras")
    parser.add_argument("--replay-train-per-class", type=int, default=80)
    parser.add_argument("--replay-val-per-class", type=int, default=30)
    parser.add_argument("--views", type=int, default=4, help="1 clean + (views-1) augmented views per train image.")
    parser.add_argument("--val-fraction", type=float, default=0.15)
    parser.add_argument("--epochs", type=int, default=25)
    parser.add_argument("--lr", type=float, default=5e-5)
    parser.add_argument("--replay-weight", type=float, default=2.0,
                        help="Extra sample-weight multiplier for PlantVillage replay images (limits forgetting).")
    parser.add_argument("--cache", default=None, help="Optional .npz file to save/reuse extracted features.")
    args = parser.parse_args()

    rng = random.Random(SEED)
    tf.keras.utils.set_random_seed(SEED)
    class_names = load_class_names(CLASS_NAMES_PATH)
    class_to_index = {n: i for i, n in enumerate(class_names)}
    model = tf.keras.models.load_model(args.base_model)
    if model.output_shape[-1] != len(class_names):
        raise SystemExit(f"Model outputs {model.output_shape[-1]} classes but class_names.json has {len(class_names)}.")
    if tuple(model.input_shape[1:]) != (224, 224, 3):
        raise SystemExit(f"Unexpected model input shape {model.input_shape}.")
    mapping = json.loads(Path(PLANTDOC_CLASS_MAP_PATH).read_text(encoding="utf-8"))

    pd_root = Path(args.plantdoc_root)
    pd_train_all = load_items(pd_root / "train", mapping, class_to_index)
    pd_test = load_items(pd_root / "test", mapping, class_to_index)
    pd_train_clean, dedup_report = dedupe(pd_train_all, pd_test)
    pd_train, pd_val = stratified_split(pd_train_clean, args.val_fraction, rng)

    pv_root = Path(args.plantvillage_root)
    pv_train, pv_val = [], []
    for name, idx in class_to_index.items():
        folder = pv_root / name
        if not folder.is_dir():
            continue
        imgs = list_images(folder)
        rng.shuffle(imgs)
        pv_val += [(str(p), idx) for p in imgs[:args.replay_val_per_class]]
        pv_train += [(str(p), idx) for p in imgs[args.replay_val_per_class:args.replay_val_per_class + args.replay_train_per_class]]
    print(f"PlantDoc train {len(pd_train)}, val {len(pd_val)}, test(held out) {len(pd_test)}; "
          f"PlantVillage replay train {len(pv_train)}, val {len(pv_val)}")

    augment, rescale, bottom, top = build_parts(model)
    cache = Path(args.cache) if args.cache else None
    if cache and cache.exists():
        z = np.load(cache)
        xt_pd, yt_pd, xt_pv, yt_pv = z["xt_pd"], z["yt_pd"], z["xt_pv"], z["yt_pv"]
        xv_pd, yv_pd, xv_pv, yv_pv = z["xv_pd"], z["yv_pd"], z["xv_pv"], z["yv_pv"]
        print(f"Loaded cached features from {cache}")
    else:
        xt_pd, yt_pd = extract(pd_train, augment, rescale, bottom, args.views, desc="PlantDoc train")
        xt_pv, yt_pv = extract(pv_train, augment, rescale, bottom, max(2, args.views // 2), desc="PlantVillage replay")
        xv_pd, yv_pd = extract(pd_val, augment, rescale, bottom, 1, desc="PlantDoc val")
        xv_pv, yv_pv = extract(pv_val, augment, rescale, bottom, 1, desc="PlantVillage val")
        if cache:
            cache.parent.mkdir(parents=True, exist_ok=True)
            np.savez(cache, xt_pd=xt_pd, yt_pd=yt_pd, xt_pv=xt_pv, yt_pv=yt_pv,
                     xv_pd=xv_pd, yv_pd=yv_pd, xv_pv=xv_pv, yv_pv=yv_pv)

    x_train = np.concatenate([xt_pd, xt_pv])
    y_train = np.concatenate([yt_pd, yt_pv])
    counts = Counter(y_train.tolist())
    n_classes = len(class_names)
    sample_w = np.asarray([len(y_train) / (n_classes * counts[y]) for y in y_train], dtype=np.float32)
    sample_w[len(yt_pd):] *= args.replay_weight
    x_val = np.concatenate([xv_pd, xv_pv])
    y_val = np.concatenate([yv_pd, yv_pv])

    def acc(x, y):
        return float((top.predict(x, batch_size=128, verbose=0).argmax(1) == y).mean())

    before = {"plantdoc_val": acc(xv_pd, yv_pd), "plantvillage_val": acc(xv_pv, yv_pv)}
    print("Before fine-tuning:", before)

    top.compile(optimizer=tf.keras.optimizers.Adam(args.lr),
                loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    callbacks = [
        tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=4, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.3, patience=2, min_lr=1e-6),
    ]
    history = top.fit(
        x_train.astype(np.float32), y_train, sample_weight=sample_w,
        validation_data=(x_val.astype(np.float32), y_val),
        epochs=args.epochs, batch_size=64, shuffle=True, callbacks=callbacks, verbose=2,
    )
    after = {"plantdoc_val": acc(xv_pd, yv_pd), "plantvillage_val": acc(xv_pv, yv_pv)}
    print("After fine-tuning:", after)

    # The top model shares layers with `model`, so the full model now holds the new weights.
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    model.save(out_path)
    reloaded = tf.keras.models.load_model(out_path)
    if reloaded.output_shape[-1] != n_classes:
        raise SystemExit("Saved model failed the class-count check.")

    report = {
        "method": "Partial fine-tuning (MobileNetV2 blocks 14-16 + Conv_1 + head) on PlantDoc train "
                  "plus PlantVillage replay, features cached from block_13_project_BN",
        "base_model": str(args.base_model),
        "output_model": str(out_path),
        "preprocessing": "utils.decode_image (EXIF transpose, RGB) + utils.preprocess_image (PIL bilinear 224x224); "
                         "MobileNetV2 scaling inside the model",
        "deduplication": dedup_report,
        "splits": {
            "plantdoc_train": len(pd_train), "plantdoc_val": len(pd_val), "plantdoc_test_held_out": len(pd_test),
            "plantvillage_replay_train": len(pv_train), "plantvillage_val": len(pv_val),
            "plantdoc_train_per_class": {class_names[k]: v for k, v in sorted(Counter(l for _, l in pd_train).items())},
        },
        "augmented_views_per_plantdoc_image": args.views,
        "learning_rate": args.lr,
        "replay_weight": args.replay_weight,
        "epochs_run": len(history.history["loss"]),
        "history": {k: [float(v) for v in vals] for k, vals in history.history.items()},
        "validation_before": before,
        "validation_after": after,
        "note": "PlantVillage replay/val images were sampled from the public PlantVillage repository and may "
                "overlap the original model's training data, so plantvillage_val is a retention check, "
                "not an independent test. Use evaluate_external.py for the held-out PlantDoc test.",
    }
    report_path = OUTPUT_DIR / f"field_finetune_{out_path.stem}.json"
    save_json(report, report_path)
    print(f"Saved model: {out_path}\nSaved report: {report_path}")


if __name__ == "__main__":
    main()
