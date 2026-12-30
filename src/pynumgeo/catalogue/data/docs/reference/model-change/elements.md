# Remove and add elements

```numgeo 
*Model change, remove
<element set> [, <element set>, ...]
*Model change, add [, position=design|deformed]
<element set> [, <element set>, ...]
```

Use these options to remove elements from the model (excavation, demolition) at the beginning of a step and to activate them — again, or for the first time — at the beginning of a later step (construction stages, backfill). Removed elements are switched off, not deleted: they keep their state and can be activated again. The concept follows `*Model change, remove` / `*Model change, add=strain free` of Abaqus/Standard; the theory and the implications are described in the [Theory Manual](../../theory/model-change/elements.md).

---

## Data lines

Each data line lists one or more [element set](../elset.md) names separated by commas; any number of data lines may follow the keyword, and both keywords may appear in the same step (with different elements). The element sets must be defined in the model section before the first step, even if they are not used otherwise.

---

## Removal (`remove`)

* The elements are removed at the beginning of the step. They are no longer evaluated (no stiffness, no internal forces, no body force), distributed loads on their faces are ignored and their faces disappear from contact surfaces.
* The nodal forces the removed elements exerted on the remaining mesh at the end of the previous step are applied as an external load and **ramped down linearly over the step** (in proportion to the step time). The remaining mesh is therefore unloaded gradually; the number of increments of the step controls the resolution of the unloading path. In a [`*Geostatic`](../step/geostatic.md) step (one increment) the removal is instantaneous.
* Nodes that are no longer connected to any active element are **frozen**: all their degrees of freedom keep the value they had at removal and are excluded from the solution and the convergence checks. Boundary conditions and concentrated loads on such nodes have no effect until an element of the node is activated again.
* The integration-point state (stress, strain, void ratio, state variables) of a removed element is frozen and restored when the element is activated again.
* An element that is already inactive is skipped with a warning.

**Initially disabled elements.** Elements that shall not exist at the beginning of the analysis (an embankment to be built later, a lining to be installed later) are removed in the first step. Their `*Initial conditions` (stress, void ratio, state variables) are kept for the later activation; since they have never been evaluated, no ramp force results.

---

## Activation (`add`)

* The elements are activated at the beginning of the step in the configuration of their nodes and **strain-free**: strain and deformation gradient are reset, the converged element force is zero. Nodes shared with elements that were active before carry the displacement of the active mesh; the other nodes are placed according to [`position`](#position-of-the-new-nodes-position). The stress, the void ratio and the constitutive state variables are **kept** — those frozen at removal, or the `*Initial conditions` for elements that have never been active. The kept stress acts immediately as internal force of the element.
* The loading of the activated elements has to be defined in the activation step: list the element set in a [`*Body force`](../boundary-conditions/body-force.md) definition of the step. For new elements with zero initial stress use `*Body force, ramp` (or an amplitude) so that the self weight is applied gradually; `instant` applies the full self weight in the first increment.
* An element that is already active is skipped with a warning. An element listed under `remove` and `add` in the same step is an error.
* [Beam](../element/elements-beam.md#construction-stages-reset-and-restart), [truss](../element/elements-u-truss.md#construction-stages-reset-and-restart) and [shell elements](../element/elements-shell.md#construction-stages-reset-and-restart) have no stress state of their own. An element that has never been active is activated strain-free and stress-free (e.g. a strut or an anchor tendon installed in the deformed state); a removed element comes back with the deformation (forces, moments) it had at the removal. A truss tendon can be stressed in its activation step with [`*Tendon prestress`](../boundary-conditions/tendon-prestress.md).

### Position of the new nodes (`position`)

The nodes of the activated elements that are not carried by an element active before the step are the *free nodes* (e.g. the upper nodes of a new lift); the other nodes of the activated elements, the *connecting nodes*, carry the displacement of the active mesh. The optional parameter `position` decides where the free nodes are when the elements are activated:

| `position` | Free nodes at the activation |
|---|---|
| `design` (default) | keep their position: the mesh position for elements that have never been active, the position at their removal for re-activated elements |
| `deformed` | are placed on the deformed configuration: the displacement of the connecting nodes is extended into the activated elements ([Theory Manual](../../theory/model-change/elements.md#position-of-the-free-nodes)) |

* With `deformed` a part follows the structure it is built on: a lift placed on a settled base is translated with the base, a facing panel placed on a displaced joint continues from the joint. With `design` the part is placed at its design position (fill placed up to a design level, a member installed between design points).
* The activation is strain-free with both options. In a geometrically linear analysis the stresses and forces of the solids, structural elements and embedded interfaces do not depend on `position`; the displacement of the free nodes differs by their displacement at the activation. Contact pairs evaluated on the current geometry see the different positions. In a step with `nlgeom` the elements are activated in the position of their nodes: with `design` the elements next to the connecting nodes are distorted.
* A free node with a boundary condition in the activation step keeps its current value of the prescribed component. Free nodes that are not connected to the active mesh through the activated elements (e.g. a block held only by contact or springs) keep their position. The guest nodes of [`*Embedded region, interaction`](../embedded-regions/interaction.md) and of [`*Embedded region, interaction-surface`](../embedded-regions/interaction-surface.md#construction-stages-reset-and-restart) follow their host elements. Only the displacements are placed: rotations, pore pressures and temperatures keep their values, and `*Equation` constraints are not considered. A free node that is connected to the active mesh only by an equation therefore keeps its position; tie it with [`*Equation, ..., relative`](../equation.md#relative-formulation) from the activation step, so that the equation does not pull the node onto the displaced node in the first increment.
* All element sets activated in a step use the same `position` (error otherwise); `position` is not available for `remove`.

!!! note "Abaqus"

    `position=design` is the behaviour of Abaqus/Standard: a reactivated element "fits into whatever configuration is given by its nodes at the moment of reactivation", and in a large-displacement analysis "the nodes of the removed elements remain at the location occupied at the time of removal" unless they are shared with elements that stay active; to carry such nodes along, Abaqus suggests additional elements that do not affect the stress solution (Abaqus Analysis User's Guide, *Element and contact pair removal and reactivation*). `position=deformed` does this without additional elements.

---

## Contact

Contact pairs are handled automatically at every step with a model change:

* the contact surfaces are rebuilt from the faces of the active elements (element-based and node-based [surfaces](../surface.md)) and the contact pairs are re-initialised in the current configuration;
* the contact history (status, contact stresses, state variables of the interaction, gap history, penalty factors) of the surviving nodes/integration points is transferred, new faces start from the initial state;
* a surface pair whose surface has no active face left is deactivated with a warning and re-activated automatically once its elements come back;
* the contact forces of the removed faces are ramped down over the step together with the nodal forces of the removed elements;
* the normal gap of new faces is measured between the current positions of the faces; with the option [`gap=activation`](../contacts/contact-pair.md#gap) of `*Contact pair` (`IPS`, `element mortar`) the gap at the activation is the reference zero gap instead, so that a fill placed next to a structure which has already moved is in contact from the start.

Supported discretisations: `element mortar` and `NTN` (verified); `IPS` (activation verified with the walls of the [geogrid benchmark](../../benchmark/geosynthetics/geogrid-wall-rowe-ho-feligha.md), removal and activation with the benchmark [Soil on both faces of a shell wall](../../benchmark/contacts/shell-wall.md)). `*Contact pair, General` cannot be combined with element removal/activation. The tutorial [Geogrid-reinforced wall with a propped facing panel](../../tutorial/geosynthetics/propped-panel-wall.md) shows the construction of a wall in 24 lifts with contact between the fill and the facing.

---

## Restart

The element flags are reconstructed from the input deck: in a [restart analysis](../restart.md) the removals/activations of the skipped steps are replayed before the restarted step begins (log message `Model change of the skipped step ... replayed (restart)`). The contact history of `IPS` contact pairs is restored from the restart files ([restart](../restart.md#restart-read)); that of the other discretisations is re-initialised in a restart, as always. With `IPS` contact pairs, the step with which a restart continues must not remove or activate elements (the analysis stops): the rebuild of the contact topology at the beginning of such a step is not reproduced by the restart.

---

## Output

Only the active elements are written to the field output ([`*Output, field`](../output/field.md)); removed elements and nodes without an active element are not part of the VTK/GiD files of the step, so that the output shows the current geometry. The nodal averaging of element quantities uses the active elements only. Element print output of a removed element reports its frozen state.

The log file summarises every model change (removed, activated and inactive elements, inactive nodes, frozen degrees of freedom; rebuilt contact surfaces, deactivated surface pairs and the maximum contact force ramped down; with `position=deformed` the free nodes placed, the free nodes without connection to the active mesh and the iterations of the extension).

---

## Restrictions

* Not available in [`*Reduction`](../step/reduction.md) and [explicit dynamic](../step/explicit-dynamic.md) steps (error).
* [`*Embedded region, interaction`](../embedded-regions/interaction.md#construction-stages-reset-and-restart) (line coupling) can be combined with the removal and activation of elements: guest elements and their host elements may be removed and activated. The interface of a guest element acts while the guest element and the host elements of its nodes are active; its forces are ramped down when it is lost and it starts free of traction when it is activated for the first time. The host search is not repeated, i.e. elements which are not part of the host element set do not become hosts. See the tutorials [Excavation pit with an anchored retaining wall](../../tutorial/staged-construction/excavation.md#variant-anchored-wall) and [Embankment with basal reinforcement](../../tutorial/geosynthetics/reinforced-embankment.md).
* [`*Embedded region, interaction-surface`](../embedded-regions/interaction-surface.md#construction-stages-reset-and-restart) (embedded piles) can be combined with the removal and activation of elements: the guest elements of a region are removed and activated together, host elements may be removed and activated. A pile removed in the first step and activated later is installed in the current configuration of the host: its coupling points are mapped to the soil which is at its position at the installation, and the interface starts free of traction. See the tutorial [Pile installed next to a raft in 3D](../../tutorial/staged-construction/pile-installation-3d.md#embedded-pile-approach-e).
* Cannot be combined with `*Embedded region, absorbed`, `*Embedded region, interaction-surface, section=plate` or with `*Contact pair, General` (error).
* `*Equation`, connector elements, mass points and springs on nodes that become orphan nodes are not adjusted; define such constraints between nodes that stay active. An equation that connects activated elements is defined from the activation step; with [`relative`](../equation.md#relative-formulation) it acts on the displacements from this step on.
* Validated for single-phase solid elements in geostatic and static steps and for u-p elements in transient steps (removal of the upper half of a soil column: the first increment follows the ramp of the released forces, the heave of the new surface agrees with the analytical value within 0.21 %). For coupled elements the pore pressure degrees of freedom of orphan nodes are frozen like the displacements and a new excavation surface is impermeable unless a drainage condition is prescribed; the released forces contain the nodal fluxes of the removed elements, which are ramped down like the forces.

---

<div class="grid cards" markdown>

- __Theory manual__

    ---

    [:octicons-arrow-right-24: Corresponding section in the Theory Manual](../../theory/model-change/elements.md)

</div>
