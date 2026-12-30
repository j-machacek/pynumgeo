# BAW-eBSM

`BAW-eBSM` is an extended bounding surface model for sands. It combines a bounding-surface plasticity formulation with stress-dependent stiffness, a critical-state description of density effects, cap hardening and optional extensions for fabric evolution, small-strain stiffness and minimum void ratio effects.

The basic version of the model is obtained by setting `ID_cap = ID_fab = ID_ss = ID_min = 0`. The complete input vector must nevertheless be supplied, i.e. parameters belonging to inactive extensions still occupy their positions in the input file.


## Input syntax

```numgeo
*Mechanical = BAW-eBSM
G0_ref (F/A), p_ref (F/A), m (-), nu (-), m_cone (-), phi_csc (deg), p_t (F/A), e_cs0 (-)
lambda (-), xsi (-), m_d (-), A_d (-), m_b (-), h_0 (-), Eoed_ref (F/A), m_oed (-), n_oed (-), K0 (-)
ID_cap (-), p_r (F/A), rho_c (-), omega (-), ID_fab (-), N_f (see table), a (-), F_f (see table), C_f (-), c_z (-), z_max (-)
ID_ss (-), m_R (-), R (-), beta_R (-), chi (-), gamma_lim (-), zeta (-), ID_min (-), e_min0 (-), b (-), bulk_w (F/A)
```

### Material parameters

The material parameters for `BAW-eBSM` are:

|  # |        Symbol       | Unit | Description                                                                                                                                                 |
| :-: | :-----------------: | :--: | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
|  1 |    $G_0^{ref}$      |  F/A | Reference shear modulus parameter.                                                                                                                          |
|  2 |      $p_{ref}$      |  F/A | Reference mean effective stress. Use the sign convention of the input file; compressive stresses are negative in the example below.                           |
|  3 |        $m$          |   –  | Exponent controlling the stress dependency of the elastic shear stiffness.                                                                                   |
|  4 |       $\nu$         |   –  | Poisson's ratio, $-1 < \nu < 0.5$ (other values are rejected).                                                                                                      |
|  5 |     $m_{cone}$      |   –  | Opening parameter of the cone yield surface.                                                                                                                |
|  6 |  $\varphi_{csc}$    |  deg | Critical-state friction angle.                                                                                                                              |
|  7 |       $p_t$         |  F/A | Suction pressure or stress-shift parameter.                                                                                                                  |
|  8 |     $e_{cs0}$       |   –  | Critical-state void ratio at zero pressure.                                                                                                                  |
|  9 |      $\lambda$      |   –  | Slope parameter of the critical-state line.                                                                                                                  |
| 10 |       $\xi$         |   –  | Exponent controlling the stress dependency of the critical-state line.                                                                                       |
| 11 |       $m_d$         |   –  | Parameter of the dilatancy state function $f_{sd} = \exp(m_d\,\mathrm{sgn}\,\psi\sqrt{\lvert\psi\rvert})$ (Eq. 3.24). |
| 12 |       $A_d$         |   –  | Dilatancy constant $A_d$ (Eq. 2.34). |
| 13 |       $m_b$         |   –  | Bounding-surface parameter, $M^b = \exp(m_b\langle-\psi\rangle)M_c$ (Eq. 3.8). |
| 14 |       $h_0$         |   –  | Cone hardening parameter (Eq. 3.9). |
| 15 |  $E_{oed}^{ref}$    |  F/A | Reference oedometer modulus (Eq. 3.30). |
| 16 |     $m_{oed}$       |   –  | Exponent controlling the stress dependency of the oedometric stiffness.                                                                                      |
| 17 |     $n_{oed}$       |   –  | Exponent controlling the void-ratio dependency of the oedometric stiffness.                                                                                  |
| 18 |       $K_0$         |   –  | Earth pressure coefficient at rest, $0 < K_0 < 1$ (other values are rejected). Used for the cap (Eqs. 3.30, 3.31, 3.38), not for the initial stresses. |
| 19 |    $ID_{cap}$       |   –  | Flag for the cap hardening (oedometric or LCC) and the loading direction factor of the cap.                                                                                                                              |
| 20 |       $p_r$         |  F/A | LCC reference pressure, used for `ID_cap = 1` and `3`.                                                                                              |
| 21 |      $\rho_c$       |   –  | LCC parameter, used for `ID_cap = 1` and `3`.                                                                                                      |
| 22 |      $\omega$       |   –  | LCC exponent, used for `ID_cap = 1` and `3`.                                                                                                       |
| 23 |    $ID_{fab}$       |   –  | Flag for the fabric evolution extension.                                                                                                                     |
| 24 |       $N_f$         | – (fab1); A/F (fab3) | Fabric scaling factor, used for `ID_fab = 1` and `ID_fab = 3`.                                                                                              |
| 25 |        $a$          |   –  | Exponent of the fabric hardening factor $h_{fab}$, used for `ID_fab = 1` and `ID_fab = 3`. |
| 26 |       $F_f$         | – (fab1); A/F (fab3) | Evolution speed of the fabric tensor, used for `ID_fab = 1` and `ID_fab = 3`. |
| 27 |       $C_f$         |   –  | Limit of the fabric tensor, used for `ID_fab = 1` and `ID_fab = 3`. |
| 28 |       $c_z$         |   –  | Fabric-dilatancy evolution factor, used for `ID_fab = 2`.                                                                                                   |
| 29 |     $z_{max}$       |   –  | Scaling factor of the fabric tensor, used for `ID_fab = 2`.                                                                                                 |
| 30 |     $ID_{ss}$       |   –  | Flag for the small-strain stiffness extension.                                                                                                               |
| 31 |       $m_R$         |   –  | Stiffness factor for a $180^\circ$ strain reversal. The default factor for a $90^\circ$ reversal is $m_T = 2m_R/5$; the optional `M_T` parameter can override it.                         |
| 32 |        $R$          |   –  | Elastic shear strain limit, used for `ID_ss = 1`.                                                                                                           |
| 33 |     $\beta_R$       |   –  | Intergranular-strain evolution exponent $\beta_R$ (Eq. 3.47), used for `ID_ss = 1`. |
| 34 |       $\chi$        |   –  | Interpolation exponent $\chi$ of the small-strain factor (Eq. 3.49), used for `ID_ss = 1`. |
| 35 |   $\gamma_{lim}$    |   –  | Shear strain defining the small-strain contour memory, used for `ID_ss = 2` and `ID_ss = 3`.                                                                |
| 36 |      $\zeta$        |   –  | Exponent $\zeta$ of the stiffness degradation (Eq. 3.44), used for `ID_ss = 2` and `ID_ss = 3`. |
| 37 |    $ID_{min}$       |   –  | Flag for the minimum-void-ratio extension.                                                                                                                   |
| 38 |     $e_{min0}$      |   –  | Minimum void ratio, used for `ID_min = 1`.                                                                                                                   |
| 39 |        $b$          |   –  | Exponent of the minimum-void-ratio factor (Eq. 3.54), used for `ID_min = 1`. |
| 40 |      $K_w$          |  F/A | Bulk modulus of the pore water for undrained analyses using a penalty approach. Set to `0` if this option is not used.                                      |

!!! note "Extension flags"

    The following flags are available:

    - `ID_cap = 0`: cap with oedometric hardening (the cap is still active).
    - `ID_cap = 1`: LCC hardening function.
    - `ID_cap = 2`: oedometric hardening with the loading direction factor of the cap (see below).
    - `ID_cap = 3`: LCC hardening with the loading direction factor of the cap.
    - `ID_fab = 0`: no fabric evolution.
    - `ID_fab = 1`: fabric evolution as a function of plastic volumetric strain.
    - `ID_fab = 2`: fabric-dilatancy evolution.
    - `ID_fab = 3`: fabric evolution as a function of dissipated energy.
    - `ID_ss = 0`: no small-strain stiffness extension.
    - `ID_ss = 1`: small-strain stiffness with intergranular strains.
    - `ID_ss = 2`: small-strain stiffness concept with stress contours.
    - `ID_ss = 3`: small-strain stiffness concept with strain contours.
    - `ID_min = 0`: no minimum-void-ratio extension.
    - `ID_min = 1`: minimum-void-ratio extension active.

!!! note "Loading direction factor of the cap (ID_cap = 2, 3)"

    Bergholz (2020, Eqs. 3.33–3.36) scales the cap hardening modulus with a factor that depends on the type of loading, $H^{cap} = H_0^{cap}\, h$ with

    $$h = C^{\alpha(\beta+\gamma)},\quad \alpha = 1-e^{-V|\dot\eta|},\quad \beta = 1-e^{-V\left|\Delta\frac{\dot\varepsilon_p}{\dot\varepsilon_q+a}\right|},\quad \gamma = e^{-V|\dot\varepsilon_p|},\quad a = 10^{-10}.$$

    According to Table 3.1 of the thesis, $h = 1$ for proportional loading (isotropic, constant stress ratio, oedometric) and the cap produces the plastic compression of $H_0^{cap}$; for drained and undrained shearing $h = C$ and the cap is practically rigid, so that the plastic strains result from the cone only. Without the factor (`ID_cap = 0, 1`) a triaxial test starting on the cap activates cone and cap simultaneously and the contraction is overestimated.

    Implementation details (see the [theory manual](../../../theory/constitutive-models/mechanical-models/baw-ebsm.md#loading-direction-factor-of-the-cap)):

    - The rates are increments divided by the time increment of the analysis; `CAP_V` therefore has the unit of time. For quasi-static steps with step time 1 they are the changes per step.
    - $\dot\eta = \sqrt{3/2}\,\lVert\Delta \boldsymbol r\rVert/\Delta t$ ($\boldsymbol r = \boldsymbol s/p$) is taken from the previous converged increment, $\dot\varepsilon_p = \mathrm{tr}\,\Delta\boldsymbol\varepsilon/\Delta t$ and $\dot\varepsilon_q = \sqrt{2/3}\,\lVert\mathrm{dev}\,\Delta\boldsymbol\varepsilon\rVert/\Delta t$ from the current increment, and the change of their ratio refers to the previous increment. The factor is constant within an increment and lies between 1 and $C^2$.
    - The factor of the last increment is written to the output `h-cap`.

    Limitations (see the [theory manual](../../../theory/constitutive-models/mechanical-models/baw-ebsm.md#loading-direction-factor-of-the-cap)):

    - Eqs. 3.34–3.36 are not scale invariant. The result depends on the step time and on the splitting of a load path into steps: an oedometric loading split into 16 steps of step time 1 gives about the strain without any cap contribution. Scaling `CAP_V` with the step time keeps $\alpha$ and $\gamma$ but not $\beta$ and does not restore the result in general.
    - $\beta$ compares two consecutive increments and therefore depends on the increment size; in a drained triaxial test with 300 increments the median of $h$ was 18 instead of $C$.
    - Isotropic and constant stress ratio paths under stress control do not give $h = 1$ in numgeo single-element tests: $h$ is about $C$ on both paths, so that the cap is almost rigid. Oedometric paths give $h = 1$.
    - Use the factor with quasi-static steps of step time 1, apply proportional loading in one step and check `h-cap` on the relevant stress paths.

!!! note "Associated cap (CAP_ASSOC)"

    By default (`CAP_ASSOC = 0`) the cap yield surface uses the steepness $M_0^{cap}$, evaluated once per material point with the initial void ratio and the $K_0$ state at the reference pressure, while the plastic potential uses the current steepness $M^{cap}$ (Eq. 3.31). With `CAP_ASSOC = 1` the yield surface uses the current steepness as well, as in Appendix A.2 of the thesis (associated cap), and the initial cap is placed with the steepness of the initial state.

    $M^{cap}$ is defined only if the numerator and the denominator of Eq. 3.31 are positive; for $K_0 > \nu/(1-\nu)$ this is the condition $E > E_{oed}(1+2K_0)(1-2\nu)$ (Eq. 5.6 of the thesis). With `CAP_ASSOC = 0` a parameter set for which $M_0^{cap}$ is undefined is rejected when the material point is initialised. Where $M^{cap}$ is undefined at the current state, $M_0^{cap}$ is used instead, and $M^{cap} = 1$ if $M_0^{cap}$ is undefined as well (only possible with `CAP_ASSOC = 1`). Where Eq. 5.6 is violated, the cap hardening modulus is practically rigid through the lower bound of its denominator. Until 3 November 2026 the substitute was $10^{-5}$, an almost vertical cap that yields in any shearing.

    The Toyoura parameter set of the thesis (Table 4.6) violates Eq. 5.6 at the reference pressure (at the initial void ratios of the tests of Fig. 5.2 below 234 to 423 kPa) and requires `CAP_ASSOC = 1`; with it, numgeo reproduces Fig. 5.2 of the thesis with an RMS deviation of 1.3 to 3.0 % in $q$ ([benchmark](../../../benchmark/constitutive-models/baw-ebsm.md#toyoura-sand-rerun-of-fig-52)).

!!! note "Initial void ratio"

    There are exactly **40 material properties**. The initial void-ratio input belongs to the **state variables**, not the material-property list. If $e_0 \leq 10$, a stress-dependent initial void ratio is generated from the critical-state compression law. If a stress-independent initial void ratio $e_i$ is to be prescribed directly, enter $10 + e_i$. For example, `*Initial conditions, type=state variables` followed by `soil, void_ratio, 0.67` uses the stress-dependent convention; `soil, void_ratio, 10.67` prescribes actual initial void ratio 0.67. Here `soil` must be the assigned section/element set. This is separate from the element void ratio used by the density calculation.

### Example

The following data set corresponds to the basic version of the model because all extension flags are set to `0`.

```numgeo
*Mechanical = BAW-eBSM
** G0_ref, p_ref, m, nu, m_cone, phi_csc, p_t, e_cs0
69d3, -100, 0.47, 0.14, 0.01, 33, 0.1, 0.93
** lambda, xsi, m_d, A_d, m_b, h_0, Eoed_ref, m_oed, n_oed, K0
0.022, 0.7, 0.4, 0.8, 1.5, 90, 260, 0.47, 5, 0.44
** ID_cap, p_r, rho_c, omega, ID_fab, N_f, a, F_f, C_f, c_z, z_max
0, 1000, 0.2, 0.1, 0, 0.12, 3, 4, 2, 600, 5
** ID_ss, m_R, R, beta_R, chi, gamma_lim, zeta, ID_min, e_min0, b, bulk_w
0, 15, 2d-3, 0.1, 1, 2d-3, 7, 0, 0.65, 2, 0
```

## Numerical controls

```numgeo
*Optional mechanical parameter
MIN_PRESSURE, 0.01
Tangent, 2
ErrTol, 1e-4
YTol, 1e-6
Max_Nsub, 1000
Drift, 1
Kp_Frac, 0.05
H_Ex, 3
M_T, 0
Cap_C, 1000
Cap_V, 1000
Cap_Assoc, 0
```

`MIN_PRESSURE` has stress units and defaults to **1**, not the illustrative 0.01 above. It floors the shifted skeleton mean stress. With `p_t=0.1`, the default can force residual total compression at a free surface. Choose and check a consistent value in the model's units. The internal shift is `sigma_skeleton = sigma_total - pw I - p_t I` (tension positive). Supply a nonnegative tensile shift; unlike `p_ref`, `p_t` is not converted to a magnitude.

| Control | Meaning | Default |
|---|---|---:|
| Tangent | 1: elastic; 2: substep-averaged continuum elastoplastic operator | 2 |
| ErrTol | Local RK stress/state error tolerance | 1e-4 |
| YTol | Normalized yield tolerance | 1e-6 |
| Max_Nsub | Budget for accepted plus rejected local RK attempts | 1000 |
| Drift | 1 enables drift correction; 0 disables optional substep correction | 1 |
| Kp_Frac | Plastic-denominator safeguard factor | 0.05 |
| H_Ex | Exponent in the void-ratio hardening function | 3 |
| M_T | 90-degree reversal factor; nonpositive selects 0.4 m_R | 0 |
| Cap_C | Maximum factor C of the cap hardening modulus (`ID_cap = 2, 3`), at least 1 | 1000 |
| Cap_V | Sensitivity V (unit of time) of the cap loading direction factor (`ID_cap = 2, 3`) | 1000 |
| Cap_Assoc | 1 = associated cap with the current steepness (Appendix A.2 of the thesis), 0 = reference steepness | 0 |

The default tangent is an approximation, not the derivative of the complete discrete update. Contour-memory changes occur at external increment boundaries; reducing ERRTOL alone does not establish independence from the global increment size. A material cutback requests a smaller global increment and preserves the supplied stress/state.

The output `nsub` counts accepted substeps, whereas the `Max_Nsub` limit also counts rejected attempts. Low-confinement loading can therefore exhaust this budget even when `nsub` is smaller than the limit. Increasing the budget can resolve this failure without loosening the local error tolerance; check the resulting response against increment/tolerance refinement. Recoverable failures are communicated to the global solver through its cutback flag; the production material routine does not create diagnostic files or inspect diagnostic environment variables. Use the normal solver status/convergence output and the requested material field/history output to assess the calculation.

## Output and current limitations

The material has 72 state variables. Public outputs include `void_ratio`, `stress-pw`, `alpha11` through `alpha23`, `pc`, `fabric11` through `fabric23`, `int_strain11` through `int_strain23`, `stress-p`, `stress-q`, `lode`, `phi-mob`, `igs-rho`, `h-sfm`, `f-fab`, `d-b`, `ipl`, `nsub`, `iproj` and `h-cap` (loading direction factor of the cap, 1 for `ID_cap = 0, 1`).

`stress-p` and `pc` are negative in compression; `stress-q` is nonnegative. `stress-pw` is tension-positive. `ipl` is 0 (elastic), 1 (cone), 2 (cap), or 3 (both). `iproj` marks enforcement of the pressure floor. Element output may average these values over integration points, so fractional flags/counts are possible. `h-sfm` is the product of small-strain, fabric and minimum-void-ratio hardening factors.

`ID_min=1` modifies cone hardening. It does not impose an exact inequality e >= e_min. For energy-based fabric (`ID_fab=3`), N_f and F_f multiply energy per unit volume and therefore need inverse-stress units; their numerical values must change when stress units change.

Separately from `ID_min`, the implementation clips void ratio to the hard numerical bounds 0.01 and 2.0 during initialization and accepted substeps. These bounds are not laboratory density limits. Clipping does not itself request a cutback and changes the void-ratio kinematics once active. Cell-averaged output below 2.0 does not exclude clipping at individual integration points; large-dilation calculations require that additional qualification.

The 28 September 2026 revision preserves contour history during null calls, initializes virgin material points independently of global step numbers, checks all trial outputs for finite values before committing, and reports mobilized friction using stress-based Lode scaling. At an active minimum-pressure constraint, the plastic multipliers and drift-correction operator are recomputed with the constrained elastic operator. Projecting only the final stress rate had violated plastic consistency and caused excessive substepping near the pressure floor. Initial void ratio remains an initial condition; the correct 40-parameter interface is unchanged. Contour evolution still depends on the external increment size and requires increment-refinement checks.

Every element calling `material_master` supplies its increment spin through the common material interface. The dispatcher forwards it to eBSM, which rotates the backstress, fabric, reversal stress and strain-history tensors inside the material update using the same Hughes–Winget increment rotation as the Cauchy stress. Cauchy stress has already been rotated by the element kinematics and is not rotated a second time in eBSM. The history rotation operates on a private trial copy: a failed rotation or integration leaves the caller's stress and state unchanged. Standard and assumed-strain kinematics provide the spin; small-geometry updates and contact stiffness queries of committed data pass zero spin. A rigid rotation must not cause spurious constitutive loading. Other material models can use this common interface in future; their interfaces are unchanged by this revision.

Parameter constraints: |p_ref| > 0 (converted internally to a magnitude), positive stiffnesses, -1 < nu < 0.5, valid cap steepness, rho_c > 0 for LCC, and e_cs0 > e_min0 for the minimum-void-ratio extension. The material routine enforces these parameter constraints and rejects nonfinite inputs and fractional or unsupported switches. Invalid cap steepness remains an input error detected during point initialization. Friction angles are specified in degrees; the collector additionally interprets values <=1 as radians, which is ambiguous for small degree values.

---

<div class="grid cards" markdown>

-   :material-update:{ .lg .middle } __Theory manual__

    ---

    [:octicons-arrow-right-24: Formulation](../../../theory/constitutive-models/mechanical-models/baw-ebsm.md)

-   :material-update:{ .lg .middle } __Benchmark manual__

    ---

    [:octicons-arrow-right-24: Validation](../../../benchmark/constitutive-models/baw-ebsm.md)

</div>
