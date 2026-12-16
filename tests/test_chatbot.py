"""Chatbot: language handling, retrieval grounding, missing keys, provider calls (mocked), safety."""
import io
import json
import logging
import urllib.error

import pytest

import chatbot

SCAN_DISEASE = {"name": "Tomato___Late_blight", "crop": "Tomato", "disease": "Late blight",
                "confidence": 0.93, "status": "disease", "warnings": []}
SCAN_LOW = {**SCAN_DISEASE, "confidence": 0.41, "status": "uncertain", "warnings": ["low_confidence"]}


@pytest.fixture(autouse=True)
def no_keys(monkeypatch):
    for var in ("GEMINI_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(var, raising=False)
    monkeypatch.setattr(chatbot, "AI_PROVIDER", "gemini")


def test_language_detection():
    assert chatbot.detect_language("How do I control blast?") == "en"
    assert chatbot.detect_language("ಅಡಿಕೆ ಕೊಳೆ ರೋಗಕ್ಕೆ ಏನು ಮಾಡಬೇಕು?") == "kn"
    assert chatbot.detect_language("123 ?", default="kn") == "kn"


def test_knowledge_base_integrity():
    kb = chatbot.load_knowledge_base()
    assert len(kb["diseases"]) >= 20
    for e in kb["diseases"]:
        assert e["crop"] in kb["crops"]
        for lang in ("en", "kn"):
            assert e["name"][lang]
        for src in e["sources"] + [s for c in e["chemical"] for s in c["sources"]]:
            assert src in kb["sources"], (e["id"], src)
        # every chemical recommendation must be sourced and bilingual
        for chem in e["chemical"]:
            assert chem["sources"] and chem["en"] and chem["kn"]
        if e["verification"] == "not_verified":
            assert not e["chemical"]
    for crop in ["arecanut", "rice", "ragi", "coconut", "black_pepper", "coffee", "banana", "mango",
                 "chilli", "groundnut", "sugarcane", "turmeric"]:
        assert any(e["crop"] == crop for e in kb["diseases"]), crop


def test_missing_key_uses_knowledge_base_with_setup_note():
    status = chatbot.provider_status()
    assert status == {"provider": "gemini", "configured": False, "reason": "missing_key"}
    reply = chatbot.answer("How do I control koleroga in arecanut?")
    assert reply.mode == "knowledge_base"
    assert "Bordeaux" in reply.text and "CPCRI" in reply.text
    assert "not configured" in reply.text


def test_placeholder_key_is_treated_as_missing(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY_HERE")
    assert chatbot.provider_status()["configured"] is False


def test_kannada_question_gets_kannada_answer():
    reply = chatbot.answer("ಅಡಿಕೆ ಎಲೆ ಚುಕ್ಕೆ ರೋಗಕ್ಕೆ ಚಿಕಿತ್ಸೆ ಏನು?")
    assert reply.language == "kn"
    assert "ಅಡಿಕೆ" in reply.text and "ಪ್ರೊಪಿಕೊನಜೋಲ್" in reply.text


def test_english_answers_for_priority_crops():
    for q, expect in [("paddy blast symptoms", "grey centre"), ("ragi blast", "resistant"),
                      ("coffee leaf rust spray", "Coffee Board"), ("banana sigatoka control", "Carbendazim"),
                      ("mango powdery mildew", "sulphur"), ("sugarcane red rot", "setts"),
                      ("turmeric leaf blotch", "IISR"), ("coconut bud rot", "Bordeaux paste")]:
        assert expect in chatbot.answer(q).text, q


def test_scan_context_is_used_for_follow_up_question():
    reply = chatbot.answer("What treatment should I follow?", scan_prediction=SCAN_DISEASE)
    assert "Tomato" in reply.text and "93%" in reply.text


def test_low_confidence_scan_asks_for_clearer_photo():
    reply = chatbot.answer("What treatment should I follow?", scan_prediction=SCAN_LOW)
    assert "clearer" in reply.text and "41%" in reply.text
    assert "Recommended care" not in reply.text


def test_unknown_or_ambiguous_questions_do_not_invent_answers():
    assert "Which crop" in chatbot.answer("my cotton has wilt").text  # asks instead of guessing banana
    unverified = chatbot.answer("arecanut stem bleeding treatment").text
    assert "do not have verified information" in unverified
    assert "Bordeaux" not in unverified
    assert "Which crop" in chatbot.answer("hello").text


class _FakeResp(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_gemini_call_is_server_side_and_grounded(monkeypatch, caplog):
    secret = "test-secret-key-123"
    monkeypatch.setenv("GEMINI_API_KEY", secret)
    captured = {}

    def fake_urlopen(req, timeout):
        captured["url"] = req.full_url
        captured["headers"] = dict(req.header_items())
        captured["body"] = json.loads(req.data)
        payload = {"candidates": [{"content": {"parts": [{"text": "Use 1% Bordeaux mixture (CPCRI)."}]}}]}
        return _FakeResp(json.dumps(payload).encode())

    monkeypatch.setattr(chatbot.urllib.request, "urlopen", fake_urlopen)
    with caplog.at_level(logging.DEBUG):
        reply = chatbot.answer("arecanut fruit rot control", scan_prediction=SCAN_DISEASE)
    assert reply.mode == "ai" and "Bordeaux" in reply.text
    assert captured["url"] == (
        "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent"
    )
    assert secret not in captured["url"]  # key travels in a header, not the URL
    assert captured["headers"].get("X-goog-api-key") == secret
    prompt = captured["body"]["contents"][-1]["parts"][0]["text"]
    assert "arecanut_fruit_rot" in prompt and "Tomato___Late_blight" in prompt
    assert "Never invent" in captured["body"]["systemInstruction"]["parts"][0]["text"]
    assert secret not in caplog.text


def test_provider_failure_falls_back_without_leaking_key(monkeypatch, caplog):
    secret = "another-secret"
    monkeypatch.setenv("GEMINI_API_KEY", secret)

    def boom(req, timeout):
        raise urllib.error.HTTPError(req.full_url, 401, "Unauthorized", {}, None)

    monkeypatch.setattr(chatbot.urllib.request, "urlopen", boom)
    with caplog.at_level(logging.DEBUG):
        reply = chatbot.answer("coconut bud rot")
    assert reply.mode == "knowledge_base_fallback"
    assert "could not be reached" in reply.text and "Bordeaux" in reply.text
    assert secret not in caplog.text and secret not in reply.text


def test_openai_requires_explicit_model(monkeypatch):
    monkeypatch.setattr(chatbot, "AI_PROVIDER", "openai")
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test")
    monkeypatch.setattr(chatbot, "OPENAI_MODEL", "")
    assert chatbot.provider_status()["reason"] == "missing_model"


def test_no_key_hardcoded_in_source():
    import re
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    for path in list(root.glob("*.py")) + [root / ".env.example"]:
        text = path.read_text(encoding="utf-8")
        assert not re.search(r"AIza[0-9A-Za-z_\-]{30,}", text), path
        assert not re.search(r"sk-[A-Za-z0-9]{20,}", text), path
