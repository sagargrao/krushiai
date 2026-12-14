"""KrishiAI agricultural assistant (retrieval-grounded, bilingual EN/KN).

Pipeline for every question:
1. Detect the language (Kannada script -> "kn", else "en"; the UI language is the fallback).
2. Retrieve the most relevant entries from the structured knowledge base
   (knowledge/karnataka_knowledge_base.json) and, when a scan result exists,
   the guidance for the detected model class (i18n.treatment_for).
3. If an AI provider key is configured, send ONLY the retrieved context, the
   latest scan result and short chat history to the provider from the server
   side, with strict grounding instructions.
4. Without a key (or if the provider fails) answer directly from the retrieved
   knowledge-base entries, so the assistant still works offline.

Keys are read from environment variables only and are never logged, echoed or
sent to the browser.
"""
from __future__ import annotations

import json
import logging
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

from config import (
    AI_PROVIDER,
    AI_TIMEOUT_SECONDS,
    CONFIDENCE_THRESHOLD,
    GEMINI_MODEL,
    KEY_PLACEHOLDERS,
    KNOWLEDGE_BASE_PATH,
    OPENAI_MODEL,
)

logger = logging.getLogger("krishiai.chatbot")

KANNADA_RE = re.compile(r"[ಀ-೿]")
TOKEN_RE = re.compile(r"[a-z0-9]+|[ಀ-೿]+")

INTENT_WORDS = {
    "symptoms": ["symptom", "sign", "look", "identify", "recognise", "recognize", "what is", "ಲಕ್ಷಣ", "ಗುರುತ", "ಹೇಗೆ ಕಾಣ"],
    "causes": ["why", "cause", "reason", "occur", "spread", "ಏಕೆ", "ಯಾಕೆ", "ಕಾರಣ", "ಹರಡ"],
    "treatment": ["treat", "control", "cure", "spray", "medicine", "fungicide", "pesticide", "manage", "remedy",
                  "what should i do", "ಚಿಕಿತ್ಸೆ", "ಔಷಧ", "ನಿಯಂತ್ರ", "ಸಿಂಪಡ", "ಏನು ಮಾಡ", "ಪರಿಹಾರ"],
    "prevention": ["prevent", "avoid", "stop", "protect", "future", "improve", "health", "ತಡೆ", "ಮುನ್ನೆಚ್ಚರಿಕೆ", "ರಕ್ಷಿ", "ಆರೋಗ್ಯ"],
    "expert": ["expert", "officer", "contact", "help", "spread", "worse", "kvk", "ತಜ್ಞ", "ಅಧಿಕಾರಿ", "ಸಂಪರ್ಕ", "ಹೆಚ್ಚಾ"],
}

LABELS = {
    "en": {
        "symptoms": "Symptoms", "causes": "Cause", "prevention": "Prevention", "cultural": "Field practices",
        "biological": "Biological option", "chemical": "Published treatment", "care": "Recommended care", "expert": "When to contact an expert",
        "sources": "Sources", "photo": "Photo note",
        "label_note": "Check the product label, crop registration and local Agriculture/Horticulture Department or KVK advice before using any chemical.",
        "not_verified": "I do not have verified information about {name} yet.",
        "no_match": "I could not find this in my verified knowledge base. Please tell me the crop name and what you see on the plant (leaves, fruit, stem or roots), or contact your nearest Raitha Samparka Kendra / Krishi Vigyan Kendra.",
        "scan_low": "Your last scan was only {conf:.0f}% confident, so it may be wrong. Please upload a clearer, closer photo of a single leaf in daylight, or show the plant to an agricultural expert before treating it.",
        "scan_ctx": "Based on your last scan: {crop} - {disease} ({conf:.0f}% model confidence).",
        "scan_healthy": "Your last scan looked healthy ({conf:.0f}% confidence). Keep monitoring the crop weekly.",
        "kb_mode": "(Answer from the KrishiAI knowledge base. The AI assistant is not configured.)",
        "fallback_err": "(The AI service could not be reached, so this answer comes from the KrishiAI knowledge base.)",
        "model_note": "Note: KrishiAI's image model cannot detect this disease from a photo yet.",
        "existing_src": "KrishiAI general guidance (educational, not crop-label advice)",
        "ask_crop": "Which crop is this about? For example: arecanut, paddy, ragi, coconut, coffee, tomato.",
    },
    "kn": {
        "symptoms": "ಲಕ್ಷಣಗಳು", "causes": "ಕಾರಣ", "prevention": "ತಡೆಗಟ್ಟುವಿಕೆ", "cultural": "ಕೃಷಿ ಕ್ರಮಗಳು",
        "biological": "ಜೈವಿಕ ಆಯ್ಕೆ", "chemical": "ಪ್ರಕಟಿತ ಚಿಕಿತ್ಸೆ", "care": "ಶಿಫಾರಸು ಮಾಡಿದ ಆರೈಕೆ", "expert": "ತಜ್ಞರನ್ನು ಯಾವಾಗ ಸಂಪರ್ಕಿಸಬೇಕು",
        "sources": "ಮೂಲಗಳು", "photo": "ಫೋಟೋ ಸೂಚನೆ",
        "label_note": "ಯಾವುದೇ ರಾಸಾಯನಿಕ ಬಳಸುವ ಮೊದಲು ಉತ್ಪನ್ನದ ಲೇಬಲ್, ಬೆಳೆ ನೋಂದಣಿ ಮತ್ತು ಸ್ಥಳೀಯ ಕೃಷಿ/ತೋಟಗಾರಿಕೆ ಇಲಾಖೆ ಅಥವಾ ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರದ ಸಲಹೆ ಪರಿಶೀಲಿಸಿ.",
        "not_verified": "{name} ಬಗ್ಗೆ ನನ್ನ ಬಳಿ ಇನ್ನೂ ದೃಢೀಕೃತ ಮಾಹಿತಿ ಇಲ್ಲ.",
        "no_match": "ಇದು ನನ್ನ ದೃಢೀಕೃತ ಮಾಹಿತಿ ಭಂಡಾರದಲ್ಲಿ ಸಿಗಲಿಲ್ಲ. ದಯವಿಟ್ಟು ಬೆಳೆಯ ಹೆಸರು ಮತ್ತು ಗಿಡದಲ್ಲಿ (ಎಲೆ, ಕಾಯಿ, ಕಾಂಡ ಅಥವಾ ಬೇರು) ಏನು ಕಾಣುತ್ತಿದೆ ಎಂದು ತಿಳಿಸಿ, ಅಥವಾ ಹತ್ತಿರದ ರೈತ ಸಂಪರ್ಕ ಕೇಂದ್ರ / ಕೃಷಿ ವಿಜ್ಞಾನ ಕೇಂದ್ರವನ್ನು ಸಂಪರ್ಕಿಸಿ.",
        "scan_low": "ನಿಮ್ಮ ಕೊನೆಯ ಸ್ಕ್ಯಾನ್‌ನ ವಿಶ್ವಾಸ ಕೇವಲ {conf:.0f}%, ಆದ್ದರಿಂದ ಅದು ತಪ್ಪಾಗಿರಬಹುದು. ಹಗಲು ಬೆಳಕಿನಲ್ಲಿ ಒಂದೇ ಎಲೆಯ ಹೆಚ್ಚು ಸ್ಪಷ್ಟ ಫೋಟೋ ಅಪ್‌ಲೋಡ್ ಮಾಡಿ, ಅಥವಾ ಚಿಕಿತ್ಸೆಗೂ ಮುನ್ನ ಕೃಷಿ ತಜ್ಞರಿಗೆ ತೋರಿಸಿ.",
        "scan_ctx": "ನಿಮ್ಮ ಕೊನೆಯ ಸ್ಕ್ಯಾನ್ ಆಧಾರದಲ್ಲಿ: {crop} - {disease} (ಮಾದರಿ ವಿಶ್ವಾಸ {conf:.0f}%).",
        "scan_healthy": "ನಿಮ್ಮ ಕೊನೆಯ ಸ್ಕ್ಯಾನ್ ಆರೋಗ್ಯಕರವಾಗಿ ಕಂಡಿತು ({conf:.0f}% ವಿಶ್ವಾಸ). ಪ್ರತಿ ವಾರ ಬೆಳೆಯನ್ನು ಗಮನಿಸುತ್ತಿರಿ.",
        "kb_mode": "(KrishiAI ಮಾಹಿತಿ ಭಂಡಾರದಿಂದ ಉತ್ತರ. AI ಸಹಾಯಕವನ್ನು ಇನ್ನೂ ಹೊಂದಿಸಿಲ್ಲ.)",
        "fallback_err": "(AI ಸೇವೆ ಲಭ್ಯವಾಗಲಿಲ್ಲ, ಆದ್ದರಿಂದ ಈ ಉತ್ತರ KrishiAI ಮಾಹಿತಿ ಭಂಡಾರದಿಂದ ಬಂದಿದೆ.)",
        "model_note": "ಸೂಚನೆ: KrishiAI ಚಿತ್ರ ಮಾದರಿ ಈ ರೋಗವನ್ನು ಫೋಟೋದಿಂದ ಇನ್ನೂ ಗುರುತಿಸಲಾರದು.",
        "existing_src": "KrishiAI ಸಾಮಾನ್ಯ ಮಾರ್ಗದರ್ಶನ (ಶೈಕ್ಷಣಿಕ, ಲೇಬಲ್ ಸಲಹೆ ಅಲ್ಲ)",
        "ask_crop": "ಇದು ಯಾವ ಬೆಳೆಯ ಬಗ್ಗೆ? ಉದಾ: ಅಡಿಕೆ, ಭತ್ತ, ರಾಗಿ, ತೆಂಗು, ಕಾಫಿ, ಟೊಮೇಟೊ.",
    },
}


# ---------------------------------------------------------------------------
# Configuration helpers (never expose the key)
# ---------------------------------------------------------------------------
def _key_for(provider: str) -> str:
    env = {"gemini": "GEMINI_API_KEY", "openai": "OPENAI_API_KEY"}.get(provider)
    value = (os.getenv(env, "") if env else "").strip()
    return "" if value in KEY_PLACEHOLDERS else value


def provider_status() -> dict:
    """Return {'provider', 'configured', 'reason'} without revealing secrets."""
    provider = AI_PROVIDER
    if provider not in ("gemini", "openai"):
        return {"provider": provider, "configured": False, "reason": "unsupported_provider"}
    if not _key_for(provider):
        return {"provider": provider, "configured": False, "reason": "missing_key"}
    if provider == "openai" and not OPENAI_MODEL:
        return {"provider": provider, "configured": False, "reason": "missing_model"}
    return {"provider": provider, "configured": True, "reason": ""}


def detect_language(text: str, default: str = "en") -> str:
    if KANNADA_RE.search(text or ""):
        return "kn"
    if re.search(r"[A-Za-z]", text or ""):
        return "en"
    return default


# ---------------------------------------------------------------------------
# Knowledge base & retrieval
# ---------------------------------------------------------------------------
@lru_cache(maxsize=4)
def load_knowledge_base(path: str = str(KNOWLEDGE_BASE_PATH)) -> dict:
    with Path(path).open(encoding="utf-8") as f:
        kb = json.load(f)
    for entry in kb["diseases"]:
        crop = kb["crops"][entry["crop"]]
        words = [entry["id"].replace("_", " "), entry["name"]["en"], entry["name"]["kn"], entry.get("pathogen", ""),
                 crop["en"], crop["kn"], *crop.get("aliases", []), *entry.get("aliases", [])]
        entry["_crop_tokens"] = set(TOKEN_RE.findall(" ".join([crop["en"], crop["kn"], *crop.get("aliases", [])]).lower()))
        entry["_disease_tokens"] = set(TOKEN_RE.findall(" ".join(
            [entry["name"]["en"], entry["name"]["kn"], entry.get("pathogen", ""), *entry.get("aliases", [])]).lower()))
        entry["_tokens"] = set(TOKEN_RE.findall(" ".join(words).lower()))
    return kb


STOPWORDS = {"the", "a", "an", "is", "my", "of", "in", "on", "and", "or", "to", "for", "what", "how", "do", "i",
             "it", "this", "that", "leaf", "leaves", "plant", "crop", "disease", "with", "are", "can", "should",
             "ಎಲೆ", "ರೋಗ", "ನನ್ನ", "ಏನು", "ಹೇಗೆ", "ಬೆಳೆ", "ಗಿಡ"}


def _query_tokens(text: str) -> set:
    return {t for t in TOKEN_RE.findall((text or "").lower()) if t not in STOPWORDS and len(t) > 1}


def _prefix_hits(query: set, vocab: set) -> int:
    """Count query tokens that match vocabulary tokens exactly or by a shared prefix (handles Kannada suffixes)."""
    hits = 0
    for q in query:
        for v in vocab:
            if q == v or (len(q) >= 3 and len(v) >= 3 and (q.startswith(v) or v.startswith(q))):
                hits += 1
                break
    return hits


def retrieve(question: str, scan: dict | None = None, k: int = 3, kb: dict | None = None) -> list:
    """Return up to k knowledge-base entries ranked by keyword overlap with the question.

    If the question names a crop, only entries for that crop are returned. If it names
    no crop, disease-name matches are returned only when they all belong to one crop;
    otherwise the caller asks which crop is meant (see ambiguous_matches()).
    """
    kb = kb or load_knowledge_base()
    q = _query_tokens(question)
    scored = []
    for entry in kb["diseases"]:
        crop_hits = _prefix_hits(q, entry["_crop_tokens"])
        disease_hits = _prefix_hits(q, entry["_disease_tokens"])
        if not crop_hits and not disease_hits:
            continue
        score = 3 * crop_hits + 2 * disease_hits + (1 if entry["verification"] == "source_verified" else 0)
        if crop_hits and disease_hits:
            score += 4
        scored.append((score, crop_hits, entry))
    if any(c for _, c, _ in scored):
        scored = [s for s in scored if s[1]]
    elif len({e["crop"] for _, _, e in scored}) > 1:
        return []
    scored.sort(key=lambda s: -s[0])
    if scored:
        top_score = scored[0][0]
        scored = [s for s in scored if s[0] >= max(3, top_score - 3)]
    return [e for _, _, e in scored[:k]]


def ambiguous_matches(question: str, kb: dict | None = None) -> list:
    """Disease-name matches across several crops when no crop was named."""
    kb = kb or load_knowledge_base()
    q = _query_tokens(question)
    if any(_prefix_hits(q, e["_crop_tokens"]) for e in kb["diseases"]):
        return []
    return [e for e in kb["diseases"] if _prefix_hits(q, e["_disease_tokens"])]


@lru_cache(maxsize=1)
def _model_class_index():
    from config import CLASS_NAMES_PATH
    from utils import load_class_names

    try:
        names = load_class_names(CLASS_NAMES_PATH)
    except (OSError, ValueError):
        return []
    synonyms = {"corn": "maize ಮೆಕ್ಕೆಜೋಳ ಜೋಳ", "tomato": "ಟೊಮೇಟೊ ಟೊಮ್ಯಾಟೊ", "potato": "ಆಲೂಗಡ್ಡೆ",
                "grape": "ದ್ರಾಕ್ಷಿ", "apple": "ಸೇಬು", "pepper": "capsicum ದೊಡ್ಡ ಮೆಣಸಿನಕಾಯಿ"}
    index = []
    for raw in names:
        crop, _, disease = raw.partition("___")
        crop_text = crop.replace("_", " ").replace(",", " ").replace("(", " ").replace(")", " ").lower()
        extra = " ".join(v for key, v in synonyms.items() if key in crop_text)
        from i18n import disease_label

        kn_disease = disease_label(raw, lang="kn").split(" — ")[-1]
        index.append((raw, _query_tokens(crop_text + " " + extra),
                      _query_tokens(disease.replace("_", " ") + " " + kn_disease)))
    return index


def retrieve_model_class(question: str) -> str | None:
    """Best matching trained model class when the question names its crop AND disease."""
    q = _query_tokens(question)
    best, best_score = None, 0
    for raw, crop_t, disease_t in _model_class_index():
        if "healthy" in raw.lower():
            continue
        c, d = _prefix_hits(q, crop_t), _prefix_hits(q, disease_t)
        if c and d and c + d > best_score:
            best, best_score = raw, c + d
    return best


def detect_intents(question: str) -> list:
    text = (question or "").lower()
    found = [name for name, words in INTENT_WORDS.items() if any(w in text for w in words)]
    return found or ["symptoms", "causes", "treatment", "prevention", "expert"]


# ---------------------------------------------------------------------------
# Scan context
# ---------------------------------------------------------------------------
@dataclass
class ScanContext:
    raw_class: str
    crop: str
    disease: str
    confidence: float
    status: str
    warnings: list = field(default_factory=list)

    @classmethod
    def from_prediction(cls, pred: dict | None):
        if not pred:
            return None
        return cls(pred.get("name", ""), pred.get("crop", ""), pred.get("disease", ""),
                   float(pred.get("confidence", 0.0)), pred.get("status", ""), list(pred.get("warnings", [])))

    @property
    def low_confidence(self) -> bool:
        return self.confidence < CONFIDENCE_THRESHOLD or self.status == "uncertain"

    @property
    def healthy(self) -> bool:
        return "healthy" in self.raw_class.lower()


def _scan_guidance(scan: ScanContext, lang: str) -> dict:
    from i18n import TRANSLATIONS, treatment_for

    return treatment_for(scan.raw_class, lang=lang, no_specific_msg=TRANSLATIONS[lang]["no_specific"])


def _scan_mentioned_or_implied(question: str, scan: ScanContext | None, entries: list) -> bool:
    """Use the scan as context unless the question is clearly about a different crop in the KB."""
    if scan is None:
        return False
    if not entries:
        return True
    q = _query_tokens(question)
    scan_tokens = _query_tokens(scan.crop + " " + scan.disease)
    return bool(q & scan_tokens)


# ---------------------------------------------------------------------------
# Knowledge-base answer (no AI key required, fully deterministic)
# ---------------------------------------------------------------------------
def _entry_text(entry: dict, intents: list, lang: str, kb: dict) -> str:
    L = LABELS[lang]
    crop = kb["crops"][entry["crop"]][lang]
    lines = [f"**{crop} - {entry['name'][lang]}**"]
    if entry["verification"] == "not_verified":
        lines.append(L["not_verified"].format(name=entry["name"][lang]))
        lines.append(entry["expert_when"][lang])
        return "\n\n".join(lines)
    if not entry.get("detectable_by_model", False):
        lines.append(f"_{L['model_note']} {entry.get('photo_note', {}).get(lang, '')}_")
    if "symptoms" in intents and entry["symptoms"][lang]:
        lines.append(f"**{L['symptoms']}:** {entry['symptoms'][lang]}")
    if "causes" in intents and entry["causes"][lang]:
        lines.append(f"**{L['causes']}:** {entry['causes'][lang]}")
    if "prevention" in intents or "treatment" in intents:
        if entry["prevention"][lang]:
            lines.append(f"**{L['prevention']}:** {entry['prevention'][lang]}")
        if entry["cultural"][lang]:
            lines.append(f"**{L['cultural']}:** {entry['cultural'][lang]}")
    if "treatment" in intents or "prevention" in intents:
        if entry["biological"][lang]:
            lines.append(f"**{L['biological']}:** {entry['biological'][lang]}")
    if "treatment" in intents:
        for chem in entry["chemical"]:
            lines.append(f"**{L['chemical']}:** {chem[lang]}")
        if entry["chemical"]:
            lines.append(f"_{L['label_note']}_")
    if entry["expert_when"][lang]:
        lines.append(f"**{L['expert']}:** {entry['expert_when'][lang]}")
    if entry["sources"]:
        refs = "; ".join(f"[{kb['sources'][s]['publisher']}]({kb['sources'][s]['url']})" for s in entry["sources"])
        lines.append(f"**{L['sources']}:** {refs}")
    return "\n\n".join(lines)


def _scan_text(scan: ScanContext, intents: list, lang: str, from_scan: bool = True) -> str:
    from i18n import disease_label

    L = LABELS[lang]
    if from_scan and scan.low_confidence:
        return L["scan_low"].format(conf=scan.confidence * 100)
    if from_scan and scan.healthy:
        return L["scan_healthy"].format(conf=scan.confidence * 100)
    guide = _scan_guidance(scan, lang)
    label = disease_label(scan.raw_class, lang=lang)
    crop_label, disease_label_text = label.split(" — ")[0], label.split(" — ")[-1]
    if from_scan:
        lines = [L["scan_ctx"].format(crop=crop_label, disease=disease_label_text, conf=scan.confidence * 100)]
    else:
        lines = [f"**{crop_label} - {disease_label_text}**"]
    if "symptoms" in intents:
        lines.append(f"**{L['symptoms']}:** {guide['symptoms']}")
    if "causes" in intents:
        lines.append(f"**{L['causes']}:** {guide['causes']}")
    if "treatment" in intents:
        lines.append(f"**{L['care']}:** {guide['treatment']}")
    if "prevention" in intents or "treatment" in intents:
        lines.append(f"**{L['prevention']}:** {guide['prevention']}")
    lines.append(f"_{L['existing_src']}. {L['label_note']}_")
    return "\n\n".join(lines)


def knowledge_answer(question: str, lang: str, scan: ScanContext | None = None) -> str:
    kb = load_knowledge_base()
    entries = retrieve(question, scan, kb=kb)
    intents = detect_intents(question)
    parts = []
    if _scan_mentioned_or_implied(question, scan, entries):
        parts.append(_scan_text(scan, intents, lang))
    elif not entries:
        model_class = retrieve_model_class(question)
        if model_class:
            parts.append(_scan_text(ScanContext(model_class, "", "", 1.0, "disease"), intents, lang, from_scan=False))
    for entry in entries[:2]:
        parts.append(_entry_text(entry, intents, lang, kb))
    if not parts:
        options = ambiguous_matches(question, kb)
        if options:
            names = ", ".join(f"{kb['crops'][e['crop']][lang]} - {e['name'][lang]}" for e in options[:6])
            parts.append(f"{LABELS[lang]['ask_crop']}\n\n{names}")
        else:
            mentions_crop = any(_prefix_hits(_query_tokens(question), e["_crop_tokens"]) for e in kb["diseases"])
            parts.append(LABELS[lang]["no_match"] if mentions_crop or len(question) > 25 else LABELS[lang]["ask_crop"])
    return "\n\n---\n\n".join(parts)


# ---------------------------------------------------------------------------
# LLM providers (server-side only)
# ---------------------------------------------------------------------------
SYSTEM_PROMPT = """You are KrishiAI, a careful agricultural assistant for farmers in Karnataka, India.
Rules:
- Answer ONLY from the CONTEXT JSON (knowledge-base entries and the latest scan result). If the context does not contain the answer, say honestly that you do not have verified information and suggest contacting the nearest Raitha Samparka Kendra, Krishi Vigyan Kendra or Horticulture Department.
- Never invent diseases, symptoms, product names, doses or spray intervals. Only repeat chemical names and doses that appear in the context, and always say they must be checked against the product label, crop registration and local Agriculture/Horticulture Department advice.
- A scan result is an AI prediction, not a diagnosis. If scan.low_confidence is true, ask the farmer to upload a clearer photo of a single leaf in daylight or consult an expert before treating.
- If an entry has detectable_by_model=false, mention that the KrishiAI image model cannot detect it from a photo.
- Mention the source publisher for important recommendations.
- If the crop or symptoms are unclear, ask one short clarifying question.
- Reply in {language}, in simple farmer-friendly words, short paragraphs or bullet points, under 220 words."""


def _context_payload(question: str, scan: ScanContext | None, lang: str) -> dict:
    kb = load_knowledge_base()
    entries = retrieve(question, scan, kb=kb)
    payload = {"knowledge_base_entries": [], "scan": None}
    for e in entries:
        clean = {k: v for k, v in e.items() if not k.startswith("_")}
        clean["crop_name"] = kb["crops"][e["crop"]]
        clean["source_details"] = [kb["sources"][s] for s in e["sources"]]
        payload["knowledge_base_entries"].append(clean)
    if scan is not None:
        guide = _scan_guidance(scan, lang)
        payload["scan"] = {
            "model_class": scan.raw_class, "crop": scan.crop, "disease": scan.disease,
            "confidence": round(scan.confidence, 4), "status": scan.status, "warnings": scan.warnings,
            "low_confidence": scan.low_confidence,
            "general_guidance": {**guide, "source": "KrishiAI general guidance (educational)"},
        }
    return payload


def _http_json(url: str, body: dict, headers: dict) -> dict:
    req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json", **headers}, method="POST")
    with urllib.request.urlopen(req, timeout=AI_TIMEOUT_SECONDS) as resp:  # noqa: S310 (fixed https hosts)
        return json.loads(resp.read().decode("utf-8"))


def _call_gemini(system: str, messages: list) -> str:
    key = _key_for("gemini")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]}
                for m in messages]
    body = {"systemInstruction": {"parts": [{"text": system}]}, "contents": contents,
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 700}}
    data = _http_json(url, body, {"x-goog-api-key": key})
    parts = data["candidates"][0]["content"]["parts"]
    return "".join(p.get("text", "") for p in parts).strip()


def _call_openai(system: str, messages: list) -> str:
    key = _key_for("openai")
    body = {"model": OPENAI_MODEL, "temperature": 0.2, "max_tokens": 700,
            "messages": [{"role": "system", "content": system}, *messages]}
    data = _http_json("https://api.openai.com/v1/chat/completions", body, {"Authorization": f"Bearer {key}"})
    return data["choices"][0]["message"]["content"].strip()


PROVIDERS = {"gemini": _call_gemini, "openai": _call_openai}


@dataclass
class ChatReply:
    text: str
    mode: str  # "ai" | "knowledge_base" | "knowledge_base_fallback"
    language: str
    error: str = ""


def answer(question: str, history: list | None = None, scan_prediction: dict | None = None,
           ui_language: str = "en") -> ChatReply:
    """Answer a farmer's question. history: [{'role': 'user'|'assistant', 'content': str}, ...]."""
    question = (question or "").strip()[:1000]
    lang = detect_language(question, default=ui_language)
    scan = ScanContext.from_prediction(scan_prediction)
    if not question:
        return ChatReply(LABELS[lang]["ask_crop"], "knowledge_base", lang)

    status = provider_status()
    if not status["configured"]:
        return ChatReply(f"{knowledge_answer(question, lang, scan)}\n\n_{LABELS[lang]['kb_mode']}_", "knowledge_base", lang)

    context = _context_payload(question, scan, lang)
    system = SYSTEM_PROMPT.format(language="Kannada" if lang == "kn" else "English")
    msgs = [m for m in (history or [])[-6:] if m.get("role") in ("user", "assistant") and m.get("content")]
    msgs.append({"role": "user", "content": f"CONTEXT:\n{json.dumps(context, ensure_ascii=False)}\n\nQUESTION:\n{question}"})
    try:
        text = PROVIDERS[status["provider"]](system, msgs)
        if not text:
            raise ValueError("empty response")
        return ChatReply(text, "ai", lang)
    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, KeyError, IndexError, ValueError, OSError) as exc:
        code = getattr(exc, "code", None)
        logger.warning("AI provider %s failed (%s%s); using knowledge base", status["provider"],
                       type(exc).__name__, f" HTTP {code}" if code else "")
        return ChatReply(f"{knowledge_answer(question, lang, scan)}\n\n_{LABELS[lang]['fallback_err']}_",
                         "knowledge_base_fallback", lang, error=type(exc).__name__)
