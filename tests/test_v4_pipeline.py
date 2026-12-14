from pathlib import Path
from PIL import Image
from scripts.prepare_v4_datasets import scan_class_folder, write_inventory


def test_prepare_v4_datasets_scans_and_detects_corrupt(tmp_path: Path):
    cls_dir = tmp_path / "Arecanut___healthy"
    cls_dir.mkdir(parents=True)
    valid_img = cls_dir / "valid.jpg"
    Image.new("RGB", (64, 64), color=(34, 139, 34)).save(valid_img)

    corrupt_img = cls_dir / "corrupt.jpg"
    corrupt_img.write_bytes(b"not-an-image")

    classes, corrupted = scan_class_folder(tmp_path)
    assert len(classes["Arecanut___healthy"]) == 1
    assert len(corrupted) == 1

    out_csv = tmp_path / "inventory.csv"
    write_inventory(classes, out_csv)
    assert out_csv.exists()
    assert "Arecanut___healthy,1" in out_csv.read_text(encoding="utf-8")
