# Distributed loads

```numgeo 
*Dload, <option>
<element set name>, <Load label>, [additional parameter]
```

This option defines a distributed load acting on the faces or in the volume of the element set `<element set name>` with a defined load magnitude. Except of `[additional parameter]` all sub-keywords are mandatory.

- `<option>`: Specify how the load should be applied. The load can either be applied:

    - instantaneously (without any temporal delay) using `<option> = instant`

    - linearly increasing with step time (0 % of the prescribed magnitude are applied at the beginning of the step and 100 % at the end of the step time) using `<option> = ramp`

    - using a user defined amplitude defined prior to the step definition using `<option> = Amplitude = <amplitude name>`

    - user-defined `<option> = user`. The user has to supply the library `user_load.so` (Linux) or `user_load.dll` (Windows), or a script `user_load.sh` (Linux) or `user_load.bat` (Windows) that builds it, in the working directory (see [user loads](../user/load.md))

    - `side=1` or `side=2` may be added to the option (`*Dload, instant, side=2`): in a model with an [embedded shell](../embedded-regions/interaction-surface-plate.md) (`host=split`) the load then acts on the host elements cut by the shell only if they belong to that side of the shell (1: side of face 1, the + side; 2: the opposite side, face 2). Elements which are not cut receive the load in any case. See [Faces of elements cut by an embedded shell](#faces-of-elements-cut-by-an-embedded-shell).

!!! note "Loads in a sequence of steps"

    The load acts only in the step in which it is defined; `ramp` starts from zero at the beginning of every step. A load which is to remain active has to be defined again in the following steps (usually with `instant`), see [Loads in a sequence of steps](./index.md#loads-in-a-sequence-of-steps).

- `<element set name>`: Element set to which the load should be applied

Each `*Dload` keyword is followed by exactly one data line. Use separate `*Dload` definitions for different element sets, faces or load types; their contributions add up.

- `<Load label>`: Load label defining the type and, where applicable, direction of the distributed load. Currently available are:

     |**Load type**                         |
     |-----------------------------------|
     |[Uniform pressure](#uniform-pressure) |
     |[Traction in global direction](#traction-in-global-direction) |
     |[Volume heat source (`HV`)](#volume-heat-source) |
     |[Heat flux (`HFi`)](#heat-flux) |
     |[Film condition (`FILMi`)](#film-condition) |
     |[Volumetric contraction and expansion (`CONTRACTION, VOLUMETRIC`)](#volumetric-contraction-and-expansion) |
     |[Water weight](#water-weight) |
     |[Hydrostatic and triangular pressure](#hydrostatic-and-triangular-pressure) |
     |[Compliant base boundary condition](#compliant-base-boundary-condition) |
     |[Beam and truss shortening or expansion](#axial-shortening-and-expansion) |
     |[Volumetric contraction and expansion (`CONTRACTION, VOLUMETRIC`)](#volumetric-contraction-and-expansion) |
     |[Shell elements, mid-surface loads and contraction](#shell-elements) |
     |[Faces of elements cut by an embedded shell](#faces-of-elements-cut-by-an-embedded-shell) |

------

## Uniform pressure

Distributed loads acting perpendicular to the element face `i` (where i is the face label):

```numgeo 
*Dload, <option>
<element set name>, Pi, <Magnitude>
```

Positive values for `Pi` act along the outward face normal (mechanical sign convention, tension is positive).

------

## Traction in global direction

Distributed loads acting in global direction `Dir`={X,Y,Z} on element face `i` (where i is the face label):

```numgeo 
*Dload, <option>
<element set name>, Di, Dir, <Magnitude>
```

For continuum elements, including u-T solids, a positive magnitude acts in the positive specified direction in 2D and in the negative specified direction in 3D. This is the existing Cartesian traction convention.

------

## Volume heat source

A volume heat source acts throughout each [u-T solid element](../element/elements-ut.md) in the specified element set:

```numgeo
*Dload, <option>
<element set name>, HV, <source density>
```

- `<source density>`: heat supplied per unit volume and time (W/m³ in SI units). Positive values add heat and negative values remove heat.

For example, a uniform source of $10^5$ W/m³ is defined by:

```numgeo
*Dload, instant
heated_elements, HV, 100000
```

The source is integrated over the element volume (in axisymmetric models over the full circumference) with the temperature shape functions. The options `instant`, `ramp` and `amplitude=<amplitude name>` scale the source density. The options `user` and `side` are not available for heat loads.

------

## Heat flux

A prescribed heat flux acts on face `i` of each u-T element in the specified element set:

```numgeo
*Dload, <option>
<element set name>, HFi, <heat flux>
```

- `i`: face number, following the continuum-element face numbering. Triangles have three faces, quadrilaterals and tetrahedra four, and bricks six.
- `<heat flux>`: heat supplied per unit area and time (W/m² in SI units). Positive values act **into** the solid; negative values remove heat.

For example, a heat flux of 500 W/m² into face 2 is defined by:

```numgeo
*Dload, instant
heated_elements, HF2, 500
```

The options `instant`, `ramp` and `amplitude=<amplitude name>` scale the flux. The options `user` and `side` are not available. A face without a prescribed temperature, flux or film condition is insulated. In plane strain, the integrated heat rate is per unit out-of-plane thickness; in axisymmetric models it refers to the full circumference $2\pi r$.

The face geometry follows the displacement interpolation, while the heat load is distributed with the temperature interpolation. In particular, a flux on a mixed element must not be replaced by equal concentrated heat loads at all displacement nodes.

------

## Film condition

A film condition describes heat exchange between a solid face and an environment at temperature $T_\infty$ (a Robin boundary condition):

```numgeo
*Dload, <option>
<element set name>, FILMi, <film coefficient>, <ambient temperature>
```

- `i`: face number, as for [heat flux](#heat-flux).
- `<film coefficient>`: heat-transfer coefficient $h$ (W/(m² K) in SI units), finite and nonnegative.
- `<ambient temperature>`: absolute ambient temperature $T_\infty$ (K in SI units), finite and strictly positive.

The inward heat flux is

$$q_{\mathrm{in}}=h(T_\infty-T).$$

For example, a film coefficient of 15 W/(m² K) and an ambient temperature of 293.15 K are defined by:

```numgeo
*Dload, instant
exposed_elements, FILM2, 15, 293.15
```

The options `instant`, `ramp` and `amplitude=<amplitude name>` scale $h$; the ambient temperature remains constant. The scaled coefficient must remain nonnegative; numgeo stops with an error otherwise. The options `user` and `side` are not available. The film contribution and its temperature derivative are included in the coupled equations. Requirements for a temperature reference in steady conduction are described under [`*Static`](../step/static.md).

The heat-load labels `HV`, `HFi` and `FILMi` belong to `*Dload`; they are not labels of [`*Dsload`](dsload.md). The benchmark [Heat sources, flux and film exchange](../../benchmark/thermal/thermal-loads.md) gives examples and heat-balance checks.

------

## Volumetric contraction and expansion

A volumetric strain which is free of stress, e.g. the shrinkage or the expansion of cement grout during hydration, is prescribed for single-phase displacement elements by:

```numgeo
*Dload, <option>
<element set name>, CONTRACTION, VOLUMETRIC, <volumetric strain>
```

- `<volumetric strain>`: total volumetric strain as a fraction with a magnitude below 1. Positive values are a loss of volume, negative values an expansion; one third acts in each direction, in plane strain also out of plane and in axisymmetric elements also in the circumferential direction.

!!! note "Supported elements"

    The load is available for the [single-phase elements](../element/elements-u.md) whose only degrees of freedom are the displacements: the solid elements in 2D, axisymmetric and 3D (e.g. `u4-solid`, `u8-solid-ax`, `u20-solid`) and the porous elements in 2D and axisymmetric (e.g. `u4`, `u8-ax`).

    Continuum elements with further degrees of freedom are **not** supported:

    - [u-T elements](../element/elements-ut.md) (temperature)
    - two-phase [u-p](../element/elements-up-sat.md), [u-U](../element/elements-uU-sat.md) and [u-p-U](../element/elements-upU-sat.md) elements
    - three-phase [u-p](../element/elements-up.md) and [u-p-p](../element/elements-upp.md) elements
    - mixed u-J and u-pmean solid elements

    If the element set contains an element which is not supported, the analysis stops with an error message. For beams and trusses use `CONTRACTION, AXIAL`, for shells `CONTRACTION` with the direction `X`, `Y` or `Z`.

An element which can deform freely takes this strain without stress. If the deformation is restrained, stresses develop: the constitutive model receives the strain of the element plus the contraction. The printed strains and the void ratio are those of the element.

The load prescribes the strain which is free of stress, not the volume of the body. The body keeps its stiffness and strength and deforms under further loads as without the expansion; the expansion only shifts the strain at which the stress is zero. For a linear elastic body which is fixed laterally and free axially, a volume expansion $\varepsilon_v$ gives the lateral compressive stress $E\varepsilon_v/(3(1-\nu))$. This stress decreases if the surrounding soil yields, or if the body creeps or cracks.

For example, the grout body expands by 0.3 % of its volume during the step:

```numgeo
*Dload, ramp
Grout, CONTRACTION, VOLUMETRIC, -0.003
```

The value is the total strain at the current time, not an increment, and the general rule for [loads in a sequence of steps](./index.md#loads-in-a-sequence-of-steps) applies. In the following steps repeat the load with `instant` to keep the strain:

```numgeo
*Dload, instant
Grout, CONTRACTION, VOLUMETRIC, -0.003
```

!!! warning "Steps without the load"

    If the load is not repeated, the volumetric strain returns to zero in the first increment of the step. The expansion is then removed and the stresses change accordingly.

- The options `instant`, `ramp` and `amplitude=<amplitude name>` are available. Several loads on the same element add up.
- The load is available in static and transient steps and with every constitutive model except Neo-Hooke.
- With `nlgeom` the value is the logarithmic volumetric strain.
- If an element is removed and activated again, the strain at the time of its removal is the reference for the next increment, as for its stress.
- The load is not available together with a PFEM remeshing.

------

## Water weight

Distributed load acting perpendicular to the element face `i` compensating (positive) pore-water pressure by its deadweight (e.g. to simulate the flooding of slopes). The magnitude of the load is calculated such that the (only positive) pore water pressure acting on the surface is compensated. The subsequent line then reads:

```numgeo 
*Dload, <option>
<element set name>, SWPi
```

------

## Hydrostatic and triangular pressure

Pressure acting perpendicular to the element face `i` which varies linearly along a global coordinate between two values of this coordinate and is zero outside of them. It serves for the water pressure on a face (linear with the depth) and for triangular or trapezoidal loads:

```numgeo
*Dload, <option>
<element set name>, HPi, <coordinate>, <p1>, <c1>, <p2>, <c2>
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
*Dload, ramp
wall_elements, HP2, Y, 0.0, 18.0, -180.0, 0.0
```

Faces above 18 m and below 0 m carry no load, also if they belong to the element set.

**Triangular and trapezoidal loads.** With a horizontal coordinate the load is triangular on a horizontal face, e.g. a surcharge which increases from zero at $x = 2$ m to 40 kPa at $x = 6$ m:

```numgeo
*Dload, ramp
top_elements, HP3, X, 0.0, 2.0, -40.0, 6.0
```

Several definitions on the same faces add up. A trapezoid consists of a rising part, a constant part (`<p1>` = `<p2>`) and a falling part:

```numgeo
*Dload, ramp
top_elements, HP3, X, 0.0, 2.0, -40.0, 6.0
*Dload, ramp
top_elements, HP3, X, -40.0, 6.0, -40.0, 10.0
*Dload, ramp
top_elements, HP3, X, -40.0, 10.0, 0.0, 14.0
```

* `instant`, `ramp` and `amplitude=<amplitude name>` scale the pressure. The options `user` and `side` are not available.
* For [plane beam faces](../surface.md#plane-beam-faces) use `HP1` or `HP2` on the exposed segments of `U2-BEAM` or `U3-BEAM`. A negative pressure acts into the selected face. The load acts through the axis. Two Gauss points on a linear segment and three on a quadratic segment integrate the pressure and its first moment. Split the beam at water levels and excavation levels. Avoid double loading an active wet interface. The other loads of element faces (`Pi`, `Di`, `SWPi`, ...) are not available for beams and trusses; numgeo stops with an error message when the input file is read.

* The load is available for the faces of 2D, axisymmetric and 3D continuum elements. It is not available for shell elements and for faces of elements cut by an [embedded shell](../embedded-regions/interaction-surface-plate.md) (`host=split`); numgeo stops with an error message.
* The pressure is evaluated at the integration points of the face from their coordinate, with the integration rule of the uniform pressure. **The coordinates `<c1>` and `<c2>` should coincide with element boundaries.** The resultant force is then exact for plane faces, and so is its line of action for elements with full integration. A face which is crossed by one of the two coordinates is loaded at its integration points inside the interval only: with three elements over the loaded height the resultant deviated by 0.3 to 3.6 % in the verification, the more the larger the pressure at the crossed coordinate.
* Faces with a single integration point (linear triangles and tetrahedra, linear quadrilaterals with reduced integration) carry the pressure of their centre as a uniform pressure: the resultant is exact in plane strain and 3D, its line of action and, in axisymmetric models, the resultant itself deviate by a term which decreases with the square of the element size (4 to 6 % with two to three elements over the loaded length).
* In a step with `nlgeom` the pressure follows the coordinates of the face at the beginning of the increment.
* The load does not depend on the pore water pressure of the model. For the free surface of two-phase elements whose pore water pressure is prescribed, the [water weight](#water-weight) (`SWP`) is the alternative.

The same load on a surface is defined with [`*Dsload`](dsload.md#hydrostatic-and-triangular-pressure) (label `HP`).

------

## Compliant base boundary condition

The compliant base boundary condition is used to impose a seismic signal at the bottom of the FE model and at the same time damping downwards propagating waves by applying equivalent viscous forces. The distributed force acts in global direction `Dir` to the element face `i` to which the force is applied. The `<Magnitude>` is defined as $\rho \cdot c_{p,s}$ of the underlying material, where $\rho$ is the density and $c_{p,s}$ is the wave speed ($c_s$ for shear waves and $c_p$ for compression waves) The subsequent line then reads:

```numgeo 
*Dload, <option>
<element set name>, <compliant type>, <Dir>, <magnitude>
```

Two types of springs are implemented, which can be chosen by setting `<compliant type>` to:

- `complianti`: This corresponds to the "implicit" implementation, where the current velocity $v$ is used to calculate the viscous stress

- `compliant0i`: This corresponds to the "explicit" implementation, where the velocity $v_0$ from the previous (converged) time step is used to calculate the viscous stress.

<div class="grid cards" markdown>
-   :material-lightbulb-on-outline:{ .lg .middle } __Theory Manual__

    ---

    [:octicons-arrow-right-24: The theory behind the implementation](../../theory/external-loads/compliant-base-bc.md)
</div>

------

<!-- author: Jan Machacek, jan-machacek@outlook.com -->
<!-- 21.12.2026, J. Machacek - Signed structural strain and tendon verification -->

## Axial shortening and expansion

Use one `*Dload` keyword per row. Select a nonempty element set of beams or trusses.
The local axis follows each element. Reversing the node order does not reverse the sign.

```numgeo
*Dload, ramp
Tie, CONTRACTION, AXIAL, 0.0025
```

The last number is a signed **fraction of the reference length**. Positive shortens and
negative extends. For example, enter `-0.0025` for 0.25% expansion. In an elastic
member of length $L$ and stiffness $EA$, a free end moves by $-cL$ along the axis
from the fixed end. With both ends restrained, $N=EA c$ is positive in tension.
Actual displacement follows from equilibrium with the surrounding structure or soil.
Always use a small strain. numgeo rejects a magnitude of one or more.

* Available on two- and three-node [trusses](../element/elements-u-truss.md) and
  [beams](../element/elements-beam.md) in 2D and 3D, including embedded members.
  Use `*Static` or `*Transient` without `nlgeom`.
* `instant`, `ramp` and a named amplitude scale the prescribed fraction in the current step.
  Overlapping strain loads add. The AXIAL form takes no gradient, datum, face, side or user routine.
* For an elastic truss, `stress-truss` gives $N$ and `strain-truss` gives the strain entering
  the axial law. This includes $c$ before the plastic-strain correction. A tension-only
  truss can go slack. A tensile limit can cause permanent strain. For a beam, read
  `beam-force-n`. The general strain output `E` excludes this prescribed contribution.
* For jacking to a target force, use [tendon prestress](./tendon-prestress.md).
  The same truss cannot receive both controls in one step, even through different sets.

**Holding and changing a value.** The strain load is local to the step.
After ramping to 0.0025, repeat that value with `instant` in a hold step.
To move continuously from 0.0025 shortening to 0.0025 expansion, use both cards below in the next step.

```numgeo
*Dload, instant
Tie, CONTRACTION, AXIAL, 0.0025
*Dload, ramp
Tie, CONTRACTION, AXIAL, -0.005
```

To release gradually from a positive value, use its negative as the ramp contribution.
Omitting the load removes the imposed strain at the start of the step.
Accumulated plastic strain and the reference configuration still apply.

See the [analytical checks for members, shells and tendons](../../benchmark/structures/structural-strain.md).

------

## Shell elements

[Shell elements](../element/elements-shell.md) have no faces in the sense of the continuum elements; they are loaded on their mid-surface. The face labels (`Pi`, `Di`, ...) of the continuum elements are not available for shell elements, instead the subsequent line reads:

```numgeo 
*Dload, <option>
<element set name>, <Load label>, <Magnitude>
```

| Load label | Load per unit area of the mid-surface |
|---|---|
| `p` | pressure normal to the mid-surface; positive values act along the normal $\boldsymbol n$ of the element |
| `x`, `y`, `z` (or `1`, `2`, `3`) | traction in the global $x$-, $y$- or $z$-direction, independent of the normal |

* The normal $\boldsymbol n$ of an element follows from its node numbering by the right-hand rule (counter-clockwise numbering seen from the tip of $\boldsymbol n$, see [shell elements](../element/elements-shell.md#orientation-and-output-axes)). A positive pressure pushes the shell from its bottom side towards its top side. A load pressing on the top side, e.g. soil or water above a plate whose normal points upwards, is therefore a *negative* pressure.
* The pressure follows the curved surface of the quadratic elements `u6-shell` and `u8-shell`; for the flat elements it acts normal to the element plane.
* The loads are converted into consistent nodal forces by integration with the shape functions of the element, like the body force. The load refers to the undeformed geometry (the shell elements are geometrically linear).
* The element set has to contain shell elements only. The option `user` is not available for shell elements.
* Several `*Dload` definitions acting on the same elements add up, also with loads of [`*Dsload`](./dsload.md#shell-elements) on the faces `F1` and `F2` of the elements.

Example: a horizontal slab whose normal points upwards, loaded by 10 kPa from above, and the dead load of 2 kPa of a roof as traction in the negative $z$-direction:

```numgeo 
*Dload, ramp
slab, p, -10.0
*Dload, instant
roof, z, -2.0
```

The loads are verified in the benchmark [Shell elements: loads](../../benchmark/shell/shell-loads.md).

------

<!-- author: Jan Machacek, jan-machacek@outlook.com -->
<!-- 21.12.2026, J. Machacek - Directional shell contraction -->

### Shell contraction

Use `CONTRACTION` to prescribe stress-free transverse shortening on a set of 3D shell elements.
The axis is the longitudinal direction. For a tunnel parallel to global Y, shortening acts around the circumference.

```numgeo
*Dload, ramp
Shield, CONTRACTION, Y, 0.0025
```

The value is a **linear strain fraction**. Positive values shorten the shell and negative values extend it.
The example gives 0.25% shortening, corresponding to approximately 0.5% area loss for an unconstrained
circular cross-section in small-strain theory. The actual change in diameter also depends on the surrounding material
and constraints.

The optional last two numbers are the gradient in inverse model length and the datum in model length.
With the following data, the prescribed shortening decreases from 0.0025 at Y = 4 to zero at Y = 9.

```numgeo
*Dload, ramp
Taper, CONTRACTION, Y, 0.0025, -0.0005, 4
```

* Use X, Y or Z. The axis must have a nonzero projection onto the shell tangent plane.
  The unit transverse vector $\mathbf{t}$ lies in that plane and is perpendicular to the specified axis.
  Reversing the shell normal leaves shortening unchanged.
* The field $c=c_0+g(x_{\mathrm{axis}}-x_0)$ applies to the complete set without clipping.
  Use separate sets for separate bands. Keep the strain small. The solver rejects a magnitude of one or more at an integration point.
* The membrane eigenstrain is $-c\,\mathbf{t}\otimes\mathbf{t}$.
  The shell integrates the initial strain with the section constitutive matrix and the same strain interpolation used for stiffness.
  `E` reports the kinematic strain relative to the shell reference configuration.
  Stress, membrane resultants and fibre stresses use the elastic strain after subtraction of the eigenstrain.
  A restrained shell can develop tension even when `E` is zero.
* The current step controls the complete strain field. An amplitude acts as a multiplier, including for an absolute amplitude.
  To hold an earlier value, repeat the previous field with `instant`. To change it gradually, add a second
  `*Dload, ramp` containing the signed difference. A removed shell has no active contraction load.
* Available for `u3-shell`, `u4-shell`, `u6-shell` and `u8-shell`, including orthotropic sections.
  Use an element set with `*Dload`. The `user` and `side` options are unavailable.
  Keep equivalent forces for the same shortening out of the model to avoid double counting.

For expansion of a free, 8.5 m diameter ring along Y use a negative value.
The diameter increases by 21.25 mm at full amplitude.

```numgeo
*Dload, ramp
Ring, CONTRACTION, Y, -0.0025
```

## Faces of elements cut by an embedded shell

Host elements cut by an [embedded shell](../embedded-regions/interaction-surface-plate.md) with `host=split` are duplicated, one copy for each side of the shell, and both copies keep the element faces of the original. A face load on such an element (the labels `Pi` and `Di`) is shared between the two copies in proportion to the part of the face which lies on their side: the integration weights of the face are scaled with face fractions sampled at the start of the analysis, so that the resultant of a pressure on a cut face is exact for both copies together, and the load of a copy is that of its part of the face (the distribution over the face is first order in the size of the sampling cells, $16\times16$ cells per face). The copies join the element sets of their original, so no change of the element set is needed.

A load which stops at the shell, such as the water on the ground surface of one side of a flood wall, is restricted to the copies of that side with the option `side=`; the side is the one of face 1 (+ side, `side=1`) or of face 2 (`side=2`) of the shell, whose orientation numgeo reports in the log file (normal of face 1 at the first coupling point). The element set of such a load contains the elements of that side up to and including the cut elements:

```numgeo
*Dload, instant, side=2
top-flood, P2, -35.0
```

The labels `PiW`, `SWPi`, `SWPiW`, `COMPLIANTi` and `COMPLIANT0i` are not available on cut elements; numgeo stops with an error message which names the load, the element set and the step. The log file lists the number of distributed loads which act on faces of the duplicated elements. The loads are verified in the element tests of the embedded shell (T10).
