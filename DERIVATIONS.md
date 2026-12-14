# Nacelle Drag Method for Turbofan Engine Optimisation

*Mathematical Derivations and Computational Methodology*

Aircraft Engine Technology | Task 1.5 — Nawal Alisya Mohd Sofiyuddin — Imperial College London
Revision 0.2 — December 2026 (14 December 2026)

> **Purpose of this file.** Machine-readable equivalent of `DERIVATIONS.tex` / `DERIVATIONS.pdf` (revision 0.2) for software development with Codex. Equation numbers in parentheses, e.g. (3.4), are identical to those in the PDF. This is internal documentation, not the final coursework submission. **No Python code exists yet**; the software, tests, GUI and repository described here are *proposed*. All numerical values are textbook reference cases or analytical parametric studies, not results for the group's engine. Codex must implement only the equations in this file and must not resolve the outstanding modelling decisions in §8.

## 1. Introduction and scope

The AET coursework (Task 1) requires an engine cycle design in which fan pressure ratio (FPR) is the independent variable and the optimum FPR accounts for nacelle drag [2, 3]. Task 1.5 develops, justifies and verifies a preliminary nacelle drag method, following Cumpsty and Heyes, Chapter 7, Section 7.6 [1], for the group's GasTurb-based optimisation. It gives nacelle drag, effective thrust, effective specific thrust, effective thrust-specific fuel consumption (TSFC), and the air and fuel mass flow required for a specified effective thrust. Scope: preliminary cruise design point. Nacelle geometry, CFD, aircraft–nacelle interference, structural design and engine weight optimisation are out of scope (§8).

| Output of Task 1.5 | Informs |
|---|---|
| $D_{\text{nac}}$, $F_{N,\text{eff}}$, $\phi$ (eqs. 3.4, 3.8, 3.9) | 1.8 engine model |
| $X_{\text{eff}}$, $\text{TSFC}_{\text{eff}}$ (eqs. 3.10, 3.12) | 1.9 design-point optimisation |
| $\dot m_{a,\text{req}}$, $\dot m_{f,\text{req}}$, $d_{\text{corr}}/d_{\text{bare}}$ (eqs. 3.14, 3.16, 3.18) | 1.10 mass flow and fan diameter |
| Applicability limits of the cruise correction (§6) | 1.11 take-off, 1.12 top-of-climb |
| Sensitivity cases for $k$ (§5) | 1.13 sensitivity and trade-offs |

Inputs are required from 1.2 (aircraft), 1.3 (constraints), 1.4 (loss assumptions) and 1.7 (required thrust).

## 2. Nomenclature

| Symbol | Definition | Unit |
|---|---|---|
| $D_{\text{nac}}$ | Nacelle drag and loss force (equivalent) | N |
| $A_w$ | Nacelle wetted area | m² |
| $A_{\text{capture}}$ | Freestream capture area | m² |
| $A_{\text{annulus}}$ | Physical fan annulus area | m² |
| $d,\ d_h$ | Fan tip, hub diameter | m |
| $\nu$ | Hub-to-tip ratio $d_h/d$ | – |
| $\rho_\infty$ | Freestream density | kg/m³ |
| $\rho_2,\ V_2$ | Fan-face density, axial velocity | kg/m³, m/s |
| $V_\infty,\ M_\infty$ | Flight velocity, Mach number | m/s, – |
| $T_\infty,\ a_\infty$ | Ambient temperature, speed of sound | K, m/s |
| $\gamma,\ R$ | Ratio of specific heats, gas constant | –, J/(kg·K) |
| $q_\infty$ | Dynamic pressure | Pa |
| $C_{D,w}$ | Equivalent drag coefficient (referenced to $A_w$) | – |
| $\lambda$ | Wetted-to-capture-area factor | – |
| $k$ | Empirical nacelle drag constant | – |
| $\dot m_a$ | Total inlet air mass flow, $\dot m_c+\dot m_b=\dot m_c(1+\text{BPR})$ | kg/s |
| $\dot m_c,\ \dot m_b,\ \dot m_f$ | Core air, bypass air, fuel mass flow | kg/s |
| $F_{N,\text{bare}}$ | Bare engine net thrust | N |
| $F_{N,\text{eff}}$ | Effective net thrust | N |
| $F_{N,\text{req}}$ | Required effective thrust per engine | N |
| $F_{N,\text{bare,req}}$ | Bare thrust needed for $F_{N,\text{req}}$ | N |
| $X$ | Bare specific thrust $F_{N,\text{bare}}/\dot m_a$ | m/s |
| $X_{\text{eff}}$ | Effective specific thrust | m/s |
| $\phi$ | Effective-to-bare thrust ratio | – |
| $\delta_F$ | Fractional thrust penalty | – |
| $\text{TSFC}_{\text{bare}},\ \text{TSFC}_{\text{eff}}$ | Bare, effective TSFC | kg/(N·s) |
| $V_{jc},\ V_{jb}$ | Core, bypass jet velocity | m/s |
| FPR | Fan pressure ratio $p_{013}/p_{02}$ (fan exit / inlet stagnation pressure) | – |
| BPR | Bypass ratio $\dot m_b/\dot m_c$ | – |
| OPR | Overall pressure ratio | – |
| $N_e$ | Number of engines | – |
| $W,\ L/D$ | Aircraft weight, lift-to-drag ratio | N, – |

## 3. Mathematical methodology

Reducing fan pressure ratio generally improves propulsive efficiency but decreases specific thrust. Consequently, a greater air mass flow and a larger fan diameter are required to deliver the same net thrust. The associated increase in nacelle size introduces an aerodynamic drag penalty, partially offsetting the improvement in bare engine fuel consumption; the net outcome depends on the cycle, architecture and constraints. The nacelle drag correction is therefore introduced to enable a more representative comparison of candidate engine designs.

### 3.1 Nacelle drag derivation

Mach number $M_\infty=V_\infty/a_\infty$, $a_\infty=\sqrt{\gamma R T_\infty}$ (calorically perfect gas), $\gamma=1.4$, $R=287.05$ J/(kg·K). $T_\infty$ follows from the specified altitude and atmosphere model; cruise Mach number and altitude come from Task 1.2 and are not adopted from the textbook.

$$V_\infty = M_\infty\sqrt{\gamma R T_\infty}\tag{3.1}$$

Conventional drag: $D=q_\infty C_D A_{\text{ref}}$, $q_\infty=\tfrac12\rho_\infty V_\infty^2$. In wetted-area form:

$$D_{\text{nac}}=\tfrac12\rho_\infty V_\infty^2\,C_{D,w}\,A_w\tag{3.2}$$

For a fixed nacelle style and flight Mach number Cumpsty assumes $D_{\text{nac}}\propto A_w\rho_\infty V_\infty^2$ [1]. Because $D_{\text{nac}}$ lumps external drag, intake losses and bypass duct losses, $C_{D,w}$ is an *equivalent* coefficient and $D_{\text{nac}}$ must not be read as purely external drag.

*Scaling (supplementary derivation).* For geometrically similar nacelles $A_w\propto A_{\text{fan}}=\pi d^2/4$. Mass conservation on the freestream capture streamtube gives $A_{\text{capture}}=\dot m_a/(\rho_\infty V_\infty)$; with $A_{\text{fan}}\propto A_{\text{capture}}$ and a dimensionless factor $\lambda$:

$$A_w=\lambda\,\frac{\dot m_a}{\rho_\infty V_\infty}\tag{3.3}$$

The capture area is **distinct** from the physical fan annulus area (density and axial velocity change through the intake); (3.3) is a scaling relation, not fan-face mass conservation (see §3.5). Substituting (3.3) into (3.2), the density cancels:

$$D_{\text{nac}}=\tfrac12\rho_\infty V_\infty^2C_{D,w}\left(\lambda\frac{\dot m_a}{\rho_\infty V_\infty}\right)=\tfrac12C_{D,w}\lambda\,\dot m_aV_\infty\;\Longrightarrow\;\boxed{D_{\text{nac}}=k\,\dot m_a\,V_\infty},\quad k\equiv\tfrac12C_{D,w}\lambda\tag{3.4}$$

Dimensions: $[-][\text{kg/s}][\text{m/s}]=\text{kg·m/s}^2=\text{N}$. $C_{D,w}$ and $\lambda$ are an explanatory reconstruction, not Cumpsty's notation; $k$ is obtained empirically. As recorded in the project brief, Cumpsty (Section 7.6, p. 92) reports that

$$k_{\text{baseline}}=0.04\tag{3.5}$$

gives plausible estimates consistent with tests. It is adopted as a **provisional baseline**. $k$ is dimensionless, depends on fan and nacelle design, includes internal losses, is not a universal drag coefficient, and may vary with Mach number, Reynolds number, geometry and operating point. Its suitability for the group's engine is an outstanding decision (§8).

### 3.2 Effective thrust and specific thrust

Bare specific thrust is defined on the **total** inlet air mass flow $\dot m_a=\dot m_c(1+\text{BPR})$, **not** the core flow:

$$X=\frac{F_{N,\text{bare}}}{\dot m_a}\quad\Longleftrightarrow\quad\dot m_a=\frac{F_{N,\text{bare}}}{X}\tag{3.6}$$

For a separate-flow turbofan with unequal jet velocities, fuel mass addition and non-negligible nozzle pressure thrust, $X\neq V_j-V_\infty$; the thrust-to-mass-flow definition must be used, and any specific thrust reported by GasTurb must be checked against it. Substituting $\dot m_a=F_{N,\text{bare}}/X$ into (3.4) and defining effective thrust as bare thrust less $D_{\text{nac}}$:

$$D_{\text{nac}}=\frac{kV_\infty}{X}\,F_{N,\text{bare}}\tag{3.7}$$

$$F_{N,\text{eff}}=F_{N,\text{bare}}-D_{\text{nac}}=F_{N,\text{bare}}\left(1-\frac{kV_\infty}{X}\right)\tag{3.8}$$

$$\phi\equiv\frac{F_{N,\text{eff}}}{F_{N,\text{bare}}}=1-\frac{kV_\infty}{X}\tag{3.9}$$

$$X_{\text{eff}}\equiv\frac{F_{N,\text{eff}}}{\dot m_a}=X-kV_\infty\tag{3.10}$$

(3.8) is the general form of Cumpsty's Equation 7.6 (p. 92) [1]; the remaining relations are supplementary. Cumpsty's numerical term 9.25 m/s is specific to his case and **must not be hard-coded**: $kV_\infty$ is calculated from the inputs. A positive-thrust solution requires

$$0<\phi\le1\quad\Longleftrightarrow\quad X>kV_\infty\tag{3.11}$$

and cases violating this must be rejected.

### 3.3 Effective TSFC

With $\text{TSFC}_{\text{bare}}=\dot m_f/F_{N,\text{bare}}$ and $\text{TSFC}_{\text{eff}}=\dot m_f/F_{N,\text{eff}}=\dot m_f/(\phi F_{N,\text{bare}})$:

$$\text{TSFC}_{\text{eff}}=\frac{\text{TSFC}_{\text{bare}}}{1-kV_\infty/X}=\frac{\text{TSFC}_{\text{bare}}}{\phi},\qquad\Delta\text{TSFC}_\%=100\left(\frac1\phi-1\right)\tag{3.12}$$

The correction compares fuel burn per unit *useful* thrust; $\dot m_f$, the thermodynamic cycle and component efficiencies are unchanged. When the drag penalty is positive ($0<\phi<1$), the percentage TSFC increase $100(1/\phi-1)$ exceeds the percentage thrust loss $100(1-\phi)$, because the denominator also changes; both are zero when the drag correction is zero ($\phi=1$).

### 3.4 Required engine mass flow and fuel flow

For a required effective thrust $F_{N,\text{req}}$: $F_{N,\text{req}}=\dot m_{a,\text{req}}X-k\dot m_{a,\text{req}}V_\infty=\dot m_{a,\text{req}}(X-kV_\infty)$, hence

$$\dot m_{a,\text{bare}}=\frac{F_{N,\text{req}}}{X}\tag{3.13}$$

$$\dot m_{a,\text{req}}=\frac{F_{N,\text{req}}}{X-kV_\infty}=\frac{F_{N,\text{req}}}{X\phi}\tag{3.14}$$

$$F_{N,\text{bare,req}}=F_{N,\text{req}}+D_{\text{nac}}=\frac{F_{N,\text{req}}}{\phi}\tag{3.15}$$

$$\dot m_{f,\text{req}}=\text{TSFC}_{\text{eff}}\,F_{N,\text{req}}=\frac{\text{TSFC}_{\text{bare}}\,F_{N,\text{req}}}{\phi}=\text{TSFC}_{\text{bare}}\,F_{N,\text{bare,req}}\tag{3.16}$$

The last equality in (3.16) is an independent arithmetic cross-check. These relations assume specific thrust and bare TSFC are unchanged when the engine is resized at the design point (A05, A06); they are not a substitute for off-design analysis of a fixed-geometry engine.

### 3.5 Performance penalties and implications for fan diameter

From (3.7), (3.9) and (3.14), $\dot m_{a,\text{req}}/\dot m_{a,\text{bare}}=1/\phi$, so

$$\delta_F=\frac{D_{\text{nac}}}{F_{N,\text{bare}}}=\frac{kV_\infty}{X}=1-\phi,\qquad\Delta F_\%=100\,\delta_F,\qquad\Delta\dot m_{a,\%}=\Delta\text{TSFC}_\%=100\left(\frac1\phi-1\right)\tag{3.17}$$

For fixed $V_\infty$ and $X$, $\delta_F$ is linear in $k$ but $\Delta\text{TSFC}_\%$ and $\Delta\dot m_{a,\%}$ are nonlinear in $k$. All penalties grow as $X$ falls. Fan diameter (interface with Task 1.10): $A_{\text{annulus}}=\tfrac\pi4(d^2-d_h^2)=\tfrac{\pi d^2}{4}(1-\nu^2)$ and $\dot m_a=\rho_2V_2A_{\text{annulus}}$, so

$$d=\sqrt{\frac{4\dot m_a}{\pi\rho_2V_2(1-\nu^2)}}\;\Longrightarrow\;\frac{d_{\text{corr}}}{d_{\text{bare}}}=\frac{1}{\sqrt\phi}\tag{3.18}$$

The ratio holds only for unchanged fan-face conditions and $\nu$. Final engine dimensions are set in Task 1.10.

## 4. Verification against textbook calculations

Cumpsty's Exercises 7.2–7.5 (pp. 88–93) provide a mathematical verification case. **Verification** shows the equations are evaluated correctly. It is **not validation**: agreement with a textbook calculation is not independent experimental evidence that the model represents real nacelle drag, which remains outstanding.

Reference conditions (the textbook's illustrative aircraft, **not** the group's): $M_\infty=0.78$ at 35 000 ft, $V_\infty=231$ m/s, $F_{N,\text{req}}=38.9$ kN, OPR $=45$, $T_{04}=1500$ K, $k=0.04$. Consistency check: (3.1) with the ISA temperature at 10 668 m (218.81 K) gives 231.3 m/s, within 0.13 % of 231 m/s.

**Reference engine cycle data** (Exercise 7.2, p. 89):

| FPR | BPR | $X$ (m/s) | Bare SFC (g/(s·kN)) |
|---|---|---|---|
| 1.4 | 13.8 | 91.8 | 12.18 |
| 1.5 | 11.2 | 108.6 | 12.49 |
| 1.6 | 9.4 | 123.9 | 12.77 |

**Worked example, FPR = 1.5, $k=0.04$.** $kV_\infty=0.04\times231=9.24$ m/s; $X=108.6$ m/s; $F_{N,\text{req}}=38\,900$ N; $\text{TSFC}_{\text{bare}}=12.49$ g/(s·kN) $=1.249e-5$ kg/(N·s) (eq. (7.1)). Intermediates are carried at higher precision than shown.

| Quantity (equation) | Calculation | Result |
|---|---|---|
| $\phi$ (3.9) | $1-9.24/108.6=1-0.085083$ | 0.914917 |
| $X_{\text{eff}}$ (3.10) | $108.6-9.24$ | 99.36 m/s |
| $\Delta F_\%$ (3.17) | $100\times0.085083$ | 8.51 % |
| $\dot m_{a,\text{bare}}$ (3.13) | $38900/108.6$ | 358.195 kg/s |
| $\dot m_{a,\text{req}}$ (3.14) | $38900/99.36$ | 391.506 kg/s |
| $D_{\text{nac}}$ (3.4) | $0.04\times391.506\times231$ | 3.618 kN |
| $F_{N,\text{bare,req}}$ (3.15) | $38900/0.914917$; check $38900+3617.5$ | 42.52 kN |
| $\text{TSFC}_{\text{eff}}$ (3.12) | $12.49/0.914917$ | 13.6515 g/(s·kN) |
| $\Delta\text{TSFC}_\%$ (3.12) | $100(1/0.914917-1)$ | 9.30 % |
| $\dot m_{f,\text{req}}$ (3.16) | $13.6515\times10^{-6}\times38900$; check $12.49\times10^{-6}\times42517.5=0.5310$ | 0.5310 kg/s |
| $\Delta\dot m_{a,\%}$ (3.17) | $100(391.506/358.195-1)$ | 9.30 % |
| $d_{\text{corr}}/d_{\text{bare}}$ (3.18) | $1/\sqrt{0.914917}$ | 1.0455 (+4.55 %) |

**Comparison with published answers** (Exercises 7.4 and 7.5), $kV_\infty=9.24$ m/s; Diff. is (calculated − published)/published:

| FPR | $\dot m_{a,\text{bare}}$ publ. | calc. | $\dot m_{a,\text{req}}$ publ. | calc. | Diff. (%) | $\text{TSFC}_{\text{eff}}$ publ. | calc. | Diff. (%) |
|---|---|---|---|---|---|---|---|---|
| 1.4 | 424 | 423.75 | 472 | 471.17 | -0.18 | 13.55 | 13.543 | -0.05 |
| 1.5 | 358 | 358.20 | 392 | 391.51 | -0.13 | 13.65 | 13.652 | 0.01 |
| 1.6 | 314 | 313.96 | 339 | 339.26 | 0.08 | 13.80 | 13.799 | -0.01 |

All calculated values agree with the published answers to within 0.83 kg/s (0.18 %) in mass flow and 0.05 % in SFC, consistent with rounding of the published values (whole kg/s; two decimals for SFC). Cumpsty's Equation 7.6 uses a rounded 9.25 m/s rather than $0.04\times231=9.24$ m/s, which alone changes $\dot m_{a,\text{req}}$ by only 0.03–0.06 kg/s.

**Plot data** (PDF Figure 1; only the three textbook cases exist, lines between them are guides to the eye, not cycle solutions; $k=0.04$):

| FPR | Bare TSFC | Effective TSFC | $\dot m_{a,\text{bare}}$ (kg/s) | $\dot m_{a,\text{req}}$ (kg/s) |
|---|---|---|---|---|
| 1.4 | 12.18 | 13.5432 | 423.7473 | 471.1725 |
| 1.5 | 12.49 | 13.6515 | 358.1952 | 391.5056 |
| 1.6 | 12.77 | 13.7991 | 313.9629 | 339.2639 |

The effective TSFC curve is flatter than the bare curve: bare TSFC rises by 0.59 g/(s·kN) across the cases but effective TSFC by only 0.256 g/(s·kN), because drag penalises low-$X$ (low-FPR) designs more heavily. Three points cannot identify a minimum and none is constructed. As recorded in the brief, Cumpsty (Sections 7.6–7.7) notes that nacelle drag alone does not give a clear minimum for his example.

**High-precision calculated benchmarks for the functional tests** (computed from the governing equations at $k=0.04$; kept separate from the rounded published answers above):

| FPR | $\dot m_{a,\text{bare}}$ (kg/s) | $\dot m_{a,\text{req}}$ (kg/s) | $D_{\text{nac}}$ (N) | $F_{N,\text{bare,req}}$ (N) | $\text{TSFC}_{\text{eff}}$ (g/(s·kN)) | $\Delta\text{TSFC}_\%$ | $\dot m_{f,\text{req}}$ (kg/s) | $d_{\text{corr}}/d_{\text{bare}}$ |
|---|---|---|---|---|---|---|---|---|
| 1.4 | 423.7473 | 471.1725 | 4353.63 | 43253.63 | 13.54317 | 11.1919 % | 0.52683 | 1.05448 |
| 1.5 | 358.1952 | 391.5056 | 3617.51 | 42517.51 | 13.65151 | 9.2995 % | 0.53104 | 1.04546 |
| 1.6 | 313.9629 | 339.2639 | 3134.80 | 42034.80 | 13.79908 | 8.0586 % | 0.53678 | 1.03951 |

## 5. Preliminary sensitivity analysis

$k$ is varied over 0, 0.02, 0.04 and 0.06. The low and high values are illustrative sensitivity cases (±50 % about the baseline), **not** experimentally established bounds. This is an analytical parametric study of the textbook data ($V_\infty=231$ m/s, $F_{N,\text{req}}=38.9$ kN), not an engine simulation; the sensitivity analysis for the group's engine belongs to Task 1.13.

| $k$ | $\Delta\text{TSFC}_\%$ FPR 1.4 | 1.5 | 1.6 | $\dot m_{a,\text{req}}$ (kg/s) FPR 1.4 | 1.5 | 1.6 |
|---|---|---|---|---|---|---|
| 0.00 | 0.00 | 0.00 | 0.00 | 423.7 | 358.2 | 314.0 |
| 0.02 | 5.30 | 4.44 | 3.87 | 446.2 | 374.1 | 326.1 |
| 0.04 | 11.19 | 9.30 | 8.06 | 471.2 | 391.5 | 339.3 |
| 0.06 | 17.78 | 14.63 | 12.60 | 499.1 | 410.6 | 353.5 |

Effective TSFC (g/(s·kN)) against FPR for each $k$ (PDF Figure 2; $k=0$ is the bare TSFC):

| $k$ | FPR 1.4 | FPR 1.5 | FPR 1.6 |
|---|---|---|---|
| 0.00 | 12.180 | 12.490 | 12.770 |
| 0.02 | 12.825 | 13.045 | 13.265 |
| 0.04 | 13.543 | 13.652 | 13.799 |
| 0.06 | 14.346 | 14.317 | 14.378 |

At FPR = 1.5 the TSFC increase is 4.44 %, 9.30 % and 14.63 % for $k=0.02$, 0.04 and 0.06: the response is nonlinear because $\phi$ appears in the denominator of (3.12), and it is larger at lower FPR because $X$ is smaller. For $k\le0.04$ effective TSFC rises monotonically with FPR across the three cases. At $k=0.06$ the lowest value occurs at FPR = 1.5, but only by 0.029 g/(s·kN) (0.2 %) relative to FPR = 1.4. With three points, rounded inputs and an uncertain $k$, this does **not** show that nacelle drag produces a clear optimum FPR; it shows only that the ranking of nearby cases is sensitive to $k$.

## 6. GasTurb integration

**Inputs per candidate engine:** FPR and BPR; cruise Mach number and ambient temperature (or $V_\infty$); total inlet air mass flow; bare net thrust; bare TSFC or fuel flow; the adopted $k$; the effective thrust requirement; and the intake and bypass duct pressure losses already in the cycle model. The nacelle model does not itself compute FPR, BPR, temperatures, nozzle performance or efficiencies; these come from GasTurb or the wider cycle model.

**Procedure** (PDF Figure 3). For each candidate FPR and BPR:

1. Specify cruise conditions and $F_{N,\text{req}}$ (Tasks 1.2, 1.7); select candidate FPR and BPR.
2. GasTurb: obtain $F_{N,\text{bare}}$, $\dot m_a$, $\dot m_f$; compute $X$ (3.6) and $\text{TSFC}_{\text{bare}}$.
3. Apply the correction: $\phi$ (3.9) and $\text{TSFC}_{\text{eff}}$ (3.12).
4. Size: required mass flow (3.14), fan and core diameter; check the applicable feasibility constraints: turbine entry and compressor delivery temperatures, minimum rear compressor blade height, take-off and climb thrust requirements (defined in the wider coursework, not finalised here).
5. Record the candidate if feasible; discard it otherwise. Repeat for all candidates.
6. Only after infeasible candidates are discarded, select the BPR with the lowest $\text{TSFC}_{\text{eff}}$, then the preferred FPR: $\min_{\text{FPR,BPR}}\text{TSFC}_{\text{eff}}$ over the feasible set.

If resizing changes efficiencies or losses, iterate the engine rather than assuming constant $X$ and $\text{TSFC}_{\text{bare}}$. Equal core and bypass jet velocities are **not** imposed: the velocity ratio emerges from the cycle (the coursework suggests $V_{jc}/V_{jb}\approx1.2$ for a high-BPR engine as guidance only; Cumpsty's $V_{jb}/V_{jc}\approx0.92$ in Section 7.8 is specific to his engine).

**Double-counting of engine losses.** Cumpsty's $k$ includes intake losses, bypass duct losses and external drag, while GasTurb may already include intake and duct pressure losses; applying the full $k=0.04$ to a loss-inclusive cycle may double-count them. *Convention A:* omit the relevant intake and duct losses from the reference cycle and apply the full correction. *Convention B:* include the internal losses in GasTurb and apply only an independently justified external or residual installation correction; the full $k=0.04$ then cannot be read as an external drag coefficient and a revised value needs evidence or calibration. No proportion may be arbitrarily subtracted from $k$. **Neither convention has been selected by the group.**

**Double-counting of aircraft drag.** For steady level cruise $L=W$:

$$D_{\text{aircraft}}=\frac{W}{L/D},\qquad F_{\text{req,engine}}=\frac{D_{\text{aircraft}}}{N_e}\tag{6.1}$$

If the aircraft $L/D$ already includes nacelle drag, deducting $D_{\text{nac}}$ again from engine thrust double-counts it. The group must state whether the thrust requirement is airframe-only or includes a baseline nacelle contribution; where appropriate, apply only the *change* in nacelle drag relative to a baseline. This is separate from the internal-loss issue.

**Off-design applicability and resizing.** The correction is a cruise design-point comparison tool. Since $D_{\text{nac}}=k\dot m_aV_\infty$ vanishes at $V_\infty=0$ although intake and duct losses persist at static take-off, a constant cruise-derived $k$ must not be applied across the flight envelope, and top-of-climb suitability must be assessed at its actual Mach number, altitude and engine operating point. Design-point resizing (3.14) rescales an engine at constant $X$; true off-design performance of a fixed-geometry engine must come from the engine model, not from resizing at each condition.

## 7. Computational implementation and repository structure

This section specifies behaviour only. **No Python code is written and none of the software exists yet.** The mathematical module (`calculations.py`) must be independent of any graphical interface.

### 7.1 Units

All calculations use SI internally: N, m/s, kg/s, K, Pa, m, kg/(N·s). The interface may display kN, ft, g/(s·kN) and percent. Since 1 g = 10⁻³ kg and 1 kN = 10³ N:

$$\text{TSFC}_{\text{SI}}=10^{-6}\,\text{TSFC}_{\text{g/(s·kN)}},\qquad\text{TSFC}_{\text{g/(s·kN)}}=10^{6}\,\text{TSFC}_{\text{SI}}\tag{7.1}$$

### 7.2 Inputs and calculation modes

Proposed input names (not existing code):

| Name | Description (unit) |
|---|---|
| `mach` | Flight Mach number (–) |
| `ambient_temperature` | $T_\infty$ (K) |
| `flight_velocity` | $V_\infty$ (m/s) |
| `air_mass_flow` | Actual total $\dot m_a$ (kg/s) |
| `bare_net_thrust` | $F_{N,\text{bare}}$ (N) |
| `specific_thrust` | $X$ (m/s) |
| `bare_tsfc` | Bare TSFC (kg/(N·s)) |
| `fuel_mass_flow` | $\dot m_f$ (kg/s) |
| `drag_constant` | $k$ (–) |
| `required_effective_thrust` | $F_{N,\text{req}}$ (N) |
| `fan_pressure_ratio` | FPR (–) |
| `bypass_ratio` | BPR (–) |

The inputs are not independent. The software derives missing quantities where possible ($X$ from $F_{N,\text{bare}}$ and total $\dot m_a$; $\text{TSFC}_{\text{bare}}$ from $\dot m_f$ and $F_{N,\text{bare}}$; $V_\infty$ from Mach number and $T_\infty$) and must check redundant inputs for consistency rather than silently choosing between conflicting values. FPR and BPR are carried for labelling and optimisation bookkeeping only. Two modes are required, since actual and resized mass flow must not be confused:

| Mode | Inputs | Outputs |
|---|---|---|
| **A**: evaluate an existing engine (no resizing) | Actual total $\dot m_a$, $F_{N,\text{bare}}$, $\text{TSFC}_{\text{bare}}$ or $\dot m_f$, $V_\infty$, $k$ | $D_{\text{nac}}$, $F_{N,\text{eff}}$, $X$, $X_{\text{eff}}$, $\text{TSFC}_{\text{eff}}$, thrust penalty, TSFC increase |
| **B**: size for a required effective thrust | $X$, $\text{TSFC}_{\text{bare}}$, $F_{N,\text{req}}$, $V_\infty$, $k$ | $\dot m_{a,\text{bare}}$, $\dot m_{a,\text{req}}$, $D_{\text{nac}}$ at $\dot m_{a,\text{req}}$, $F_{N,\text{bare,req}}$, $\text{TSFC}_{\text{eff}}$, $\dot m_{f,\text{req}}$, $\Delta\dot m_{a,\%}$, $d_{\text{corr}}/d_{\text{bare}}$ |

### 7.3 Proposed functions

Proposed interfaces, not implemented functions. Each implements only the cited equations.

| Function | Inputs → outputs | Eq. |
|---|---|---|
| `calculate_flight_velocity()` | $M_\infty$, $T_\infty$ → $V_\infty$ | (3.1) |
| `calculate_specific_thrust()` | $F_{N,\text{bare}}$, total $\dot m_a$ → $X$ | (3.6) |
| `calculate_nacelle_drag()` | $k$, $\dot m_a$, $V_\infty$ → $D_{\text{nac}}$ | (3.4) |
| `calculate_thrust_correction_factor()` | $k$, $V_\infty$, $X$ → $\phi$ | (3.9) |
| `calculate_effective_thrust()` | $F_{N,\text{bare}}$, $\phi$ → $F_{N,\text{eff}}$ | (3.8) |
| `calculate_effective_specific_thrust()` | $X$, $k$, $V_\infty$ → $X_{\text{eff}}$ | (3.10) |
| `calculate_effective_tsfc()` | $\text{TSFC}_{\text{bare}}$, $\phi$ → $\text{TSFC}_{\text{eff}}$ | (3.12) |
| `calculate_thrust_penalty()` | $\phi$ (or $k$, $V_\infty$, $X$) → $\delta_F$, $\Delta F_\%$ | (3.17) |
| `calculate_tsfc_increase()` | $\phi$, $\text{TSFC}_{\text{bare}}>0$ → $\Delta\text{TSFC}_\%$ | (3.12) |
| `calculate_required_bare_mass_flow()` | $F_{N,\text{req}}$, $X$ → $\dot m_{a,\text{bare}}$ | (3.13) |
| `calculate_required_corrected_mass_flow()` | $F_{N,\text{req}}$, $X$, $k$, $V_\infty$ → $\dot m_{a,\text{req}}$ | (3.14) |
| `calculate_required_bare_thrust()` | $F_{N,\text{req}}$, $\phi$ → $F_{N,\text{bare,req}}$ | (3.15) |
| `calculate_required_fuel_flow()` | $\text{TSFC}_{\text{eff}}$, $F_{N,\text{req}}$ → $\dot m_{f,\text{req}}$ | (3.16) |
| `calculate_mass_flow_increase()` | $\phi$ → $\Delta\dot m_{a,\%}$ | (3.17) |
| `calculate_fan_diameter_ratio()` | $\phi$ → $d_{\text{corr}}/d_{\text{bare}}$ | (3.18) |
| `evaluate_existing_engine()` | Mode A driver | (3.4)–(3.12) |
| `size_engine_for_required_thrust()` | Mode B driver; assumes constant $X$, $\text{TSFC}_{\text{bare}}$ | (3.13)–(3.18) |

### 7.4 Input validation and testing

The implementation must enforce

$$\dot m_a>0,\ F_{N,\text{bare}}>0,\ F_{N,\text{req}}>0,\ X>0,\ k\ge0,\ V_\infty\ge0,\ \text{TSFC}_{\text{bare}}\ge0,\ T_\infty>0,\ X-kV_\infty>0\tag{7.2}$$

and all inputs must be finite. When a percentage TSFC increase is reported, $\text{TSFC}_{\text{bare}}>0$ is required: the increase is defined relative to $\text{TSFC}_{\text{bare}}$ and is undefined for zero baseline fuel consumption, so it must then be reported as undefined (not as zero or infinity). Invalid or inconsistent inputs raise descriptive errors. Mathematical validity is distinguished from physical applicability: for example $V_\infty=0$ is mathematically valid but must raise an applicability warning (§6).

*Unit tests* (`tests/`) cover: each governing equation; unit conversions (7.1); the zero-drag limit ($k=0\Rightarrow\phi=1$); the $V_\infty=0$ limit; negative and non-finite inputs; non-positive $X-kV_\infty$; consistency of alternative paths (for example the two forms of (3.16)); and redundant-input consistency. *Functional verification tests* (`functional_tests/`) reproduce the Exercise 7.4–7.5 cases of §4. High-precision calculated benchmarks are kept separate from rounded textbook answers and given appropriate tolerances: for example 1 kg/s against the whole-number published mass flows (the largest difference in the comparison table is 0.83 kg/s), and far tighter floating-point tolerances for direct equation tests. The software must not be described as verified until the tests have been executed.

### 7.5 Repository structure

Proposed (repository name `Nacelle-Drag-Method`); none of these files exists yet.

```
Nacelle-Drag-Method/
├── data/
│   ├── cumpsty_reference.csv
│   └── gasturb_results.csv
├── functional_tests/
│   └── test_cumpsty_verification.py
├── images/
├── tests/
│   ├── test_calculations.py
│   └── test_input_validation.py
├── .gitignore
├── DERIVATIONS.md
├── DERIVATIONS.tex
├── README.md
├── calculations.py
├── gui.py
├── main.py
├── requirements.txt
└── variables.py
```

- **`calculations.py`**: the functions of §7.3. Independent of the GUI; no hard-coded aircraft conditions; SI units internally; importable by the optimisation code; docstrings, type hints and input validation; implements only documented equations.
- **`variables.py`**: constants, defaults and display-unit settings. $k=0.04$ is a configurable default; textbook reference conditions are kept distinct from the group's aircraft conditions.
- **`gui.py`, `main.py`**: interface and entry point only: Mode A and B, input editing, results, sweeps and plots, import and export. The GUI calls `calculations.py` and duplicates no mathematics.
- **`tests/`, `functional_tests/`**: unit tests, and the Exercise 7.4–7.5 verification of §4.
- **`data/`**: `cumpsty_reference.csv`: textbook reference cases. `gasturb_results.csv`: placeholder for future cycle results; its contents must not be invented.
- **`DERIVATIONS.tex`, `DERIVATIONS.md`**: the formal document, and this machine-readable version, kept consistent with each other.
- **`README.md`, `requirements.txt`, `.gitignore`, `images/`**: overview, installation and limitations; dependencies added only when needed; exclusion of caches, virtual environments and build artefacts; generated plots and diagrams.

## 8. Assumptions, limitations and outstanding decisions

"Open" items must be resolved before integration into the group's engine model. They do not prevent development of the standalone calculator.

| ID | Item | Implication and action | Status |
|---|---|---|---|
| A01 | Steady cruise design point | Transients excluded. | Assumed |
| A02 | Geometrically similar nacelles | $A_w\propto A_{\text{fan}}$; a different nacelle shape at low FPR would mis-estimate drag. Compare with comparable engines. | Assumed |
| A03 | Fixed $k$ for a comparison | Geometry, Reynolds and Mach effects unresolved. Vary in Task 1.13. | Assumed |
| A04 | Baseline $k=0.04$ | Textbook estimate. At fixed $V_\infty$ and $X$ the fractional thrust penalty $\delta_F=kV_\infty/X$ is linear in $k$, whereas the TSFC and mass-flow penalties $100[1/(1-kV_\infty/X)-1]$ are nonlinear (§5). Suitability for the group's engine needs independent evidence. | Open |
| A05, A06 | Constant $X$ and $\text{TSFC}_{\text{bare}}$ when resizing | Enable closed-form mass and fuel flow; re-evaluate with GasTurb after resizing. | Assumed |
| A07 | Lumped external drag and internal losses | Risk of double-counting with GasTurb losses; select Convention A or B (§6). Intake recovery and bypass duct loss assumptions pending cycle configuration. | Open |
| A08 | Aircraft $L/D$ accounting | Risk of double-counting nacelle drag in the thrust requirement; agree a consistent force balance (§6). | Open |
| A09 | Engine weight excluded | Cumpsty (Section 7.7) uses $W_{\text{engine}}\propto d^{2.4}$ and finds a clearer optimum FPR when weight is included. Weight is not modelled here, so minimum $\text{TSFC}_{\text{eff}}$ need not minimise mission fuel burn. Not implemented unless requested. | Limitation |
| A10, A11 | No interference or nacelle geometry | Installation performance may differ; external drag cannot yet be independently estimated. Revisit after Task 1.10. | Limitation |
| A12 | Cruise-derived correction | Limited off-design applicability; use the engine model for off-design (§6). | Limitation |
| A13 | No independent validation | Textbook agreement is verification only; a literature search for nacelle drag data is needed. | Open |
| A14 | Unequal jet velocities allowed | Use the general definition of $X$ (3.6). | Assumed |
| D01 | Aircraft Mach number, altitude, required cruise thrust | From Tasks 1.2 and 1.7. | Pending |
| D02 | Engine architecture; final mass flow and dimensions | From Tasks 1.3, 1.9 and 1.10; no values invented here. | Pending |
| D03 | External-only coefficient; justified range of $k$ | Needs supporting evidence and literature review. | Open |

## 9. References

1. N. Cumpsty and A. Heyes, *Jet Propulsion: A Simple Guide to the Aerodynamic and Thermodynamic Design and Performance of Jet Engines*. Edition, publisher and year: **to be confirmed from the physical copy**. Chapter 7, pp. 82–98: Sections 7.1, 7.4–7.8 (Section 7.6, pp. 91–93; Equation 7.6, p. 92; Section 7.7, pp. 93–95; Section 7.8, pp. 96–97), Exercises 7.2–7.5 (pp. 88–93). *Source verification:* the principal nacelle drag equations, the empirical constant $k=0.04$ and the reference exercise values used here were cross-checked against photographs of Chapter 7 (pp. 82–98) in a separate technical review. The edition, publisher and publication year have not yet been supplied and remain to be confirmed.
2. Imperial College London, *Aircraft Engine Technology, Coursework Task 1*, 2026–2027 (recommended design process; guidance on nacelle drag, FPR and unequal core and bypass jet velocities).
3. Imperial College London, *AET Coursework Briefing Session*, November 2026 (slide 22: role of nacelle drag in selecting the optimum FPR).
