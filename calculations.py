"""Nacelle drag equations from DERIVATIONS.md, revision 0.2, in SI units."""

from dataclasses import dataclass
from math import isclose, isfinite, sqrt
import warnings

import variables as v


class ApplicabilityWarning(UserWarning):
    """A valid input lies outside the intended cruise application."""


def _finite(value: float, name: str) -> float:
    try:
        valid = isfinite(value)
    except (TypeError, OverflowError):
        valid = False
    if not valid:
        raise ValueError(f"{name} must be a finite number.")
    return value


def _nonnegative(value: float, name: str) -> float:
    if _finite(value, name) < 0:
        raise ValueError(f"{name} must be non-negative.")
    return value


def _positive(value: float, name: str) -> float:
    if _finite(value, name) <= 0:
        raise ValueError(f"{name} must be positive.")
    return value


def _factor(phi: float) -> float:
    if _positive(phi, "Thrust correction factor (phi)") > 1:
        raise ValueError("Thrust correction factor (phi) must be at most 1.")
    return phi


def newtons_to_kilonewtons(force: float) -> float:
    """Convert N to kN (DERIVATIONS.md §7.1)."""
    return _finite(_finite(force, "Force") * v.N_TO_KN, "Force in kN")


def kilonewtons_to_newtons(force: float) -> float:
    """Convert kN to N (DERIVATIONS.md §7.1)."""
    return _finite(_finite(force, "Force") * v.KN_TO_N, "Force in N")


def feet_to_metres(altitude: float) -> float:
    """Convert ft to m (DERIVATIONS.md §7.1)."""
    return _finite(_finite(altitude, "Altitude") * v.FT_TO_M, "Altitude in m")


def metres_to_feet(altitude: float) -> float:
    """Convert m to ft (DERIVATIONS.md §7.1)."""
    return _finite(_finite(altitude, "Altitude") * v.M_TO_FT, "Altitude in ft")


def tsfc_to_si(tsfc: float) -> float:
    """Convert g/(s·kN) to kg/(N·s) (7.1)."""
    return _nonnegative(tsfc, "TSFC") * v.DISPLAY_TO_SI_TSFC


def tsfc_from_si(tsfc: float) -> float:
    """Convert kg/(N·s) to g/(s·kN) (7.1)."""
    return _finite(
        _nonnegative(tsfc, "TSFC") * v.SI_TO_DISPLAY_TSFC, "Display TSFC"
    )


def calculate_flight_velocity(mach: float, ambient_temperature: float) -> float:
    """Return velocity in m/s from dimensionless Mach and temperature in K (3.1)."""
    _nonnegative(mach, "Mach number")
    _positive(ambient_temperature, "Ambient temperature")
    speed = sqrt(v.GAMMA * v.AIR_GAS_CONSTANT) * sqrt(ambient_temperature)
    return _finite(mach * speed, "Flight velocity")


def calculate_specific_thrust(
    bare_net_thrust: float, air_mass_flow: float
) -> float:
    """Return specific thrust in m/s from thrust in N and total flow in kg/s (3.6)."""
    thrust = _positive(bare_net_thrust, "Bare net thrust")
    flow = _positive(air_mass_flow, "Total inlet air mass flow")
    return _positive(thrust / flow, "Bare specific thrust")


def _drag_velocity(drag_constant: float, flight_velocity: float) -> float:
    _nonnegative(drag_constant, "Drag constant")
    _nonnegative(flight_velocity, "Flight velocity")
    return _finite(drag_constant * flight_velocity, "Drag velocity kV")


def calculate_nacelle_drag(
    drag_constant: float, air_mass_flow: float, flight_velocity: float
) -> float:
    """Return drag in N from dimensionless k, flow in kg/s and speed in m/s (3.4)."""
    _positive(air_mass_flow, "Total inlet air mass flow")
    return _finite(
        _drag_velocity(drag_constant, flight_velocity) * air_mass_flow,
        "Nacelle drag",
    )


def calculate_drag_from_thrust(
    drag_constant: float, flight_velocity: float,
    specific_thrust: float, bare_net_thrust: float,
) -> float:
    """Return drag in N from k, velocity and specific thrust in m/s, thrust in N (3.7)."""
    thrust = _positive(bare_net_thrust, "Bare net thrust")
    specific = _positive(specific_thrust, "Bare specific thrust")
    return _finite(
        _drag_velocity(drag_constant, flight_velocity) / specific * thrust,
        "Nacelle drag",
    )


def calculate_effective_specific_thrust(
    specific_thrust: float, drag_constant: float, flight_velocity: float
) -> float:
    """Return effective specific thrust in m/s from X and V in m/s and k (3.10–3.11)."""
    _positive(specific_thrust, "Bare specific thrust")
    return _positive(
        specific_thrust - _drag_velocity(drag_constant, flight_velocity),
        "Effective specific thrust (X − kV)",
    )


def calculate_thrust_correction_factor(
    drag_constant: float, flight_velocity: float, specific_thrust: float
) -> float:
    """Return dimensionless phi from k and V and X in m/s (3.9–3.11)."""
    effective = calculate_effective_specific_thrust(
        specific_thrust, drag_constant, flight_velocity
    )
    return _factor(effective / specific_thrust)


def calculate_effective_thrust(bare_net_thrust: float, phi: float) -> float:
    """Return effective thrust in N from bare thrust in N and phi (3.8)."""
    return _positive(
        _positive(bare_net_thrust, "Bare net thrust") * _factor(phi),
        "Effective thrust",
    )


def calculate_effective_tsfc(bare_tsfc: float, phi: float) -> float:
    """Return effective TSFC in kg/(N·s) from bare TSFC in SI and phi (3.12)."""
    return _finite(_nonnegative(bare_tsfc, "Bare TSFC") / _factor(phi),
                   "Effective TSFC")


def calculate_thrust_penalty(phi: float) -> tuple[float, float]:
    """Return fractional and percentage thrust penalties from phi (3.17)."""
    fraction = 1 - _factor(phi)
    return fraction, 100 * fraction


def calculate_tsfc_increase(phi: float, bare_tsfc: float) -> float | None:
    """Return TSFC increase in percent, or None for zero SI bare TSFC (3.12)."""
    _factor(phi)
    if _nonnegative(bare_tsfc, "Bare TSFC") == 0:
        return None
    return calculate_mass_flow_increase(phi)


def calculate_required_bare_mass_flow(
    required_effective_thrust: float, specific_thrust: float
) -> float:
    """Return bare flow in kg/s from required thrust in N and X in m/s (3.13)."""
    thrust = _positive(required_effective_thrust, "Required effective thrust")
    specific = _positive(specific_thrust, "Bare specific thrust")
    return _positive(thrust / specific, "Bare required mass flow")


def calculate_required_corrected_mass_flow(
    required_effective_thrust: float, specific_thrust: float,
    drag_constant: float, flight_velocity: float,
) -> float:
    """Return corrected kg/s from required N, X and V in m/s and k (3.14)."""
    thrust = _positive(required_effective_thrust, "Required effective thrust")
    effective = calculate_effective_specific_thrust(
        specific_thrust, drag_constant, flight_velocity
    )
    return _positive(thrust / effective, "Corrected required mass flow")


def calculate_required_bare_thrust(
    required_effective_thrust: float, phi: float
) -> float:
    """Return bare required thrust in N from required effective N and phi (3.15)."""
    thrust = _positive(required_effective_thrust, "Required effective thrust")
    return _finite(thrust / _factor(phi), "Required bare thrust")


def calculate_required_fuel_flow(
    effective_tsfc: float, required_effective_thrust: float
) -> float:
    """Return required fuel in kg/s from TSFC in kg/(N·s) and thrust in N (3.16)."""
    tsfc = _nonnegative(effective_tsfc, "Effective TSFC")
    thrust = _positive(required_effective_thrust, "Required effective thrust")
    return _finite(tsfc * thrust, "Fuel mass flow")


def calculate_mass_flow_increase(phi: float) -> float:
    """Return required mass-flow increase in percent from phi (3.17)."""
    return _finite(100 * (1 / _factor(phi) - 1), "Percentage increase")


def calculate_fan_diameter_ratio(phi: float) -> float:
    """Return dimensionless diameter ratio from phi at fixed fan-face conditions (3.18)."""
    return 1 / sqrt(_factor(phi))


def _check_consistency(supplied: float, derived: float, name: str) -> None:
    if not isclose(supplied, derived, rel_tol=v.CONSISTENCY_RTOL):
        raise ValueError(
            f"Inconsistent {name}: supplied {supplied:g}, derived {derived:g}."
        )


def resolve_flight_velocity(
    flight_velocity: float | None, mach: float | None,
    ambient_temperature: float | None,
) -> float:
    """Resolve direct m/s or Mach and K (3.1); cross-check when both are given."""
    if mach is not None:
        _nonnegative(mach, "Mach number")
    if ambient_temperature is not None:
        _positive(ambient_temperature, "Ambient temperature")
    derived = None
    if mach is not None and ambient_temperature is not None:
        derived = calculate_flight_velocity(mach, ambient_temperature)
    if flight_velocity is None:
        if derived is None:
            raise ValueError("Enter flight velocity or both Mach and ambient temperature.")
        return derived
    _nonnegative(flight_velocity, "Flight velocity")
    if derived is not None:
        _check_consistency(flight_velocity, derived, "flight velocity")
    return flight_velocity


def resolve_cycle_point(
    air_mass_flow: float | None, bare_net_thrust: float | None,
    specific_thrust: float | None, bare_tsfc: float | None,
    fuel_mass_flow: float | None,
) -> tuple[float, float]:
    """Resolve bare specific thrust (m/s) and SI TSFC from SI cycle data (3.6, 3.12)."""
    if air_mass_flow is not None:
        _positive(air_mass_flow, "Total inlet air mass flow")
    if bare_net_thrust is not None:
        _positive(bare_net_thrust, "Bare net thrust")
    if specific_thrust is not None:
        _positive(specific_thrust, "Bare specific thrust")
    if bare_tsfc is not None:
        _nonnegative(bare_tsfc, "Bare TSFC")
    if fuel_mass_flow is not None:
        _nonnegative(fuel_mass_flow, "Fuel mass flow")
    if air_mass_flow is not None and bare_net_thrust is not None:
        derived = calculate_specific_thrust(bare_net_thrust, air_mass_flow)
        if specific_thrust is not None:
            _check_consistency(specific_thrust, derived, "specific thrust")
        specific_thrust = derived
    if specific_thrust is None:
        raise ValueError("Enter specific thrust or both bare thrust and total air flow.")
    if bare_net_thrust is None and air_mass_flow is not None:
        bare_net_thrust = _positive(specific_thrust * air_mass_flow, "Bare thrust")
    if fuel_mass_flow is not None:
        if bare_net_thrust is None:
            raise ValueError("Fuel flow requires bare thrust to determine or check TSFC.")
        derived = _finite(fuel_mass_flow / bare_net_thrust, "Bare TSFC")
        if bare_tsfc is not None:
            _check_consistency(bare_tsfc, derived, "bare TSFC")
        bare_tsfc = derived
    if bare_tsfc is None:
        raise ValueError("Enter bare TSFC or fuel flow with bare thrust.")
    return specific_thrust, bare_tsfc


@dataclass(frozen=True)
class Performance:
    """Shared SI outputs. Phi and fractional penalty are dimensionless.

    Thrust fields and drag are in N, specific thrusts and velocity in m/s,
    TSFC fields in kg/(N·s). The TSFC percentage is None at zero bare TSFC.
    """

    flight_velocity: float
    specific_thrust: float
    effective_specific_thrust: float
    drag_constant: float
    phi: float
    bare_tsfc: float
    effective_tsfc: float
    thrust_penalty_fraction: float
    thrust_penalty_percent: float
    tsfc_increase_percent: float | None
    nacelle_drag: float
    bare_net_thrust: float
    effective_net_thrust: float


@dataclass(frozen=True)
class EngineEvaluation(Performance):
    """Mode A outputs including actual total air and fuel flows in kg/s."""

    air_mass_flow: float
    fuel_mass_flow: float


@dataclass(frozen=True)
class EngineSizing(Performance):
    """Mode B outputs. Required flows are in kg/s and diameter ratio is dimensionless."""

    required_bare_air_mass_flow: float
    required_corrected_air_mass_flow: float
    required_fuel_mass_flow: float
    mass_flow_increase_percent: float
    fan_diameter_ratio: float
    fan_diameter_increase_percent: float


def _performance(
    velocity: float, specific: float, tsfc: float, k: float
) -> dict[str, float | None]:
    phi = calculate_thrust_correction_factor(k, velocity, specific)
    fraction, percent = calculate_thrust_penalty(phi)
    if velocity == 0:
        warnings.warn(v.STATIC_WARNING, ApplicabilityWarning, stacklevel=3)
    return {
        "flight_velocity": velocity,
        "specific_thrust": specific,
        "effective_specific_thrust": calculate_effective_specific_thrust(
            specific, k, velocity
        ),
        "drag_constant": k,
        "phi": phi,
        "bare_tsfc": tsfc,
        "effective_tsfc": calculate_effective_tsfc(tsfc, phi),
        "thrust_penalty_fraction": fraction,
        "thrust_penalty_percent": percent,
        "tsfc_increase_percent": calculate_tsfc_increase(phi, tsfc),
    }


def evaluate_existing_engine(
    air_mass_flow: float, bare_net_thrust: float,
    bare_tsfc: float | None = None, flight_velocity: float | None = None,
    drag_constant: float = v.BASELINE_DRAG_CONSTANT, *,
    fuel_mass_flow: float | None = None, specific_thrust: float | None = None,
    mach: float | None = None, ambient_temperature: float | None = None,
) -> EngineEvaluation:
    """Evaluate a fixed engine in SI (3.4–3.12, 3.17); total flow in kg/s.

    Supply TSFC or fuel flow and velocity or Mach plus temperature in K.
    """
    specific, tsfc = resolve_cycle_point(
        air_mass_flow, bare_net_thrust, specific_thrust, bare_tsfc, fuel_mass_flow
    )
    velocity = resolve_flight_velocity(flight_velocity, mach, ambient_temperature)
    performance = _performance(velocity, specific, tsfc, drag_constant)
    fuel = fuel_mass_flow
    if fuel is None:
        fuel = calculate_required_fuel_flow(tsfc, bare_net_thrust)
    return EngineEvaluation(
        **performance,
        nacelle_drag=calculate_nacelle_drag(drag_constant, air_mass_flow, velocity),
        bare_net_thrust=bare_net_thrust,
        effective_net_thrust=calculate_effective_thrust(
            bare_net_thrust, performance["phi"]
        ),
        air_mass_flow=air_mass_flow,
        fuel_mass_flow=fuel,
    )


def size_engine_for_required_thrust(
    specific_thrust: float, bare_tsfc: float, required_effective_thrust: float,
    flight_velocity: float | None = None,
    drag_constant: float = v.BASELINE_DRAG_CONSTANT, *,
    mach: float | None = None, ambient_temperature: float | None = None,
) -> EngineSizing:
    """Size in SI at constant bare X and TSFC (3.4, 3.9–3.18).

    Specific thrust and velocity are in m/s, TSFC in kg/(N·s) and thrust in N.
    The diameter ratio assumes unchanged fan-face density, speed and hub ratio.
    """
    velocity = resolve_flight_velocity(flight_velocity, mach, ambient_temperature)
    performance = _performance(velocity, specific_thrust, bare_tsfc, drag_constant)
    phi = performance["phi"]
    corrected_flow = calculate_required_corrected_mass_flow(
        required_effective_thrust, specific_thrust, drag_constant, velocity
    )
    diameter_ratio = calculate_fan_diameter_ratio(phi)
    return EngineSizing(
        **performance,
        nacelle_drag=calculate_nacelle_drag(drag_constant, corrected_flow, velocity),
        bare_net_thrust=calculate_required_bare_thrust(required_effective_thrust, phi),
        effective_net_thrust=required_effective_thrust,
        required_bare_air_mass_flow=calculate_required_bare_mass_flow(
            required_effective_thrust, specific_thrust
        ),
        required_corrected_air_mass_flow=corrected_flow,
        required_fuel_mass_flow=calculate_required_fuel_flow(
            performance["effective_tsfc"], required_effective_thrust
        ),
        mass_flow_increase_percent=calculate_mass_flow_increase(phi),
        fan_diameter_ratio=diameter_ratio,
        fan_diameter_increase_percent=100 * (diameter_ratio - 1),
    )

