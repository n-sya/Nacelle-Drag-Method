"""Invalid, inconsistent and unrepresentable inputs."""

import pytest

import calculations as c


@pytest.mark.parametrize(("function", "args"), [
    (c.calculate_flight_velocity, (-0.1, 200)),
    (c.calculate_flight_velocity, (0.8, 0)),
    (c.calculate_specific_thrust, (100, 0)),
    (c.calculate_specific_thrust, (0, 100)),
    (c.calculate_nacelle_drag, (-0.1, 100, 200)),
    (c.calculate_nacelle_drag, (0.1, 100, -200)),
    (c.calculate_effective_specific_thrust, (10, 0.05, 200)),
    (c.calculate_effective_specific_thrust, (9, 0.05, 200)),
    (c.calculate_effective_tsfc, (-1e-5, 1)),
    (c.calculate_effective_tsfc, (1e-5, 0)),
    (c.calculate_fan_diameter_ratio, (1.001,)),
    (c.calculate_required_bare_mass_flow, (0, 100)),
    (c.calculate_specific_thrust, (1e308, 1e-100)),
    (c.calculate_nacelle_drag, (1, 1e308, 200)),
    (c.calculate_mass_flow_increase, (5e-324,)),
    (c.tsfc_from_si, (1e308,)),
])
def test_invalid_equations(function, args):
    with pytest.raises(ValueError):
        function(*args)


@pytest.mark.parametrize("number", [float("nan"), float("inf"), -float("inf")])
def test_nonfinite(number):
    with pytest.raises(ValueError, match="finite"):
        c.calculate_flight_velocity(0.8, number)


@pytest.mark.parametrize(("kwargs", "message"), [
    ({"specific_thrust": 101}, "Inconsistent specific thrust"),
    ({"fuel_mass_flow": 0.3}, "Inconsistent bare TSFC"),
    ({"fuel_mass_flow": -1}, "Fuel mass flow"),
    ({"mach": 0.8, "ambient_temperature": 250}, "Inconsistent flight velocity"),
    ({"mach": -0.8}, "Mach number"),
])
def test_redundant_inputs(kwargs, message):
    with pytest.raises(ValueError, match=message):
        c.evaluate_existing_engine(100, 10000, 18e-6, 200, **kwargs)


def test_derived_velocity_and_consistency_tolerance():
    result = c.evaluate_existing_engine(100, 10000, 18e-6, mach=0.8,
                                        ambient_temperature=250,
                                        specific_thrust=100.00001)
    assert result.flight_velocity == pytest.approx(253.57286921119936)
    assert c.resolve_flight_velocity(253.5729, 0.8, 250) == 253.5729


def test_missing_flight_conditions():
    with pytest.raises(ValueError, match="both Mach"):
        c.resolve_flight_velocity(None, 0.78, None)

