# Nacelle Drag Method

### Overview

Aircraft Engine Technology Coursework Task 1.5, Imperial College London.
Developed by Nawal Alisya Mohd Sofiyuddin.

The calculator estimates equivalent nacelle drag, the resulting performance
penalty and the engine scaling required for a specified effective cruise thrust.
Use the desktop interface for individual cases and datasets, or import the
calculation functions for use in a wider cycle optimisation model.

### Mathematical methodology

The method uses total inlet air mass flow \(\dot m_a\), bare specific thrust
\(X=F_{N,\mathrm{bare}}/\dot m_a\), flight velocity \(V_\infty\), and empirical
constant \(k\).

$$
D_{\mathrm{nac}}=k\dot m_aV_\infty,\qquad
\phi=1-\frac{kV_\infty}{X}
$$

$$
F_{N,\mathrm{eff}}=\phi F_{N,\mathrm{bare}},\qquad
TSFC_{\mathrm{eff}}=\frac{TSFC_{\mathrm{bare}}}{\phi},\qquad
\dot m_{a,\mathrm{req}}=\frac{F_{N,\mathrm{req}}}{X-kV_\infty}
$$

A positive-thrust solution requires \(X>kV_\infty\), with \(0<\phi\leq1\).
Inputs and outputs of the mathematical module use SI. See
[DERIVATIONS.md](DERIVATIONS.md) and [DERIVATIONS.pdf](DERIVATIONS.pdf).

### Features

- Mode A evaluates actual air and fuel flows and compares bare and effective performance.
- Mode B sizes for required effective thrust at constant bare specific thrust and TSFC,
  with a conditional fan diameter ratio.
- Sensitivity analysis sweeps \(k\), bare specific thrust or flight velocity in
  either mode and marks invalid points. Export numeric results as CSV and plots
  as PNG, SVG or PDF.
- Batch processing previews, validates, sorts and exports candidate CSVs.
  Textbook FPR plots use the three published cycle points. Connecting lines
  guide the eye.
- Verification displays the calculation, published answer, absolute and
  percentage differences, tolerance and pass/fail for each comparison.
- The importable calculation module uses the Python standard library.

### Repository structure

~~~text
Nacelle-Drag-Method/
├── .gitignore
├── DERIVATIONS.md
├── DERIVATIONS.pdf
├── DERIVATIONS.tex
├── README.md
├── analysis.py
├── calculations.py
├── data/
│   ├── cumpsty_reference.csv
│   └── gasturb_results.csv
├── functional_tests/
│   ├── test_analysis_workflows.py
│   └── test_cumpsty_verification.py
├── gui.py
├── images/
│   └── .gitkeep
├── main.py
├── requirements.txt
├── tests/
│   ├── test_calculations.py
│   └── test_input_validation.py
└── variables.py
~~~

### Installation

Use Python 3.10 or newer with Tcl/Tk available. Run the following in PowerShell from the repository root.

~~~powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
~~~

If PowerShell activation is unavailable, invoke the environment directly with
`.\.venv\Scripts\python.exe`. The calculator accepts CSV files independently of
the GasTurb installation.

### Running the application

~~~powershell
python main.py
~~~

Load any of the three Cumpsty presets or enter your own conditions. The Mode A
preset derives its reference air flow from the uncorrected requirement in
equation (3.13), uses the corresponding 38.9 kN bare thrust and derives the
consistent fuel flow. Mode B uses 38.9 kN as the required effective thrust.
Both presets use the specified 231 m/s. Mach and altitude are reference
metadata. Computing velocity from Mach requires a user-supplied temperature.

### Running the tests

~~~powershell
python -m pytest -v
~~~

### Using calculations.py independently

~~~python
from calculations import (
    evaluate_existing_engine,
    size_engine_for_required_thrust,
    tsfc_to_si,
)

bare_tsfc = tsfc_to_si(12.49)
existing = evaluate_existing_engine(
    air_mass_flow=358.195211786372,
    bare_net_thrust=38900,
    bare_tsfc=bare_tsfc,
    flight_velocity=231,
)
sized = size_engine_for_required_thrust(
    specific_thrust=108.6,
    bare_tsfc=bare_tsfc,
    required_effective_thrust=38900,
    flight_velocity=231,
)
print(existing.effective_net_thrust)             # N
print(sized.required_corrected_air_mass_flow)    # kg/s
~~~

The drivers return immutable typed results. Redundant inputs are checked with a
relative tolerance of \(10^{-6}\) and zero absolute tolerance. Inconsistent or
invalid inputs raise `ValueError`. A zero bare TSFC gives `None` for
`tsfc_increase_percent`. A mathematically valid static operating point emits
`ApplicabilityWarning`.

### Reference verification

The Windows verification run passed 65 tests (53 unit and 12 functional), with zero failures or skips. The three cases pass independent equation checks at relative tolerance
\(10^{-11}\). Each also passes all three rounded published comparisons at
1 kg/s for mass flows and 0.01 g/(s·kN) for TSFC. Parentheses show the signed
difference from the published answer.

| FPR | Bare flow published → calculated (kg/s) | Corrected flow published → calculated (kg/s) | Effective TSFC published → calculated (g/(s·kN)) |
|---:|---:|---:|---:|
| 1.4 | 424 → 423.7473 (−0.2527) | 472 → 471.1725 (−0.8275) | 13.55 → 13.54317 (−0.00683) |
| 1.5 | 358 → 358.1952 (+0.1952) | 392 → 391.5056 (−0.4944) | 13.65 → 13.65151 (+0.00151) |
| 1.6 | 314 → 313.9629 (−0.0371) | 339 → 339.2639 (+0.2639) | 13.80 → 13.79908 (−0.00092) |

The differences reflect comparison against rounded textbook inputs and
answers. The implementation computes \(kV_\infty=9.24\) m/s from the documented
inputs. The textbook's worked expression uses a rounded 9.25 m/s. The checks
verify the mathematical implementation. Independent physical validation is
still outstanding.

### CSV interface

Use UTF-8 comma-delimited CSVs with unique headers. Start with the header-only
[GasTurb template](data/gasturb_results.csv). Leave unused inputs blank. Original
columns are retained in the export, including arbitrary metadata. The proposed
schema is a generic post-processing interface.

| Header | Units | Use |
|---|---|---|
| `candidate_id` | text | Optional identifier |
| `fan_pressure_ratio`, `bypass_ratio` | dimensionless | Optional cycle metadata |
| `air_mass_flow_kg_s`, `bare_net_thrust_n` | kg/s, N | Required in A. In B, can supply \(X\) or check it |
| `specific_thrust_m_s` | m/s | Optional cross-check in A. In B, supply directly or derive from the preceding pair |
| `bare_tsfc_kg_n_s`, `bare_tsfc_g_s_kn` | kg/(N·s), g/(s·kN) | Either TSFC representation in both modes |
| `fuel_mass_flow_kg_s` | kg/s | Optional alternative to TSFC when bare thrust is known |
| `flight_velocity_m_s` | m/s | Direct velocity in either mode |
| `mach`, `ambient_temperature_k` | dimensionless, K | Alternative velocity inputs in either mode |
| `required_effective_thrust_n` | N | Required in B |
| `drag_constant` | dimensionless | Optional per-row \(k\) |

Common flight conditions fill rows with all flight fields blank. With per-row
\(k\) enabled, common \(k\) fills blank values. Select common \(k\) to apply one
value across the batch. Record numbers start at 2, with the header counted as
record 1. A record containing a quoted multiline field still counts as one
record. Invalid rows retain their source values and receive an error message.
The import file is protected from export overwrite.

Exports append these calculated columns where applicable. The prefix gains
`result_` when an input column already uses the output name.

| Appended column(s) | Unit or meaning |
|---|---|
| `calc_mode`, `calc_csv_record`, `calc_error`, `calc_warning` | A/B, source record number, error and applicability text |
| `calc_extra_csv_values` | Extra cells from malformed records when present |
| `calc_applied_k`, `calc_phi`, `calc_thrust_penalty_fraction`, `calc_fan_diameter_ratio` | Dimensionless |
| `calc_flight_velocity_m_s`, `calc_bare_specific_thrust_m_s`, `calc_effective_specific_thrust_m_s` | m/s |
| `calc_bare_thrust_kn`, `calc_effective_thrust_kn`, `calc_nacelle_drag_kn` | kN |
| `calc_bare_tsfc_g_s_kn`, `calc_effective_tsfc_g_s_kn` | g/(s·kN) |
| `calc_actual_air_kg_s`, `calc_actual_fuel_kg_s` | kg/s, A |
| `calc_bare_required_air_kg_s`, `calc_corrected_required_air_kg_s`, `calc_required_fuel_kg_s` | kg/s, B |
| `calc_thrust_penalty_pct`, `calc_tsfc_increase_pct`, `calc_mass_flow_increase_pct`, `calc_fan_diameter_increase_pct` | Percent. Undefined TSFC increase is blank in CSV |

### Assumptions and limitations

The model lumps external nacelle aerodynamic drag, intake losses and bypass
duct losses. The provisional \(k=0.04\) may double-count internal losses in a
GasTurb model that already includes them. External nacelle drag may also be
double-counted if already included in aircraft \(L/D\). The group must decide
both accounting conventions and justify any external-only or residual \(k\).

The model applies to preliminary cruise design points. Cruise-derived \(k\)
has limited off-design applicability. Intake and bypass losses can persist
at zero flight velocity, where the lumped equation gives zero. The size
correction assumes constant bare specific thrust and TSFC, with fixed fan-face
density, axial velocity and hub-to-tip ratio for the conditional diameter
ratio. Task 1.10 determines absolute fan size. Engine weight, interference,
nacelle geometry design and thermodynamic cycle simulation are outside scope.
The calculator uses supplied FPR and BPR points for comparison.

### Future work

- Validate the physical model independently and justify the applicable range of \(k\).
- Resolve cruise conditions, thrust, engine architecture, design variables,
  mass flow, dimensions and aircraft-level drag accounting.
- Confirm the GasTurb export format and intake/bypass losses, then integrate
  the CSV post-processing with the cycle model.
- Perform feasible design-point optimisation and appropriate fixed-geometry
  off-design analysis.

### References

- N. Cumpsty and A. Heyes, *Jet Propulsion: A Simple Guide to the Aerodynamic
  and Thermodynamic Design and Performance of Jet Engines*, Chapter 7,
  §§7.6–7.8 and Exercises 7.2–7.5. Edition, publisher and year remain to be confirmed.
- Imperial College London, *Aircraft Engine Technology, Coursework Task 1*,
  2026–2027.
- Imperial College London, *AET Coursework Briefing Session*, November 2026,
  slide 22.

