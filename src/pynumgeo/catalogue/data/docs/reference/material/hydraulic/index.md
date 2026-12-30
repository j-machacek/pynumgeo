# Hydraulic constitutive model

```numgeo 
*Material, ...
...
*Hydraulic = <hydraulic model> [,Swr=residual water saturation]
<parameter 1>, ... , <parameter n>
[*Jacobian = <method>]
[*Hydraulic iteration = Newton | Modified-Picard]
[*Hydraulic evaluation = profile | nodes | integration-points]
...
``` 

Use this keyword to specify the hydraulic model to be used for the calculation of the degree of saturation. The subsequent lines `<parameter 1>, ... , <parameter n>}` depend on the constitutive model chosen. A list of available soil-water retention models implemented in numgeo is given in Section [Soil-water retention models](#soil-water-retention-models). In addition, optional settings (given in squared brackets `[...]` in above keyword snipped) can be prescribed by the user as outlined in Section [Optional settings](#optional-settings).

The `*Hydraulic` keyword is only allowed for materials with more than one phase.

## Default settings

Partially saturated soils are calculated with the following settings unless the input contains the option:

| Setting | Option | Partially saturated soils (default) | Other materials |
|---|---|---|---|
| Place of evaluation of the retention curve and of the relative permeability | [`*Hydraulic evaluation`](#optional-settings) | `profile` | `integration-points` |
| Iteration | [`*Hydraulic iteration`](#optional-settings) | `Newton` | `Modified-Picard` |
| Derivative of the retention curve | [`*Jacobian`](#optional-settings) | `Analytical` | `Smoothed` |
| Correction of the pore water pressure at a wetting front | part of `profile` and `nodes` ([theory](../../../theory/solution-method/unsaturated-flow.md#correction-of-the-pore-water-pressure)) | yes | no |
| `*Transient` steps: initial estimate of the pore water pressure | [`*Extrapolation`](../../extrapolation.md) | `none-pw` | `linear` |
| `*Transient` steps: growth of the time increment | - | factor 2 after every increment with less than 7 iterations, no growth for four increments after a cutback | factor 1.25 after every second one |
| `*Transient` steps: maximum number of iterations | [`maxiter`](../../step/index.md) | 16 | 24 |

These defaults apply to materials for which

- all elements are [flow elements](../../element/elements-p.md) or [u-p elements for partially saturated soils](../../element/elements-up.md),
- the retention curve depends on the capillary pressure only (Van Genuchten, Brooks & Corey, Fredlund & Xing and the exponential model), also the one of a material which is replaced by [`*Model change, material`](../../model-change/material.md),
- no step uses `*Transient-critical` or `*Explicit dynamic`.

Models with [contact pairs](../../contacts/contact-pair.md) or [embedded regions](../../embedded-regions/index.md) use `profile` only for 4-node quadrilaterals and 8-node hexahedra whose edges are inclined by up to 45° to the direction of gravity. The other elements with a linear interpolation of the pore water pressure are calculated with `nodes`, the quadratic ones with `integration-points`. The log file then contains a warning.

The settings of a `*Transient` step change if at least one element of the step is calculated with `profile` or `nodes`. The log file lists the evaluation for every material with a retention curve, and the reason if it is another one than `profile`:

```
- Partially saturated soils, evaluation of the retention and relative permeability laws:
   SAND: saturation profile between the nodes
   SILT: nodes (input)
   CLAY: integration points (element type U8PP4)
```

`*Hydraulic evaluation=integration-points` in all materials with a retention curve restores all settings of the last column. `*Hydraulic evaluation=nodes` changes the place of evaluation only.

!!! note "Size and shape of the elements"
    The defaults are chosen for reliable calculations: a wetting front in dry soil neither stops nor oscillates, and the stored water follows a water table which moves within an element. On coarse meshes the water taken up by dry fine-grained soil is overestimated, see [hydraulic evaluation](#optional-settings). Compare two meshes if the amount of infiltrated water is important.

    Triangles, quadrilaterals, tetrahedra and hexahedra are equally suitable ([comparison of all flow elements](../../../theory/solution-method/unsaturated-flow.md#accuracy)). With quadratic elements in fine-grained soils, check a smooth pressure distribution also with `integration-points`. In models with contact pairs or embedded regions, use 4-node quadrilaterals or 8-node hexahedra with vertical edges where the water table moves, or elements which are lower than its expected movement, about 0.25 m in sand.

## Soil-water retention models

**Model** | **Dependence** | **Hysteresis**
---|---|---
[Van Genuchten](./van-genuchten.md) | capillary pressure $p^c$ | no
[Brooks & Corey](./brooks-corey.md) | capillary pressure $p^c$ | no
[Fredlund & Xing](./fredlund-xing.md) | capillary pressure $p^c$ | no
[Exponential model](./exponential.md) | capillary pressure $p^c$ | no
[Gallipoli Model](./gallipoli-model.md) | capillary pressure $p^c$, void ratio $e$ | no
[Karlsruhe Model](./karlsruhe-model.md) | capillary pressure $p^c$, void ratio $e$ | yes

## Optional settings

In addition to the selection of the constitutive model for the soil-water retention behaviour, users can specify the following optional settings:

* Residual water saturation $S^{wr}$ 

    $S^{wr}$ can be prescribed by adding `[,Swr=<residual water saturation>]` after the model specification. $S^{wr}$ is given as fraction of 1, e.g. $S^{wr}=0.32$ for a residual degree of saturation of 32 %. If this parameter is omitted, $S^{wr}=0$ is assumed.

* Jacobian $d(S^w)/d(s)$

    The iteration matrix can use different approximations of $d(S^w)/d(s)$. Add `*Jacobian = <method>` after the hydraulic material parameters to select the method. These choices concern the nonlinear linearisation; they are not different physical retention curves.
    
    The `method`s available in numgeo are:

    - `Analytical`: The analytical derivative of the respective constitutive model for the current suction $s$ is used. This is the default with `profile` and `nodes`.

    - `Smoothed`: The analytical derivation is smoothed by evaluating the Jacobian over at least 10 substeps (up to 25 for large changes of the degree of saturation). This is the default for the evaluation at the integration points.
    
    - `Chord-Slope`: A chord-slope approximation of the Jacobian for the current values of $d (S^w)$ and $d(s)$ is used. 

    - `Time-Step-Centered`: The analytical derivation is averaged for the current suction $s$ and previous suction $s_0$. 

* Hydraulic iteration

    `*Hydraulic iteration=Modified-Picard` omits mobility derivatives from the element matrix while updating mobility in the residual at every iterate. This is the default for the evaluation at the integration points. `*Hydraulic iteration=Newton` includes mobility derivatives using the selected retention and relative-permeability Jacobians. It is the default with `profile` and `nodes`. Near full saturation the slope of the relative permeability of van Genuchten type is unbounded. With the evaluation at the integration points Newton can then need considerably more iterations and increments than Modified-Picard (seepage benchmarks with a wetting front: up to three times as many). The option is independent of the hydraulic `*Jacobian` option and uses the same global solve and time-increment controller. See [Nonlinear solution of unsaturated flow](../../../theory/solution-method/unsaturated-flow.md).

    With the evaluation at the integration points, use `Newton` for **silt and clay close to saturation** with a van Genuchten parameter $n<2$, together with [`*Accelerator, type=linear, default`](../../accelerator.md) in the step. The relative permeability of these soils falls steeply already at a suction of less than 1 kPa, and Modified-Picard can alternate between two states for any time increment. A clay column of 1 m ($n=1.4$, 10 elements) with a steady infiltration of 90 % of the saturated permeability over 10 days needed 182 increments and 1.3 s with `Newton`. Modified-Picard had reached less than one day after 45 s and more than 4000 increments.

* Hydraulic evaluation

    This option selects where the degree of saturation and the relative permeability are evaluated in the flow equation:

    - `profile`: the change of the stored water and the flow are calculated from the pressure profile which the pore water forms between the lower and the upper nodes of the element ([theory](../../../theory/solution-method/unsaturated-flow.md#saturation-profile-between-the-nodes)). [Default](#default-settings) for all flow elements and all u-p elements for partially saturated soils: triangles, quadrilaterals, tetrahedra and hexahedra with a linear or quadratic interpolation of the pore water pressure. A calculation with `*Hydraulic evaluation=profile` in the input stops with an error message if no element of the material can use the profile. The output variables `SAT` and `SAT_EFF` are mean values of this profile over the height of the element, i.e. the values that are used for the stored water: in an element crossed by the water table, `SAT` lies between the values of the saturated and of the dry part. The degree of saturation at a point follows from the pore water pressure and the retention curve.
    - `nodes`: both are evaluated at the nodes. The change of the stored water is assigned to the nodes (lumped), the relative permeability is interpolated between the nodes ([theory](../../../theory/solution-method/unsaturated-flow.md#evaluation-at-the-nodes)). It requires a linear interpolation of the pore water pressure: `p3`, `p4`, `p4-3d`, `p8-3d`, `u3p3`, `u4p4`, `u6p3`, `u8p4`, `u8p8-3D-stab` and their variants. Quadratic elements stop with an error message.
    - `integration-points`: both are evaluated at the integration points. Default for the elements with the pore air pressure as additional unknown (u-p-p) and for retention models which depend on the void ratio.

    `profile` and `nodes` are equal for **sharp wetting fronts** which move downwards, e.g. infiltration into dry sand or gravel. With `integration-points`, the pore water pressure ahead of such a front oscillates, the front can stop, also without a message, or the analysis requires very small time increments or fails. Smaller elements help only for a moderate initial suction (about 10 kPa in dune sand). With `profile` and `nodes`, the time increment can be chosen freely; the front is smeared over one to two elements. In a column of dry dune sand, the depth of the front, 5 m in the exact solution, was 1 %, 3 %, 8 % and 14 % too small with elements of 0.125, 0.25, 0.5 and 1 m, independent of the initial suction. In very dry clay the water infiltrates too fast instead (7 % with elements of 0.25 m, 22 % with 1 m).

    A slowly **moving water table** needs small elements with `nodes` and `integration-points`, but not with `profile`. In a sand column with a pumped volume that lowers the water table by 0.23 m, the calculated lowering was 0.22 m with `profile` and 0.03 m with `nodes` for elements of 3 m height ([examples](../../../theory/solution-method/unsaturated-flow.md#element-height-at-a-moving-water-table)).

    Use fine elements for a slow **capillary rise** in moist fine-grained soils: the water rises too fast on coarse meshes. Column of loam above a water table, error of the water taken up (%):

    | Initial suction | Element height | after half a day: `profile` / `nodes` | after 10 days: `profile` / `nodes` |
    |---|---|---|---|
    | 20 kPa | 0.4 m | 74 / 124 | 18 / 29 |
    | 20 kPa | 0.1 m | 21 / 30 | 5 / 5 |
    | 100 kPa | 0.4 m | 98 / 169 | 29 / 52 |
    | 100 kPa | 0.1 m | 27 / 45 | 8 / 12 |

    `integration-points` is more accurate for 20 kPa (elements of 0.1 m: 11 % too small after half a day, exact within 0.1 % after 10 days), but not for 100 kPa (91 % and 28 % too small). All errors vanish with the element size.

    `profile` and `nodes` are available for retention models which depend on the capillary pressure only: Van Genuchten, Brooks & Corey, Fredlund & Xing and the exponential model. Other combinations stop with an error message. Both are not available in models with `*Transient-critical` or `*Explicit dynamic` steps. Use `*Transient` instead of `*Transient-critical`, since they have no lower limit of the time increment. After a [change of the material](../../model-change/material.md) the soil keeps its water content, and the pore water pressure adjusts to the retention curve of the new material. The [FPL stabilisation](../fpl-stabilisation.md) contains no storage of the pore water in this case, since the storage is already lumped.

---

<div class="grid cards" markdown>

-   :material-update:{ .lg .middle } __Theory manual__

    ---

    [:octicons-arrow-right-24: The theory behind the implementation](../../../theory/constitutive-models/hydraulic-models/index.md)

    [:octicons-arrow-right-24: Unsaturated flow and the saturation profile between the nodes](../../../theory/solution-method/unsaturated-flow.md)

-   :material-school:{ .lg .middle } __Tutorials__

    ---

    [:octicons-arrow-right-24: Muskat problem: free surface in a dam](../../../tutorial/flow/muskat-problem.md)

    [:octicons-arrow-right-24: 3D groundwater flow with wells in layered ground](../../../tutorial/flow/groundwater-3d.md)

</div>
