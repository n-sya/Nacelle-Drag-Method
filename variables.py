"""Physical constants, display conversions and software defaults."""

GAMMA = 1.4
AIR_GAS_CONSTANT = 287.05
BASELINE_DRAG_CONSTANT = 0.04
SENSITIVITY_DRAG_CONSTANTS = (0.00, 0.02, 0.04, 0.06)
N_TO_KN = 0.001
KN_TO_N = 1000.0
FT_TO_M = 0.3048
M_TO_FT = 1 / FT_TO_M
SI_TO_DISPLAY_TSFC = 1e6
DISPLAY_TO_SI_TSFC = 1e-6
CONSISTENCY_RTOL = 1e-6
STATIC_WARNING = (
    "Static condition: the lumped correction is zero. Intake and bypass "
    "duct losses can still persist. This model is for cruise design points."
)

