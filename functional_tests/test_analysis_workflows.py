"""Exercise the same dataset and sweep entry points as the GUI."""

import pytest

from analysis import (
    REFERENCE_CSV, compare_textbook, process_rows, read_csv, sweep, write_csv,
)


def test_textbook_import_and_export(tmp_path):
    columns, rows = read_csv(REFERENCE_CSV)
    processed = process_rows(rows, "B", common_k=0.02, columns=columns)
    assert all(row["calc_mode"] == "B" and row["calc_applied_k"] == 0.04
               for row in processed)
    assert all(row[-1] == "Pass" for row in compare_textbook(rows, processed))
    assert all(result["candidate_id"] == source["candidate_id"]
               for source, result in zip(rows, processed, strict=True))
    with pytest.raises(ValueError, match="different"):
        write_csv(REFERENCE_CSV, processed, source=REFERENCE_CSV)
    target = tmp_path / "results.csv"
    write_csv(target, processed, source=REFERENCE_CSV)
    fields, exported = read_csv(target)
    assert fields[:len(columns)] == columns
    assert float(exported[0]["calc_nacelle_drag_kn"]) == pytest.approx(4.35363372093)


def test_batch_rows_are_independent_and_source_columns_are_retained():
    rows = [
        {"air_mass_flow_kg_s": "100", "bare_net_thrust_n": "10000",
         "fuel_mass_flow_kg_s": ".18", "calc_error": "original"},
        {"air_mass_flow_kg_s": "-1", "bare_net_thrust_n": "10000",
         "fuel_mass_flow_kg_s": ".18", "calc_error": "original"},
    ]
    first, second = process_rows(
        rows, "A", common_k=0.05, common_flight={"flight_velocity": 200}
    )
    assert first["calc_error"] == second["calc_error"] == "original"
    assert first["result_calc_error"] == ""
    assert first["calc_effective_tsfc_g_s_kn"] == pytest.approx(20)
    assert "positive" in second["result_calc_error"]


@pytest.mark.parametrize(("mode", "drag"), [("A", 1.0), ("B", 1.0)])
def test_sweep_modes_and_invalid_points(mode, drag):
    records = sweep(
        mode, "k", 0.05, 0.5, 2, specific_thrust=100, bare_tsfc=18e-6,
        flight_velocity=200, k=0, fixed_thrust=9000, air_mass_flow=100,
    )
    assert records[0]["calc_nacelle_drag_kn"] == pytest.approx(drag)
    assert "positive" in records[1]["calc_error"]
    assert "calc_nacelle_drag_kn" not in records[1]
    assert ("calc_corrected_required_air_kg_s" in records[0]) == (mode == "B")


def test_sizing_sweep_changes_flow_at_fixed_thrust():
    records = sweep(
        "B", "k", 0, 0.05, 2, specific_thrust=100, bare_tsfc=0,
        flight_velocity=200, k=0, fixed_thrust=9000, air_mass_flow=0,
    )
    assert [row["calc_corrected_required_air_kg_s"] for row in records] == [90, 100]
    assert all(row["calc_effective_thrust_kn"] == 9 for row in records)
    assert all(row["calc_tsfc_increase_pct"] is None for row in records)


def test_batch_retains_malformed_record_and_static_warning(tmp_path):
    path = tmp_path / "input.csv"
    path.write_text(
        "specific_thrust_m_s,bare_tsfc_g_s_kn,required_effective_thrust_n,"
        "flight_velocity_m_s\n100,0,9000,0\n100,12,9000\n",
        encoding="utf-8",
    )
    columns, rows = read_csv(path)
    first, second = process_rows(rows, "B", common_k=0.04, columns=columns)
    assert "Static" in first["calc_warning"]
    assert first["calc_mass_flow_increase_pct"] == 0
    assert "field count" in second["calc_error"]

