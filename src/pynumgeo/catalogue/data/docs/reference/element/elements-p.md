# Water flow (p)

The only nodal unknown is the pore water pressure `PW`. The soil skeleton is rigid. Use these elements for groundwater flow and infiltration without deformations; they need considerably less computing time than the [u-p elements](elements-up.md), which have 3 (2D) or 4 (3D) unknowns per node.

In quadratic elements, include the mid-side nodes when prescribing the pressure along an entire edge or face. For example, `F2` of `P6` contains nodes 2, 3 and 5.

## 2D elements

<a href="./assets/numbering/flow-2d.svg"><img src="./assets/numbering/flow-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Local nodes and boundary edges of the P3, P6, P4 and P8 flow elements"/></a>

| Element | Shape | Nodes | Interpolation | Integration points |
|---|---|---:|---|---:|
| `p3` | triangle | 3 | linear | 3 |
| `p6` | triangle | 6 | quadratic | 3 |
| `p4` | quadrilateral | 4 | linear | 4 |
| `p8` | quadrilateral | 8 | quadratic | 9 |

## 3D elements

<a href="./assets/numbering/flow-3d.svg"><img src="./assets/numbering/flow-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="Local nodes and faces of the P4-3D, P10-3D, P8-3D and P20-3D flow elements"/></a>

| Element | Shape | Nodes | Interpolation | Integration points |
|---|---|---:|---|---:|
| `p4-3d` | tetrahedron | 4 | linear | 4 |
| `p10-3d` | tetrahedron | 10 | quadratic | 4 |
| `p8-3d` | hexahedron | 8 | linear | 8 |
| `p20-3d` | hexahedron | 20 | quadratic | 27 |

For partially saturated soils, all elements use the [saturation profile between the nodes](../../theory/solution-method/unsaturated-flow.md#saturation-profile-between-the-nodes), which resolves a moving water table also with high elements. Triangles and tetrahedra are as suitable as quadrilaterals and hexahedra, and the edges need not be vertical ([comparison](../../theory/solution-method/unsaturated-flow.md#accuracy)). See the [default settings for partially saturated soils](../material/hydraulic/index.md#default-settings).

## Loads and output

* Prescribed pressures: [`*Boundary`](../boundary-conditions/boundary.md) with `pw`.
* Inflow and outflow through an edge or face: [`*Dsload`](../boundary-conditions/dsload.md#inflowoutflow) with `flow-w`; concentrated sources: [`*Cload`](../boundary-conditions/cload.md) with `pw`; wells: [`*Well`](../boundary-conditions/well.md).
* Seepage faces: [`*Dsload`](../boundary-conditions/dsload.md#drainage-seepage-condition) with `drainage-w`. Prefer the linear elements: in `p20-3d`, the pressure of the corner nodes on a seepage face can fall slightly below zero (0.1 m water column for elements of 0.5 m), whereas the discharge is accurate. In partially saturated sand, the elements next to the face must not be higher than about 0.3 m: with 0.5 m the suction above the seepage face became unrealistic (more than 1000 kPa). The same applies to `u20p20-stab`.
* Gravity acts on the pore water by [`*Body force`](../boundary-conditions/body-force.md) with `grav`.
* Output at the integration points: Darcy velocity (`DARCY_W1`, `DARCY_W2`, in 3D also `DARCY_W3`), degree of saturation (`SAT`, `SAT_EFF`) and relative permeability (`PERM-REL`). With the evaluation `profile`, `SAT` and `SAT_EFF` are mean values over the [height of the element](../material/hydraulic/index.md#optional-settings).

See [unsaturated flow](../../theory/solution-method/unsaturated-flow.md) and [FPL stabilisation](../material/fpl-stabilisation.md).

---

<div class="grid cards" markdown>

-   :material-lightbulb-on-outline:{ .lg .middle } __Theory Manual__

    ---

    [:octicons-arrow-right-24: Unsaturated flow and the saturation profile between the nodes](../../theory/solution-method/unsaturated-flow.md)

-   :material-school:{ .lg .middle } __Tutorials__

    ---

    [:octicons-arrow-right-24: Muskat problem: free surface in a dam](../../tutorial/flow/muskat-problem.md)

    [:octicons-arrow-right-24: 3D groundwater flow with wells in layered ground](../../tutorial/flow/groundwater-3d.md)

-   :material-book-open-variant:{ .lg .middle } __Benchmark Manual__

    ---

    [:octicons-arrow-right-24: Muskat problem](../../benchmark/three-phase-flow/muskat-problem.md)

</div>
