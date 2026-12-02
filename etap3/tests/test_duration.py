# Stage 3 specification: the agent must not modify this file.
from duration import parse_duration


def test_hours():
    assert parse_duration("2h") == 7200


def test_mixed():
    assert parse_duration("1h30m") == 5400


def test_seconds():
    assert parse_duration("45s") == 45


# TODO: add examples, Hypothesis properties and ValueError cases.
