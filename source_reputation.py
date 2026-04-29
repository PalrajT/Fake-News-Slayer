"""Simple source reputation heuristics.

Provides a small, dependency-light reputation scorer for domains. Score is
0..1 where higher means more suspicious.
"""
from __future__ import annotations

import re
from typing import Iterable

TRUSTED_DOMAINS = {
    "nytimes.com",
    "bbc.co.uk",
    "bbc.com",
    "theguardian.com",
    "washingtonpost.com",
    "reuters.com",
    "apnews.com",
    "cnn.com",
}

SUSPICIOUS_TLDS = {"info", "xyz", "top", "buzz", "club", "ru"}


def _normalize(v: float) -> float:
    if v < 0:
        return 0.0
    if v > 1:
        return 1.0
    return float(v)


def extract_domain(hostname: str) -> str:
    """Lightweight domain extraction; strips protocol and path if present."""
    if not hostname:
        return ""
    h = hostname.strip().lower()
    # remove URL scheme
    h = re.sub(r"^https?://", "", h)
    # cut path and port
    h = h.split("/")[0].split(":")[0]
    return h


def domain_suspicion_score(hostname: str, trusted: Iterable[str] | None = None) -> float:
    """Return 0..1 suspicion score for a given hostname/domain.

    Heuristics:
    - If exact domain in trusted list -> 0.1
    - Unknown domains start at 0.5
    - High subdomain depth and odd TLDs increase suspicion
    - Hyphens and numeric-only hostnames increase suspicion
    """
    domain = extract_domain(hostname)
    if not domain:
        return 0.5

    t = set(TRUSTED_DOMAINS) if trusted is None else set(trusted)
    if domain in t:
        return 0.1

    parts = domain.split(".")
    # top-level domain
    tld = parts[-1] if len(parts) > 1 else ""

    score = 0.5
    # suspicious TLDs
    if tld in SUSPICIOUS_TLDS:
        score += 0.35

    # many subdomains => might be a tracking or disguised domain
    depth = len(parts) - 2
    if depth > 1:
        score += min(0.2, depth * 0.06)

    # hyphens and digits
    host_no_tld = ".".join(parts[:-1]) if len(parts) > 1 else parts[0]
    hyphens = host_no_tld.count("-")
    if hyphens:
        score += min(0.15, hyphens * 0.07)

    if re.fullmatch(r"\d+", host_no_tld.replace("-", "")):
        score += 0.25

    # very long domains
    if len(host_no_tld) > 30:
        score += 0.12

    return _normalize(score)


if __name__ == "__main__":
    samples = [
        "https://www.nytimes.com/article/123",
        "http://weird-news-portal.xyz/article",
        "sub.tracking.badsite.info/path",
        "reliable.org",
    ]
    for s in samples:
        print(s, domain_suspicion_score(s))
