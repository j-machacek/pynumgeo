# `*Embedded region, interaction-surface, section=plate`

```text
*Embedded region, interaction-surface, section=plate [, type=constant | type=mohr-coulomb]
                                                     [, sigma=interface | sigma=soil]
                                                     [, host=split | host=continuous]
                                                     [, integration=standard | integration=material]
                                                     [, tension=no | tension=yes]
                                                     [, baselaw=elastic-plastic | baselaw=hyperbolic [, bfac=<>] [, bexp=<>]]
                                                     [, reduction]
<guest elset>, <host elset>, <toe nset | none>, k_t, k_n, k_b, <capacity>, sigma_lim [, E_void, nu_void]
```

The synopsis is wrapped for readability; the keyword and all selected options are written on one input line. The keyword is followed by one or more data lines, each defining one embedded wall (or a group of walls sharing the same parameters).

This keyword embeds [shell elements](../element/elements-shell.md) into a three-dimensional continuum mesh which does not conform to them (*embedded shell with a two-sided interaction surface*). The shell elements keep their own nodes with translational and rotational degrees of freedom. Every integration point of a shell element carries two faces, each of which interacts with the soil on its own side of the wall through a unilateral normal contact and a frictional law. By default the host elements which are cut by the wall are split (duplicated), so that the soil on both sides of the wall moves independently. Typical applications are monopiles and open-ended steel piles under lateral and axial load, sheet pile walls and caissons, in particular when the wall geometry is to be varied without re-meshing the soil. For piles which can be represented by their axis, [`*Embedded region, interaction-surface`](interaction-surface.md) with beam elements is the simpler alternative.

See the [Theory Manual](../../theory/embedded-regions/interaction-surface-plate.md) for the formulation, the [Benchmark Manual](../../benchmark/embedded/index.md#embedded-shells) for verification examples and the [Tutorial](../../tutorial/embedded-shells/monopile-lateral.md) for a complete worked example.

## Keyword options

`section=plate` is required; it selects the embedded shell. All other options are optional. Unknown, duplicated or incompatible options are rejected with an error message.

| Option | Values | Default | Effect |
|---|---|---:|---|
| `section` | `plate` | -- | Embedded shell with two-sided interaction surface (this page). Without this option, or with `section=circular`, the keyword defines the [interaction surface of embedded beams](interaction-surface.md). |
| `type` | `constant`, `Mohr-Coulomb` | `constant` | Tangential capacity of both faces: constant skin traction `t_ult` or Mohr-Coulomb capacity $t_{\mathrm{cap}}=\max(c+p_{\mathrm{cap}}\tan\varphi,\,0)$. |
| `sigma` | `interface`, `soil` | `interface` | Source of the pressure $p_{\mathrm{cap}}$ of the Mohr-Coulomb capacity: the current contact pressure of the face (capacity and consistent tangent follow the pressure within the increment) or the normal stress recovered from the host stresses on the side of the face at the end of the previous increment. Only with `type=Mohr-Coulomb`. |
| `host` | `split`, `continuous` | `split` | `split`: the host elements cut by the wall are duplicated, the displacement fields on both sides of the wall are independent. `continuous`: the host displacement field remains continuous across the wall; for comparison and for host elements which cannot be split. |
| `integration` | `standard`, `material` | `standard` | Integration points of the host elements cut by the wall (`host=split` only, see [Integration of the cut elements](#integration-of-the-cut-elements)). `standard`: positions of the element type, weights scaled with the part of the element on the side of the wall. `material`: all integration points lie in the material of their side; recommended, in particular for quadratic host elements and for [`*Reduction`](../step/reduction.md) steps. |
| `reduction` | -- | off | Strength of the faces in [`*Reduction`](../step/reduction.md) steps: $c$, $\tan\varphi$ and `t_ult` are divided by the factor of safety. Without this option the faces keep their full strength. With `type=constant` a capacity `t_ult` > 0 is required. The toe is not reduced. |
| `tension` | `no`, `yes` | `no` | `no`: a face opens as soon as its contact pressure vanishes and then transfers neither normal nor tangential tractions. `yes`: bilateral normal spring. |
| `baselaw` | `elastic-plastic`, `hyperbolic` | `elastic-plastic` | Axial law of the toe: elastic-perfectly plastic with the stiffness $k_b$ and the capacity $\sigma_{\lim}$, or the hyperbolic mobilisation of the [embedded beams](interaction-surface.md) (see *Toe* below). `hyperbolic` requires $\sigma_{\lim}>0$ if a toe node set is given. |
| `bfac` | $\ge 1$ | 1 | `baselaw=hyperbolic`: asymptote $b_{\mathrm{fac}}\,\sigma_{\lim}$ of the hyperbola, capped at $\sigma_{\lim}$. With $b_{\mathrm{fac}}>1$ the capacity is reached at a finite displacement. |
| `bexp` | $>0$ | 1 | `baselaw=hyperbolic`: shape exponent $m$ of the mobilisation (1: Kondner hyperbola, large values approach the elastic-plastic law). |

## Data lines

```text
** type=constant
<guest elset>, <host elset>, <toe nset | none>, k_t, k_n, k_b, t_ult, sigma_lim [, E_void, nu_void]
** type=Mohr-Coulomb
<guest elset>, <host elset>, <toe nset | none>, k_t, k_n, k_b, c, phi, sigma_lim [, E_void, nu_void]
```

The two parameters `E_void, nu_void` are present **if and only if** `host=split` and `integration=standard` (the defaults). With `integration=material` there are no integration points without material. A wrong number of entries is rejected.

| Data item | Unit | Requirement and meaning |
|---|---:|---|
| `guest elset` | -- | Element set of the wall: [`u3-shell`, `u4-shell`, `u6-shell` or `u8-shell`](../element/elements-shell.md) elements. Guest nodes and host nodes must be **different nodes** (coincident coordinates are permitted). |
| `host elset` | -- | Element set of the three-dimensional continuum region in which the wall is embedded. Parts of the wall outside this region (pile above the ground surface) are not coupled. |
| `toe nset` | -- | Node set with the shell nodes along the free edge which acts as toe (lower edge of a pile or wall; for quadratic shell elements including the mid-side nodes). The resistance of the wall cross-section is generated along the element edges between these nodes. Use `none` to omit it. |
| `k_t` | F/L³ | Tangential stiffness of the faces per unit area, $k_t>0$. |
| `k_n` | F/L³ | Normal stiffness of the faces per unit area, $k_n>0$. |
| `k_b` | F/L³ | Toe stiffness per unit area of the wall cross-section. Required $>0$ if a toe node set is given; ignored (but read) for `none`. |
| `t_ult` | F/L² | `type=constant`: ultimate skin traction of each face. A non-positive value leaves the tangential response elastic. |
| `c` | F/L² | `type=Mohr-Coulomb`: adhesion of the faces, $c\ge0$. |
| `phi` | degree | `type=Mohr-Coulomb`: friction angle of the faces, $0\le\varphi<90^\circ$; `c` and `phi` must not both be zero. |
| `sigma_lim` | F/L² | Compressive capacity of the toe (wall cross-section). A non-positive value leaves the toe elastic. Ignored for `none`. |
| `E_void` | F/L² | `integration=standard`: Young's modulus of the integration points of duplicated elements which carry no material, $E_{\mathrm{void}}>0$. These points are scaled with the factor $10^{-3}$ and only keep the element equations regular. A value of the order of the soil stiffness is appropriate. |
| `nu_void` | -- | `integration=standard`: Poisson's ratio of these integration points, $0\le\nu_{\mathrm{void}}<0.5$. |

The stiffnesses $k_t$, $k_n$ and $k_b$ are penalty-like parameters with the dimension of a subgrade modulus. They should be large enough that the relative displacements of the faces remain small compared with the displacements of the wall (the contact pressure changes by $k_n$ times the normal relative displacement), but not larger than necessary: values of 3 to 10 times $E_{\mathrm{soil}}/h$ with the stiffness of the soil $E_{\mathrm{soil}}$ and the host element size $h$ have worked well in the [benchmarks](../../benchmark/embedded/interaction-surface-plate.md) and in the [tutorial](../../tutorial/embedded-shells/monopile-lateral.md#influence-of-the-interface-stiffness). Larger values hardly change the resultants, but they increase the scatter of the contact pressures of the individual coupling points and deteriorate the convergence of the contact status iteration.

## Behaviour of the faces

At every coupling point (integration point of a shell element) **face 1** looks to the + side of the wall and **face 2** to the $-$ side. The + side is determined automatically: it points away from the centroid of the wall nodes, i.e. to the outside of a pile. For a plane wall, whose centroid lies in the plane of the wall, the normal of the first guest element (right-hand rule of its node numbering) defines the + side. The log file reports the normal of face 1 at the first coupling point; check it before using the option `side=` of the loads.

* **Normal direction:** the wall is *wished in place*. The initial contact pressure $p_{\mathrm{ini}}$ of each face is recovered from the initial stresses of the host on its side, and the contact pressure is $p=p_{\mathrm{ini}}+k_n g_n$ with the normal relative displacement $g_n$ between wall and host. With `tension=no` the face opens when $p$ would become negative.
* **Tangential direction:** elastic-perfectly plastic slider with the stiffness $k_t$ and the capacity $t_{\mathrm{cap}}$ (circular yield surface in the tangent plane). With `type=Mohr-Coulomb`, $p_{\mathrm{cap}}$ is the current contact pressure of the face (`sigma=interface`, default): the capacity changes with the pressure within the increment and the consistent tangent of a sliding face contains the coupling term $k_n\tan\varphi$, so that the response does not depend on the increment size. With `sigma=soil` it is the compressive normal stress recovered from the host elements on the side of the face at the end of the previous increment: the capacity is frozen within the increment and lags the host state by one increment.
* **Toe:** spring $k_b$ over the wall cross-section along the toe edge, acting in the direction of the wall (axial direction of a pile), compression only (`tension=no`) with the capacity $\sigma_{\lim}$. With `baselaw=hyperbolic` the toe pressure follows $t=k_b s/\left(1+(k_b s/(b_{\mathrm{fac}}\sigma_{\lim}))^{m}\right)^{1/m}$ with the axial relative displacement $s$ (compression positive), capped at $\sigma_{\lim}$; unloading and reloading are linear with $k_b$ from the largest displacement reached, as for the base of the [embedded beams](interaction-surface.md).
* **Coupled hosts:** for saturated $u$-$p$ host elements with `host=split` the wall is impermeable. The pore water pressure degrees of freedom are duplicated with the nodes, the faces transfer effective stresses, and the pore water pressure of each side loads the wall and the cut faces of the host. Beyond a free edge the closure points tie the pore water pressures of both sides with the conductance $5k/(\gamma_w h)$ per unit area, so that the water flows around the edge (see the [Theory Manual](../../theory/embedded-regions/interaction-surface-plate.md#5-coupled-host-elements)).

!!! note "Initial state and installation"

    The initial contact pressures are recovered once, in the first assembly of the analysis, from the initial stresses of the host ([`*Initial conditions, type=stress`](../initial-conditions/stress.md)); a `*Geostatic` step does not update them. The initial stresses should therefore be in equilibrium (e.g. `type=stress, geostatic`). The wall elements may be present with their real material from the beginning: they are loaded by the difference of the initial pressures of both sides only, which vanishes for equal stresses on both sides. A pile with self weight, or a wall between different soil levels, can be installed after the geostatic step with [`*Model change, material`](../model-change/material.md) (soft dummy shell material first).

!!! note "Contact pressures of individual coupling points"

    The resultants of the interaction (load-displacement curves, soil reaction per unit length, stress resultants of the shell elements) are accurate on coarse meshes. The contact pressures of individual coupling points scatter more, as is typical for a penalty coupling of two independent meshes: the displacement field of a host element cannot follow a stiff wall at all coupling points it contains. The scatter decreases with mesh refinement and with a smaller interface stiffness; evaluate local pressures as averages over several coupling points. For curved walls (piles) the quadratic shell elements are preferable: the normals of neighbouring flat elements differ, so that a slip of the soil along a faceted wall produces a sawtooth of the contact pressure within every element (amplitude about $k_n\,s\,\sin(\alpha/2)$ for the slip $s$ and the angle $\alpha$ between the normals of neighbouring elements).

## Integration of the cut elements

With `host=split` a host element cut by the wall exists twice, and each copy carries only the material on its side of the wall. The option `integration` selects where this material is evaluated ([theory](../../theory/embedded-regions/interaction-surface-plate.md#33-integration-of-the-parts)):

* `integration=standard` (default) keeps the integration points of the element type. A thin part contains only one layer of them or none. Such a part of a quadratic element can deform almost without resistance.
* `integration=material` moves all integration points into the part. Thin parts are as accurate as thick ones, and `E_void`, `nu_void` are omitted.

!!! warning "Strength reduction with quadratic host elements"

    Use `integration=material`. With `integration=standard` and thin parts (less than 30 % of the element) the factor of safety can be far too low although a plateau is found: in a slope with a wall that cuts the elements 20 : 80 the upper bound was 1.17 instead of 1.66 ([benchmark](../../benchmark/embedded/interaction-surface-plate.md#strength-reduction)). At large displacements the points without material can also carry load, then the value is too high. numgeo writes a warning if a model has a `*Reduction` step and cut elements with `integration=standard`.

* Restart: the option must be the same as in the original model, otherwise numgeo stops with an error message.
* `*Output, print` of the integration points gives the actual positions. Nodal values of the VTK output are extrapolated as if the integration points were at the positions of the element type: in cut elements they are approximate, evaluate the integration points there.
* On curved walls the volume of a part is approximated; the stresses of the cut elements are then less accurate than on plane walls (up to 1.5 % in a test with a strongly curved wall and one element over the curvature).

## Split host: requirements

The split (`host=split`) is available for the host elements `u8-solid-3D`, `u8-solid-3D-red`, `u20-solid`, `u4-solid-3D`, `u8p8-sat-3D`, `u20p8-sat` and `u8p8-sat-3D-stab-red`, and for `u20-solid-red` and `u20p8-sat-red`, there with a warning if `integration=standard` (errors of a few percent in the contact pressures). Other host elements are rejected; `host=continuous` works with every three-dimensional host element with displacements. The flow elements `P4-3D`, `P8-3D`, `P10-3D` and `P20-3D` have no displacements and cannot be hosts.

* Nodes and elements must be numbered consecutively from 1 in the order of their definition; parts and instances, rigid bodies and the conversion of serendipity elements (`bi-quadratic`) are not supported together with the split.
* Twin nodes and copied elements are created automatically and join the node and element sets of their originals: displacement and rotation boundary conditions, body forces, initial conditions and output requests need no changes. The exception are **one-sided conditions**: a node set which carries a boundary condition on a degree of freedom other than `u1`, `u2`, `u3`, `r1`, `r2`, `r3` (a pore water pressure, e.g. the drained ground surface of one side or the water level of one side), a concentrated load (`*Cload`) or a well ([`*Well`](../boundary-conditions/well.md)) is *not* extended by the twin nodes, because a twin node carries the field of the other side of the wall. Such conditions can therefore be prescribed on the nodes of one side up to the wall; the log file lists the sets concerned. A set which contains nodes of cut elements and carries both kinds of conditions is refused with an error message: use separate sets.
* Distributed loads on the faces of cut elements ([`*Dload`](../boundary-conditions/dload.md#faces-of-elements-cut-by-an-embedded-shell) `Pi`, `Di`; [`*Dsload`](../boundary-conditions/dsload.md#faces-of-elements-cut-by-an-embedded-shell) `P`, `X`, `Y`, `Z`, `FLOW-W`, `DRAINAGE-W` and the ground springs) are shared between the two copies of the element in proportion to the part of the face on their side. A load which stops at the wall, such as the water on the ground surface of the flood side, is restricted to the copies of one side with the option `side=1|2` of the load (side of face 1 or face 2 of the wall, see the log line *normal of face 1*). The other load types (`PiW`, `SWP`, `SWPi`, `SWPiW`, `T`, compliant base) are not available on cut elements, a surface with cut elements cannot be used in a contact pair, a host element must not be cut by the guest elements of two different data lines (combine walls which cut the same host elements in one guest element set), and walls must not branch. numgeo stops with an error message in these cases.
* A pore water pressure prescribed on the ground surface must be accompanied by the corresponding total stress: without it the soil next to the wall is in effective tension at the surface, and the analysis of a frictional soil stalls at the apex of the yield surface. A pore water pressure condition on a node set with nodes of cut elements acts on the originals only (one-sided condition, see above); a condition meant for both sides of the wall is expressed through the face loads (`FLOW-W`, `DRAINAGE-W`) instead.
* Host nodes should not lie on the mid-surface of the wall. A node on the surface is assigned to one side (the side opposite to the normal of the wall), and a one-sided condition on it acts on the copy of that side only; a mesh line that coincides with a web or a flange should be shifted by a fraction of the element size.
* The shell elements should not be larger than the host elements they cut. numgeo checks that every element which is cut through by the wall (both parts with more than 10 % of its material) contains coupling points on both sides and warns otherwise: the material of an uncoupled part is felt by the wall through the neighbouring elements only and its response is too soft. A layer boundary of the host mesh at the level of the toe is favourable, but not required.

The log file lists the number of cut and duplicated elements, the twin nodes, the node sets with one-sided conditions which the twin nodes do not join, the coupled points and areas of both faces, the integration points without material, the toe points, the closure points beyond free edges and the twin nodes anchored to the linear extension of the displacement field of their side (see the [Theory Manual](../../theory/embedded-regions/interaction-surface-plate.md#3-split-host)).

## Strength reduction

* The option `reduction` divides the strength of the faces by the factor of safety, like [`*Contact options, reduction`](../contacts/contact-options.md) for contact pairs.
* With `integration=material` the largest displacement `Max |u-u_0|` of the `.sta` file and the search for the plateau leave out the twin nodes: they lie in the material of the other side, and their displacement is not the one of the soil.
* If both faces slide everywhere, nothing holds the wall in its own plane. In `*Reduction` steps the sliding faces therefore keep the stiffness $10^{-6}\,k_t$ in the system matrix. The forces do not contain it.
* With [`bounds`](../step/reduction.md#bounds-of-the-factor-of-safety) the faces keep their own friction law in all three runs; only the soil is changed. `bounds=direct` is not available with embedded shells.

## Output

1. **VTK field output.** Add the variable `embedded` to a [`*Node output`](../output/field.md#node-output) (or `*Element output`) list of a `*Output, field, vtk` request. For every embedded wall the dataset `<job>-embedded-plate-<n>-<step>-<k>.vtu` is written and added to the multiblock file `<job>-all-results-<step>-<k>.vtm` (block *Embedded plate n*, dataset *Interaction surface*; `<k>`: running number of the field output within the step, restarting at 1 in every step). It contains one quadrilateral cell per coupling point and face, shifted by half the wall thickness to its side of the wall, and one cell per toe point, with the point data `Displacement` (displacement of the wall) and the cell data

    | Cell data | Description |
    |---|---|
    | `SurfacePart` | 1: face 1 (+ side), 2: face 2 ($-$ side), 3: toe |
    | `ParentLabel`, `CouplingPoint`, `HostLabel` | label of the shell element (0 for toe points), number of the coupling (or toe) point, label of the host element of the face |
    | `Status` | 0: closed and sticking, 1: sliding, 2: open |
    | `Traction` | traction vector acting on the wall (global components) |
    | `NormalDirection` | normal of the face pointing into its host (toe: direction of the toe resistance) |
    | `t_n`, `p_ini` | contact pressure $p$ (toe: toe pressure) and initial contact pressure |
    | `t_1`, `t_2`, `t_tan`, `t_cap`, `Mobilisation` | tangential tractions in the vertical (axial) and horizontal (circumferential) direction, their magnitude, the capacity and the ratio $t_{\mathrm{tan}}/t_{\mathrm{cap}}$ |
    | `SlipMagnitude`, `Gap_n`, `Gap_tan` | plastic slip, normal and tangential relative displacement between wall and host |
    | `p_w` | pore water pressure of the host on the face (coupled hosts) |
    | `Area` | integration area of the coupling point |

    The shell elements of the wall remain part of the two-dimensional dataset of the model, where their [stress resultants](../element/elements-shell.md#output) are available.

2. **Diagnostic files**, written only if numgeo is started with the command-line option `diagnostics` (e.g. `numgeo inp=model out=job diagnostics`, see [Running numgeo](../../tutorial/running-numgeo.md)). They are meant for verification and development and are not needed for the regular evaluation; without the option nothing is written. With the option, two text files named after the output file are written after every converged increment and replaced at the start of every analysis:
    * `<job>-embedded-plate-interactions.res`: per increment and wall one line per coupling point and face (position, normal of the face, area, `t1`, `t2`, contact pressure `p`, capacity, plastic slips, normal gap, pore water pressure, host element), one line per toe point and the resultant forces of face 1, face 2 and the toe on the wall (and of the pore water pressure for coupled hosts). The file grows with the number of coupling points times the number of increments.
    * `<job>-embedded-plate-resultants.res`: a header line and one line per increment and wall (step, increment, time, number of the wall, the four resultant force vectors, number of open and of sliding faces).

    The log file names the diagnostic files.

3. **Print output** of the wall nodes (`U`, `UR`, `RF`, `RM`) and of the shell elements (`shell-n11`, ..., see [Shell elements](../element/elements-shell.md#output)).

4. **Restart files.** The converged state of the faces (initial contact pressures, plastic slips, opening and sliding status) and of the toe points is written with [`*Restart write`](../restart.md) to `_embedded_plates_step_<n>.dat` (`_embedded_plates_step_<n>_submodel.dat` for a submodel) in the restart directory and read with `*Restart read`; a restart directory without this file is refused with an error message. The restarted analysis reproduces the uninterrupted one within the convergence tolerance (the extrapolated predictor of the first increment after the restart has no history).

## Examples

Monopile with Mohr-Coulomb faces ($\varphi=25^\circ$), toe resistance and split host (see the [tutorial](../../tutorial/embedded-shells/monopile-lateral.md)):

```numgeo
*Embedded region, interaction-surface, section=plate, type=Mohr-Coulomb
pile, soil, pile-toe, 3.0e5, 3.0e5, 3.0e5, 0.0, 25.0, 5000.0, 60000.0, 0.3
```

Wall in a slope for a strength reduction, friction angle of the faces 20° reduced together with the soil:

```numgeo
*Embedded region, interaction-surface, section=plate, type=Mohr-Coulomb, integration=material, reduction
wall, soil, none, 1.0e6, 1.0e6, 0.0, 0.0, 20.0, -1.0
```

Wall with constant skin friction of 50 kPa on both faces, no toe, continuous host:

```numgeo
*Embedded region, interaction-surface, section=plate, type=constant, host=continuous
wall, soil, none, 1.0e5, 1.0e6, 0.0, 50.0, -1.0
```

!!! warning "Limitations"

    - Three-dimensional models only. The coupling is defined in the reference configuration (small relative sliding, no `nlgeom`).
    - The lever arm of half the wall thickness is neglected: both faces act at the mid-surface of the shell.
    - Host elements: see [Split host: requirements](#split-host-requirements).
    - `*Model change, remove/add` and explicit dynamic steps are not available together with embedded shells.
    - No interface dilatancy, no installation effects, no degradation.

---

<div class="grid cards" markdown>

-   :material-update:{ .lg .middle } __Theory manual__

    ---

    [:octicons-arrow-right-24: The theory behind it](../../theory/embedded-regions/interaction-surface-plate.md)

-   :material-school:{ .lg .middle } __Tutorial__

    ---

    [:octicons-arrow-right-24: Laterally loaded monopile step by step](../../tutorial/embedded-shells/monopile-lateral.md)

</div>

---
