"""Dataset verification tools for adding new crops (e.g. arecanut, paddy, ragi).

    python dataset_tools.py report  data/arecanut            # quality / balance / duplicate report
    python dataset_tools.py leakage data/new_train data/new_test   # near-duplicates across two splits

A dataset is an image folder: <root>/<Crop>___<Disease>/<image>.jpg, using the same
"Crop___Disease" naming as models/class_names.json. Every class folder must be
listed in datasets/registry.json with its source and licence before training.
Nothing here invents labels: it only reports problems so a person can fix them.
"""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

from config import ALLOWED_EXTENSIONS, OUTPUT_DIR, ROOT_DIR
from utils import decode_image, file_sha256, hamming, perceptual_hash, save_json

REGISTRY_PATH = ROOT_DIR / "datasets" / "registry.json"


def scan(root: Path):
    rows, unreadable = [], []
    for class_dir in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        for path in sorted(class_dir.rglob("*")):
            if not path.is_file() or path.suffix.lower() not in ALLOWED_EXTENSIONS:
                continue
            try:
                img = decode_image(path, max_bytes=0)
            except ValueError as exc:
                unreadable.append({"path": str(path), "reason": str(exc)})
                continue
            rows.append({"path": str(path), "label": class_dir.name, "w": img.size[0], "h": img.size[1],
                         "sha256": file_sha256(path), "dhash": perceptual_hash(img)})
    return rows, unreadable


def near_duplicates(rows_a, rows_b=None, threshold=4):
    pairs = []
    rows_b = rows_b if rows_b is not None else rows_a
    same = rows_b is rows_a
    for i, a in enumerate(rows_a):
        for j, b in enumerate(rows_b):
            if same and j <= i:
                continue
            if hamming(a["dhash"], b["dhash"]) <= threshold:
                pairs.append({"a": a["path"], "b": b["path"], "same_label": a["label"] == b["label"],
                              "exact": a["sha256"] == b["sha256"]})
    return pairs


def check_registry(labels):
    if not REGISTRY_PATH.exists():
        return {"status": "missing", "unregistered": sorted(labels)}
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    registered = {c["class_name"] for src in reg.get("sources", []) for c in src.get("classes", [])}
    return {"status": "ok", "unregistered": sorted(set(labels) - registered)}


def report(root: Path):
    rows, unreadable = scan(root)
    counts = Counter(r["label"] for r in rows)
    by_sha = defaultdict(list)
    for r in rows:
        by_sha[r["sha256"]].append(r)
    exact_dups = [[x["path"] for x in group] for group in by_sha.values() if len(group) > 1]
    conflicting = [[x["path"] + " -> " + x["label"] for x in group] for group in by_sha.values()
                   if len({x["label"] for x in group}) > 1]
    near = near_duplicates(rows)
    small = [r["path"] for r in rows if min(r["w"], r["h"]) < 128]
    n_max, n_min = (max(counts.values()), min(counts.values())) if counts else (0, 0)
    result = {
        "dataset": str(root),
        "images_readable": len(rows),
        "images_unreadable": len(unreadable),
        "classes": dict(sorted(counts.items())),
        "imbalance_ratio_max_over_min": round(n_max / n_min, 2) if n_min else None,
        "exact_duplicate_groups": len(exact_dups),
        "same_image_with_different_labels": conflicting[:50],
        "near_duplicate_pairs": len(near),
        "near_duplicate_examples": near[:50],
        "images_smaller_than_128px": len(small),
        "unreadable_examples": unreadable[:50],
        "registry_check": check_registry(counts),
        "class_name_format_ok": all("___" in c for c in counts),
    }
    out = OUTPUT_DIR / f"dataset_report_{root.name}.json"
    save_json(result, out)
    print(json.dumps({k: v for k, v in result.items() if not k.endswith("examples")}, indent=2, ensure_ascii=False))
    print(f"Saved: {out}")
    return result


def leakage(train_root: Path, test_root: Path):
    a, _ = scan(train_root)
    b, _ = scan(test_root)
    pairs = near_duplicates(a, b, threshold=6)
    out = OUTPUT_DIR / f"leakage_{train_root.name}_vs_{test_root.name}.json"
    save_json({"train": str(train_root), "test": str(test_root), "near_duplicate_pairs": pairs}, out)
    print(f"{len(pairs)} near-duplicate pairs across splits. Saved: {out}")
    return pairs


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("report")
    r.add_argument("root")
    lk = sub.add_parser("leakage")
    lk.add_argument("train_root")
    lk.add_argument("test_root")
    args = parser.parse_args()
    if args.cmd == "report":
        report(Path(args.root))
    else:
        leakage(Path(args.train_root), Path(args.test_root))


if __name__ == "__main__":
    main()
