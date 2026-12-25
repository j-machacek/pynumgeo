<!-- author: Jan Machacek, jan-machacek@outlook.com -->
<!-- 24.12.2026, J. Machacek - Initial version -->
# Well

```numgeo
*Well, name=<name> [, type=extraction | infiltration] [, radius=<r_w>]
      [, spacing=<a>] [, casing-area=<A_c>] [, elevation=<z>]
      [, instant | ramp | amplitude=<amplitude name>]
<node set>, <discharge>, <limit level>, <unit weight of water>
```

The command with all its options has to be written in one line of the input file.

This command models a pumping or infiltration well. All nodes of the node set belong to the screen of one well and share **one water level**, which is an additional unknown. The discharge and a limit of the water level are given. numgeo determines the water level, the distribution of the discharge along the screen and, if the limit level is reached, the discharge the soil can deliver ([theory](../../theory/external-loads/well.md)).

The command belongs to the step. A well that is still in operation in the next step has to be defined again; a well with the same name continues with the water level of the previous step. Several wells per step are possible, one `*Well` command each.

## Data line

- `<node set>` = nodes of the screen, see [Mesh and options](#mesh-and-options). Nodes which belong to removed elements only and the mid-side nodes of mixed elements (e.g. `u8p4`) are not part of the well. The number of these nodes is given in the log file.
- `<discharge>` = largest discharge $Q \geq 0$ of the pump (volume per time, e.g. $\mathrm{m^3/s}$)
- `<limit level>` = elevation in the vertical coordinate of the model. Extraction: lowest water level in the well, e.g. the elevation of the pump. Infiltration: highest water level. The water level does not fall below the lower end of the screen; for a well without a limit of its own, specify a value below it (extraction).
- `<unit weight of water>` = $\gamma_w$ (e.g. 10 $\mathrm{kN/m^3}$). It has to agree with the density of the water and the gravity of the [body force](./body-force.md).

!!! warning "Discharge of the part inside the model"

    `<discharge>` and `casing-area` refer to the part of the well which is part of the model: the complete well in axisymmetric models, half of it for a well in a plane of symmetry, a quarter for a well in the corner of two planes of symmetry. In plane strain models with `spacing` the values of one complete well are specified (half of them, if the well lies in a plane of symmetry).

## Options

- `name` = name of the well (required). It is part of the name of the output file and must not contain the characters `/ \ : * ? " < > |`.
- `type` = `extraction` (default) or `infiltration`
- `radius` = radius $r_w$ of the well, see below
- `spacing` = distance $a$ of the wells of a row normal to a plane strain section, see below
- `casing-area` = area of the free water surface in the well (e.g. $\pi r_c^2$). With this option, the water stored in the well is part of the balance: at the beginning of pumping, a part of the discharge is taken from the well itself. The storage is neglected without this option and in `*Static`, `*Geostatic` and `*Reduction` steps.
- `elevation` = elevation of the well in a model in plan view, see below
- `instant` (default), `ramp`, `amplitude` = time course of the discharge as for [concentrated loads](./cload.md). A negative amplitude is not accepted.

### Elevation

The water level, the limit level and the pore water pressure are related by the elevation $z$ of the nodes: a well at rest has the level $h = z + p^w/\gamma_w$. The elevation is the vertical coordinate of the nodes ($y$ in 2D, $z$ in 3D). In steps with `nlgeom` the displacement of the nodes at the beginning of the increment is added, and the water stored in the well (`casing-area`) moves with the lower end of the screen.

A model **in plan view** has no vertical coordinate. Specify the elevation to which the pore water pressures of the model refer with `elevation`, e.g. `elevation=0.0` if the pore water pressure is $\gamma_w$ times the hydraulic head. Without this option, the coordinate $y$ is used. This is correct for a single node in a vertical section, which is a horizontal well or drain normal to the section.

A **horizontal screen** (all nodes at the same elevation) fills with water over the height $2 r_w$ above the nodes if `radius` is given, otherwise over 1 % of the distance to the next node outside of the well. If the soil tilts the screen in a step with `nlgeom`, this height decreases gradually by the difference of the elevations of the nodes.

## Mesh and options

| Model | Nodes of the screen | `radius` | `spacing` |
|---|---|---|---|
| Axisymmetric | nodes at the radius of the well | not available, the radial coordinate is the radius | not available |
| Plane strain section, row of wells normal to the section | vertical line of nodes | required | required |
| Plane strain model as plan view (gravity 0) | one node, option `elevation` | radius of the well | not available |
| 3D, well not meshed | straight line of nodes along edges of the elements | radius of the well | not available |
| 3D, wall of the bore meshed | all nodes of the wall | omit | not available |

With `radius`, the head loss between the mesh and the wall of the well is calculated for each node from the actual mesh. The water level and the discharge then hardly depend on the size of the elements. This requires

- elements around the well that are larger than about 9 times the radius of the well (rectangular elements; numgeo stops with a message, if the mesh is too fine),
- a permeability which is isotropic in the plane normal to the well,
- a linear interpolation of the pore water pressure (e.g. `u4p4-stab`, `u8p4`, `u8p8-3D-stab`, `u20p8-sat`).

Elements of 20 to 40 times the radius of the well are a good choice. If the screen ends within an aquifer, elements close to the lower limit are less accurate: for a screen over 20 % of the thickness of a confined aquifer, the drawdown in the well deviated by 4 % with elements of 9 radii and by less than 1.5 % with elements of 22 and 40 radii.

Without `radius` in plane strain and 3D models with a line of nodes, the result depends on the mesh.

The first minutes of pumping are affected by the [stabilisation of the pore water pressure](../material/fpl-stabilisation.md) of the `-stab` elements. It acts on the rate of the pore water pressure and delays the drawdown next to the well; the steady state and the water balance are not affected. In a test with a confined aquifer (transmissivity 0.001 m²/s, storage coefficient 0.001, elements of 3 m around the well), the drawdown in the well was too small by 45 % after 10 s, 10 % after 1 min and 2 % after 17 min. Without stabilisation (`*FPL-stabilisation` with the factor 0) the deviations were 1.4 %, 0.7 % and 0.5 %. If the first minutes are of interest, use smaller elements or switch the stabilisation off, provided that the pore water pressure does not oscillate.

!!! note "Restrictions"

    * Elements with a pore water pressure as the only pore fluid unknown are supported: u-p elements for saturated and partially saturated soils and the pressure elements. u-p-U elements and elements with pore air pressure or concentration are rejected with a message.
    * The pore water pressure of the nodes of a well must not be prescribed by `*Boundary`. A node can belong to one well only.
    * Wells are not available in `*Explicit dynamic` steps and in steps with PFEM remeshing.
    * Head losses in the filter and in a disturbed zone (skin) are not part of the model.
    * A well at nodes of elements which are cut by an [embedded shell](../embedded-regions/interaction-surface-plate.md) acts on one side of the wall only, the side on which the nodes lie.

## Output

For each well the file `<job name>-well-<NAME>.res` is written with one line per converged increment: step, increment, total time, step time, status, water level, discharge (positive: extraction), volume pumped in the step and the flow from the soil to the well at each node of the screen. The status is

- `R`: the prescribed discharge is pumped,
- `L`: the water level is held at the limit level, the discharge is a result,
- `O`: the pump is off, since the water level at rest is already beyond the limit level.

The flows of the wells are external flows. They are not part of the reactions `RPW`.

## Restart

The water levels are part of the [restart files](../restart.md). A well of the restarted analysis continues with the level of the well with the same name.

## Example

Well with a radius of 0.15 m on the vertical line of nodes `screen` in a 3D model with two planes of symmetry through the axis of the well. The well delivers 5 l/s, a quarter of it belongs to the model. The water level must not fall below the elevation -9 m (units kN, m, s):

```numgeo
*Well, name=W1, radius=0.15
screen, 1.25e-3, -9.0, 10.0
```

Row of wells with a spacing of 20 m normal to a plane strain section, 2 l/s per well, discharge increased with the amplitude `start`:

```numgeo
*Well, name=row-A, radius=0.15, spacing=20.0, amplitude=start
screen, 2.0e-3, -9.0, 10.0
```
