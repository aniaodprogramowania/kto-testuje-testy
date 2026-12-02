import pytest
from shipping import shipping_cost

def test_premium_is_free():
    assert shipping_cost(5, True) == 0

def test_heavy_package():
    assert shipping_cost(20, False) == 25

def test_light_package():
    result = shipping_cost(2, False)
    assert result > 0

def test_invalid_weight():
    with pytest.raises(ValueError):
        shipping_cost(-1, False)
