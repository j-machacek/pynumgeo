# Elements

```numgeo
*Element, Type = <element type>, <bi-quadratic>
<element label>, <node 1>, ..., <node n>                          
...
``` 

The [element catalogue](catalogue.md) lists the available names and links each one to a drawing of its nodes and faces. Select a figure to enlarge it.

The numbers inside the circles are local node positions. Each colour represents one set of independent degrees of freedom. For example, a Taylor–Hood element carries displacement and pressure at the corners, while only displacement is independent at the edge midpoints. A dashed circle marked `b` is an internal bubble. Omit it from the input connectivity.

## Element families

Use ``Type`` to select the element formulation.

* [Truss elements](./elements-u-truss.md)
* [Beam elements](./elements-beam.md)
* [Shell elements](./elements-shell.md)
* [Single-phase solids and porous media](elements-u.md)
* [Mixed solids with volume ratio or mean pressure](elements-mixed.md)
* [Solid displacement and temperature](elements-ut.md)
* [Saturated soil with water pressure](elements-up-sat.md)
* [Saturated soil with water pressure and transport](elements-transport.md)
* [Solid and water displacements](elements-uU-sat.md)
* [Solid and water displacements with water pressure](elements-upU-sat.md)
* [Three phases with water pressure](elements-up.md)
* [Three phases with water and air pressures](elements-upp.md)
* [Water flow](elements-p.md)

## Connectivity

* ``bi-quadratic``: Transforms serendipity elements to full bi-quadratic elements. This keyword is optional. The transformation is made for all elements of the model, also if the keyword is given for only one of several ``*Element`` statements. All elements must then be of a type that can be transformed and have the same number of nodes.
* ``element label``: Element number
* ``<node 1>, ..., <node n>``: Node numbers forming the element.


For element 1 the local positions 1, 2, 3 and 4 correspond to mesh labels 3, 4, 2 and 1. The highlighted edge `F1` therefore joins mesh nodes 3 and 4. Use the local face label in a [surface](../surface.md) definition.

## Mass matrix in dynamic analyses

In dynamic analyses the mass matrix of an element is the consistent one, $\mathbf{M} = \int \rho\,\mathbf{N}^T\mathbf{N}\,\mathrm{d}V$. A sum of $n_{IP}$ dyads $\mathbf{N}\mathbf{N}^T$ has at most the rank $n_{IP}$ per direction: integrated with fewer integration points than the element has nodes, the mass matrix is singular, and the assembled mass of a mesh has modes without mass. In such a mode the system matrix of an implicit dynamic step contains the stiffness only; where the stiffness vanishes (e.g. liquefied soil), the Newton iteration does not converge, also not with small time increments.

Elements whose integration rule has fewer points than nodes therefore integrate their mass matrix with a full rule: reduced integrated quadratic elements (e.g. ``u8-solid-red``, ``u8p4-sat-red``, ``u8u8-red``, ``u20-solid-red``, ``u20p8-sat-red``), one-point elements (e.g. ``u4-solid-red``, ``u3-solid``, ``u4p4-sat-red``) and quadratic triangles and tetrahedra (e.g. ``u6-solid``, ``u6p3-sat``, ``u10-solid-3d``, ``u10p4-sat``). The rule is exact for $\mathbf{N}^T\mathbf{N}$:

Shape | linear | quadratic
--- | --- | ---
triangle | 3 points | 7 points
quadrilateral | 4 points | 9 points
tetrahedron | 4 points | 14 points
hexahedron | 8 points | 27 points

The total mass of the element (density at its integration points) is preserved, axisymmetric elements are weighted with the radius, and the stiffness and all other terms keep the integration rule of the element. The lowest modes of a mesh (e.g. the natural period of a soil column) are practically unchanged; the high-frequency part of the response changes. Elements with a bubble function (MINI elements) are not modified. Until 04.12.2026 the mass matrix of these elements was integrated with their integration points.

<a href="./assets/numbering/connectivity.svg"><img src="./assets/numbering/connectivity.svg" width="85%" style="display: block; margin: auto; max-width: 40em" alt="Local positions and mesh labels on the same quadrilateral"/></a>

```numgeo
*Element, Type=u4-solid 
1, 3, 4, 2, 1
```
