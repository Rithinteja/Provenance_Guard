from config import (
    AI_THRESHOLD,
    DISAGREEMENT_THRESHOLD,
    FALSE_POSITIVE_BIAS,
    HUMAN_THRESHOLD,
    LLM_WEIGHT,
    STYLOMETRIC_WEIGHT,
)


def compute_confidence(llm_score: float, stylometric_score: float) -> dict:
    """
    Combine two signal scores into a single confidence score and attribution.
    Higher score = more likely AI-generated.
    Applies false-positive bias when signals disagree significantly.
    """
    combined = (LLM_WEIGHT * llm_score) + (STYLOMETRIC_WEIGHT * stylometric_score)

    disagreement = abs(llm_score - stylometric_score)
    if disagreement > DISAGREEMENT_THRESHOLD and stylometric_score > llm_score:
        combined = max(0.0, combined - FALSE_POSITIVE_BIAS)

    combined = round(max(0.0, min(1.0, combined)), 4)
    attribution = _map_attribution(combined)

    return {
        "confidence": combined,
        "attribution": attribution,
        "llm_score": round(llm_score, 4),
        "stylometric_score": round(stylometric_score, 4),
        "signals_disagreed": disagreement > DISAGREEMENT_THRESHOLD,
    }


def _map_attribution(score: float) -> str:
    if score >= AI_THRESHOLD:
        return "likely_ai"
    if score <= HUMAN_THRESHOLD:
        return "likely_human"
    return "uncertain"
