# Distributed surface loads

```numgeo 
*Dsload, <option>
<surface name>, <load label>, <Load magnitude>
```

This option defines a distributed surface load acting on the surface with the name `<surface name>` with a defined load magnitude.

Heat flux and film exchange on u-T solids are defined using [`HFi` under `*Dload`](dload.md#heat-flux) and [`FILMi` under `*Dload`](dload.md#film-condition); these heat-load labels are not available for `*Dsload`.

!!! note "Shell elements"

    Surfaces can contain the faces `F1` and `F2` of shell elements. The labels `P`, `X`, `Y` and `Z` are available for them, see [Shell elements](#shell-elements).

!!! note "Beams and trusses"

    Beams carry only two of the surface loads: the [hydrostatic and triangular pressure](#hydrostatic-and-triangular-pressure) `HP` on the faces `F1` and `F2` of `U2-BEAM` and `U3-BEAM` (element-based surface, see [Plane beam faces](../surface.md#plane-beam-faces)) and the [springs](#springs) `spring-ground-x`, `-y`, `-z` and their `-tabular` variants on `U2-BEAM`, `U3-BEAM` and `U2-BEAM-3D`. Trusses carry no surface load. If a surface with beams or trusses carries another load, numgeo stops with an error message when the input file is read. A uniform pressure $p$ on a beam face is `HP` with $p$ at both coordinates, e.g. `wall, HP, Y, -10.0, 0.0, -10.0, 18.0`.

- `<option>`: Specify how the load should be applied. The load can either be applied:

    - using a [moving footprint](#moving-pressure-and-traction) with time-stamped positions and optional rotations

    - instantaneously (without any temporal delay) using `<option> = instant`

    - linearly increasing with step time (0% of the prescribed magnitude are applied at the beginning of the step and 100% at the end of the step time) using `<option> = ramp`

    - using a user defined amplitude defined prior to the step definition using `<option> = Amplitude = <amplitude name>`

    - user-defined load using `<option> = user`. The user has to supply the library `user_load.so` (Linux) or `user_load.dll` (Windows), or a script `user_load.sh` (Linux) or `user_load.bat` (Windows) that builds it, in the working directory (see [user loads](../user/load.md)). The definition of a `<Load magnitude>` is not required in this case. 

    - `side=1` or `side=2` may be added to the option (`*Dsload, instant, side=2`): in a model with an [embedded shell](../embedded-regions/interaction-surface-plate.md) (`host=split`) the load then acts on the host elements cut by the shell only if they belong to that side of the shell (1: side of face 1, the + side; 2: the opposite side, face 2). Elements which are not cut receive the load in any case. See [Faces of elements cut by an embedded shell](#faces-of-elements-cut-by-an-embedded-shell).
        
!!! note "Loads in a sequence of steps"

    The load acts only in the step in which it is defined; `ramp` starts from zero at the beginning of every step. A load which is to remain active has to be defined again in the following steps (usually with `instant`), see [Loads in a sequence of steps](./index.md#loads-in-a-sequence-of-steps).

- `<surface name>`: Surface name to which the load should be applied.

- `<Load label>`: Load label defining the type of load and the direction of action of the external distributed load. Currently available are:

     |**Load type**                         |
     |-----------------------------------|
     |[Uniform pressure](#uniform-pressure) |
     |[Tangential traction](#tangential-traction) |
     |[Traction in global direction](#traction-in-global-direction) |
     |[Water weight](#water-weight) |
     |[Hydrostatic and triangular pressure](#hydrostatic-and-triangular-pressure) |
     |[Springs](#springs) |
     |[Compliant base boundary condition](#compliant-base-boundary-condition) |
     |[Drainage condition (seepage)](#drainage-seepage-condition)|
     |[Inflow/Outflow](#inflowoutflow)|
     |[Shell elements: faces F1 and F2](#shell-elements)|
     |[Faces of elements cut by an embedded shell](#faces-of-elements-cut-by-an-embedded-shell)|

------

## Uniform pressure

Distributed load acting perpendicular to the surface face.

```numgeo 
*Dsload, <option>
<surface name>, P, <Magnitude>
```

Positive values for `Pi` act along the outward face normal (mechanical sign convention, tension is positive).

------

## Moving pressure and traction

Use one named surface and a path in step time to move a uniformly loaded footprint through an arbitrary sequence of positions.
The footprint is the intersection of the selected reference surface with a moving rectangle in 2D or a moving box in 3D.
Only active faces contribute. Motion, turning, dwell, reversal and changes of magnitude can all occur within one step.

### Input

For plane strain and axisymmetry use

```numgeo
*Dsload, moving
<surface>, <P or X or Y>, <signed magnitude>
<size x>, <size y>
<step time>, <x>, <y>, <factor> [, <angle>]
<step time>, <x>, <y>, <factor> [, <angle>]
```

In three dimensions use

```numgeo
*Dsload, moving
<surface>, <P or X or Y or Z>, <signed magnitude>
<size x>, <size y>, <size z>
<step time>, <x>, <y>, <z>, <factor> [, <yaw>, <pitch>, <roll>]
<step time>, <x>, <y>, <z>, <factor> [, <yaw>, <pitch>, <roll>]
```

* Supply **full positive side lengths** along the footprint's local axes in model length units. Choose sufficient thickness to reach the intended face. The box can load multiple faces of the selected surface at once. Thickness does not multiply the pressure.
* Supply at least two rows. Start at zero, increase time strictly, and cover the entire step. Times are local to the step. The centre, factor and angles vary linearly between consecutive rows. The instantaneous magnitude is the signed magnitude multiplied by the factor. Repeat a centre to dwell. Enter a zero factor to unload.
* Omit angles from every row for a fixed global orientation. Otherwise include all angles in every row, in degrees. The 2D angle is positive counterclockwise. In 3D the rotation from local to model axes is $R_z(\mathrm{yaw}) R_y(\mathrm{pitch}) R_x(\mathrm{roll})$. Angles are interpolated as written. For a short positive turn from 350° to 10°, write 350° and 370°.
* The option uses the **reference configuration**, including in a geometrically nonlinear step. Pressure acts along the reference normal. Prescribe the orientation independently of the direction of travel. Use the factor column for the loading history. Use a separate keyword for each additional footprint.
* The footprint moves in a static, transient or dynamic step. The time increment is limited at the next waypoint and by a bound on the travel of the box corners (half the shortest side per increment). Allow enough increments and a sufficiently small minimum increment. Use a finer time resolution where required by the mesh, the response or the motion. Compare with a refined run.
* Repeat the load definition in every step in which it acts. On restarting at a completed step, the next path begins at step time zero. During a retry the load is evaluated at the new trial time.

### Directions and units

The signs follow the corresponding full-face loads. Use pressure units for a solid or shell, with the same model units as the existing surface load.

| Label | Positive direction |
| --- | --- |
| `P` | Outward normal of the solid face. For shells, the positive normal on F1 and the opposite normal on F2. Use a negative pressure for compression. |
| `X`, `Y` in 2D | Positive global axis |
| `X`, `Y`, `Z` on a 3D continuum | **Negative** global axis, following the [Cartesian traction convention](dload.md#traction-in-global-direction) |
| `X`, `Y`, `Z` on a shell | Positive global axis on either face |

In plane strain a strip represents a load per unit out-of-plane depth. In axisymmetry x is radius and y is axial position.
The loaded part of a meridian generates a complete ring or band. The solver includes $2\pi r$. A vehicle passing at a single azimuth requires a 3D model.

### Example of a turn on a horizontal surface

The following example assumes a surface named `Track` in the plane z = 1 m and a step of duration 1 s. The first point is the centre of a 0.18 m by 0.08 m patch. The pressure changes from −12 kPa to −6 kPa and back as the box turns through 90°.

```numgeo
*Dsload, moving
Track, P, -12
0.18, 0.08, 0.20
0,   0.18, 0.18, 1, 1,   0, 0, 0
0.5, 0.40, 0.18, 1, 0.5, 45, 0, 0
1,   0.40, 0.40, 1, 1,  90, 0, 0
```

For a full footprint on an upward-facing, flat receiver the vertical resultant is −0.1728 kN at both endpoints and −0.0864 kN halfway through the step. Only the overlap contributes when the footprint enters or leaves the surface. Pressure is never rescaled to maintain a total force.

### Integration and limits

The solver locates edge intersections on linear and quadratic 2D faces. In 3D it clips in natural coordinates and integrates the original element shape functions and the reference area vector over the loaded part of triangular and quadrilateral faces. This includes the six-node faces of ten-node tetrahedra. Curved boundary crossings are subdivided using bounds on the mapped coordinates. The geometric tolerance uses one millionth of the corresponding box dimension with a floor for coordinate roundoff. This bounds the clipping approximation locally. It is not a bound on the global solution error.

Shell loads enter the element before any internal centre-node condensation. Split embedded host faces are unsupported. Use separate model changes to remove or add material. Moving pressure does not advance a contact surface, change contact clearance or excavate soil.

------

## Tangential traction

Distributed load acting tangential to the surface face.

```numgeo 
*Dsload, <option>
<surface name>, T, <Magnitude>
```

!!! Note 

    This is only valid for 2D simulations, since the tangential direction is only unique in 2D.

------

## Traction in global direction

Distributed load acting in global coordinate direction `<Global direction {X,Y,Z}>` on the surface face.

```numgeo 
*Dsload, <option>
<surface name>, <Global direction {X,Y,Z}>, <Magnitude>
```

------

## Water weight

Distributed load acting perpendicular to the surface face compensating(positive) pore-water pressure by its deadweight (e.g. to simulate the flooding of slopes):

```numgeo 
*Dsload, <option>
<surface name>, SWP
```

The magnitude of the load is calculated such that the (only positive) more water pressure acting on the surface is compensated.

------

## Hydrostatic and triangular pressure

Pressure acting perpendicular to the faces of the surface which varies linearly along a global coordinate between two values of this coordinate and is zero outside of them. It serves for the water pressure on a face (linear with the depth) and for triangular or trapezoidal loads:

```numgeo
*Dsload, <option>
<surface name>, HP, <coordinate>, <p1>, <c1>, <p2>, <c2>
```

$$
p(c) =
\begin{cases}
p_1 + (p_2 - p_1)\,\dfrac{c - c_1}{c_2 - c_1} & \text{for } c \text{ between } c_1 \text{ and } c_2 \\[1ex]
0 & \text{otherwise}
\end{cases}
$$

- `<coordinate>`: global coordinate $c$ along which the pressure varies: `X`, `Y` or `Z` (`Z` in 3D models only). It has to be given; numgeo does not assume a direction.
- `<p1>`, `<p2>`: pressure at the coordinates `<c1>` and `<c2>`. The sign is that of the [uniform pressure](#uniform-pressure): positive values act along the outward face normal, a pressure which presses on the face is negative.
- `<c1>`, `<c2>`: two different values of the coordinate. They limit the load: a point outside of the interval between them carries no load, a point on one of them belongs to the interval.

**Water pressure.** The coordinate is the vertical one (`Y` in 2D and axisymmetric models, `Z` in 3D models), with $p_1 = 0$ at the water level $c_1 = h_w$ and $p_2 = -\gamma_w\,(h_w - c_2)$ at the lowest loaded level $c_2$. Water level at 18 m, bottom of the pit at 0 m, $\gamma_w = 10$ kN/m³:

```numgeo
*Dsload, ramp
wall_pit_side, HP, Y, 0.0, 18.0, -180.0, 0.0
```

Faces above 18 m and below 0 m carry no load, also if they belong to the surface.

**Triangular and trapezoidal loads.** With a horizontal coordinate the load is triangular on a horizontal face, e.g. a surcharge which increases from zero at $x = 2$ m to 40 kPa at $x = 6$ m:

```numgeo
*Dsload, ramp
ground, HP, X, 0.0, 2.0, -40.0, 6.0
```

Several definitions on the same faces add up. A trapezoid consists of a rising part, a constant part (`<p1>` = `<p2>`) and a falling part:

```numgeo
*Dsload, ramp
ground, HP, X, 0.0, 2.0, -40.0, 6.0
*Dsload, ramp
ground, HP, X, -40.0, 6.0, -40.0, 10.0
*Dsload, ramp
ground, HP, X, -40.0, 10.0, 0.0, 14.0
```

* `instant`, `ramp` and `amplitude=<amplitude name>` scale the pressure. The options `user` and `side` are not available.
* For [plane beam faces](../surface.md#plane-beam-faces) use `HP` on the exposed segments of `U2-BEAM` or `U3-BEAM`. A negative pressure acts into the selected face. The load acts through the axis. Two Gauss points on a linear segment and three on a quadratic segment integrate the pressure and its first moment. Split the beam at water levels and excavation levels. Avoid double loading an active wet interface. Use an element-based surface: a node set does not define the loaded side, and numgeo stops if `HP` acts on a node-based surface which covers a beam.

* The load is available for the faces of 2D, axisymmetric and 3D continuum elements. It is not available for shell elements and for faces of elements cut by an [embedded shell](../embedded-regions/interaction-surface-plate.md) (`host=split`); numgeo stops with an error message.
* The pressure is evaluated at the integration points of the face from their coordinate, with the integration rule of the uniform pressure. **The coordinates `<c1>` and `<c2>` should coincide with element boundaries.** The resultant force is then exact for plane faces, and so is its line of action for elements with full integration. A face which is crossed by one of the two coordinates is loaded at its integration points inside the interval only: with three elements over the loaded height the resultant deviated by 0.3 to 3.6 % in the verification, the more the larger the pressure at the crossed coordinate.
* Faces with a single integration point (linear triangles and tetrahedra, linear quadrilaterals with reduced integration) carry the pressure of their centre as a uniform pressure: the resultant is exact in plane strain and 3D, its line of action and, in axisymmetric models, the resultant itself deviate by a term which decreases with the square of the element size (4 to 6 % with two to three elements over the loaded length).
* In a step with `nlgeom` the pressure follows the coordinates of the face at the beginning of the increment.
* The load does not depend on the pore water pressure of the model. For the free surface of two-phase elements whose pore water pressure is prescribed, the [water weight](#water-weight) (`SWP`) is the alternative.

The same load on the faces `i` of an element set is defined with [`*Dload`](dload.md#hydrostatic-and-triangular-pressure) (label `HPi`).

------

## Springs

Distributed surface load which corresponds to a support of the surface `<surface name>` (or, for beam elements, the edge set running along the beam) by a plurality of spring elements acting between the model and a fixed, immovable ground ("Winkler-type" elastic foundation).

Four families of ground springs are available, chosen via `<spring type>`:

| `<spring type>` | Direction of action | Compatible elements |
|---|---|---|
| [`spring-ground-n`](#normal-and-tangential-springs) | normal to the element edge | 2D solid elements only (triangular/rectangular, incl. axisymmetric) |
| [`spring-ground-t`](#normal-and-tangential-springs) | tangential to the element edge | 2D solid elements only (triangular/rectangular, incl. axisymmetric) |
| [`spring-ground-(x,y,z)`](#global-direction-springs) | fixed global coordinate direction | beam elements and 3D solid elements only (tetrahedral/hexahedral) |
| [`spring-ground-(x,y,z)-tabular`](#nonlinear-tabular-springs) | fixed global coordinate direction, nonlinear $F$-$u$ law | beam elements and 3D solid elements only (tetrahedral/hexahedral) |

!!! warning "No N/T equivalent for beams/3D, no X/Y/Z equivalent for 2D solids"

    There is no `spring-ground-n`/`-T` for beam or 3D solid elements, and no `spring-ground-x`/`-Y`/`-Z` for 2D solid elements. Assigning a spring to a surface of an incompatible element type aborts with an error at assembly. More springs will be available in the future.

All four families additionally support the [relative displacement (installation) formulation](#relative-displacement-installation-formulation) described below, and — like every `Dsload` — the `<option>` mechanism described at the top of this page (`instant`, `ramp`, `Amplitude=...`, `user`; the last requires the library `user_load.so` or `user_load.dll`, see [user loads](../user/load.md)), except where noted for tabular springs.

------

### Linear springs

```numgeo 
*Dsload, <option>
<surface name>, spring-ground-n, <k> [, <formulation>]
<surface name>, spring-ground-t, <k> [, <formulation>]
<surface name>, spring-ground-x, <k> [, <formulation>]
<surface name>, spring-ground-y, <k> [, <formulation>]
<surface name>, spring-ground-z, <k> [, <formulation>]
```

The nodal spring force is obtained by numerical integration of $f = k(\boldsymbol{u}-\boldsymbol{u}_{ref})$ over the element edge/face/beam-length, projected onto the spring's direction of action (see below). `<k>` is the constant spring stiffness; `<formulation>` is the optional 'relative'/`total` keyword described [below](#relative-displacement-installation-formulation) (default `total`, omit for the previous, backwards-compatible behaviour).

!!! danger "Units of `<k>` depend on the element type"

    `<k>` is **not** a discrete spring stiffness — it is a stiffness *density* that gets integrated over the element, so its unit depends on what is being integrated over:

    | Springs on... | integrated over | unit of `<k>` |
    |---|---|---|
    | 2D solid edges (`N`, `T`) | an edge length (unit out-of-plane thickness) | force/length³, e.g. kN/m³ |
    | 3D solid faces (`X`, `Y`, `Z`) | a face area | force/length³, e.g. kN/m³ |
    | beam elements (`X`, `Y`, `Z`) | the beam length | force/length², e.g. kN/m² |

    The 2D and 3D cases match the classical subgrade-reaction modulus $k_s$; beam springs are one length dimension "shorter" since they are only integrated along a line, not over an area. Getting this wrong by a factor of the tributary length/area is the most common spring-modelling error - verify a single-element patch test against $f = k\cdot A \cdot u$ (solid faces) or $f=k\cdot L \cdot u$ (beams) before trusting the value in a full model. See the [Benchmark section](../../benchmark/springs/spring-ground-n.md) for worked examples.

------

### Normal and tangential springs

`spring-ground-n` acts perpendicular (in normal direction) to the surface; `spring-ground-t` acts tangential to the surface. Both are only available on 2D solid element edges (triangular/rectangular, including axisymmetric elements, where the usual $2\pi r$ integration factor is applied automatically).

!!! info "Where do springs attach"

    Springs that are defined as distributed surface loads (`DSloads`) attach at the integration points of the element edges/faces forming the surface to which they are assigned to. The resulting nodal forces are obtained by means of numerical integration. 

    <p align="center" markdown>
        <img src="./assets/dsload-spring.webp" width=100%/><br>
        <em> Figure 1: Examples of springs assigned to surfaces using the `DSload` keyword. </em>
    </p>

!!! note "Reference configuration only"

    The direction of action of `N`/`T` springs is evaluated once from the reference (undeformed) configuration and does not rotate with the deformation, even in an `NLGEOM` step — there is currently no follower-direction (large-rotation) formulation for 2D ground springs.

------

### Global direction springs

`spring-ground-x`, `spring-ground-y` and `spring-ground-z` act along the corresponding **fixed global coordinate axis**, regardless of the orientation of the beam or 3D element face the spring is assigned to — e.g. an inclined raker beam supported by `spring-ground-y` is always resisted vertically, not perpendicular to its own axis. Only available on beam elements and 3D (tetrahedral/hexahedral) solid element faces.

!!! note "Follower area (NLGEOM), 3D solid faces only"

    For springs on 3D solid faces, an `NLGEOM` step activates a geometric (follower-area) stiffness contribution accounting for the change of the tributary face area with deformation — the direction of action itself remains fixed in space, since it is a global-direction spring by definition; only the *area* it is integrated over follows the deformation. Beam elements do not currently support a follower-length update under `NLGEOM` (the beam's reference-configuration length is used regardless of the `NLGEOM` step setting).

------

### Nonlinear (tabular) springs

Appending `-tabular` to a global-direction spring label replaces the constant stiffness `<k>` by a nonlinear force-displacement law read from a plain-text data file:

```numgeo 
*Dsload, <option>
<surface name>, spring-ground-x-tabular, <filename> [, <formulation>]
<surface name>, spring-ground-y-tabular, <filename> [, <formulation>]
<surface name>, spring-ground-z-tabular, <filename> [, <formulation>]
```

`<filename>` points to a two-column text file of $(u,F)$ pairs, sorted by ascending $u$, defining a piecewise-linear force-displacement curve — see [Figure 2](#fig-tabular) below.

At every Newton iteration, the current (relative) displacement is looked up in the table; both the interpolated force and the local secant slope of the active table segment are used directly as the spring force and its consistent tangent stiffness, respectively. No additional linearisation step is required, and full quadratic Newton convergence is retained even through table segments of very different local stiffness (e.g. a near-flat, fully mobilised plateau).

<p align="center" markdown id="fig-tabular">
    <img src="./assets/dsload-spring-beam.webp" width=100%/><br>
    <em> Figure 2: Tabular (nonlinear) spring assigned to a beam by means of a `SPRING-GROUND-*-tabular` load, reading a force-displacement curve from a text file. Note: the label shown in this figure, <code>spring-n-Fu</code>, reflects an earlier, pre-release naming convention; the current keyword for the case depicted (a beam supported by a nonlinear tabular spring) is <code>spring-ground-y-tabular</code> (or <code>-X</code>/<code>-Z</code>, depending on the direction of action), as described in this section. </em>
</p>

!!! danger "Units of the table's force column depend on the element type - same rule as `<k>` above"

    The force column of the table is not a discrete force; like `<k>` for linear springs, it is a force *density* that is integrated over the element:

    - beam elements: force **per unit beam length**, e.g. kN/m
    - 3D solid faces: force **per unit face area** (a traction), e.g. kN/m²

    The example table in Figure 2 (`F` in kN) is illustrative; for a beam it should be read as kN/m.

!!! warning "`<option>` (RAMP/INSTANT/AMPLITUDE) has no effect on tabular springs"

    Unlike constant-stiffness springs, the tabular force-displacement law is evaluated directly against the (relative) displacement at every iteration — the loading path is governed entirely by the structure's own displacement history, exactly like a real nonlinear spring, not by an externally imposed amplitude. `<option>` remains mandatory input syntactically but has no bearing on the result for tabular springs.

!!! note "N/T springs have no tabular variant"

    There is currently no `spring-ground-n-tabular`/`spring-ground-t-tabular` — nonlinear springs are only available for the global-direction family, i.e. on beam elements or 3D solid faces.

------

### Relative displacement (installation) formulation

By default, ground springs act on the **total** displacement of the model, $f = k\,\boldsymbol{u}$: the spring is force-free only when $\boldsymbol{u}=\boldsymbol{0}$, i.e. at the very start of the analysis. This is inconvenient for springs that represent a support **installed at some point during the analysis** — a strut installed only after an excavation step has already deflected a wall, for instance — since such a spring would otherwise immediately register a large, unphysical force corresponding to the deflection that had already occurred *before* it was installed.

An optional `<formulation>` keyword, appended as the last entry on the data line, selects between the two available formulations:

```numgeo 
*Dsload, <option>
<surface name>, <spring type>, <k or filename>, relative
<surface name>, <spring type>, <k or filename>, total
```

- `total` (default — omitting `<formulation>` entirely is equivalent and remains backwards compatible): $f = k\,(\boldsymbol{u}-\boldsymbol{u}_{ref})$ with $\boldsymbol{u}_{ref}\equiv\boldsymbol{0}$ for the whole analysis.

- 'relative': the spring is installed **strain-free**. Upon the first assembly of the step in which the load is (re-)declared, numgeo captures the converged displacement field at that instant — i.e. the state at the end of the *previous* step — as the reference field $\boldsymbol{u}_{ref}$; from then on the spring acts on $\boldsymbol{u}-\boldsymbol{u}_{ref}$. Redeclaring the *same* spring (same surface and load label) in the following step **inherits** $\boldsymbol{u}_{ref}$ rather than capturing it anew, so the spring keeps its original installation state across step boundaries instead of being reset force-free at the start of every step it is redeclared in.

!!! example "Strut installed after excavation"

    ```numgeo 
    ** step 2: excavate; strut not yet present
    ** (no *Dsload entry for the strut surface in this step)
    *Step
    ...
    ** step 3: install the strut, force-free at the (already deflected) wall position
    *Dsload
    strut_surface, spring-ground-n, 1.5e5, relative
    ```

!!! warning "Remeshing"

    'relative' springs store a snapshot of the global displacement field at activation. This is currently incompatible with a change of mesh topology (e.g. PFEM remeshing) occurring between the step in which the reference state was captured and any later step in which it is used; numgeo aborts with a descriptive error if the size of the stored reference field no longer matches the current global solution vector, rather than silently producing incorrect results.

See the [Benchmark section](../../benchmark/springs/spring-ground-n.md) for a worked example demonstrating strain-free activation.

<div class="grid cards" markdown>
-   :material-lightbulb-on-outline:{ .lg .middle } __Theory Manual__

    ---

    [:octicons-arrow-right-24: The theory behind the implementation](../../theory/external-loads/ground-springs.md)
</div>

------

## Compliant base boundary condition

The compliant base boundary condition is used to impose a seismic signal at the bottom of the FE model and at the same time damping downwards propagating waves by applying equivalent viscous forces. The distributed force acts in global direction `Dir` to the element faces of surface `<surface name>` to which the force is applied.

```numgeo 
*Dsload, <option>
<surface name>, <compliant type>, <Dir>, <magnitude>
```

The `<Magnitude>` is defined as $\rho \cdot c_{p,s}$ of the underlying material, where $\rho$ is the density and $c_{p,s}$ is the wave speed ($c_s$ for shear waves and $c_p$ for compression waves) The subsequent line then reads:

Two types of springs are implemented, which can be chosen by setting
`<compliant type>` to:

- `compliant`: This corresponds to the "implicit" implementation, where the current velocity $v$ is used to calculate the viscous stress

- `compliant0`: This corresponds to the "explicit" implementation, where the velocity $v_0$ from the previous (converged) time step is used to calculate the viscous stress.

<div class="grid cards" markdown>
-   :material-lightbulb-on-outline:{ .lg .middle } __Theory Manual__

    ---

    [:octicons-arrow-right-24: The theory behind the implementation](../../theory/external-loads/compliant-base-bc.md)
</div>

------

## Drainage (seepage) condition

A special boundary condition is needed if the phreatic surface reaches an open, freely draining surface. In such a case the pore fluid can drain freely down the face of the dam, so at all points on this surface below its intersection with the phreatic surface. Above this point negative pore water pressures occur, with their particular value depending on the solution. This drainage-only flow condition consists of prescribing the flow velocity on the freely draining surface in a way that approximately satisfies the requirement of on the completely saturated portion of this surface.

```numgeo 
*Dsload, <option>
<surface name>, drainage-w, <magnitude>
```

At nodes with a positive pore water pressure $p^w$, the outflow per area is

$$
q^w = \frac{\texttt{<magnitude>}}{c}\,(p^w)^2 ,
$$

at nodes with a negative pore water pressure it is zero. Choose the `<magnitude>` as $s_k \dfrac{k^{sat}}{\gamma_w}$ with the scaling factor $s_k$ in the range of $10^3$ to $10^4$ 1/kPa, the saturated hydraulic conductivity $k^{sat}$ and the unit weight of water $\gamma_w$. The larger the factor, the smaller the pore water pressure that remains at the draining surface. numgeo divides the `<magnitude>` by the characteristic element size $c$ of the underlying finite element, which is determined automatically from the area (2D) or the volume (3D) of the element.

<div class="grid cards" markdown>
-   :material-lightbulb-on-outline:{ .lg .middle } __Theory Manual__

    ---

    [:octicons-arrow-right-24: The theory behind the implementation](../../theory/external-loads/drainage-condition.md)

-   :material-school:{ .lg .middle } __Tutorials__

    ---

    [:octicons-arrow-right-24: Muskat problem: seepage face of a dam](../../tutorial/flow/muskat-problem.md)

</div>

------

## Inflow/Outflow

This boundary condition allows to define a flow for infiltration boundary problems. The flow velocity $v$ in m/s on the specific surface is directly defined in `<value>`. Negative values correspond to an inflow over the model boundary `<surface name>` into the domain. Positive values prescribe an outflow (exfiltration/evaporation).

```numgeo 
*Dsload, <option>
<surface name>, flow-w, <value>
```

Note that the flow specified via the velocity takes places continuously on the defined surface area, independent of i.e. the pore water pressure. It might, however, vary over time, e.g. by coupling it with an [Amplitude](../amplitude.md) using the `<option>` keyword.

A concentrated volume source [`*Cload, pw`](./cload.md) uses the opposite sign (positive values flow into the model). The water flux conditions `flow-w` and `drainage-w` are not available for u-p-U elements (`u8p4u8-sat`, ...): their pore water flux across the boundary is the relative fluid displacement `w`, which has to be prescribed instead; numgeo terminates with an error message.

<div class="grid cards" markdown>
-   :material-lightbulb-on-outline:{ .lg .middle } __Theory Manual__

    ---

    [:octicons-arrow-right-24: The theory behind the implementation](../../theory/external-loads/flow-condition.md)

-   :material-school:{ .lg .middle } __Tutorials__

    ---

    [:octicons-arrow-right-24: 3D groundwater flow with wells: rain on the surface](../../tutorial/flow/groundwater-3d.md)

</div>

------

## Shell elements

An element-based [surface](../surface.md) can contain faces of [shell elements](../element/elements-shell.md). A shell element has two faces:

| Face | Side of the shell | Outward normal of the face |
|---|---|---|
| `F1` (or `S1`) | top side, into which the normal $\boldsymbol n$ of the element points | $+\boldsymbol n$ |
| `F2` (or `S2`) | bottom side | $-\boldsymbol n$ |

The normal $\boldsymbol n$ follows from the node numbering by the right-hand rule (see [shell elements](../element/elements-shell.md#orientation-and-output-axes)). The following load labels are available for the faces of shell elements; the load acts per unit area of the mid-surface:

| Load label | Load |
|---|---|
| `P` | [uniform pressure](#uniform-pressure) normal to the face; positive values act along the outward normal of the face |
| `X`, `Y`, `Z` | [traction in a global direction](#traction-in-global-direction), independent of the face |

* As for continuum elements, a load which *presses on* a face is a negative pressure. `P` on the face `F1` acts like the label `p` of [`*Dload`](./dload.md#shell-elements), `P` on the face `F2` in the opposite direction. A load of 10 kPa from above on a horizontal slab whose normal points upwards is `P, -10.0` on the face `F1` or, equivalently, `P, 10.0` on the face `F2`.
* A traction does not depend on the face: `F1` and `F2` give the same load. A surface which contains both faces of an element loads it twice (a pressure `P` on both faces cancels).
* The pressure follows the curved surface of the quadratic elements `u6-shell` and `u8-shell`. The loads are integrated with the shape functions of the element like the loads of `*Dload` and refer to the undeformed geometry.
* A surface may contain faces of shell elements and faces of continuum elements.
* The other load labels (`T`, `SWP`, springs, compliant base, drainage, inflow/outflow) and the option `user` are not available for shell elements. Node-based surfaces must not cover shell elements, since the loaded side of a shell cannot be derived from its nodes. numgeo stops with an error message in these cases.

Example: a slab whose normal points upwards, loaded by 10 kPa from above, and the wall of a tank whose normals point outwards, loaded by an internal pressure of 50 kPa:

```numgeo
*Surface, type=element, name=slab-top
slab, F1
*Surface, type=element, name=tank-inside
wall, F2
...
*Dsload, ramp
slab-top, P, -10.0
tank-inside, P, -50.0
```

The loads are verified in the benchmark [Shell elements: loads](../../benchmark/shell/shell-loads.md#surface-loads-on-the-faces-f1-and-f2).

------

## Faces of elements cut by an embedded shell

A surface may contain faces of host elements cut by an [embedded shell](../embedded-regions/interaction-surface-plate.md) with `host=split`. The cut elements are duplicated, one copy for each side of the shell; a surface defined by element sets receives both copies through the element sets of the original, a surface defined by nodes receives them with the face of the original. A load on such a face is shared between the two copies in proportion to the part of the face which lies on their side (face fractions, see [`*Dload`](./dload.md#faces-of-elements-cut-by-an-embedded-shell)). This holds for the labels `P`, `X`, `Y`, `Z`, `FLOW-W`, `DRAINAGE-W` and the ground springs; `T`, `SWP` and the compliant base conditions are not available on cut elements, and a surface with cut elements cannot be used in a [contact pair](../contacts/contact-pair.md). numgeo stops with an error message in these cases. A load which stops at the shell is restricted to the copies of one side with the option `side=`.

## Moving line load

A segment in 3D carries a signed force per unit reference length in a fixed global X, Y or Z direction. Use an element-based receiver with planar, straight-sided convex faces. A segment may cross conforming solid or shell face boundaries. Its entire length must stay on the selected active receiver at each loaded trial position. Point and line forces use the global force sign convention. A negative Z value points down in a model with Z up.

~~~numgeo
*Dsload, moving, line
Road, Z, -7.5
1.6, 0.15
0,   1, 5, 5, 1,  0, 0, 0
0.5, 5, 8, 5, 1, 45, 0, 0
1,   9, 5, 5, 1, 90, 0, 0
~~~

The second row gives full length and maximum travel per increment. Both must be positive. Waypoints give step time, X, Y, Z of the centre, factor, yaw, pitch and roll. Omit all three angles on every row to align with X. Otherwise use degrees and keep roll at zero. The segment direction is (cos yaw cos pitch, sin yaw cos pitch, −sin pitch). This rotation affects the segment geometry only. Time, centre, factor and angles follow the same interpolation as a moving patch. For a continuous turn through 360 degrees, enter the unwrapped angles. Start at time zero and cover the entire step.

The example gives a total of −12 force units throughout. For a horizontal segment use pitch zero. Refine the time limit to resolve changes of position and rotation. The solver clips the segment against the receiver, integrates shape functions over physical length, checks force conservation and counts a conforming shared edge once. Gaps, ambiguous overlapping receivers and partial coverage of a nonzero line are errors. There is no automatic projection to another body or tracking of a deformed surface. A zero factor allows unloaded travel. Use a moving pressure or traction on the edge in 2D.

See also [Moving point force](cload.md#moving-point-force).
