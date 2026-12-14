"""Reproducible dataset preparation, deduplication, and inventory for Krushi AI v4.

Usage:
    python scripts/prepare_v4_datasets.py --data-root /path/to/datasets --out-dir data_v4
"""

from __future__ import annotations

import argparse
import csv
import json
from collections import Counter
from pathlib import Path
from typing import Dict, List, Tuple

from PIL import Image

from utils import perceptual_hash


def is_valid_image(path: Path) -> bool:
    try:
        with Image.open(path) as img:
            img.verify()
        return True
    except Exception:
        return False


def scan_class_folder(root: Path) -> Tuple[Dict[str, List[Path]], List[Path]]:
    classes: Dict[str, List[Path]] = {}
    corrupted: List[Path] = []
    exts = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
    for class_dir in sorted(p for p in root.iterdir() if p.is_dir()):
        valid_files: List[Path] = []
        for f in sorted(class_dir.rglob("*")):
            if f.is_file() and f.suffix.lower() in exts:
                if is_valid_image(f):
                    valid_files.append(f)
                else:
                    corrupted.append(f)
        classes[class_dir.name] = valid_files
    return classes, corrupted


def deduplicate_against_test(
    train_files: List[Path], test_hashes: List[int], threshold: int = 6
) -> Tuple[List[Path], int]:
    kept: List[Path] = []
    removed = 0
    for f in train_files:
        try:
            with Image.open(f) as img:
                h = perceptual_hash(img.convert("RGB"))
            if any((h ^ th).bit_count() <= threshold for th in test_hashes):
                removed += 1
            else:
                kept.append(f)
        except Exception:
            removed += 1
    return kept, removed


def write_inventory(classes: Dict[str, List[Path]], out_csv: Path) -> None:
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["class_name", "image_count"])
        for cls_name, files in sorted(classes.items()):
            writer.writerow([cls_name, len(files)])


def main() -> None:
    parser = argparse.ArgumentParser(description="Prepare and audit datasets for Krushi AI v4")
    parser.add_argument("--data-root", type=Path, required=True, help="Root folder with class subdirectories")
    parser.add_argument("--inventory-csv", type=Path, default=Path("reports/crop_dataset_inventory.csv"))
    args = parser.parse_args()

    if not args.data_root.exists():
        raise FileNotFoundError(f"Dataset root not found: {args.data_root}")

    classes, corrupted = scan_class_folder(args.data_root)
    write_inventory(classes, args.inventory_csv)
    summary = {
        "total_classes": len(classes),
        "total_valid_images": sum(len(v) for v in classes.values()),
        "corrupted_images": len(corrupted),
        "inventory_csv": str(args.inventory_csv),
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
