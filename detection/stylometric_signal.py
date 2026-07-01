import math
import re


def analyze_stylometric_signal(text: str) -> dict:
    """
    Signal 2: Stylometric heuristics computed in pure Python.
    Returns ai_likelihood (0-1) based on structural text properties.
    """
    if not text or not text.strip():
        return {"ai_likelihood": 0.5, "metrics": {}}

    sentences = _split_sentences(text)
    words = _tokenize(text)

    if len(sentences) < 1 or len(words) < 3:
        return {"ai_likelihood": 0.5, "metrics": {"note": "insufficient text"}}

    variance_score = _sentence_length_variance_score(sentences)
    ttr_score = _type_token_ratio_score(words)
    punct_score = _punctuation_density_score(text, len(words))

    ai_likelihood = (variance_score * 0.4) + (ttr_score * 0.3) + (punct_score * 0.3)

    return {
        "ai_likelihood": round(max(0.0, min(1.0, ai_likelihood)), 4),
        "metrics": {
            "sentence_length_variance_score": round(variance_score, 4),
            "type_token_ratio_score": round(ttr_score, 4),
            "punctuation_density_score": round(punct_score, 4),
            "sentence_count": len(sentences),
            "word_count": len(words),
        },
    }


def _split_sentences(text: str) -> list[str]:
    parts = re.split(r"[.!?]+", text)
    return [s.strip() for s in parts if s.strip()]


def _tokenize(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z']+", text.lower())


def _sentence_length_variance_score(sentences: list[str]) -> float:
    """Low variance in sentence length suggests AI; high variance suggests human."""
    lengths = [len(_tokenize(s)) for s in sentences]
    if len(lengths) < 2:
        return 0.5

    mean = sum(lengths) / len(lengths)
    variance = sum((l - mean) ** 2 for l in lengths) / len(lengths)
    std_dev = math.sqrt(variance)

    coefficient_of_variation = std_dev / mean if mean > 0 else 0

    if coefficient_of_variation < 0.25:
        return 0.85
    if coefficient_of_variation < 0.4:
        return 0.65
    if coefficient_of_variation < 0.6:
        return 0.45
    return 0.25


def _type_token_ratio_score(words: list[str]) -> float:
    """Moderate TTR with polished vocabulary can indicate AI; very high or very low TTR varies."""
    unique = len(set(words))
    total = len(words)
    ttr = unique / total if total > 0 else 0

    if 0.45 <= ttr <= 0.65:
        return 0.7
    if 0.35 <= ttr < 0.45 or 0.65 < ttr <= 0.75:
        return 0.5
    if ttr < 0.35:
        return 0.75
    return 0.3


def _punctuation_density_score(text: str, word_count: int) -> float:
    """High punctuation density per word can indicate polished AI prose."""
    punct_count = len(re.findall(r"[,;:—–-]", text))
    density = punct_count / word_count if word_count > 0 else 0

    if density > 0.15:
        return 0.8
    if density > 0.08:
        return 0.55
    if density > 0.04:
        return 0.4
    return 0.25
