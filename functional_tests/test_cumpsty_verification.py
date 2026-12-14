"""Verify equations and rounded published answers as separate comparisons."""

import csv
from pathlib import Path

import pytest

import calculations as c

with (Path(__file__).resolve().parents[1] / "data" / "cumpsty_reference.csv").open(
    encoding="utf-8", newline=""
) as source:
    CASES = list(csv.DictReader(source))

# Independently evaluated equation values, kept outside the published dataset.
BENCHMARKS = [
    (423.747276688453, 471.172480620155, 4353.63372093023, 43253.6337209302,
     13.5431686046512, 11.1918604651163, 0.526829258720930, 1.05447551164129),
    (358.195211786372, 391.505636070854, 3617.51207729469, 42517.5120772947,
     13.6515096618357, 9.29951690821256, 0.531043725845411, 1.04546409267948),
    (313.962873284907, 339.263910692482, 3134.79853479854, 42034.7985347985,
     13.7990842490842, 8.05860805860805, 0.536784377289377, 1.03951242445008),
]


def calculate(row):
    return c.size_engine_for_required_thrust(
        float(row["specific_thrust_m_s"]),
        c.tsfc_to_si(float(row["bare_tsfc_g_s_kn"])),
        float(row["required_effective_thrust_n"]),
        float(row["flight_velocity_m_s"]),
        float(row["drag_constant"]),
    )


@pytest.mark.parametrize(("row", "expected"), list(zip(CASES, BENCHMARKS)))
def test_governing_equations(row, expected):
    result = calculate(row)
    actual = (
        result.required_bare_air_mass_flow, result.required_corrected_air_mass_flow,
        result.nacelle_drag, result.bare_net_thrust,
        c.tsfc_from_si(result.effective_tsfc), result.tsfc_increase_percent,
        result.required_fuel_mass_flow, result.fan_diameter_ratio,
    )
    assert actual == pytest.approx(expected, rel=1e-11)


@pytest.mark.parametrize("row", CASES)
def test_published_answers(row):
    result = calculate(row)
    assert abs(result.required_bare_air_mass_flow
               - float(row["published_bare_mass_flow_kg_s"])) <= 1
    assert abs(result.required_corrected_air_mass_flow
               - float(row["published_corrected_mass_flow_kg_s"])) <= 1
    assert abs(c.tsfc_from_si(result.effective_tsfc)
               - float(row["published_effective_tsfc_g_s_kn"])) <= 0.01

