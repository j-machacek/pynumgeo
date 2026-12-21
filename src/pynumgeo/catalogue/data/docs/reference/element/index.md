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

* ``bi-quadratic``: Transforms serendipity elements to full bi-quadratic elements. This keyword is optional.
* ``element label``: Element number
* ``<node 1>, ..., <node n>``: Node numbers forming the element.


For element 1 the local positions 1, 2, 3 and 4 correspond to mesh labels 3, 4, 2 and 1. The highlighted edge `F1` therefore joins mesh nodes 3 and 4. Use the local face label in a [surface](../surface.md) definition.

<a href="./assets/numbering/connectivity.svg"><img src="./assets/numbering/connectivity.svg" width="85%" style="display: block; margin: auto; max-width: 40em" alt="Local positions and mesh labels on the same quadrilateral"/></a>

```numgeo
*Element, Type=u4-solid 
1, 3, 4, 2, 1
```
