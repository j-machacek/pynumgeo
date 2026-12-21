# Tendon prestress

!!! note "Release information"

    `*Tendon prestress` is part of the [upcoming release](../../release/release_notes_upcoming.md).

## Syntax

```numgeo
*Tendon prestress
<element set name>, <force>
```

## Description

This step keyword stresses [truss elements](../element/elements-u-truss.md) to a prescribed axial force, e.g. the free length of a ground anchor or a tie rod which is tensioned with a jack. The force is transmitted inside the element: both end nodes receive the opposite nodal forces of the tendon, so that no pair of external loads has to be defined. While the keyword is defined for an element, the element is *force-controlled*: it carries the prescribed force whatever the displacement of its end nodes is. In the first step without the keyword the tendon is *locked off* and behaves like an ordinary truss which carries the locked force.

The keyword has no options. It is followed by one or more data lines.

## Parameters

| Parameter | Description | Units | Notes |
|-----------|-------------|-------|-------|
| `<element set name>` | Element set of truss elements | -- | every element of the set receives the force; the set must exist and must not be empty |
| `<force>` | Target axial force **per element** | F (e.g., kN) | $F>0$ (tension); it is the total force of the tendon, not an increment |

The force is given in the force unit of the model. It is not divided by the number of elements of the set and not related to the cross-sectional area: two tendons in a set with the target 200 carry 200 each. In a plane strain model the force refers to the same out-of-plane width as `A` of [`*Truss properties`](../material/truss-properties.md).

## Requirements

* The step uses the procedure [`*Static`](../step/static.md) or [`*Transient`](../step/transient.md) without `nlgeom`. As every step keyword, `*Tendon prestress` follows the procedure definition.
* The elements are of the type `u2-truss`, `u3-truss`, `u2-truss-3D` or `u3-truss-3D` and are active in the step. A tendon which is installed with [`*Model change, add`](../model-change/elements.md) can be stressed in its activation step.
* An element may appear only once per step, also if it belongs to several sets or if the keyword is repeated in the step.
* The target must be smaller than the tensile capacity $A\,f_t$ of elements with a tensile strength.
* Two-node trusses can use all options of `*Truss properties` (`tension-only`, tensile strength). Three-node trusses must be straight with the third node at the midpoint and linear elastic (no `tension-only`, no tensile strength), see the [notes](#notes).
* Both ends of a force-controlled element must be held by the remaining model, see [Restraints](#restraints).

## Jacking, holding and lock-off

The force of a tendon follows from the steps in which the keyword is defined for it:

| Stage | Input | Behaviour |
|-------|-------|-----------|
| Jack | keyword with the target $F$ | The force increases linearly with the step time from the force of the tendon at the beginning of the step to $F$ at the end of the step. A tendon that was activated without force starts at zero. |
| Hold | keyword repeated with the same $F$ | The force stays at $F$ while the structure deforms, e.g. during the stressing of neighbouring anchors. |
| Retension | keyword with another target | The force changes linearly with the step time from the current force to the new target (increase or partial release). |
| Lock off | keyword omitted | The tendon keeps the force of the last increment of the previous step and behaves as an ordinary truss from then on: its force changes by $EA\,\Delta L/L$ with the further elongation $\Delta L$. |

`*Tendon prestress` differs from the loads of a step in one point: [a load which is not defined again disappears](./index.md#loads-in-a-sequence-of-steps), whereas a tendon which is not listed again keeps its force and is locked off. To release a tendon, retension it to a small force or remove the element with `*Model change, remove`.

The force varies with the *step time*. After a reduction of the time increment the force of an increment still corresponds to its step time, and the target is reached at the end of the step. A step that ends before its step time is complete (maximum number of increments `inc` of [`*Step`](../step/index.md)) leaves the tendon at the force of the last increment.

At the end of every converged increment numgeo stores the elongation of the tendon that is not related to its force, i.e. the travel of the jack, in the [stress-free reference state](../element/elements-u-truss.md#construction-stages-reset-and-restart) of the element. The lock-off therefore requires no input. [`*Reset, Displacement`](../reset.md) and a [restart](../restart.md) keep the locked force. A locked tendon that is removed and activated again with `*Model change` returns with the force it had at the removal, like every truss element.

## Restraints

A force-controlled element has no axial stiffness: the jack keeps the force constant however far the two ends move towards each other. The remaining model must therefore hold both end nodes in the direction of the tendon, e.g. the wall with the soil behind it at the anchor head and the grout body at the other end.

* If a part of the model is connected to its supports only through force-controlled elements, nothing balances the tendon force. numgeo reduces the time increment and stops with the message that the time increment needed is smaller than the minimum time increment. An example are two parallel bars between the same nodes which are both stressed in the same step.
* A free node between two force-controlled elements (free length divided into several truss elements) transmits the force, but the tendon does not determine its displacement along the axis until lock-off. Use one element for the free length.

The usual restraints of truss elements against transverse mechanisms are required as well.

## Output

The element variables of the [truss elements](../element/elements-u-truss.md#additional-output) keep their meaning:

* `stress-truss` is the **total** axial force of the tendon (tension positive): the prescribed force while the tendon is jacked or held, the locked force plus the change caused by later construction stages after lock-off. Do not add the target to this value.
* `strain-truss` is the strain relative to the adjusted reference state, i.e. force divided by $EA$ for an elastic tendon. It does not contain the travel of the jack.

## Example

A tendon ($EA=20\,000$ kN, length 2 m) and a prop with the same stiffness connect the same two nodes, units kN and m. The first step stresses the tendon to 200 kN against the prop. The second step locks the tendon off and pulls at the right node with 100 kN.

```numgeo
*Node
1, 0., 0.
2, 2., 0.
*Element, type=u2-truss
1, 1, 2
2, 1, 2
*Nset, nset=left
1
*Nset, nset=right
2
*Nset, nset=all
1, 2
*Elset, elset=tendon
1
*Elset, elset=prop
2
*Elset, elset=bars
1, 2
*Solid section, elset=tendon, material=strand
*Solid section, elset=prop, material=prop
*Material, name=strand, phases=1
*Truss properties
0.02, 1.0e6
*Material, name=prop, phases=1
*Truss properties
0.02, 1.0e6
**
** Jack: 0 -> 200 kN
*Step, name=Jack, inc=20
*Static
0.25, 1., 0.25, 0.25
*Boundary
left, u1, 0.
all, u2, 0.
*Tendon prestress
tendon, 200.
*Output, print
*Element output, elset=bars
stress-truss, strain-truss
*End step
**
** Lock off: no *Tendon prestress, external load of 100 kN
*Step, name=Lock, inc=20
*Static
0.25, 1., 0.25, 0.25
*Boundary
left, u1, 0.
all, u2, 0.
*Cload, ramp
right, 1, 100.
*Output, print
*Element output, elset=bars
stress-truss, strain-truss
*End step
*End input
```

| End of step | `stress-truss` tendon | `stress-truss` prop | Displacement of node 2 |
|-------------|-----------------------|---------------------|------------------------|
| Jack | 200 kN | −200 kN | −20 mm |
| Lock | 250 kN | −150 kN | −15 mm |

During the first step the prop alone resists the tendon (shortening $200\cdot 2/20\,000 = 0.02$ m). After lock-off both bars act in parallel: the load of 100 kN stretches them by 5 mm and adds $20\,000 \cdot 0.005/2 = 50$ kN to each.

## Error messages

| Message | Cause |
|---------|-------|
| `*Tendon prestress does not accept keyword options.` | text after the keyword on the keyword line |
| `*Tendon prestress requires a small-displacement static or transient step.` | other procedure (`*Geostatic`, `*Dynamic`, `*Reduction`) or `nlgeom` |
| `*Tendon prestress requires an element set and a positive force on each line.` | data line without set name or without force |
| `Unknown element set in *Tendon prestress: ...` | the element set is not defined |
| `Empty element set in *Tendon prestress: ...` | the element set has no elements |
| `Expected one finite, positive force in *Tendon prestress: ...` | force zero, negative or not a number, or more than two entries on the line |
| `*Tendon prestress requires truss elements. Check element ...` | the set contains other elements than trusses |
| `Duplicate *Tendon prestress for element ...` | an element is given twice in the step (overlapping sets, repeated keyword) |
| `*Tendon prestress requires at least one element set and force.` | keyword without a data line |
| `*Tendon prestress on inactive element ...` | the element is removed in this step or was not activated |
| `*Tendon prestress requires positive EA and length. Check element ...` | $A$ or $E$ of `*Truss properties` is not positive, or the end nodes coincide |
| `*Tendon prestress must be below the tensile capacity of element ...` | target $\ge A\,f_t$ |
| `*Tendon prestress requires straight, midpoint, linear elastic quadratic trusses. Element ...` | three-node truss with an offset third node, `tension-only` or tensile strength |

## Notes

- Seating losses of the jack, creep and relaxation of the tendon are not modelled. A loss can be applied by retensioning to the reduced force before lock-off.
- Do not combine the keyword with a pair of equivalent jacking loads (`*Cload`) on the anchor head and the anchorage: the two prestresses would add up.

!!! note "Three-node trusses"

    The force control of a three-node truss acts on the mean elongation of the element; the midpoint node keeps its elastic stiffness. The target is the mean force of the element. An axial force $P$ on the midpoint node (e.g. a nodal load or the reaction of a connected element) varies the force along the element: the end towards which $P$ points transmits $F-P/2$ and the other end $F+P/2$, during jacking, holding and after lock-off. The element output of [`*Output, print`](../output/print.md) gives the mean force.

## See Also

- [Truss elements](../element/elements-u-truss.md#tendon-prestress)
- [Truss properties](../material/truss-properties.md)
- [Model change, elements](../model-change/elements.md)
- [Theory Manual: Truss elements](../../theory/elements/truss.md#8-tendon-prestress)

<!-- author: Jan Machacek, jan-machacek@outlook.com -->
<!-- 21.12.2026, J. Machacek - Signed structural strain and tendon verification -->

## When the free length is known

Choose [axial strain](dload.md#axial-shortening-and-expansion) when a free length change is prescribed.
Use tendon prestress for a known jacking force. The same truss cannot receive both in one step.
After lock-off, a separately applied strain acts relative to the locked reference.
A force target divided by $EA$ gives the required shortening only if the end separation stays fixed.
See [two parallel trusses through lock-off](../../benchmark/structures/structural-strain.md#force-controlled-tendon).
