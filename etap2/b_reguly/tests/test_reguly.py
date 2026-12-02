# Stage 2B: every test must be a property with @given.
import pytest
from hypothesis import given, strategies as st
from shipping import shipping_cost

# Weight generator: think about its range!
waga = st.floats(min_value=0.01, max_value=1000, allow_nan=False)


@given(waga)
def test_premium_zawsze_za_darmo(w):
    assert shipping_cost(w, True) == 0


# TODO: add more properties.
