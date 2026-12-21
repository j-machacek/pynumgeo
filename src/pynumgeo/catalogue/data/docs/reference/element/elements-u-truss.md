# Truss elements

!!! note "Release information"

    Truss elements were introduced in the [November 2025 release](../../release/release_notes_2025_11.md).

Truss (or cable) elements are structural members capable of transmitting stresses only in the direction normal to the cross section. It is assumed that this normal stress is constant over the cross-sectional area. Details on the implementation are provided in the [Theory Manual](../../theory/elements/truss.md).

The properties of truss elements are assigned using the `*Material` keyword in combination with the `*Truss properties` sub-keyword. See the [Reference Manual](../material/truss-properties.md) for more information. By default the elements are linear elastic in tension and compression. With the option `tension-only` they carry no compressive force, and with a tensile strength their normal force is limited; both are meant for cables, tie rods and geosynthetics.

Truss elements can be embedded into a mesh of continuum elements with [`*Embedded region, interaction`](../embedded-regions/interaction.md): grouted anchors and nails (default) or, in two-dimensional models, geotextiles and geogrids (`section=sheet`).

---

## 2D Elements

`u` denotes the solid displacement. `F1` identifies the element axis. The side selection for plane beam contact does not apply here. Node 3 lies between the two end nodes. Crosses are offset from the line to show the integration points.

<a href="./assets/numbering/truss-2d.svg"><img src="./assets/numbering/truss-2d.svg" width="85%" style="display: block; margin: auto; max-width: 40em" alt="Local nodes and integration points for 2-node and 3-node truss elements in 2D"/></a>

|**Element label** | **Dim.** | **Shape** | **Nodes** | **Order** |**nIP\*** |
|---|---|---|---|---|---|
|``u2-truss``           | 2D            | truss       | 2              | linear      | 1  |
|``u3-truss``           | 2D            | truss      | 3             |   quadratic   | 3  |   

\*  nIP = number of integration points

!!! warning "3-node elements"

    Since truss elements have no bending stiffness, mechanisms may occur, when using 3-node truss elements as ‘stand alone’ elements, if the central node is not constrained in some way.

---

## 3D Elements

`u` denotes the solid displacement. `F1` identifies the element axis. The side selection for plane beam contact does not apply here.

<a href="./assets/numbering/truss-3d.svg"><img src="./assets/numbering/truss-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="Local nodes and integration points for 2-node and 3-node truss elements in 3D"/></a>

|**Element label** | **Dim.** | **Shape** | **Nodes** | **Order** |**nIP\*** |
|---|---|---|---|---|---|
|``u2-truss-3D``           | 3D            | truss       | 2              | linear      | 1  |
|``u3-truss-3D``           | 3D            | truss      | 3             |   quadratic   | 3  |   

\*  nIP = number of integration points

---

## Construction stages, reset and restart

The strain of a truss element is not integrated incrementally: the elongation follows from the displacements relative to a *stress-free reference state* of the element. The only state variable is the plastic strain of elements with a tensile strength. The reference state is the initial configuration unless it is changed by one of the following options:

* **`*Model change, add`** ([element activation](../model-change/elements.md)): an element that has never been active is activated strain-free and without force in the current position of its nodes, e.g. a strut installed after an excavation stage. It carries only the loads applied after its activation.
* **`*Model change, remove`**: a removed element is not evaluated. The nodal forces it exerted on the remaining model are ramped down over the step. If it is activated again later, it comes back with the elongation (and therefore with the normal force) it had at the removal.
* **`*Reset, Displacement`** ([reset](../reset.md)): the displacements start again from zero, the truss elements keep their elongation and normal force.
* **`*Tendon prestress`** ([tendon prestress](#tendon-prestress)): while the force of an element is prescribed, the travel of the jack is added to its reference state at the end of every increment.
* **Restart** ([`*Restart write` / `*Restart read`](../restart.md)): the reference state and the plastic strain are part of the restart files. Restart files written by earlier versions can be read.

`*Model change, material` assigns new `*Truss properties`; since the elements are elastic, the new stiffness acts on the complete elongation relative to the reference state (see the anchor of the tutorial [Excavation pit with a retaining wall](../../tutorial/staged-construction/excavation.md#installation-and-prestressing)).

---

<!-- author: Jan Machacek, jan-machacek@outlook.com -->
<!-- 21.12.2026, J. Machacek - Signed structural strain and tendon verification -->

## Prescribed free length

Use [CONTRACTION, AXIAL](../boundary-conditions/dload.md#axial-shortening-and-expansion) to shorten
or extend the free length of a truss in a 2D or 3D model. A positive fraction increases tensile force
if the ends cannot move. A negative fraction can slacken a tension-only member.
The axial law uses the displacement strain plus this fraction, including the plastic return if required.
For a specified tensile force see the next section.

## Tendon prestress

Truss elements can be stressed to a prescribed axial force with the step keyword [`*Tendon prestress`](../boundary-conditions/tendon-prestress.md), e.g. the free length of a ground anchor or a tie rod:

```numgeo
*Tendon prestress
WestAnchor, 200.
EastAnchor, 200.
```

Each data line gives an element set and the positive target force **per element** in the force unit of the model (here 200 kN in a model with m and kN). The keyword is available in `*Static` and `*Transient` steps without `nlgeom`. While it is defined for a tendon, the force is ramped to the target over the step (jack) or kept (hold). In the first step without the keyword the tendon is locked off and continues as an ordinary truss. The syntax, the requirements, the error messages and a complete example are given on the [keyword page](../boundary-conditions/tendon-prestress.md). For the elements note:

* **Reference state.** The travel of the jack is stored in the stress-free reference state of the element at the end of every converged increment. After lock-off the force changes by $EA\,\Delta L/L$ from the locked value: a two-node bar of 2 m with $EA=20\,000$ kN which was locked at 200 kN carries 250 kN after an additional elongation of 5 mm. `*Reset, Displacement` and a restart keep the locked force.
* **Output.** `stress-truss` is the total tensile force of the tendon and `strain-truss` the strain relative to the adjusted reference state. Do not add the target to this result and do not apply a second pair of jacking loads.
* **Two-node trusses** have no axial stiffness while they are force-controlled: the remaining model must hold both ends in the direction of the tendon. They support the options of `*Truss properties`; the target must stay below the tensile capacity $A\,f_t$.
* **Three-node trusses** must be straight, with the third node at the midpoint, and linear elastic (no `tension-only`, no tensile strength). The force control acts on the mean elongation; the midpoint node keeps its elastic stiffness. The target is the mean force of the element: an axial force on the midpoint node varies the force along the element, see the [note on the keyword page](../boundary-conditions/tendon-prestress.md#notes).

For both orders the usual restraints against transverse mechanisms are necessary. Seating losses of the jack, creep and relaxation are outside this model.

---

## Additional output

For truss elements additional output variables are available. In addition to general output in cartesian coordinates such as displacements, stress and strain, local quantities in direction of the truss axis can be requested:

* `stress-truss`: normal force $N = A\,\sigma$ of the truss in F, tension positive. With $A = 1$ it is the axial stress in F/L² or, for a geosynthetic layer in a plane strain model, the tensile force per unit width.
* `strain-truss`: axial strain entering the truss law, including prescribed shortening and before subtraction of plastic strain
* `pstrain-truss`: plastic strain in direction of the truss axis (elements with a tensile strength)
* `state-truss`: state of the axial law: -1 slack (`tension-only`), 0 elastic, 1 at the tensile strength

Truss elements which are embedded with [`*Embedded region, interaction`](../embedded-regions/interaction.md#output) also provide the state of their interface: `interface-shear`, `interface-disp`, `interface-slip` and `interface-cap`.

The variables are calculated at the integration points; the element output is their mean. For output at the nodes ([`*Output, field`](../output/field.md#node-output)) the values are extrapolated to the nodes of each element and averaged over the line elements (truss and beam elements) which share the node, weighted with their length.
