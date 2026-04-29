from source_reputation import domain_suspicion_score


def test_trusted_domain():
    assert domain_suspicion_score("https://www.nytimes.com/section/world") == 0.0


def test_suspicious_tld_and_hyphen():
    score = domain_suspicion_score("http://weird-news-portal.xyz/article")
    assert score > 0.2
