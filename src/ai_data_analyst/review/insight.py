from __future__ import annotations

FORBIDDEN_CAUSAL_WORDS = ["доказано", "очевидно", "proves", "obviously"]


def review_text(text: str) -> list[str]:
    lowered = text.casefold()
    warnings: list[str] = []
    for word in FORBIDDEN_CAUSAL_WORDS:
        if word in lowered:
            warnings.append(f"Unsupported causal wording detected: {word}")
    return warnings
