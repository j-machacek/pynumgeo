# Embedded regions

```text
*Embedded region, <method>
```

Embedded regions couple guest elements to a continuum host without requiring a conforming mesh.

- [**absorbed**](absorbed.md): perfect kinematic following. Guest degrees of freedom are prescribed from the host interpolation, and the guest elements do not contribute mechanical stiffness.
- [**interaction**](interaction.md): line coupling for trusses or beams. Distributed axial and lateral interface springs are integrated along the guest centreline. The guest elements are bars (`section=bar`, default: anchors, nails and very slender inclusions) or, in two-dimensional models, sheets (`section=sheet`: geotextiles and geogrids).
- [**interaction-surface**](interaction-surface.md): three-dimensional beam coupling on an implicit cylindrical shaft surface and optional base disk (`section=circular`, default). The formulation includes beam rotations, unilateral separation, tangential sliding, selectable capacity-pressure sources, nonlinear base mobilisation and an optional elastic ghost zone.
- [**interaction-surface, section=plate**](interaction-surface-plate.md): two-sided interaction surface of embedded shell elements (pile walls, sheet pile walls, monopiles modelled as shells). Both faces of the wall interact with the soil on their side through a unilateral contact with friction; the host elements cut by the wall are split, so that the soil on both sides of the wall deforms independently.

The option `section` states what the guest elements represent:

| Method | `section` | Guest elements | Model | The guest elements are |
|---|---|---|---|---|
| [`interaction`](interaction.md#bars-sectionbar) | `bar` (default) | truss, beam | 2D, 3D | a bar surrounded by soil: anchor, nail, micro pile |
| [`interaction`](interaction.md#geosynthetic-layers-sectionsheet) | `sheet` | truss, beam | 2D | a layer with soil on its two faces: geotextile, geogrid |
| [`interaction-surface`](interaction-surface.md) | `circular` (default) | beam | 3D | a pile with a circular shaft of diameter $D$ and a base |
| [`interaction-surface`](interaction-surface-plate.md) | `plate` | shell | 3D | a wall with soil on its two faces: pile wall, sheet pile wall, monopile |

The guest elements follow the displacements of the host elements or are connected to them by springs. Elements without displacements, i.e. the [flow elements](../element/elements-p.md), cannot be host elements: numgeo stops with an error if guest elements lie in them.

!!! note "Partially saturated soils"
    Models with embedded regions use the [saturation profile between the nodes](../../theory/solution-method/unsaturated-flow.md#saturation-profile-between-the-nodes) only in 4-node quadrilaterals and 8-node hexahedra whose edges are inclined by up to 45° to the direction of gravity. The other elements are evaluated at the nodes or at the integration points, and the log file contains a warning ([`*Hydraulic evaluation`](../material/hydraulic/index.md#optional-settings)).

The [Theory Manual](../../theory/embedded-regions/index.md) describes the common host search and the mechanical assumptions of each method.
