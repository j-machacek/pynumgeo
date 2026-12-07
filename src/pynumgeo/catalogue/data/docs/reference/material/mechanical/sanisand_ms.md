# Sanisand-MS

SANISAND-MS is a critical state compatible bounding surface plasticity model for sand with a **memory surface** that controls the stiffness evolution during cyclic loading and thereby the accumulation of strains (ratcheting) over many load cycles. It extends SANISAND (DM04)[@dafalias2004] as proposed by Liu et al. (2019)[@liu2019sanisandms]. numgeo implements the formulation of the PLAXIS/Abaqus implementation of Li et al.[@li2026sanisandms] that was used for the calibration and the monopile analyses of Liu et al. (2026)[@liu2026sanisandms]: Van Eekelen Lode angle dependence, an upper bound $M^b_{c,max}$ of the bounding stress ratio and the regularised hardening coefficient. The equations and the integration scheme are given in the [theory manual](../../../theory/constitutive-models/mechanical-models/sanisand-ms.md), the validation in the [benchmark](../../../benchmark/constitutive-models/sanisand-ms.md) and an application in the tutorial [drained high-cyclic triaxial test](../../../tutorial/element-test-simulations/triaxial-CD-SANISAND-MS.md).

SANISAND-MS simulates every load cycle explicitly. It is an alternative to the [HCA model](hca-sand.md) where the number of cycles is moderate (up to some $10^4$ cycles in element tests, some $10^2$ to $10^3$ cycles in boundary value problems), where the loading is irregular or where the transient response of each cycle is of interest.

---

## Input syntax

```numgeo
*Mechanical = Sanisand-MS
p_atm (F/A), e_c0 (-), lambda_c (-), xi (-), M_c (-), M_e (-), m (-), G_0 (-)
nu (-), h_0 (-), c_h (-), n_b (-), A_0 (-), n_d (-), mu_0 (-), zeta (-)
beta (-), M_b,max (-)
```

The first 14 parameters have the same meaning and order as in [Sanisand-2](sanisand.md#sanisand-2). SANISAND-MS has no fabric tensor; the parameters $z_{max}$ and $c_z$ of SANISAND are replaced by the memory surface parameters.

### Material parameters

| Index | Symbol | Unit | Description |
| :---: | :---: | :---: | :--- |
| 1 | $p_{atm}$ | F/A | Atmospheric pressure, e.g. 100 kPa, $p_{atm} > 0$ |
| 2 | $e_{c0}$ | - | Critical void ratio at $p = 0$ (critical state line $e_c = e_{c0} - \lambda_c (p/p_{atm})^{\xi}$), $e_{c0} > 0$ |
| 3 | $\lambda_c$ | - | Critical state line, $\lambda_c \ge 0$ |
| 4 | $\xi$ | - | Critical state line, $\xi > 0$ |
| 5 | $M_c$ | - | Critical stress ratio $q/p$ in triaxial compression, $M_c > 0$ |
| 6 | $M_e$ | - | Critical stress ratio in triaxial extension (magnitude), $M_e > 0$; $c = M_e/M_c$ |
| 7 | $m$ | - | Opening of the yield surface (elastic range), $0 < m < \min(M_c, M_e)$; typically 0.01 to 0.1 |
| 8 | $G_0$ | - | Shear modulus constant, $G = G_0\,p_{atm}\,\dfrac{(2.97-e)^2}{1+e}\sqrt{p/p_{atm}}$, $G_0 > 0$ |
| 9 | $\nu$ | - | Poisson's ratio, $0 \le \nu < 0.5$; a value of about 0.05 is recommended[@dafalias2004] |
| 10 | $h_0$ | - | Hardening constant, $h_0 > 0$ |
| 11 | $c_h$ | - | Hardening constant (void ratio dependence of $h$), $c_h \ge 0$ |
| 12 | $n_b$ | - | Bounding surface constant (peak strength), $n_b \ge 0$ |
| 13 | $A_0$ | - | Dilatancy constant, $A_0 \ge 0$ |
| 14 | $n_d$ | - | Dilatancy surface constant (phase transformation), $n_d \ge 0$ |
| 15 | $\mu_0$ | - | Ratcheting constant: stiffening of the response inside the memory surface, $\mu_0 \ge 0$ ($\mu_0 = 0$: no memory effect on $h$) |
| 16 | $\zeta$ | - | Shrinkage of the memory surface by dilation, $\zeta > 0$ |
| 17 | $\beta$ | - | Dilatancy memory: increase of the contractancy after a dilative loading in the opposite direction, $\beta \ge 0$ |
| 18 | $M^b_{c,max}$ | - | Upper bound of the bounding stress ratio in triaxial compression, $M^b_{c,max} \ge M_c$ |

All 18 parameters are required. Stresses are positive in tension in numgeo; $p_{atm}$ is entered as a positive value in the stress unit of the analysis. The parameters are checked when the input file is read; an inadmissible value stops the analysis with a message that names the material and the parameter.

The parameters $G_0$ to $n_d$ are calibrated as for SANISAND on monotonic drained and undrained triaxial tests[@dafalias2004]. The memory surface parameters are calibrated on (drained) high-cyclic tests: $\mu_0$ on the accumulated strain versus number of cycles, $\zeta$ and $\beta$ on the post-dilation unloading and the cyclic dilatancy[@liu2019sanisandms]. A calibration procedure for monopile analyses is described by Liu et al. (2026)[@liu2026sanisandms]. Their parameters for Geba sand (Table 5) are:

| $p_{atm}$ | $e_{c0}$ | $\lambda_c$ | $\xi$ | $M_c$ | $M_e$ | $m$ | $G_0$ | $\nu$ | $h_0$ | $c_h$ | $n_b$ | $A_0$ | $n_d$ | $\mu_0$ | $\zeta$ | $\beta$ | $M^b_{c,max}$ |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 100 kPa | 0.935 | 0.0015 | 0.7 | 1.25 | 0.875 | 0.1 | 400 | 0.05 | 8.64 | 1.09 | 0.96 | 1.1 | 0.75 | 100 | 0.0001 | 1 | 1.9 |

($M_e = c\,M_c$ with $c = 0.7$; $M^b_{c,max} = 1.9$ from the calibration for Karlsruhe sand.)

!!! note "Differences to SANISAND"

    The Lode angle dependence uses the Van Eekelen function, which remains convex for $c = M_e/M_c$ down to about 0.6 (Argyris function in SANISAND: $c \ge 0.78$). $h_0$, $n_b$ and $n_d$ calibrated for SANISAND can therefore not be transferred unchanged. The term $\lvert 1 - c_h\,e\rvert$ in $h$ keeps the hardening positive for loose states with $c_h e > 1$.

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
| `tol_yield` | $10^{-8}$ | $0 <$ `tol_yield` $< 1$. Tolerance of the yield function relative to the mean effective stress, $\lvert f\rvert/p$. Plastic substeps end on the yield surface within this tolerance (drift correction). |
| `tol_stress` | $10^{-8}$ | $0 <$ `tol_stress` $< 1$. Tolerance of the local relative error of a substep (stress and back stress ratio), see [integration](../../../theory/constitutive-models/mechanical-models/sanisand-ms.md#integration-of-the-constitutive-equations). Do not increase it for cyclic loading (see below). |
| `min_pressure` | 0.5 | `min_pressure` $> 0$. Minimum mean effective stress (F/A, compression positive); 0.5 kPa with stresses in kPa. States below are shifted isotropically to this pressure. At this floor, strain increments with volumetric extension are not integrated (tension cut-off, see below). |
| `minimum_dh` | $10^{-6}$ | $0 <$ `minimum_dh` $\le 1$. Minimum substep as a fraction of the strain increment. If the tolerance cannot be met with this substep, a cutback of the global increment is requested. |
| `jacobi` | 1 | 1: elastic stiffness at the beginning of the increment (as in the PLAXIS implementation[@li2026sanisandms]); 2: elasto-plastic continuum tangent at the end of the increment (non-symmetric); 3: numerical (algorithmic) Jacobian of the integration, forward differences of a replay of the accepted substeps (non-symmetric), see [Jacobian](../../../theory/constitutive-models/mechanical-models/sanisand-ms.md#jacobian). |
| `maximum_voidratio` | 0 | 0: inactive; otherwise $0 < e^{max} < 2.97$ and $e = \min(e, e^{max})$. |
| `minimum_voidratio` | 0 | 0: inactive; otherwise $0 < e^{min} < 2.97$ and $e = \max(e, e^{min})$; with both limits $e^{min} < e^{max}$. |
| `tension_cutoff` | 1 | Treatment of a volumetric extension at the pressure floor (`min_pressure`). 1: the strain increment is not integrated, the stress stays at the floor with its stress ratio. 2: a volumetric gap between the grains takes the extension that would reduce $p$ below the floor; the deviatoric strain is integrated at $p$ = `min_pressure`. With 2 the stress is a continuous function of the strain increment, see below. |

The elastic Jacobian (`jacobi = 1`) is robust but the equilibrium iterations converge only linearly in plastic increments. The continuum tangent (`jacobi = 2`) can reduce the number of iterations for monotonic loading; it is not the algorithmic tangent of the substepping and may not converge from a load reversal within an increment. The numerical Jacobian (`jacobi = 3`) is the derivative of the integration over the increment, including the intersection with the yield surface, load reversals, the drift correction, the tension cut-off (zero stiffness of an increment at the pressure floor) and the change of the hypoelastic stiffness within the increment; the equilibrium iterations converge quadratically. The latter matters at low mean stress also in purely elastic increments: $G, K \propto \sqrt{p}$, a compression from $p$ = 1 kPa to 5 kPa more than doubles the stiffness, and with the stiffness at the beginning of the increment (`jacobi = 1`) the iterations overshoot (at a material point, a stress-controlled compression from 1 kPa to 50 kPa in one increment does not converge with `jacobi = 1` and converges in 7 iterations with `jacobi = 3`). It does not change the stress update (the results are those of `jacobi = 1` and 2 up to the equilibrium tolerance), but it costs `ntens` + 1 additional evaluations of the substeps of every integration point with a strain increment, about 6.5 times the computing time of the material update with `jacobi = 1` in plastic increments. In boundary value problems, where the solution of the system of equations dominates, the smaller number of iterations outweighs this (see [Jacobian](../../../theory/constitutive-models/mechanical-models/sanisand-ms.md#jacobian)). The void ratio limits are a numerical aid for states far from the calibrated range; they are inactive by default.

---

## State variables

The void ratio must be initialised:

```numgeo
*Initial conditions, Type = state variables
<element set>, void_ratio, <e_0>
```

The analysis stops with an error message if the void ratio is not in $0 < e < 2.97$. At the first call of the material routine, the yield surface, the memory surface and the back stress ratio at the last load reversal are centred at the current stress ratio, $\boldsymbol{\alpha} = \boldsymbol{\alpha}_{in} = \boldsymbol{\alpha}^M = \boldsymbol{s}/p$, and the memory surface coincides with the yield surface. A larger initial memory surface (e.g. to represent a known loading history) can be prescribed with `memory_size` $> m$. The other state variables cannot be initialised.

| Variable | Position | Description |
|---|:---:|---|
| `void_ratio` | 1 | Void ratio $e$ |
| `alpha_11`, `alpha_22`, `alpha_33`, `alpha_12`, `alpha_13`, `alpha_23` | 2 to 7 | Back stress ratio $\boldsymbol{\alpha}$ (centre of the yield surface) |
| `alpha_in_11`, ..., `alpha_in_23` | 8 to 13 | Back stress ratio at the last load reversal $\boldsymbol{\alpha}_{in}$ |
| `alpha_m_11`, ..., `alpha_m_23` | 14 to 19 | Centre of the memory surface $\boldsymbol{\alpha}^M$ |
| `memory_size` | 20 | Accumulated size of the memory surface. The model uses the radius $m^M = \max(m, \texttt{memory\_size})$; dilation can decrease `memory_size` below $m$ (as in the implementation of Li et al.[@li2026sanisandms]), and a subsequent expansion first recovers this deficit |
| `fyield` | 21 | Yield function $f/p$ (0 on the yield surface, negative inside) |
| `psi` | 22 | State parameter $\psi = e - e_c(p)$ |
| `stress-p` | 23 | Mean effective stress $p$ (compression positive) |
| `stress-q` | 24 | Deviatoric stress $q = \sqrt{3/2}\,\lVert\boldsymbol{s}\rVert$ |
| `m_b` | 25 | Bounding stress ratio $g(\theta)\min(M_c e^{-n_b\psi}, M^b_{c,max})$ for the Lode angle of the normal $\boldsymbol{n}$ |
| `m_d` | 26 | Dilatancy stress ratio $g(\theta)\,M_c e^{n_d\psi}$ |
| `nsub` | 27 | Number of accepted substeps of the last increment (diagnostic) |

Position 28 is an internal flag of the initialisation.

---

## Numerical aspects

* The constitutive equations are integrated with adaptive substeps (third-order Runge-Kutta method with error estimate). Elastic parts are integrated with the stress dependent stiffness; the transition to plastic loading within a substep, including unloading followed by reloading, is located on the yield surface. Each plastic substep ends with a consistent drift correction.
* If the integration fails (tolerance not met with `minimum_dh`, inadmissible intermediate states), the model requests a cutback of the global increment; stress and state variables of the failed attempt are not stored.
* Tension cut-off (`tension_cutoff = 1`, default): at the pressure floor (`min_pressure`), a strain increment with volumetric extension (soil that is pulled apart, e.g. behind a laterally loaded pile near the surface) is not integrated. The stress stays at `min_pressure` with its stress ratio (limited by the bounding surface), the void ratio follows the volumetric strain, see the [theory manual](../../../theory/constitutive-models/mechanical-models/sanisand-ms.md#integration-of-the-constitutive-equations). Isochoric (undrained) and contractive increments are integrated as usual. A shear increment at the floor therefore gives the shear response if it is isochoric and none with an arbitrarily small volumetric extension; where the equilibrium solution lies at this switch, the equilibrium iterations may not converge.
* Volumetric gap (`tension_cutoff = 2`): at the floor, a gap between the grains takes only the part of the volumetric extension that would reduce $p$ below the floor; the deviatoric strain is integrated at $p$ = `min_pressure`. A purely volumetric extension leaves the stress unchanged as with `tension_cutoff = 1`, and the stress is continuous in the strain increment.
* After a load reversal outside the bounding surface (softening), the plastic modulus is limited such that the strain-driven update remains well posed ($K_p + K_{el} \ge 0.1 K_{el}$), see the [theory manual](../../../theory/constitutive-models/mechanical-models/sanisand-ms.md#well-posedness-after-load-reversals).
* The model integrates every load cycle. Use at least about 20 increments per cycle and check the results with a finer time discretisation; the number of cycles in a boundary value problem is limited by the computational cost.
* The accumulated strain is a small difference of the large strains of loading and unloading. A local error of the stress that is small compared with the stress can still produce a plastic strain error of one sign in every increment, which accumulates over the cycles: with `tol_stress` $= 10^{-5}$ the accumulated axial strain of the [benchmark](../../../benchmark/constitutive-models/sanisand-ms.md#tolerance-of-the-integration) deviates by 3 to 8 % after 100 cycles (more with more increments per cycle), with the default $10^{-8}$ by less than 0.2 %. The default costs about four times the computing time of the material update with $10^{-5}$.
* The global equilibrium tolerance limits the accuracy of the accumulated strain as well. With the default [controls](../../controls.md) ($\epsilon^r = 10^{-2}$) the accumulated axial strain of the [tutorial](../../../tutorial/element-test-simulations/triaxial-CD-SANISAND-MS.md) deviates by 13 % after 10 cycles and by 2 % after 1000 cycles, and it depends on the size of the increments. With $\epsilon^d = \epsilon^r \le 10^{-5}$ (`*Controls, u, modify`) the single element reproduces the material point response independently of the increment size. With `jacobi = 1` the equilibrium iterations converge linearly in plastic increments; allow enough iterations (`maxiter` of `*Step`) or use `jacobi = 3`.
* With `phases = 2` or 3 the model describes the effective stress. Undrained element tests can also be simulated by prescribing isochoric deformation (see the [benchmark](../../../benchmark/constitutive-models/sanisand-ms.md)).
* The model is not reducible in strength reduction analyses.

---

## References
