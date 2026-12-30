```numgeo 
*Reduction [, arc-length] [, <option>=<value>, ...]
<FoS_0>, <Delta FoS_0>, <Delta FoS_max>, <Delta FoS_min>
```
This procedure is used to perform a strength reduction analysis. In a reduction analysis, inertia effects are not taken into consideration. A reduction step can be linear or nonlinear, but time-dependent material effects (e.g. creep, swelling) are ignored. However, rate-dependent plasticity and hysteretic behavior are taken into account. The void ratio and the density of the soil keep their values from the start of the step.

The following line specifies the 
- Initial factor of safety $\text{FoS}_0$
- The initial increment of the factor of safety $\Delta \text{FoS}_0$
- The maximum increment of the factor of safety $\Delta \text{FoS}_\text{max}$
- The minimum increment of the factor of safety $\Delta \text{FoS}_\text{min}$

Recommended values are:

|$\text{FoS}_0$|$\Delta \text{FoS}_0$|$\Delta \text{FoS}_\text{max}$|$\Delta \text{FoS}_\text{min}$|
|--------------|---------------------|------------------------------|------------------------------|
|1.            | 0.01                | 0.05                         | 0.0001                       |

Only materials with `*Reducible strength` are reduced. The recommended setup is [Mohr-Coulomb-2](../material/mechanical/mohr_coulomb.md#mohr-coulomb-2), which uses its elasto-plastic Jacobian in reduction steps by default, with the line search [`*Accelerator, type=linear, default`](../accelerator.md) and the default controls and maximum number of iterations (`maxiter=100`) of the reduction step:

```numgeo
*Step, name=reduction, inc=1000
*Reduction
1.0, 0.01, 0.05, 0.0001
*Accelerator, type=linear, default
...
*End step
```

When the prescribed increment falls below $\Delta \text{FoS}_\text{min}$, read the last accepted factor of safety from the reduction step in the status file (`.sta`). The legacy history CSV records factor of safety, maximum displacement and energy. It can omit accepted states and can include the final rejected trial. The status table identifies which trials converged. [Reading the factor of safety](../../theory/solution-method/strength-reduction.md#reading-the-factor-of-safety)

Note that time intervals $\Delta t$ are set to 1 and the total time is automatically set equal to the maximum number of increments specified in the step definition. This should be considered when using amplitude definitions such as loading or unloading ramps.

## Pore water pressure

It is a widely used standard to fix the pore water pressure during the strength-reduction step. We recommend to do so as well. The factor of safety then belongs to the pore water pressures at the start of the step. The *Safety* calculation of PLAXIS, for example, takes the steady-state pore pressures from the previous phase, and with the option *Ignore undrained behaviour* the excess pore pressures do not change either [@plaxis2026rm].

To obtain this in numgeo, use [`*Boundary, increment`](../boundary-conditions/boundary.md#4-increment) with the value 0 for all nodes with a pore water pressure:

```numgeo
*Step, name=reduction, inc=1000
*Reduction, arc-length
1.0, 0.01, 0.05, 0.0001
*Boundary, increment
<node set>, pw, 0
...
*End step
```

The pressure changes by zero in every increment, so every node keeps the value from the end of the previous step. This works in the same way with and without `arc-length` and with `bounds`.

- **All nodes:** the node set has to contain all nodes with the degree of freedom `pw`, not only those at the edges of the model. At a node that is left free, numgeo calculates the pressure during the reduction, and the factor of safety belongs to other pressures. With partially saturated elements such a step can end without a factor of safety.
- **Other conditions for `pw`:** the line replaces the conditions for `pw` of the previous steps, e.g. a hydrostatic pressure. They are not repeated.
- **Pore air pressure:** in elements with the degree of freedom `pa`, fix `pa` in the same way.
- **Water loads:** the pressure of free water on the surface of the soil or on a wall is a load. Repeat it like all other loads.
- **Excess pore water pressures** from the construction are kept and are part of the factor of safety. For the factor of safety after the consolidation, calculate the consolidation in a step before the reduction.

The tutorial [Cantilever retaining wall with groundwater](../../tutorial/slope-stability-simulations/ak16-retaining-wall-groundwater.md) shows a complete example with steady-state flow and partially saturated soil.

## Arc-length control

```numgeo
*Reduction, arc-length [, arc-increments=<N>] [, max-displacement=<u>] [, plateau-tolerance=<tol>] [, plateau-increments=<N>] [, perturbation=<eps>]
<FoS_0>, <Delta FoS_0>, <Delta FoS_max>, <Delta FoS_min>
```

With `arc-length` the strength reduction continues into the failure mechanism, as the *Safety* calculation of PLAXIS. As soon as the prescribed increments of the factor of safety no longer converge, the factor of safety becomes an unknown of the equilibrium iteration: every increment prescribes how far the structure moves on, and the iteration determines the factor of safety that is in equilibrium with this state (indirect displacement control). The factor of safety may increase or decrease, and the analysis follows the mechanism to large displacements. The method is described in the [Theory Manual](../../theory/solution-method/strength-reduction.md#arc-length-control).

**Course of the step.**

1. The step starts with prescribed increments, as without `arc-length`.
2. A single rejected increment is repeated with a third of the increment of the factor of safety, as without `arc-length`. At the second consecutive rejected increment (or at the first, if a third of the increment would reach or fall below the minimum increment) for which a secant of the last converged increment exists, the arc-length control takes over and stays active until the end of the step. With `max-displacement`, a repeated increment is also rejected if its largest displacement jumps from less than 1 % of the limit beyond the limit ([theory](../../theory/solution-method/strength-reduction.md#course-of-the-step)).
3. The step computes `arc-increments` arc-length increments (default 100). It can end earlier on a step termination condition, at the displacement limit `max-displacement`, after ten consecutive rejected arc-length increments, or at the increment limit `inc` of `*Step`.
4. The optional displacement limit applies from the first accepted increment. Before arc-length control engages, a cutback to $\Delta \text{FoS} \leq \Delta \text{FoS}_\text{min}$ ends the step if a usable secant is unavailable.

An arc-length increment must satisfy the equilibrium criteria of the step, the relative FoS correction $|\delta F|/F \leq$ `plateau-tolerance` and the relative normal-plane error $|g|/(\boldsymbol b^T\boldsymbol b) \leq \sqrt{\epsilon_{\rm machine}}$.

The arc-length increments iterate with the Jacobian of the input (for [Mohr-Coulomb-2](../material/mechanical/mohr_coulomb.md#mohr-coulomb-2) the elasto-plastic Jacobian, optional parameter `cep_ratio_reduction`), factorized in every iteration, with the force tolerance of the step and an iteration limit of `min(maxiter, max(60, miniter))`. After an increment with at most 6 iterations the next step length is doubled, after 15 or more halved; it is limited such that the factor of safety changes by at most $\Delta \text{FoS}_\text{max}$ and the largest displacement grows by at most $2^{1/(2N)}$ per increment ($N$ = `plateau-increments`, 7 % for the default). A rejected increment is repeated from the last converged state with half the step length.

**Factor of safety.** After every accepted arc-length increment numgeo checks for a plateau: with the largest displacement $u$ of the increment, the mean factor of safety of the accepted arc-length increments in the window $u/4 < u_i \le u/2$ and that in the window $u/2 < u_i \le u$ differ by no more than `plateau-tolerance` relative to the mean of the upper window; each window holds at least `plateau-increments` increments, and $u$ is at least four times the largest displacement at the switch to the arc-length control.

The plateau does not end the step.

- If the windows at the **end of the step** form a plateau, the factor of safety of the step is their mean, given with its minimum and maximum ("plateau at the end of the step").
- Otherwise, e.g. for a factor of safety that oscillates with the displacement, it is the mean over the windows of the **first plateau** of the step, marked as such. The `.sta` file always gives the first plateau as well.
- If the run ends before any plateau is confirmed, the limiting factor of safety is undetermined. The log and status files flag this outcome. The history and final-window means remain available for inspection.

| Option | Meaning | Default |
| --- | --- | --- |
| `arc-length` | arc-length control of the factor of safety | not active |
| `arc-increments=<N>` | number of arc-length increments of the step (accepted increments after the switch) | 100 |
| `max-displacement=<u>` | end of the step when the largest displacement since the start of the step reaches `<u>` (length unit of the model) | not active |
| `plateau-tolerance=<tol>` | plateau: largest difference of the mean factor of safety of the two displacement windows, relative to the mean of the upper window | $2 \cdot 10^{-3}$ |
| `plateau-increments=<N>` | plateau: smallest number of accepted arc-length increments in each displacement window, at least 2; the largest displacement grows by at most $2^{1/(2N)}$ per increment | 5 |
| `perturbation=<eps>` | relative perturbation $\epsilon$ of the factor of safety for the pseudo-load $\partial r/\partial FoS$ | $10^{-3}$ |
| `bounds` | upper bound and lower value of the factor of safety from two further runs ([below](#bounds-of-the-factor-of-safety)) | not active |
| `bounds=direct` | the same two values by limit analysis, without further runs ([below](#direct-calculation-of-the-bounds)) | not active |
| `refine-mesh=<n>` | with `bounds=direct`: number of refinements of the mesh along the slip surface, 0 to 20 | 0 |

With `arc-length`, the four data values must be finite and positive, with $\Delta \text{FoS}_\text{min} \leq \Delta \text{FoS}_0 \leq \Delta \text{FoS}_\text{max}$. The maximum bounds the change from the preceding accepted factor even after a line-search update. The minimum controls cutbacks during prescribed increments. An unknown arc-length option or an invalid value produces an input error.

**Results.** The `.sta` file shows the control of every increment in the column `Ctrl` (`F`: factor of safety prescribed, `A`: arc-length control) and a summary at the end of the step: the reason for the end, the switch to the arc-length control, the windows at the end of the step and whether they agree, the mean, minimum and maximum over all arc-length increments, the first plateau of the step, the limiting factor of safety when a plateau was detected, the peak of the step (flagged if it exceeds the factor of safety by more than the plateau tolerance), the magnitude of the last scalar Newton correction and the largest constraint error. The history file `<step name>-strength-reduction-history.csv` has the columns `FoS`, `max_disp`, `energy`, `inc` and `control` (`F` or `A`) and lists every accepted increment in the order of the increments; it contains no non-converged increment.

On restarting into a reduction step, displacement is measured from the restored step-entry state. New ordinary FEM checkpoints also store the reference internal force for the energy column. A legacy checkpoint without that reference produces a warning and `NaN` in the energy column. The displacement and FoS calculations use the restored equilibrium state.

### Bounds of the factor of safety

```numgeo
*Reduction, arc-length, bounds
<FoS_0>, <Delta FoS_0>, <Delta FoS_max>, <Delta FoS_min>
```

If the dilatancy angle is smaller than the friction angle, the factor of safety depends on the size of the elements ([non-associated flow](../../theory/solution-method/strength-reduction.md#non-associated-flow)). With `bounds` the step gives two further factors of safety, which show how large this influence can be. After the run with the flow rule of the input, the strength reduction is repeated twice from the state at the beginning of the step:

- **Upper bound:** associated flow, $\psi = \varphi$.
- **Lower value:** strength that remains in a slip surface after the complete rotation of the principal stresses, calculated from the current reduced angles in every iteration, with associated flow.

[Equations, assumptions and checks](../../theory/solution-method/strength-reduction.md#bounds-of-the-factor-of-safety) are given in the theory manual.

The results of the step (field and print output, history file), the restart files and the following steps belong to the run with the flow rule of the input. They are the same with and without `bounds`. The step takes about two to four times as long.

**Files.** The `.sta` file ends the step with the three values:

```
Bounds of the factor of safety, step RED
Lower value, stress state fully rotated:            1.196564
Factor of safety, flow rule of the input:           1.235823
Upper bound, associated flow (psi = phi):           1.329596
```

`undetermined, no plateau (largest value ...)` means that the run did not reach a plateau; the largest value of its accepted increments is given for information.

| File | Content |
| --- | --- |
| `<step name>-strength-reduction-bounds.csv` | the runs `lower`, `input` and `upper` with `found` (1: plateau found), `FoS`, `FoS_min`, `FoS_max` (windows of the plateau) and `peak` (largest accepted value) |
| `<step name>-upper-strength-reduction-history.csv`, `<step name>-lower-strength-reduction-history.csv` | accepted increments of the two further runs, columns as in the history file of the step |
| `<step name>-upper-strength-reduction-status.txt`, `<step name>-lower-strength-reduction-status.txt` | increments and summary of the two further runs |

**Rules.**

- `bounds` needs `arc-length`.
- All reducible materials have to be [Mohr-Coulomb-2](../material/mechanical/mohr_coulomb.md#mohr-coulomb-2), otherwise the step ends with an error message. Both runs apply to every Mohr-Coulomb-2 material of the model, also to those without `*Reducible strength` (with $FoS = 1$). Other models keep their flow rule and strength; the `.sta` file names them.
- `max-displacement` ends the two further runs only after they have found their first plateau, because their mechanisms can develop at larger displacements than the one of the input.
- The bounds hold for small displacements. With `NLGEOM` the factor of safety changes with the geometry of the moving mechanism, and the further runs may not reach a plateau.

### Direct calculation of the bounds

```numgeo
*Reduction, arc-length, bounds=direct [, refine-mesh=<n>]
<FoS_0>, <Delta FoS_0>, <Delta FoS_max>, <Delta FoS_min>
```

`bounds=direct` calculates the upper bound and the lower value by limit analysis. It searches directly for the factor of safety at which the soil can just carry the loads. There are no increments, no stiffness and no stress history, so the two values cannot oscillate and need no plateau. The strengths are those of [`bounds`](#bounds-of-the-factor-of-safety), and on the same mesh of quadratic elements both options give the same values. Linear elements are treated as quadratic ones, because they give too large factors of safety otherwise. The run with the flow rule of the input remains the result of the step. The method is described in the [Theory Manual](../../theory/solution-method/strength-reduction.md#direct-calculation-by-limit-analysis).

**Refined mesh.** With `refine-mesh=<n>` numgeo divides the elements along the slip surfaces of both bounds and repeats the limit analysis, `n` times in total. Every refinement halves the size of these elements. Only the mesh of the limit analysis changes: the finite element model, its results and the following steps keep the mesh of the input. Use 3 to 4 refinements in 2D and 1 to 2 in 3D. Every refinement multiplies the number of equations by 2 to 3 in 2D and 5 to 8 in 3D, and the computing time grows a little faster ([examples](../../theory/solution-method/strength-reduction.md#direct-calculation-by-limit-analysis)).

```numgeo
*Step, name=reduction, inc=1000
*Reduction, arc-length, bounds=direct, refine-mesh=4
1.0, 0.01, 0.05, 0.0001
*Accelerator, type=linear, default
...
*End step
```

**Results.** The `.sta` file lists the values on every mesh before the first increment of the step:

```
Bounds of the factor of safety by limit analysis (bounds=direct)
    mesh  elements equations       upper       lower    time [s]
       0       423      1698    1.946129    1.858517        1.06
       1       544      2196    1.915089    1.825989        1.36
       2       866      3508    1.872683    1.781462        2.49
       3      1540      6212    1.857417    1.765408        3.93
       4      3083     12402    1.850946    1.758598        9.75
extrapolated:                  1.844474    1.751788
```

The values decrease with every refinement towards the value of a very fine mesh. The error is proportional to the size of the elements along the slip surface. If the changes of both values decrease regularly, by 30 to 80 % from one mesh to the next, the `.sta` file gives the extrapolated values, otherwise a note. The extrapolation needs at least two refinements.

| File | Content |
| --- | --- |
| `<step name>-strength-reduction-bounds-meshes.csv` | number of elements and equations, both values and the calculation time of every mesh |
| `<step name>-strength-reduction-bounds.csv` | as with `bounds`; the rows `upper` and `lower` contain the values of the last mesh (`FoS`), the extrapolated value (`FoS_min`) and the largest value of all meshes (`peak`) |
| `<step name>-strength-reduction-mechanism-upper.vtk`, `<step name>-strength-reduction-mechanism-lower.vtk` | mesh, velocities and shear rates of the failure mechanism on the last mesh, for ParaView |

**Which parts are taken into account.**

| Part of the model | Limit analysis |
| --- | --- |
| Mohr-Coulomb-2 | cohesion, friction and tension cut-off, reduced with `*Reducible strength`; plane strain, axisymmetric and 3D elements |
| elastic materials | rigid |
| trusses | strength and `tension-only` as given; without a strength they do not stretch |
| beams | rigid; plastic hinges are not considered |
| embedded lines (`*Embedded region, interaction`, sections `sheet` and `bar`) | cohesion and friction of the interface with the normal stress of the soil at failure, reduced with `reduction` |
| piles with a surface (`*Embedded region, interaction-surface`) | skin friction, contact and base pressure as given, not reduced; the soil inside of the pile (`ghost`) is rigid |
| `*Embedded region, absorbed` | left out, they carry no forces in the finite element model either |
| contact pairs (`coulomb`, `mohr-coulomb`) | friction, adhesion, no tension; reduced with [`*Contact options, reduction`](../contacts/contact-options.md) |
| pore water | pore water pressures at the beginning of the step |
| loads | self-weight, surface loads and nodal loads of the step |

Everything else ends the step with an error message, e.g. another reducible material model, embedded shells (`interaction-surface, section=plate`), springs, `*Connector` and coupled displacements other than equal displacements of two nodes. Use `bounds` in these cases.

**Rules.**

- The state before the reduction has to be in equilibrium with the loads of the reduction step. New loads belong in a static step before it. numgeo compares the loads with the stresses and stops if they differ. After every refinement it also checks that the new mesh carries the same loads. Both differences are written to the `.msg` file.
- **Pore water pressures.** `bounds=direct` uses the pore water pressures at the beginning of the step, also those of a consolidation which is not finished. The run with the flow rule of the input uses the same pressures if they are fixed with `*Boundary, increment` and the value 0 at all nodes with a pore water pressure. Otherwise it calculates the steady state of the flow in the reduction step. If the pore water pressures change by more than 1 % in this run, a note in the `.sta` file states that the values do not belong to the same pore water pressures.
- **Nodal loads.** `*Cload` on nodes of the soil is refused for linear elements and together with `refine-mesh`: on a fine mesh the load would act on a point, for which the soil has no resistance. Use a surface load ([`*Dsload`](../boundary-conditions/dsload.md)). Nodal loads on beams, trusses and parts with equal displacements are possible.
- **Bars, anchors and piles as lines in 3D.** Beams and trusses with nodes of the soil or with `*Embedded region, interaction` are lines without thickness, which the soil passes more easily with every refinement. The values are not extrapolated. Refine only until the elements around the bars are as large as the diameter of the bars. Piles with an [`interaction-surface`](../embedded-regions/interaction-surface.md) have a diameter and do not have this restriction.
- **Piles with an interaction surface.** Their strength is not reduced. If the loads exceed the capacity of the pile, there is no equilibrium at any factor of safety and the `.sta` file says so. For `type=Mohr-Coulomb` the friction follows from the contact pressure at the beginning of the step. Elements as large as the pile give much too high values or no mechanism at all (`-` in the `.sta` file, `NaN` in the `.csv` file): refine at least twice. The points of the surface follow the geometry of the input, also with `position=deformed`.
- **Local failure.** A finer mesh also finds failure at places which a coarse mesh hides, e.g. at a free vertical edge of a soil without cohesion. If the limit analysis does not converge on a refined mesh, the `.sta` file names the coordinates with the largest velocity and gives the values of the last mesh before.

### Staged construction with IPS contact

Define the contact pairs with finite sliding during construction. In the reduction step, add `*Model change, contact pair, sliding=small` and list the slave and master surfaces in their original order. Each pair takes the deformed geometry at the start of reduction as its reference. The existing gaps and frictional state carry over. The segmental wall example uses this switch when reducing the fill alone and when reducing both the fill and interface strengths. [Contact-pair syntax](../model-change/contact-pair.md) · [Segmental wall tutorial](../../tutorial/geosynthetics/segmental-wall-safety-factor.md)

### Solver settings

!!! warning "Embedded shells"

    Use [`integration=material`](../embedded-regions/interaction-surface-plate.md#integration-of-the-cut-elements) for embedded shells (`*Embedded region, interaction-surface, section=plate`) in quadratic elements. With the default `integration=standard` the wall can cut off thin parts of elements which deform almost without resistance; the factor of safety can then be far too low, or no plateau is found. numgeo writes a warning for this combination.

**Restrictions.** The arc-length control needs the direct solver PARDISO or MUMPS without reuse of the factorization (not `iterative`), and it cannot be combined with `*Accelerator, type=anderson` or with `NOCUTBACK` in the `*Step` line; these combinations end with an error message. Embedded interfaces with [`*Embedded region, interaction, ..., reduction`](../embedded-regions/interaction.md#strength-reduction-of-the-interface) enter the pseudo-load with the derivative of their capacity, and so do the faces of [embedded shells with `reduction`](../embedded-regions/interaction-surface-plate.md#strength-reduction). Contact interactions with [`*Contact options, reduction`](../contacts/contact-options.md) are reduced, but they contribute nothing to the pseudo-load (a note is written to the `.sta` file): the equilibrium states are not affected, but if the reduced friction of a contact governs the mechanism, the arc-length increments are rejected; use prescribed increments or model the interface with elements (e.g. a thin layer).

```numgeo
*Step, name=reduction, inc=1000
*Reduction, arc-length
1.0, 0.01, 0.05, 0.0001
*Accelerator, type=linear, default
...
*End step
```
