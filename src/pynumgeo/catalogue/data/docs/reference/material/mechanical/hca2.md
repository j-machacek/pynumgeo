# High-Cycle Accumulation model HCA2

HCA2 is a new implementation of the High-Cycle Accumulation (HCA) model for sand by Niemunis et al. (2005)[@NiemunisWichtmann05_model]. By default, the accumulation law and its parameters are those of the [HCA model for sand](./hca-sand.md). The control cycles use a hypoplastic model with one of three extensions, including the projection of inadmissible stresses. The differences to the first implementation are listed [below](#differences-to-the-hca-model-for-sand).

The model for the control cycles is part of the keyword:

| Keyword | Control model | Parameters in total |
|---|---|---|
| `HCA2-HYPO-IGS` | [Hypoplasticity + Intergranular Strain](./hypoplasticity_igs.md) | 13 + 15 |
| `HCA2-HYPO-ISA` | [Hypoplasticity + ISA](./hypoplasticity_isa.md) | 16 + 15 |
| `HCA2-HYPO-GIS` | [Hypoplasticity + GIS](./hypoplasticity_gis.md) | 18 + 15 |

`HCA2` without an extension is `HCA2-HYPO-IGS`.

```numgeo
*Mechanical = HCA2-HYPO-IGS
phi (rad), h_s (F/A), n (-), e_d0 (-), e_c0 (-), e_i0 (-), alpha (-), beta (-)
m_R (-), m_T (-), R (-), beta_R (-), chi (-)
C_N1 (-), C_N2 (-), C_N3 (-), C_ampl (-), C_e (-), C_p (-), C_Y (-)
p_atm (F/A), e_ref (-), epsilon^ampl_ref (-), A (-), a (-), n (-), nu (-), phi_c (rad)
```

The first parameters are those of the control model in the sequence of its own keyword (note: `e_i0` is the absolute value, the sequence is `m_R`, `m_T`). The last 15 parameters belong to the accumulation model, see [HCA model for sand](./hca-sand.md). They are the same for all control models. Friction angles above 1 are read as degrees. For the other two control models, the second line is replaced by

```numgeo
** HCA2-HYPO-ISA
m_R (-), R (-), beta_h0 (-), chi^0 (-), chi^max (-), epsilon^acc (-), c^z (-), beta_hmax (-)
** HCA2-HYPO-GIS
m_R (-), m_T (-), R (-), beta_R (-), chi^R (-), chi^0 (-), chi^max (-), gamma_chi (-)
gamma_omega (-), c_omega (-)
```

The control model determines the strain amplitude and thus the rate of accumulation. A change of the control model requires a new calibration of its parameters on the strain amplitude measured in cyclic tests.

!!! note "Void ratio with HYPO-GIS"
    HYPO-GIS stops with a request for a smaller increment if the void ratio is below $e_d$ (the pressure-dependent minimum void ratio). This also holds for `HCA2-HYPO-GIS` if the accumulation compacts dense sand to this limit.

## Steps

Every step of the analysis has to be assigned to exactly one of the three lists. The time of a cycle has to be given for every explicit step.

```numgeo
*Implicit hca steps
<step 1>, <step 2>
*Recording hca steps
<step 3>
*Explicit hca steps
<step 4>
*HCA cycle time
<time of one cycle in step 4>
```

- **Implicit steps**: changes of the average load and the irregular first cycle of a package, calculated with the control model.
- **Recording steps**: one complete cycle, calculated with the control model. The strain amplitude is evaluated from the strain path of the complete step, including its start and its end, also if the step ends early (e.g. `*Termination`). Consecutive recording steps are allowed, the last one defines the strain amplitude. Assign all control cycles within a package of cycles to this list: the residual strain of recording steps does not count as monotonic loading (`erase_ga`).
- **Explicit steps**: accumulation model. The number of cycles is the step time divided by the cycle time.

numgeo stops if a step has no type, more than one type, or if a list contains a name that does not exist. Without a recording step, the strain amplitude `strain_ampl` has to be defined with [`*Initial conditions, type = state variables`](../../initial-conditions/index.md) or `*Modify`.

`*Adaptive strain ampl` (update of the strain amplitude with the stiffness of the control model), `*Minimum epsampl` and `*Maximum epsampl` are used as in the [HCA model for sand](./hca-sand.md). The reference of `*Adaptive strain ampl` is the stiffness in the direction of the recorded strain amplitude at the start of the explicit step; without a recording step, the norm of the complete tangent is used. `*HCA recording time` and `*Min pressure` are not supported; numgeo stops with an error message if they are defined.

## Optional parameters

```numgeo
*Optional mechanical parameter
<property 1>, <value 1>
```

| Name | Default | Meaning |
|---|---|---|
| `min_pressure` | 0.01 | smallest mean effective pressure (positive in compression) |
| `projection_dev` | 2 | control cycles: projection on the Matsuoka-Nakai surface, see [Hypoplasticity + Intergranular Strain](./hypoplasticity_igs.md) and [below](#control-cycles); 0 = off |
| `projection_iso` | 0 | control cycles: projection on the isotropic pressure bound |
| `integrator` | 1 (HYPO-GIS: 2) | control cycles: 1 = Forward Euler, 2 = Euler-Richardson |
| `erase_ga` | 0 | loss of the cyclic history by monotonic strain, see [below](#loss-of-the-cyclic-history); 0 = no loss |
| `proj_angle` | 0 | explicit phase: largest mobilised friction angle related to `phi_c`; 0 = dependent on the density, $\tan\varphi_{max} = \max(1, f_e f_d)\tan\varphi_c$ as in the projection of the control cycles |
| `m_factor` | 0 | flow rule: 0 = critical stress ratio $M$ depends on the Lode angle; > 0: $M$ = `m_factor` $\cdot M_c$ |
| `scale_fampl_max` | 1 | $f_{ampl}$ is constant for strain amplitudes above $10^{\text{scale_fampl_max}}\cdot\varepsilon^{ampl}_{ref}$ |
| `dil_d` | 0 | dilatant flow near failure: volumetric part of the flow direction at full mobilisation; 0 = off |
| `dil_y0` | 0.5 | dilatant flow: normalised mobilisation at which it starts |
| `hca_tol` | 1e-5 | explicit phase: allowed relative error of the stress of a subincrement |
| `tangent` | 1 | explicit phase: 1 = consistent tangent with a lower bound, 0 = elastic stiffness |
| `n_law` | 1 | explicit phase: law of the number of cycles, see [below](#explicit-phase); 1 = logarithmic and linear part, 2 = power law (requires 0 < `C_N2` ≤ 1 and `C_N3` = 0) |

!!! warning "Projection and initial intergranular strain"
    Do not switch off `projection_dev` if the calculation starts with a neutral intergranular strain ($\mathbf{h}_0 = \mathbf{0}$). Without the projection, the increased stiffness after a change of the strain path leads to stresses with mobilised friction angles far above the peak friction angle.

## Theory

### Control cycles

The control cycles use the routine of the selected control model without changes. The variables of its extension (intergranular strain, for HYPO-ISA also the back strain and the accumulated strain, for HYPO-GIS also $\Omega$) are kept constant in the explicit phase. With `projection_dev` = 1 or 2, this model admits the friction angle of the pseudo-hypoplastic trial stress. This angle has no upper limit if the density factor $f_d$ becomes very small, i.e. if the accumulation compacts the sand to a void ratio close to or below $e_d$ of the control model. HCA2 therefore projects mobilised friction angles above 50° back to 50°. All other results of the control cycles are identical to those of Hypoplasticity + Intergranular Strain. Without the projection (`projection_dev` = 0) this limit is not active.

### Explicit phase

In the explicit phase, the effective stress follows from

$$
\frac{\partial \boldsymbol{\sigma}}{\partial N} = \mathbf{E} : \left( \frac{\partial \boldsymbol{\varepsilon}}{\partial N} - f_{ampl}\,\dot{f}_N\,f_p\,f_Y\,f_e\,\mathbf{m} \right).
$$

**Preloading variable.** For a constant strain amplitude, $g^A$ has the closed solution

$$
g^A(N) = g^A_0 + C_{N1} f_{ampl} \ln\left[ 1 + C_{N2} N \exp\left(-\frac{g^A_0}{C_{N1} f_{ampl}}\right) \right].
$$

It is valid for any initial value $g^A_0$ and for a change of the strain amplitude between two increments. The result does not depend on the number of increments.

**Power law of the number of cycles.** With `n_law` = 2, the power law by Tantivangphaisal et al. (2025)[@Tantivangphaisal2025] replaces the logarithmic and the linear part:

$$
g^A(N) = C_{N1} f_{ampl} \left[ \left( 1 + N_0 + N \right)^{C_{N2}} - 1 \right], \qquad N_0 = \left( 1 + \frac{g^A_0}{C_{N1} f_{ampl}} \right)^{1/C_{N2}} - 1.
$$

$N_0$ is the number of cycles with the current strain amplitude that leads to $g^A_0$. As with `n_law` = 1, $g^A$ is kept from one explicit step to the next and only reduced if `erase_ga` > 0, see [below](#loss-of-the-cyclic-history). $C_{N2}$ is the exponent of the power law. $C_{N1}$ and $C_{N2}$ have to be calibrated for this law; the values for `n_law` = 1 cannot be used. numgeo stops if $C_{N2}$ is not in the range $0 < C_{N2} \le 1$ or if $C_{N3}$ is not zero.

**Distribution of the strain in the increment.** Only the strain $\Delta\boldsymbol{\varepsilon}$ of all $\Delta N$ cycles of an increment is known. It is distributed in proportion to the accumulation

$$
G(N) = g^A(N) - g^A_0 + C_{N1} C_{N3} f_{ampl} N
$$

and not in proportion to the number of cycles. The accumulation is much faster in the first cycles of an increment. A constant strain per cycle would thus lead to a relaxation and a new increase of the stress within the increment, even if the stress is constant in reality. With the relative position $x = G/G(\Delta N)$, the rate no longer depends on the number of cycles:

$$
\frac{\partial \boldsymbol{\sigma}}{\partial x} = \mathbf{E} : \left[ \Delta\boldsymbol{\varepsilon} - G(\Delta N)\,f_p\,f_Y\,f_e\,\mathbf{m} \right], \qquad 0 \le x \le 1.
$$

**Integration with error control.** This equation is integrated with the Runge-Kutta scheme 3(2) by Bogacki and Shampine. The scheme has a solution of third order and an embedded solution of second order. The difference of both is the error of the stress. The size of the subincrements is adapted such that this error, related to the norm of the stress, does not exceed `hca_tol`.

**Limits of the stress.** The mean effective pressure is not smaller than `min_pressure`, and the mobilised friction angle does not exceed the limit given by `proj_angle`. A subincrement that would cross a limit ends at the limit. If the stress rate points outwards at a limit, only the part of the rate along the limit is integrated. The projection of the stress only removes the remaining drift, which is not larger than the admissible error. Order and error control of the scheme thus also hold at the limits.

**Tangent.** The consistent tangent $\partial\boldsymbol{\sigma}/\partial\boldsymbol{\varepsilon}$ is integrated with the same scheme. It contains the dependence of the stiffness and of the accumulation rate on the stress (including the Lode angle and the dilatant flow) and on the void ratio, and the limits of the stress. At the limits, this tangent has directions without stiffness, and the equilibrium iteration can diverge, e.g. at the ground surface. The smallest stiffness of the tangent is therefore kept at 10 % of the elastic one, and its norm at not more than ten times the elastic one. The converged solution does not depend on the tangent.

**Size of the increments.** The error of the integration in an integration point does not depend on the number of increments. The number of increments is only relevant for the change of the strain path in the increment and for the convergence of the equilibrium iteration. The first iteration of an increment starts without strain, i.e. with a strong relaxation of the stress. An explicit step should thus start with a small increment (0.01 to 1 cycles) and automatic increments. A single increment with several percent of accumulated strain may not converge.

### Loss of the cyclic history

A monotonic loading between two packages of cycles erases a part of the cyclic history. With `erase_ga` = $C_{er} > 0$, the preloading variable is reduced at the start of every explicit step:

$$
g^A \leftarrow r\, g^A, \qquad r = \exp\left(-C_{er}\, \Vert \Delta\boldsymbol{\varepsilon}^{av} \Vert \right).
$$

$\Delta\boldsymbol{\varepsilon}^{av}$ is the strain accumulated in the implicit steps since the end of the last explicit step, i.e. the change of the average strain including the residual strain of irregular cycles. Cycles without a change of the average strain do not reduce $g^A$. There is no reduction before the first explicit step: the initial value of $g^A$ (`cyclic_history`) is the state at the start of the first explicit step.

$C_{er} = 200$ describes the mean curve of the drained triaxial tests of Knittel et al. (2023) on fine sand ($r = 0.37$ for a strain of 0.5 %). The scatter of these tests is large; for an increase of the stress ratio, the reduction is stronger. The parameter should be determined from drained cyclic tests with several packages and different average stress.

### Dilatant flow near failure

With `dil_d` > 0, the flow direction changes from the one of the modified Cam clay model to

$$
\mathbf{m}_{dil} \parallel \frac{\boldsymbol{\sigma}^*}{\Vert\boldsymbol{\sigma}^*\Vert} + \frac{\text{dil_d}}{\sqrt{3}}\,\mathbf{1}
$$

if the extremes of the control cycle come close to the critical stress ratio. The weight increases linearly from 0 at $\bar{Y}$ = `dil_y0` to 1 at $\bar{Y}$ = 1, where $\bar{Y}$ is the normalised mobilisation of the more critical extreme, shifted with the current average stress. The weight fades out linearly for stress ratios $q/p < 0.2\,M_c$ of the average stress because the direction of the deviator is not defined for an isotropic stress.

## State variables

In addition to the state variables of the control model:

| Name | Meaning |
|---|---|
| `strain_ampl` | strain amplitude (state variable 46) |
| `strain_acc` | intensity of accumulation (strain per cycle) at the end of the increment |
| `cyclic_history` | preloading variable $g^A$ |
| `fampl`, `fp`, `fy`, `fe_hca` | factors of the accumulation rate |
| `nrec_points` | number of points of the recorded strain path |
| `ncycles` | number of cycles of all explicit steps |
| `erasure` | factor $r$ applied at the start of the last explicit step |
| `nsub` | number of subincrements of the last explicit increment |
| `dil_weight` | weight of the dilatant flow direction |
| `phi_mob` | mobilised friction angle (Matsuoka-Nakai) in degrees |

## Differences to the HCA model for sand

- The strain path of the control cycle is stored for every integration point independently. In the first implementation, recorded points are lost under certain conditions in the second and all following recording steps; the strain amplitude of the previous recording step is then used without a message.
- The strain amplitude is evaluated from the complete strain path; if more than 24 points are necessary, the points with the smallest influence are removed.
- Integration with error control and consistent tangent instead of one Forward Euler step per increment with the elastic stiffness. The strain increment is distributed like the accumulation and not evenly over the cycles.
- Optional power law of the number of cycles (`n_law` = 2).
- The critical stress ratio of the flow rule depends on the Lode angle by default (`m_factor` = 0). `m_factor` = 1 is the default of the first implementation.
- $f_p$ is not limited for mean pressures below 10 kPa. The equations do not contain constants with units.
- `*Adaptive strain ampl` evaluates the control model with a copy of the state; stress and state variables are not changed.
- Upper limit of 50° for the mobilised friction angle in the control cycles.
- Loss of the cyclic history as a function of the monotonic strain (`erase_ga`) instead of a constant factor (`scale_gA`).
