# Surface

This keyword is used to define a surface containing element edges or faces. 

```numgeo 
*Surface, Type = <surf type>, Name = <surface name>
<set name>, [<face number>]
``` 

- `Name = <surface name>`: Set this parameter equal to the name of the surface. This parameter is mandatory.

- `Type = <surf type>` specifies if the surface definition is **node based** or **element based**:

    - `Type = node`: 
    
        The `<set name>` has to be a predefined [node set](./nset.md). The definition of a `<face number>` is not required. numgeo will automatically find all element surfaces defined by the nodes in the specified node set. For this, it is necessary that the node set is (topologically) continuous; see also *Figure 1*.

        <p align="center">
            <img src="./assets/surface-nset.webp" width=100%/><br>
            <em> Figure 1: Examples of node-based surfaces. Top: correct surface definitions, Bottom: wrong surface definitions (nset-1 is not continuous). </em>
        </p>

    - `Type= element`: 
    
        The `<set name>` has to be a predefined [element set](./elset.md). The definition of a `<face number>` is required. The face number has to be given as e.g. `F4` or `S4` in case the fourth element faces are assigned to the surface.

Both surface definitions can be used further in the definition of contact pairs (see [*Contact pair](./contacts/contact-pair.md)) or distributed surface loads (see [*DSload](./boundary-conditions/dsload.md)).

Surfaces can contain continuum faces, [plane beam faces](#plane-beam-faces) or [shell faces](./element/elements-shell.md). A shell element has the two faces `F1` (the side into which the normal of the element points) and `F2` (the opposite side). A surface can take `F1` of some and `F2` of other shell elements, e.g. for a wall whose elements do not have the same orientation. Surfaces with faces of shell elements can be loaded with [`*Dsload`](./boundary-conditions/dsload.md#shell-elements) (labels `P`, `X`, `Y`, `Z`) and can be the master surface of a three-dimensional contact pair with `discretisation=IPS` ([`*Contact pair`](./contacts/contact-pair.md#shell-elements-as-master-surface)); other contact pairs cannot be defined on them. Node-based surfaces must not cover shell elements, since the loaded side of a shell cannot be derived from its nodes. numgeo stops with an error message in these cases. Shell elements are coupled to a continuum with [`*Embedded region, interaction-surface, section=plate`](./embedded-regions/interaction-surface-plate.md).

## Plane beam faces

For a plane `U2-BEAM` or `U3-BEAM`, define an element-based surface. Looking from end node 1 to end node 2, `F1` lies on the right and `F2` on the left. Both lie on the axis. The ordered nodes are (1, 2) and (2, 1) for the linear beam and (1, 2, 3) and (2, 1, 3) for the quadratic beam. Node 3 is the midpoint. For a beam directed **downwards**, the pit to its right on the drawing (positive global x) is on `F2`.

```numgeo
*Surface, type=element, name=PIT_SIDE
WallDown, F2
```

Use a separate surface for each [IPS beam master](contacts/contact-pair.md#plane-beam-elements-as-master-surface). The orientation also selects the direction of [hydrostatic pressure](boundary-conditions/dsload.md#hydrostatic-and-triangular-pressure). A node set alone cannot distinguish the two sides: numgeo stops if `HP` acts on a node-based surface which covers a beam. Beam faces carry `HP` and the global-direction ground springs only, see [`*Dsload`](boundary-conditions/dsload.md).
