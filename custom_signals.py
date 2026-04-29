"""Lightweight heuristic signals for headline credibility.

These are intentionally simple, explainable heuristics that run locally
without external APIs. Each signal returns a 0..1 score where higher means
more suspicious.
"""
from __future__ import annotations

import re
from typing import Dict

SENSATIONAL_TERMS = {
    "shocking",
    "miracle",
    "secret",
    "exposed",
    "unbelievable",
    "amazing",
    "you won't believe",
    "breakthrough",
    "shocker",
    "instantly",
}


def _normalize(v: float) -> float:
    if v < 0:
        return 0.0
    if v > 1:
        return 1.0
    return float(v)


def sensational_score(headline: str) -> float:
    text = (headline or "").lower()
    count = sum(1 for term in SENSATIONAL_TERMS if term in text)
    # normalize against a reasonable cap
    return _normalize(count / 3.0)


def caps_score(headline: str) -> float:
    if not headline:
        return 0.0
    letters = re.findall(r"[A-Za-z]", headline)
    if not letters:
        return 0.0
    caps = sum(1 for c in letters if c.isupper())
    ratio = caps / len(letters)
    # treat >40% uppercase as suspicious
    return _normalize((ratio - 0.18) / 0.6)


def punctuation_score(headline: str) -> float:
    if not headline:
        return 0.0
    exclam = headline.count("!")
    q = headline.count("?")
    ellipses = headline.count("...")
    score = exclam * 0.45 + q * 0.25 + ellipses * 0.35
    return _normalize(score / 1.6)


def length_score(headline: str) -> float:
    # extremely short or extremely long headlines can be more suspicious
    n = len((headline or "").split())
    if n == 0:
        return 1.0
    if n < 3:
        return _normalize((3 - n) / 3.0)
    if n > 18:
        return _normalize((n - 18) / 8.0)
    return 0.0


def compute_text_signals(headline: str) -> Dict[str, float]:
    return {
        "sensational": sensational_score(headline),
        "caps": caps_score(headline),
        "punctuation": punctuation_score(headline),
        "length": length_score(headline),
    }


def combine_signals(signals: Dict[str, float], weights: Dict[str, float] | None = None) -> float:
    """Combine signals into a single suspiciousness score 0..1.

    weights default gives more weight to sensational and punctuation signals.
    """
    if weights is None:
        weights = {"sensational": 0.45, "caps": 0.15, "punctuation": 0.25, "length": 0.15}
    total_w = sum(weights.values())
    if total_w <= 0:
        return 0.0
    s = 0.0
    for k, w in weights.items():
        s += signals.get(k, 0.0) * w
    return _normalize(s / total_w)


if __name__ == "__main__":
    sample = "SHOCKING: Alien spaceship lands in New York City!"
    sigs = compute_text_signals(sample)
    print(sample)
    print(sigs)
    print("combined", combine_signals(sigs))
