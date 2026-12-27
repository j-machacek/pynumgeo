# Controls

```numgeo
*Controls, method, mode
<parameter 1>, ..., <parameter n>
```

The nonlinear convergence controls are evaluated separately for every active physical field. Global convergence controls are no longer supported. Overall convergence is obtained only when all active fields with free equations have converged and any additional contact-iteration requirements are fulfilled.

The convergence evaluation requires residual equilibrium together with a secondary correction or energy criterion. For numerically stagnant fields, residual equilibrium may alternatively be established by a scale-aware absolute residual safeguard. The safeguard is generated internally from machine precision and the current force scale; it is not prescribed through `*Controls`. For the pore-water pressure, the water balance of the increment is required in addition, see [Water balance control](#water-balance-control).

Details of the mathematical formulation and acceptance logic are provided in Section [Convergence criteria](../theory/solution-method/convergence-criteria.md) of the [Theory Manual](../theory/index.md).

## Dof-based solution control

```numgeo
*Controls, <degree of freedom name>, mode
epsilon^d, epsilon^e, epsilon^r, epsilon^{Delta d}, epsilon^{Delta e}, r^epsilon
```

This optional keyword modifies or deactivates the convergence controls for an individual physical field. If no modification is given, the default values listed below are used.

### `<degree of freedom name>`

The following user-configurable fields are available:

* `u`: solid displacement in the $x_1$-, $x_2$- and $x_3$-directions;
* `r`: rotations $r_1$, $r_2$, $r_3$ (2D: $r_3$) of the nodes of beam and shell elements (moment equilibrium). Without `*Controls, r` the rotation field uses the tolerances of the displacement field, including a modification by `*Controls, u`. With `*Controls, r, modify` the rotations can be relaxed or tightened independently of the displacements, `*Controls, r, deactivate` switches off the check of the moment equilibrium. The references of the displacement and the rotation field are converted into each other with the mean element size, see [Rotation field](../theory/solution-method/convergence-criteria.md#rotation-field);
* `pw`: pore-water pressure;
* `pa`: pore-air pressure;
* `tt`: absolute temperature $T$ of [u-T solids](element/elements-ut.md), with heat rate as the conjugate residual;
* `w`: water displacement in the $x_1$-, $x_2$- and $x_3$-directions.

The mixed-element fields `J` and `pmean` are activated automatically when required by the selected element formulation and use internal default controls.

### `mode`

Set `mode` to one of the following values:

* `modify`: replace the default tolerances for the selected field. A subsequent parameter line is required;
* `deactivate`: suppress the convergence evaluation for the selected field. No subsequent parameter line is read.

For the solid displacement, the force equilibrium of the single nodes can be checked with `*Controls, u, local`, see [Nodal force control](#nodal-force-control). For the pore-water pressure, `*Controls, pw, balance` sets the tolerance of the water balance, see [Water balance control](#water-balance-control).

A field can participate in convergence evaluation only if its degree of freedom exists in the model. A field whose equations are all constrained is automatically excluded from the equilibrium check and is reported with status `2` in `<jobname>.conv.fields`.

### Parameters for `modify`

The parameters are prescribed in the following order:

1. $\epsilon^{d}$: tolerance for the ratio of the largest Newton correction to the largest accumulated solution increment;
2. $\epsilon^{e}$: tolerance for the relative unbalanced energy;
3. $\epsilon^{r}$: tolerance for the relative residual norm;
4. $\epsilon^{\Delta d}$: absolute threshold used to identify a negligible accumulated increment and negligible latest correction;
5. $\epsilon^{\Delta e}$: absolute threshold for negligible unbalanced energy;
6. $r^{\epsilon}$: relaxation factor for nonquadratic convergence. The default is 2.

The negligible-response threshold $\epsilon^{\Delta d}$ does not accept a field by itself. After iteration zero, numerical stagnation is identified only when both the accumulated field increment and the latest Newton correction are not larger than $\epsilon^{\Delta d}$. A stagnant field is accepted only if either a relaxed relative residual criterion or the internal scale-aware absolute residual criterion is also fulfilled.

Residual equilibrium remains mandatory for all normal acceptance routes. Correction and energy criteria cannot establish convergence together when the residual criterion is not fulfilled.

For `tt`, the correction and increment are temperature changes and the residual is a heat rate. The quantity called "unbalanced energy" is a residual-times-temperature-correction diagnostic; it is not thermodynamic energy. The `tt` field also contains the interpolation constraints of the dependent temperatures of the mixed elements. See [Temperature field](../theory/solution-method/convergence-criteria.md#temperature-field).

### Relaxation

The relaxation iteration is

$$
n_{rel}
=
\max\left(
1,
\min\left(
\left\lfloor\frac{n_{max}}{2}\right\rfloor,
12
\right)
\right),
$$

where $n_{max}$ is the maximum number of equilibrium iterations of the current step.

For ordinary nonlinear steps, the correction, residual and energy tolerances are multiplied by $r^{\epsilon}$ from iteration $n_{rel}$ onwards. For `*Reduction` steps, the correction tolerance is multiplied by $r^{\epsilon}$, the residual tolerance is multiplied by 5, and the energy tolerance is not relaxed.

Independently of this late-iteration relaxation, numerical stagnation activates a residual check with $5\epsilon^{r}$. This fixed factor is not changed by the user-defined value of $r^{\epsilon}$.

### Absolute residual safeguard

No absolute force tolerance is entered on the `*Controls` card. If a field has numerically stagnated, **numgeo** calculates a characteristic per-equation force scale from the current and stored force vectors and evaluates the largest residual component against

$$
\epsilon_{mach}^{2/3}F_{char}.
$$

For IEEE double precision and a unit characteristic force scale, the limit is approximately $3.67\cdot10^{-11}$. A fixed absolute tolerance of $10^{-8}$ is therefore not used and would be too permissive at unit force scale. With [u-T solid elements](element/elements-ut.md) the force scale also considers the largest element contributions to the nodal forces and heat flows, see [absolute residual safeguard](../theory/solution-method/convergence-criteria.md#scale-aware-absolute-residual-safeguard).

### Examples

Modify the displacement controls:

```numgeo
*Controls, u, modify
1e-3, 2e-3, 5e-4, 1e-6, 1e-6, 1.5
```

Relax the residual tolerance of the rotations only (e.g. a shell structure whose moment equilibrium converges slowly):

```numgeo
*Controls, r, modify
1e-2, 1e-2, 5e-2, 1e-6, 1e-5
```

Modify the temperature controls:

```numgeo
*Controls, tt, modify
1e-3, 1e-3, 1e-3, 1e-3, 1e-10, 2
```

Deactivate the pore-air-pressure convergence evaluation:

```numgeo
*Controls, pa, deactivate
```

Global controls such as

```numgeo
*Controls, global, modify
```

are obsolete and must not be used. They are still read, but have no effect.

### Default values

| dof | $\epsilon^{d}$ | $\epsilon^{e}$ | $\epsilon^{r}$ | $\epsilon^{\Delta d}$ | $\epsilon^{\Delta e}$ | $r^{\epsilon}$ |
| --- | -------------- | -------------- | -------------- | ---------------------- | ---------------------- | ---------------------- |
| `u`  | $1\cdot10^{-2}$ | $1\cdot10^{-2}$ | $1\cdot10^{-2}$ | $1\cdot10^{-6}$ | $1\cdot10^{-5}$  | 2 |
| `r`  | as `u` | as `u` | as `u` | as `u` | as `u` | as `u` |
| `w`  | $1\cdot10^{-2}$ | $1\cdot10^{-2}$ | $1\cdot10^{-2}$ | $1\cdot10^{-5}$ | $1\cdot10^{-5}$  | 2 |
| `pw` | $1\cdot10^{-2}$ | $1\cdot10^{-2}$ | $1\cdot10^{-2}$ | $1\cdot10^{-3}$ | $1\cdot10^{-10}$ | 2 |
| `pa` | $1\cdot10^{-2}$ | $1\cdot10^{-2}$ | $1\cdot10^{-2}$ | $1\cdot10^{-3}$ | $1\cdot10^{-10}$ | 2 |
| `tt` | $1\cdot10^{-2}$ | $1\cdot10^{-2}$ | $1\cdot10^{-2}$ | $1\cdot10^{-3}$ | $1\cdot10^{-10}$ | 2 |

## Nodal force control

```numgeo
*Controls, u, local [, replace]
epsilon^{loc}
```

This optional keyword adds a check of the force equilibrium of every single node to the convergence evaluation of the solid displacement. Without it, the nodal check is not evaluated.

The [relative residual criterion](../theory/solution-method/convergence-criteria.md#relative-residual-criterion) compares the residual norm of the whole model with the norm of the applied loads. If a zone with small forces lies in a model with large forces (soil at low confining stress near a free surface or next to a penetrating tool, a thin layer placed on a heavy subsoil), an out-of-balance force of the order of the forces acting in this zone is small in this norm and can be accepted. The nodal force control measures the residual of each node against the forces acting at this node:

$$
\max_j\frac{r_j}{\widetilde{S}_j}\leq\epsilon^{loc},
$$

where $r_j$ is the out-of-balance force of node $j$ and $\widetilde{S}_j$ its nodal force scale, the sum of the magnitudes of all forces acting on the node (element forces, body forces, dynamic forces, external loads, contact and constraint forces), but at least a tenth of the mean force scale of the nodes of the adjacent elements. The ratio lies between 0 (equilibrium) and 1 (none of the forces at the node is balanced). See [Nodal force criterion](../theory/solution-method/convergence-criteria.md#nodal-force-criterion) for the definition.

### Parameter

* $\epsilon^{loc}$: tolerance for the ratio of the out-of-balance force of a node to its nodal force scale, $0<\epsilon^{loc}<1$. The value is required; there is no default.

### Modes

* `*Controls, u, local`: the nodal criterion is required **in addition** to the residual equilibrium of the displacement field;
* `*Controls, u, local, replace`: the nodal criterion **replaces** the residual equilibrium of the displacement field (relative residual criterion, absolute residual safeguard and stagnation test). The relative residual is still reported, with the result `INFO` and the role `diagnostic`.

In both modes the secondary criterion of the displacement field (correction or energy) and the criteria of all other fields are unchanged. The tolerances of `*Controls, u, modify` can be given in the same step.

### Notes

* The keyword applies to the step in which it is given and can be given once per step.
* It is not available in `*Reduction` and `*Explicit dynamic` steps and requires the convergence evaluation of the displacement field (not together with `*Controls, u, deactivate`).
* Only the displacement equations are checked. The moment equilibrium of beam and shell nodes is not part of the nodal check.
* From the relaxation iteration $n_{rel}$ onwards $\epsilon^{loc}$ is multiplied by $r^{\epsilon}$ of the displacement field, and by 5 if the displacement field has numerically stagnated (see [Relaxation](#relaxation)). An accepted increment can therefore show a nodal ratio of up to $r^{\epsilon}\epsilon^{loc}$.
* The nodal ratio does not depend on the size of the load increment. If the criterion is not reached within the maximum number of iterations, a smaller time increment does not necessarily help; the maximum number of iterations (`maxiter` of [`*Step`](step/index.md)) or $\epsilon^{loc}$ has to be increased.
* One additional vector of the size of the system of equations is stored; it is allocated only if a step of the analysis uses the keyword.

### Output

The `.msg` file lists the nodal criterion as an additional row of the solid displacement, with the out-of-balance force and the force scale of the node with the largest ratio, followed by this node and the number of nodes exceeding the limit:

```text
   Solid displacement
      Relative criterion                Measure      Reference    Ratio        Limit (<=)    Result  Role
      Force residual (L2)                1.3767E-01   1.5653E+02   8.7953E-04   1.0000E-03     PASS  required
      Nodal force residual               1.9353E-02   7.4063E-02   2.6130E-01   1.0000E-02     FAIL  required
      Solution correction                1.3497E-06   6.9274E-03   1.9484E-04   1.0000E-03     PASS  secondary
      Unbalance energy                   2.2649E-07   3.9379E-02   5.7515E-06   1.0000E-03     PASS  secondary
      Field status: NOT CONVERGED - correction passed but force equilibrium failed
      Nodal force residual: largest ratio at node 1759, 20 of 1707 nodes exceed the limit
```

The files `<jobname>.conv` and `<jobname>.conv.fields` do not contain the nodal measure. The `status` of the field `U` in `<jobname>.conv.fields` includes the decision of the nodal criterion.

### Example

Nodal force control in addition to the default criteria:

```numgeo
*Controls, u, local
0.05
```

Nodal force control instead of the relative residual criterion of the displacement field:

```numgeo
*Controls, u, local, replace
0.05
```

## Water balance control

```numgeo
*Controls, pw, balance
epsilon^{b}
```

```numgeo
*Controls, pw, balance, deactivate
```

In models with pore-water pressure, an increment is accepted only if the water balance is fulfilled:

$$
\sum_i\left|r_i\right|\leq\epsilon^{b}\,Q_{turn},
$$

where $r_i$ is the residual of the pore-water pressure at node $i$, a volume of water per time that is created or lost at this node, and $Q_{turn}$ is the water turned over in the increment: the larger of inflow plus release from the storage and outflow plus increase of the storage. This requirement is active by default with $\epsilon^{b}=0.01$ and is checked in addition to the criteria of the field `pw`. The keyword is only needed to change the tolerance or to switch the requirement off.

The [relative residual criterion](../theory/solution-method/convergence-criteria.md#relative-residual-criterion) compares the residual with the flow that gravity causes in the saturated soil. In a permeable soil this flow is large even if the water is almost at rest. With a large time increment, a residual within the tolerance can then exceed the water that has moved during the increment. The pore-water pressures are hardly affected, but the volume flow `RPW` at the nodes with prescribed pore-water pressure contains the error in full. See [Water balance criterion](../theory/solution-method/convergence-criteria.md#water-balance-criterion) for the definition and an example.

### Parameter

* $\epsilon^{b}$: tolerated ratio of the residual to the water turned over in the increment, $0<\epsilon^{b}<1$.

### Modes

* `*Controls, pw, balance`: replace the default tolerance. One line with $\epsilon^{b}$ is required;
* `*Controls, pw, balance, deactivate`: the water balance is not required for convergence. No parameter line is read. The balance is still calculated and written to the `.msg` and `.log` files.

### Notes

* The keyword applies to the step in which it is given and can be given once per step. It can be combined with `*Controls, pw, modify`.
* The tolerance is not relaxed in late iterations.
* It is not required if no water can enter or leave the model (no prescribed pore-water pressure and no external flow in the step), and if the residual consists of round-off only, e.g. in hydrostatic equilibrium.
* The water balance is not formed for u-p-U elements (`u8p4u8-sat`, ...), whose flow across the boundary follows from the water displacement, and not in `*Reduction` and `*Explicit dynamic` steps. `*Controls, pw, balance` with a tolerance stops the analysis with an error message in these cases, in a model without pore-water pressure and together with `*Controls, pw, deactivate`.

### Output

The `.msg` file lists the balance as an additional row of the pore-water pressure. "Measure" is the residual, "Reference" the water turned over (both volume/time):

```text
Pore-water pressure
   Relative criterion                Measure      Reference    Ratio        Limit (<=)    Result  Role
   Force residual (L2)                5.2333E-08   2.5275E-05   2.0706E-03   1.0000E-02     PASS  required
   Water balance                      1.3604E-07   5.4769E-06   2.4838E-02   1.0000E-02     FAIL  required
   Solution correction                6.2528E-02   4.6590E+00   1.3421E-02   1.0000E-02     FAIL  secondary
   Unbalance energy                   2.5539E-09   2.4086E-05   1.0603E-04   1.0000E-02     INFO  diagnostic
   Field status: NOT CONVERGED - force passed but the water balance of the increment failed
```

The files `<jobname>.conv` and `<jobname>.conv.fields` do not contain the balance. The `status` of the field `PW` in `<jobname>.conv.fields` includes its decision.

At the end of every step, the `.log` file lists the volumes of the step:

```text
Water balance of step WT (step time  0.00000E+00 to  4.00000E+07)
  Inflow (length^3):              9.970345E-01
  Outflow (length^3):             9.969186E-01
  Increase of storage (length^3)  7.765947E-06
  Error (length^3):              -1.081117E-04  (0.0054 % of the water turned over)
  Largest error of an increment: 0.6895 % (increment 6)
```

Inflow and outflow comprise all nodes with prescribed pore-water pressure (`*Boundary`, `*Boundary-Flexible`) and all external flows (`*Cload, pw`, `*Dsload` with `flow-w` and `drainage-w`, `*Robin`, `*Well`, water-filled gaps of contact pairs). A volume is the sum of rate times time increment, in 2D per unit out-of-plane thickness and in axisymmetric models for the full circumference. In a `*Static` step the time is the step time. If a step is interrupted for a PFEM remeshing, the balance starts anew; the first line gives the step times covered.

### Example

Tighter water balance, e.g. to evaluate small seepage volumes:

```numgeo
*Controls, pw, balance
1e-3
```

## Failure handling and diagnostics

NaN, infinity and arithmetic overflow in the convergence quantities cause immediate rejection and an enforced cutback. This safeguard also applies when `NOCUTBACK` is active. The `.msg` file identifies the affected quantity and, where available, the global degree of freedom and node.

The `.msg` file reports the active tolerances and the exact acceptance or rejection route for every field. Two machine-readable convergence files are written:

```text
<jobname>.conv
<jobname>.conv.fields
```

The existing `<jobname>.conv` file remains compatible with the convergence viewer and contains

```text
step inc attempt iter rhs_ratio inc_ratio rhs_criterion inc_criterion
```

When the absolute stagnation safeguard is used, equivalent ratios are written so that the viewer remains consistent with the solver decision. The `attempt` column remains equal to 1 because the legacy report interface does not provide the actual attempt number.

The field-resolved `<jobname>.conv.fields` file contains

```text
step inc iter field residual_ratio correction_ratio energy_ratio force_criterion correction_criterion energy_criterion max_abs_residual abs_component_limit status
```

with the status values:

* `1`: accepted;
* `0`: rejected;
* `-1`: non-finite value or arithmetic overflow;
* `2`: no free equations.

## Maximum solution increment

```numgeo
*Controls, max-<dof>, activate
tilde{Delta}_{dof}, s^{max}
```

This optional keyword modifies the time-step control after a successful Newton iteration. If activated, all sub-keywords are mandatory.

See [Maximum solution increment](../theory/solution-method/automatic-time-stepping.md#maximum-solution-increment) for further information.

### `<dof>`

The following solution increment can currently be controlled:

* `dpw`: change in pore-water pressure.

### Parameters

* $\widetilde{\Delta}_{dof}$: target solution increment that should not be exceeded within one increment;
* $s^{max}$: maximum time-scaling factor.

If the target is exceeded, the next time increment is reduced at once. The time increment stays between the minimum and the maximum time increment of the step.

### Example

```numgeo
*Controls, max-dpw, activate
50, 4
```
