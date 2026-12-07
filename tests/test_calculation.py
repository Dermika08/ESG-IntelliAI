import pytest
from calculations.engine import calculate
def test_demo_calculation():
    assert calculate(10,"kWh","demo_grid_electricity")["result"]==pytest.approx(7)
def test_unit_mismatch():
    with pytest.raises(ValueError): calculate(10,"litre","demo_grid_electricity")
