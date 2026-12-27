# CAM-S

CAM-S (constitutive anamnesis model for sand)[@tafili2026cams] is a hypoplastic model that stores the previous loading in a **historiotropic yield surface**[@grandas2020], a strain memory and the number of load reversals. It describes monotonic and cyclic loading of sand, drained and undrained, with one set of equations: the influence of density and pressure, small and large preshearing, the pore pressure accumulation up to liquefaction and the growth of the strain loops in the cycles after liquefaction. The equations and the integration scheme are given in the [theory manual](../../../theory/constitutive-models/mechanical-models/cam-s.md), the validation in the [benchmark](../../../benchmark/constitutive-models/cam-s.md).

CAM-S simulates every load cycle explicitly. For many cycles with small strain amplitudes see the [HCA model](hca-sand.md).

!!! Info
    CAM-S was developed by M. Tafili, C. E. Grandas Tavera, T. Wichtmann and T. Triantafyllidis[@tafili2026cams] on the basis of the model hypoYS by C. E. Grandas Tavera[@grandas2020]. The implementation in numgeo is by [Merita Tafili](https://www.bgu.ruhr-uni-bochum.de/lehrstuhl/team/tafili.html.de).

---

## Input syntax

```numgeo
*Mechanical = CAM-S
alpha (-), n (-), c (-), phi_c (degree), e_c0 (-), n_Bc (-), h_sc (F/A)
e_i0 (-), n_Bi (-), h_si (F/A), n_peak (-), n_PTL (-), n_O (-), c_b (-)
C_2 (-), n_YD (-), P_0 (F/A)
```

### Material parameters

| Index | Symbol | Unit | Description |
| :---: | :---: | :---: | :--- |
| 1 | $\alpha$ | - | Hyperelasticity: exponent of the mean stress, controls Poisson's ratio, $0 \le \alpha < 1$ |
| 2 | $n$ | - | Hyperelasticity: degree of homogeneity of the stiffness, $E \propto p^n$, $0 < n < 1$ |
| 3 | $c$ | - | Hyperelasticity: compliance coefficient (a larger $c$ gives a softer response), $c > 0$ |
| 4 | $\varphi_c$ | degree | Critical friction angle, $1.5° < \varphi_c \le 60°$ |
| 5 | $e_{c0}$ | - | Critical void ratio at $p = 0$, $e_c = e_{c0}\exp[-(3p/h_{sc})^{n_{Bc}}]$, $e_{c0} > 0$ |
| 6 | $n_{Bc}$ | - | Exponent of the critical void ratio, $0 < n_{Bc} < 1$ |
| 7 | $h_{sc}$ | F/A | Granular hardness of the critical void ratio, $h_{sc} > 0$ |
| 8 | $e_{i0}$ | - | Void ratio of the limiting compression curve at $p = 0$, $e_i = e_{i0}\exp[-(3p/h_{si})^{n_{Bi}}]$, $e_{i0} \ge e_{c0}$ |
| 9 | $n_{Bi}$ | - | Exponent of the limiting compression curve, $0 < n_{Bi} < 1$ |
| 10 | $h_{si}$ | F/A | Granular hardness of the limiting compression curve, $h_{si} > 0$ |
| 11 | $n_{peak}$ | - | Exponent of the peak friction angle, $\tan\varphi_B = \tan\varphi_c\,(e_c/e)^{n_{peak}}$, $n_{peak} \ge 0$ |
| 12 | $n_{PTL}$ | - | Exponent of the friction angle at the phase transformation line, $\tan\varphi_{PTL} = \tan\varphi_c\,(e/e_c)^{n_{PTL}}$, $n_{PTL} \ge 0$ |
| 13 | $n_O$ | - | Exponent of the overconsolidation ratio (stiffness and nonlinearity inside the yield surface), $n_O \ge 0$ |
| 14 | $c_b$ | - | Shape of the yield surface, $0 < c_b \le 1$ |
| 15 | $C_2$ | - | Rate of the evolution of the back stress, $C_2 \ge 0$ |
| 16 | $n_{YD}$ | - | Exponent of the nonlinearity in shearing, $n_{YD} > 0$ |
| 17 | $P_0$ | F/A | Reference pressure: 1 kPa in the stress unit of the analysis (1 for kPa, 0.001 for MPa) |

All 17 values are required. They are checked when the input file is read; an inadmissible value stops the analysis with a message that names the material and the parameter. $P_0$ is not a material constant.

$\alpha$ and $n$ follow from small-strain stiffness measurements, $c$ from the unloading branches of oedometer tests, $\varphi_c$, $e_{c0}$, $n_{Bc}$, $h_{sc}$, $e_{i0}$, $n_{Bi}$ and $h_{si}$ as for hypoplasticity[@bauer1996] from the critical states and from the compression of loose samples. $n_{peak}$, $n_{PTL}$, $n_O$, $c_b$, $C_2$ and $n_{YD}$ are determined by simulation of monotonic and cyclic tests. Calibrated sets are given in the [benchmark](../../../benchmark/constitutive-models/cam-s.md#material-parameters). The monotonic and the cyclic behaviour of a sand are usually not reproduced equally well by one set; separate sets for monotonic (M) and cyclic (C) loading are therefore given there.

---

## Optional parameters

```numgeo
*Optional mechanical parameter
<property 1>, <value 1>
<property 2>, <value 2>
```

Each option can be specified individually; omitted options keep their default. Inadmissible values stop the analysis when the input file is read.

| Property | Default | Admissible values and meaning |
| --- | --- | --- |
| `tol_stress` | $10^{-4}$ | $0 <$ `tol_stress` $< 1$. Tolerance of the relative stress error of a substep, see [integration](../../../theory/constitutive-models/mechanical-models/cam-s.md#integration-of-the-constitutive-equations). |
| `min_pressure` | 0 | `min_pressure` $\ge 0$ (F/A). Minimum mean effective stress; 0 selects $0.001\,P_0$ (0.001 kPa). Stresses below are shifted isotropically to this pressure. |
| `minimum_dh` | $10^{-6}$ | $0 <$ `minimum_dh` $\le 1$. Minimum substep as a fraction of the strain increment. The limit for a stable integration of the back stress can require smaller substeps, see [integration](../../../theory/constitutive-models/mechanical-models/cam-s.md#integration-of-the-constitutive-equations). |
| `jacobi` | 2 | 1: hyperelastic stiffness (symmetric); 2: derivative of the stress rate with respect to the strain rate (non-symmetric), see [Jacobian](../../../theory/constitutive-models/mechanical-models/cam-s.md#jacobian). |
| `frozen_fabric` | 0 | 0: inactive, `shear_fabric` has no effect; 1: shear fabric frozen in by a drained unloading, with compressible pore water also by an undrained one (state variable `shear_fabric`), see [theory](../../../theory/constitutive-models/mechanical-models/cam-s.md#optional-shear-fabric-frozen-by-drained-unloading). |
| `bulk_water` | 0 | `bulk_water` $\ge 0$ (F/A). Bulk modulus of the pore water for undrained element tests with `phases = 1`; 0: inactive. The material then returns the total stress and stores the excess pore water pressure in `stress-pw`. Not active in geostatic steps. Not admissible with `phases` > 1, because the pore water pressure is a nodal variable of the coupled elements. |

---

## State variables

The void ratio must be initialised:

```numgeo
*Initial conditions, Type = state variables
<element set>, void_ratio, <e_0>
```

A point without a prescribed size of the yield surface (`p_b` = 0) is a **virgin point**: at the first call of the material routine `p_b` and `p_d` are set to the current mean effective stress, all other variables start with zero. Other initial states can be prescribed with `p_b`, `p_d`, `omega_11` to `omega_23`, `zeta_11` to `zeta_23`, `memory_size`, `memory_frozen`, `reversals`, `shear_fabric` and `direction`. A known loading history should be simulated in preceding steps instead, see [initial state](../../../theory/constitutive-models/mechanical-models/cam-s.md#initial-state).

!!! Warning
    The default of a virgin point is meant for (nearly) isotropic initial stresses. With a prescribed stress field of $K_0$ below about 0.6 to 0.8, depending on the parameters and the density, the point lies far outside its yield surface: the model softens at the beginning of the loading, the equilibrium iterations of stress-controlled compression fail with tight tolerances, and with the default tolerances the settlements are too large. In a single element with $K_0 \approx 0.45$ and $\sigma_v$ = 100 → 110 kPa they were 1.7 times (KFS-C) and 2.6 times (KFS-M) those after a simulated $K_0$ loading. Simulate the $K_0$ loading from a low stress in a preceding step, or prescribe `p_b`, `p_d`, `omega_11`, `omega_22` and `omega_33` from such a simulation together with the stresses.

| Variable | Position | Description |
|---|:---:|---|
| `void_ratio` | 1 | Void ratio $e$ |
| `omega_11`, `omega_22`, `omega_33`, `omega_12`, `omega_13`, `omega_23` | 2 to 7 | Inclination of the yield surface $\boldsymbol{\Omega}$ (deviatoric; tension positive, i.e. negative in the direction of the larger compression) |
| `p_b` | 8 | Size of the yield surface $p_B$ |
| `p_d` | 9 | Mean effective stress at the onset of the current dilative phase $p_d$ |
| `zeta_11`, ..., `zeta_23` | 10 to 15 | Deviatoric strain relative to the centre of the strain memory $\boldsymbol{\zeta}$ (tensor components) |
| `memory_size` | 16 | Radius of the strain memory $A$ |
| `memory_frozen` | 17 | Part of the strain memory frozen in by volumetric compression $A_h$ |
| `reversals` | 18 | Number of load reversals $N_c$ (decreases in dilative flow) |
| `shear_fabric` | 19 | Frozen shear fabric $x_f$ (`frozen_fabric = 1`) |
| `direction` | 20 | Direction of loading relative to the back stress (1 or −1), detection of the next reversal |
| `stress-pw` | 21 | Excess pore water pressure of the option `bulk_water` (compression positive) |
| `stress-p` | 22 | Mean effective stress $p$ (compression positive) |
| `stress-q` | 23 | Deviatoric stress $q = \sqrt{3/2}\,\lVert\boldsymbol{\sigma}^*\rVert$ |
| `void_ratio_c`, `void_ratio_i` | 24, 25 | Critical void ratio $e_c$ and void ratio of the limiting compression curve $e_i$ at the current $p$ |
| `phi_m`, `phi_b`, `phi_ptl` | 26 to 28 | Mobilised friction angle, peak friction angle and friction angle at the phase transformation line [degree] |
| `psi` | 29 | Dilatancy angle $\psi$ [degree] |
| `ocr` | 30 | Overconsolidation ratio $OCR$ |
| `y`, `y_i`, `y_d` | 31 to 33 | Degree of nonlinearity $Y$ and its parts for radial compression $Y_I$ and shearing $Y_D$ |
| `f_cyc` | 34 | Cyclic stabilisation factor $f_{cyc}$ |
| `b_rel` | 35 | Share of $p$ built up by dilatancy $B_{rel}$ |
| `g_sf` | 36 | Degree of semifluidisation $g_{sf}$ |
| `nsub` | 37 | Number of substeps of the last increment (diagnostic) |

The variables 22 to 37 are output variables; initial values have no effect.

---

## Example

Undrained triaxial compression of Karlsruhe fine sand with prescribed isochoric deformation (set KFS-M, $p_0$ = 200 kPa, $e_0$ = 0.95; units kN, m):

```numgeo
*Solid Section, Elset=Sand, material=Soil
*Material, name=Soil, phases=1
*Mechanical = CAM-S
0.02, 0.6455, 0.00193815, 33, 1.054, 0.27, 4000000
1.1, 0.48, 8400000, 0.93, 0.2, 1.312, 0.2981
100, 1, 1
*Density
1.8
*Initial conditions, Type=state variables
Sand, void_ratio, 0.95
```

The complete input files are part of the [benchmark](../../../benchmark/constitutive-models/cam-s.md).

---

## Numerical aspects

* CAM-S can be used in plane strain, axisymmetric and three-dimensional solid elements. With `phases = 2` or 3 the model describes the effective stress.
* **Increments.** The constitutive equations are integrated with adaptive substeps. The size of the global increment still influences the detection of load reversals: use at least about 100 increments per cycle, more if the soil liquefies. In the [benchmark](../../../benchmark/constitutive-models/cam-s.md#benchmark-suite) cycles with 200 to 400 increments give stresses within 0.2 % of the largest mean stress of those with twice the number of increments.
* **Strain memory at very low stress.** Close to the critical state at mean stresses of a few kPa and below, the growth of `memory_size` can depend on `tol_stress`, because it is switched by the sign of the state variable `psi`. Reduce `tol_stress` to $10^{-6}$ if this range matters.
* **Jacobian.** The default `jacobi = 2` reduces the number of equilibrium iterations in stress-controlled loading (oedometer with loading, unloading and reloading: 1.1 instead of 3.4 iterations per increment). It is non-symmetric. In strain-controlled single-element tests both options need the same number of iterations.
* **Cycles after liquefaction.** A stress-controlled cycle after initial liquefaction contains strain jumps at $p \approx 0$, and the equilibrium iterations fail or need very small increments. Use a displacement control instead: with the amplitude [`lab-cyclic-stress-strain-control`](../../amplitude.md) the displacement is prescribed and reversed at the target values of the deviatoric stress. The [benchmark](../../../benchmark/constitutive-models/cam-s.md#undrained-cyclic-tests) uses strain increments of $4\cdot10^{-6}$ to $10^{-5}$.
* **Equilibrium tolerance.** The default [controls](../../controls.md) are too coarse for an accurate accumulation of pore water pressure in many cycles. The single-element tests of the benchmark use $\epsilon^d = \epsilon^r = 10^{-6}$ (`*Controls, u, modify`). In nearly isotropic stress-controlled loading the direction of the strain deviator is not defined, and the iterations can stagnate at a residual ratio of $10^{-6}$ to $10^{-5}$. The preshearing tests of the benchmark that start with isotropic stress paths (AP1, MT1) therefore use $10^{-5}$.
* **Geostatic steps** do not count load reversals.
* **Dynamic analyses.** A load reversal is counted without a threshold of the strain amplitude. Quiet phases, small pre-motion and numerical oscillations in dynamic steps increase `reversals`, which reduces the build-up of pore water pressure in the subsequent shaking. The result is then on the unsafe side. Compare `reversals` with the number of cycles of the loading (one to two reversals are counted per cycle, two in symmetric cycles; dilative flow reduces the value), in particular before the strong motion begins, and avoid quiet phases in dynamic steps.
* **Plane strain after the peak.** In drained plane strain compression the model can respond near and after the peak with sudden stress drops and recoveries, and the results depend on the size of the increments, see [limitations](../../../theory/constitutive-models/mechanical-models/cam-s.md#limitations). Check the response of the material point before the application in boundary value problems with localised failure.
* If the integration fails, the model requests a cutback of the global increment; stress and state variables of the failed attempt are not stored.
* The model is not reducible in strength reduction analyses.

---

## References
