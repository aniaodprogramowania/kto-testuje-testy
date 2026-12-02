# Tests written by the agent, all green.
from split import split_bill


def test_even():
    assert split_bill(100, 4) == [25, 25, 25, 25]


def test_three():
    assert split_bill(90, 3) == [30, 30, 30]


# TODO: add Hypothesis properties (README, stage 2A).
