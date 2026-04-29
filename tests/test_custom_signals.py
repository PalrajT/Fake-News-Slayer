import pytest

from custom_signals import compute_text_signals, combine_signals


def test_sensational_and_punctuation():
    h = "SHOCKING: You won't believe this breakthrough!!!"
    s = compute_text_signals(h)
    assert s["sensational"] > 0
    assert s["punctuation"] > 0
    combined = combine_signals(s)
    assert 0 <= combined <= 1


def test_short_and_caps():
    h = "WOW"
    s = compute_text_signals(h)
    assert s["caps"] > 0
    assert s["length"] > 0
