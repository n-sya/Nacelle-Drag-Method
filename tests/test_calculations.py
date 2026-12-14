"""Independent arithmetic checks for the documented equations."""

import pytest

import calculations as c


@pytest.mark.parametrize(("function", "args", "expected"), [
    (c.calculate_flight_velocity, (0.8, 250), 253.57286921119936),
    (c.calculate_specific_thrust, (10000, 100), 100),
    (c.calculate_nacelle_drag, (0.05, 100, 200), 1000),
    (c.calculate_drag_from_thrust, (0.05, 200, 100, 10000), 1000),
    (c.calculate_thrust_correction_factor, (0.05, 200, 100), 0.9),
    (c.calculate_effective_thrust, (10000, 0.9), 9000),
    (c.calculate_effective_specific_thrust, (100, 0.05, 200), 90),
    (c.calculate_effective_tsfc, (18e-6, 0.9), 20e-6),
    (c.calculate_thrust_penalty, (0.9,), (0.1, 10)),
    (c.calculate_tsfc_increase, (0.9, 18e-6), 11.111111111111),
    (c.calculate_required_bare_mass_flow, (9000, 100), 90),
    (c.calculate_required_corrected_mass_flow, (9000, 100, 0.05, 200), 100),
    (c.calculate_required_bare_thrust, (9000, 0.9), 10000),
    (c.calculate_required_fuel_flow, (20e-6, 9000), 0.18),
    (c.calculate_mass_flow_increase, (0.9,), 11.111111111111),
    (c.calculate_fan_diameter_ratio, (0.9,), 1.05409255338946),
    (c.newtons_to_kilonewtons, (38900,), 38.9),
    (c.kilonewtons_to_newtons, (38.9,), 38900),
    (c.feet_to_metres, (35000,), 10668),
    (c.metres_to_feet, (10668,), 35000),
    (c.tsfc_to_si, (12.49,), 1.249e-5),
    (c.tsfc_from_si, (1.249e-5,), 12.49),
])
def test_equations(function, args, expected):
    assert function(*args) == pytest.approx(expected, rel=1e-10, abs=1e-15)


def test_mode_a():
    result = c.evaluate_existing_engine(
        100, 10000, 18e-6, 200, 0.05, fuel_mass_flow=0.18, specific_thrust=100
    )
    assert result.air_mass_flow == 100
    assert result.fuel_mass_flow == 0.18
    assert result.effective_net_thrust == 9000
    assert result.nacelle_drag == 1000


def test_mode_b():
    result = c.size_engine_for_required_thrust(100, 18e-6, 9000, 200, 0.05)
    assert result.required_corrected_air_mass_flow == 100
    assert result.effective_net_thrust == 9000
    assert result.nacelle_drag == 1000
    assert result.required_fuel_mass_flow == pytest.approx(0.18)
    assert result.required_fuel_mass_flow == pytest.approx(
        result.bare_tsfc * result.bare_net_thrust
    )


def test_zero_drag():
    engine = c.evaluate_existing_engine(100, 10000, 18e-6, 200, 0)
    result = c.size_engine_for_required_thrust(100, 18e-6, 9000, 200, 0)
    assert engine.effective_net_thrust == 10000
    assert result.required_bare_air_mass_flow == result.required_corrected_air_mass_flow
    assert result.fan_diameter_ratio == 1
    assert result.mass_flow_increase_percent == 0
    for performance in (engine, result):
        assert performance.nacelle_drag == 0
        assert performance.phi == 1
        assert performance.effective_specific_thrust == 100
        assert performance.effective_tsfc == 18e-6
        assert performance.thrust_penalty_percent == 0
        assert performance.tsfc_increase_percent == 0


def test_static_warning():
    with pytest.warns(c.ApplicabilityWarning, match="Intake and bypass"):
        result = c.evaluate_existing_engine(100, 10000, flight_velocity=0,
                                            fuel_mass_flow=0.18)
    assert result.phi == 1
    assert result.nacelle_drag == 0
    assert result.bare_tsfc == pytest.approx(18e-6)


def test_zero_tsfc():
    result = c.size_engine_for_required_thrust(100, 0, 9000, 200, 0.05)
    assert result.effective_tsfc == result.required_fuel_mass_flow == 0
    assert result.tsfc_increase_percent is None
    assert result.effective_net_thrust == 9000
    assert result.mass_flow_increase_percent == pytest.approx(11.1111111111)

