# Mixed solid elements

The solid displacement `u` is independent at every mesh node. The second field is the volume ratio `JJ` or mean pressure `PM`. Node colours show where each field is independent. A dashed circle `b` is an internal displacement bubble. The element eliminates it by static condensation.

## Volume ratio

In a mixed-order element the corners carry both fields. The edge, face and interior nodes carry independent displacement only.

=== "Mixed in 2D"

    <a href="./assets/numbering/volume-mixed-2d.svg"><img src="./assets/numbering/volume-mixed-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Independent volume ratio at triangle and quadrilateral corners"/></a>

=== "Mixed in 3D"

    <a href="./assets/numbering/volume-mixed-3d.svg"><img src="./assets/numbering/volume-mixed-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="Independent volume ratio at tetrahedral and hexahedral corners"/></a>

=== "Equal order in 2D"

    <a href="./assets/numbering/volume-2d.svg"><img src="./assets/numbering/volume-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Equal-order triangles and quadrilaterals with a volume ratio field"/></a>

=== "Equal order in 3D"

    <a href="./assets/numbering/volume-3d.svg"><img src="./assets/numbering/volume-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="Equal-order tetrahedron and hexahedron"/></a>

### MINI elements

=== "2D and axisymmetric"

    <a href="./assets/numbering/volume-mini-2d.svg"><img src="./assets/numbering/volume-mini-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Triangular volume-ratio element with condensed bubble"/></a>

=== "3D"

    <a href="./assets/numbering/volume-mini-3d.svg"><img src="./assets/numbering/volume-mini-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="Tetrahedral volume-ratio element with condensed bubble"/></a>

## Mean pressure

The triangular elements carry displacement and mean pressure at each corner. The quadrilateral entries `U4PMEAN4-SOLID` and `U4PMEAN4-SOLID-AX` are registered without an active element routine. The drawing shows their numbering only.

=== "Equal order"

    <a href="./assets/numbering/mean-2d.svg"><img src="./assets/numbering/mean-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Mean pressure and displacement corners for the triangle and registered quadrilateral"/></a>

=== "MINI"

    <a href="./assets/numbering/mean-mini-2d.svg"><img src="./assets/numbering/mean-mini-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Three-node mean pressure triangle with a condensed displacement bubble"/></a>

See the [element catalogue](catalogue.md) for the exact labels and axisymmetric variants.
