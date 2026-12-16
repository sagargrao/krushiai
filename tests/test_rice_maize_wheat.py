import json
from pathlib import Path


def test_crop_disease_class_mapping_structure():
    data = json.loads(Path("CROP_DISEASE_CLASS_MAPPING.json").read_text(encoding="utf-8"))
    assert "maize" in data["crops"]
    assert "rice" in data["crops"]
    assert "wheat" in data["crops"]
    assert data["crops"]["maize"]["status"] == "trained_in_v3"
    assert len(data["crops"]["maize"]["classes"]) == 4
    assert len(data["crops"]["rice"]["classes"]) == 9
    assert len(data["crops"]["wheat"]["classes"]) == 6


def test_crop_treatment_knowledge_bilingual_and_sourced():
    kb = json.loads(Path("CROP_TREATMENT_KNOWLEDGE.json").read_text(encoding="utf-8"))
    entries = kb["entries"]
    assert len(entries) >= 6
    crops_covered = {e["crop"] for e in entries}
    assert {"Rice (Paddy)", "Maize (Corn)", "Wheat"}.issubset(crops_covered)
    for e in entries:
        assert e["disease_en"] and e["disease_kn"]
        assert e["symptoms_en"] and e["symptoms_kn"]
        assert e["management_en"] and e["management_kn"]
        assert e["source_url"].startswith("https://")
