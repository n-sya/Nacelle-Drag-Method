"""CSV, textbook comparison and sensitivity workflows shared by UI and scripts."""

import csv
from math import isfinite
from pathlib import Path
import warnings

import calculations as c

REFERENCE_CSV = Path(__file__).resolve().parent / "data" / "cumpsty_reference.csv"

# Export key: result attribute, display label, unit, optional unit conversion.
OUTPUTS = {
    "calc_flight_velocity_m_s": ("flight_velocity", "Flight velocity", "m/s", None),
    "calc_applied_k": ("drag_constant", "Applied k", "—", None),
    "calc_bare_thrust_kn": ("bare_net_thrust", "Bare net thrust", "kN",
                          c.newtons_to_kilonewtons),
    "calc_effective_thrust_kn": ("effective_net_thrust", "Effective net thrust", "kN",
                               c.newtons_to_kilonewtons),
    "calc_nacelle_drag_kn": ("nacelle_drag", "Equivalent nacelle drag", "kN",
                           c.newtons_to_kilonewtons),
    "calc_bare_specific_thrust_m_s": ("specific_thrust", "Bare specific thrust",
                                     "m/s", None),
    "calc_effective_specific_thrust_m_s": (
        "effective_specific_thrust", "Effective specific thrust", "m/s", None
    ),
    "calc_phi": ("phi", "Thrust correction factor", "—", None),
    "calc_bare_tsfc_g_s_kn": ("bare_tsfc", "Bare TSFC", "g/(s·kN)", c.tsfc_from_si),
    "calc_effective_tsfc_g_s_kn": (
        "effective_tsfc", "Effective TSFC", "g/(s·kN)", c.tsfc_from_si
    ),
    "calc_actual_air_kg_s": ("air_mass_flow", "Actual inlet air flow", "kg/s", None),
    "calc_actual_fuel_kg_s": ("fuel_mass_flow", "Actual fuel flow", "kg/s", None),
    "calc_bare_required_air_kg_s": (
        "required_bare_air_mass_flow", "Bare required air flow", "kg/s", None
    ),
    "calc_corrected_required_air_kg_s": (
        "required_corrected_air_mass_flow", "Corrected required air flow", "kg/s", None
    ),
    "calc_required_fuel_kg_s": ("required_fuel_mass_flow", "Required fuel flow",
                               "kg/s", None),
    "calc_thrust_penalty_fraction": (
        "thrust_penalty_fraction", "Fractional thrust penalty", "—", None
    ),
    "calc_thrust_penalty_pct": ("thrust_penalty_percent", "Thrust penalty", "%", None),
    "calc_tsfc_increase_pct": ("tsfc_increase_percent", "TSFC increase", "%", None),
    "calc_mass_flow_increase_pct": (
        "mass_flow_increase_percent", "Required air flow increase", "%", None
    ),
    "calc_fan_diameter_ratio": ("fan_diameter_ratio", "Conditional diameter ratio",
                               "—", None),
    "calc_fan_diameter_increase_pct": (
        "fan_diameter_increase_percent", "Conditional diameter increase", "%", None
    ),
}

SWEEP_OUTPUTS = (
    "calc_nacelle_drag_kn", "calc_effective_tsfc_g_s_kn",
    "calc_corrected_required_air_kg_s", "calc_thrust_penalty_pct",
    "calc_tsfc_increase_pct", "calc_mass_flow_increase_pct",
    "calc_fan_diameter_ratio",
)
SWEEP_PARAMETERS = {
    "k": ("Drag constant k", "—"),
    "specific_thrust": ("Bare specific thrust", "m/s"),
    "flight_velocity": ("Flight velocity", "m/s"),
}

VERIFICATION_COLUMNS = (
    ("published_bare_mass_flow_kg_s", "calc_bare_required_air_kg_s", 1.0),
    ("published_corrected_mass_flow_kg_s", "calc_corrected_required_air_kg_s", 1.0),
    ("published_effective_tsfc_g_s_kn", "calc_effective_tsfc_g_s_kn", 0.01),
)


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Read a UTF-8 CSV, retaining header order and malformed-row details."""
    try:
        with path.open(encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            fields = reader.fieldnames or []
            if not fields or any(not key.strip() for key in fields):
                raise ValueError("CSV requires a header with named columns.")
            if len(set(fields)) != len(fields):
                raise ValueError("CSV column names must be unique.")
            rows = list(reader)
            return fields, rows
    except csv.Error as error:
        raise ValueError(f"Invalid CSV: {error}") from error


def write_csv(
    path: Path, records: list[dict], *, source: Path | None = None
) -> None:
    """Export all columns in first-seen order while protecting the import source."""
    if source and (path.resolve() == source.resolve()
                   or (path.exists() and path.samefile(source))):
        raise ValueError("Choose an export file different from the imported CSV.")
    columns = list(dict.fromkeys(key for record in records for key in record))
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, columns)
        writer.writeheader()
        writer.writerows(records)


def result_record(result: c.Performance, mode: str) -> dict:
    """Create a unit-labelled record from an SI result."""
    record = {"calc_mode": mode}
    for key, (attribute, _, _, convert) in OUTPUTS.items():
        if hasattr(result, attribute):
            value = getattr(result, attribute)
            record[key] = convert(value) if convert else value
    return record


def number(row: dict, name: str) -> float | None:
    """Read an optional finite numeric field from a CSV record."""
    value = row.get(name)
    if value is None or (isinstance(value, str) and not value.strip()):
        return None
    try:
        value = float(value)
    except (ValueError, TypeError) as error:
        raise ValueError(f"{name} must be numeric.") from error
    if not isfinite(value):
        raise ValueError(f"{name} must be finite.")
    return value


def required(row: dict, name: str) -> float:
    value = number(row, name)
    if value is None:
        raise ValueError(f"Missing {name}.")
    return value


def _candidate(row: dict, mode: str, k: float, common_flight: dict) -> c.Performance:
    mass = number(row, "air_mass_flow_kg_s")
    thrust = number(row, "bare_net_thrust_n")
    specific = number(row, "specific_thrust_m_s")
    tsfc = number(row, "bare_tsfc_kg_n_s")
    display_tsfc = number(row, "bare_tsfc_g_s_kn")
    if display_tsfc is not None:
        converted = c.tsfc_to_si(display_tsfc)
        if tsfc is None:
            tsfc = converted
        else:
            c._check_consistency(tsfc, converted, "bare TSFC unit columns")
    fuel = number(row, "fuel_mass_flow_kg_s")
    # Validate optional metadata when supplied, without using it in the equations.
    fpr = number(row, "fan_pressure_ratio")
    bpr = number(row, "bypass_ratio")
    if fpr is not None:
        c._positive(fpr, "Fan pressure ratio")
    if bpr is not None:
        c._nonnegative(bpr, "Bypass ratio")
    flight = {key: number(row, column) for key, column in (
        ("flight_velocity", "flight_velocity_m_s"), ("mach", "mach"),
        ("ambient_temperature", "ambient_temperature_k"),
    )}
    if all(value is None for value in flight.values()):
        flight = common_flight
    if mode == "A":
        return c.evaluate_existing_engine(
            required(row, "air_mass_flow_kg_s"), required(row, "bare_net_thrust_n"),
            tsfc, drag_constant=k, fuel_mass_flow=fuel, specific_thrust=specific,
            **flight,
        )
    specific, tsfc = c.resolve_cycle_point(mass, thrust, specific, tsfc, fuel)
    return c.size_engine_for_required_thrust(
        specific, tsfc, required(row, "required_effective_thrust_n"),
        drag_constant=k, **flight,
    )


def process_rows(
    rows: list[dict], mode: str, *, common_k: float, use_row_k: bool = True,
    common_flight: dict | None = None, columns: list[str] | None = None,
) -> list[dict]:
    """Process each candidate independently and retain inputs, errors and warnings.

    Row k overrides common k when requested. Common flight conditions apply to
    rows with no flight inputs. Result names are made unique against source names.
    """
    if mode not in ("A", "B"):
        raise ValueError("Calculation mode must be A or B.")
    input_keys = set(columns or ()) | {key for row in rows for key in row if key}
    result_keys = (*OUTPUTS, "calc_mode", "calc_error", "calc_warning",
                   "calc_csv_record", "calc_extra_csv_values")
    output_keys = {}
    for key in result_keys:
        available = key
        while available in input_keys:
            available = f"result_{available}"
        input_keys.add(available)
        output_keys[key] = available
    processed = []
    for index, row in enumerate(rows, start=2):
        output = {"calc_mode": mode, "calc_csv_record": index,
                  "calc_applied_k": None, "calc_error": "", "calc_warning": ""}
        try:
            if None in row or any(value is None for value in row.values()):
                raise ValueError("CSV record has a different field count from the header.")
            row_k = number(row, "drag_constant") if use_row_k else None
            k = common_k if row_k is None else row_k
            output["calc_applied_k"] = k
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always", c.ApplicabilityWarning)
                result = _candidate(row, mode, k, common_flight or {})
            output["calc_warning"] = " ".join(str(item.message) for item in caught)
            output.update(result_record(result, mode))
        except ValueError as error:
            output["calc_error"] = str(error)
        if None in row:
            output["calc_extra_csv_values"] = repr(row[None])
        processed.append(
            {**{key: value for key, value in row.items() if key is not None},
             **{output_keys[key]: value for key, value in output.items()}}
        )
    return processed


def processed_key(columns: list[str], key: str) -> str:
    """Find the appended output key given the original CSV headers."""
    while key in columns:
        key = f"result_{key}"
    return key


def textbook_inputs(row: dict, mode: str) -> dict:
    """Return editable display inputs for one published textbook cycle point.

    Mode A uses the model's bare required mass flow from Eq. (3.13).
    """
    specific = required(row, "specific_thrust_m_s")
    thrust = required(row, "required_effective_thrust_n")
    display_tsfc = required(row, "bare_tsfc_g_s_kn")
    fields = {
        "bare_tsfc": display_tsfc,
        "flight_velocity": required(row, "flight_velocity_m_s"),
        "drag_constant": required(row, "drag_constant"),
        "mach": required(row, "reference_mach"),
        "ambient_temperature": "",
    }
    if mode == "A":
        fields.update(
            air_mass_flow=c.calculate_required_bare_mass_flow(thrust, specific),
            bare_net_thrust=c.newtons_to_kilonewtons(thrust),
            fuel_mass_flow=c.calculate_required_fuel_flow(c.tsfc_to_si(display_tsfc),
                                                         thrust),
        )
    else:
        fields.update(specific_thrust=specific,
                      required_effective_thrust=c.newtons_to_kilonewtons(thrust))
    return fields


def sweep(
    mode: str, parameter: str, minimum: float, maximum: float, count: int,
    *, specific_thrust: float, bare_tsfc: float, flight_velocity: float, k: float,
    fixed_thrust: float, air_mass_flow: float,
) -> list[dict]:
    """Sweep one parameter, recording errors and retaining gaps at invalid points.

    Mode A holds inlet flow and bare TSFC fixed, varying bare thrust if X varies.
    Mode B holds required effective thrust and bare TSFC fixed.
    """
    if (mode not in ("A", "B") or parameter not in SWEEP_PARAMETERS
            or not isinstance(count, int) or not 2 <= count <= 2000
            or not isfinite(minimum) or not isfinite(maximum) or minimum >= maximum):
        raise ValueError("Use a finite increasing range and 2 to 2,000 points.")
    records = []
    for index in range(count):
        fraction = index / (count - 1)
        value = (1 - fraction) * minimum + fraction * maximum
        inputs = {"specific_thrust": specific_thrust, "flight_velocity": flight_velocity,
                  "k": k}
        inputs[parameter] = value
        specific = inputs["specific_thrust"]
        velocity = inputs["flight_velocity"]
        drag_constant = inputs["k"]
        record = {
            "sweep_parameter": parameter,
            "sweep_value": value,
            "sweep_unit": SWEEP_PARAMETERS[parameter][1],
            "input_specific_thrust_m_s": specific,
            "input_flight_velocity_m_s": velocity,
            "input_bare_tsfc_kg_n_s": bare_tsfc,
            "input_fixed_air_kg_s": air_mass_flow if mode == "A" else None,
            "input_required_effective_thrust_n": fixed_thrust if mode == "B" else None,
            "calc_mode": mode, "calc_applied_k": drag_constant,
            "calc_error": "", "calc_warning": "",
        }
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter("always", c.ApplicabilityWarning)
                if mode == "A":
                    result = c.evaluate_existing_engine(
                        air_mass_flow, specific * air_mass_flow, bare_tsfc,
                        velocity, drag_constant,
                    )
                else:
                    result = c.size_engine_for_required_thrust(
                        specific, bare_tsfc, fixed_thrust, velocity, drag_constant,
                    )
            record.update(result_record(result, mode))
            record["calc_warning"] = " ".join(str(item.message) for item in caught)
        except ValueError as error:
            record["calc_error"] = str(error)
        records.append(record)
    return records


def compare_textbook(rows: list[dict], processed: list[dict]) -> list[tuple]:
    """Return published comparisons with absolute and signed percent differences."""
    comparisons = []
    for row, result in zip(rows, processed, strict=True):
        if result["calc_error"]:
            raise ValueError(result["calc_error"])
        for published_key, calculated_key, tolerance in VERIFICATION_COLUMNS:
            published = required(row, published_key)
            calculated = result[calculated_key]
            difference = calculated - published
            _, label, unit, _ = OUTPUTS[calculated_key]
            comparisons.append((
                required(row, "fan_pressure_ratio"), label, unit, published, calculated,
                abs(difference), 100 * difference / published, tolerance,
                "Pass" if abs(difference) <= tolerance else "Fail",
            ))
    return comparisons

