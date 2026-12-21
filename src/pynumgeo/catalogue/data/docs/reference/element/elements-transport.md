# Saturated soil with transport (u–p–c)

The solid displacement `u`, pore water pressure `PW` and concentration `CC` use the same interpolation order. All three are independent at every node, including each edge midpoint of the quadratic elements.

=== "2D and axisymmetric"

    <a href="./assets/numbering/transport-2d.svg"><img src="./assets/numbering/transport-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Concentration, pore pressure and displacement on triangles and quadrilaterals"/></a>

=== "3D"

    <a href="./assets/numbering/transport-3d.svg"><img src="./assets/numbering/transport-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="Eight-node transport element and its six faces"/></a>

## Element labels

| Element | Model | Nodes | Integration points |
|---|---|---:|---:|
| `u3p3c3-sat-stab` | 2D | 3 | 1 |
| `u3p3c3-sat-stab-ax` | Axisymmetric | 3 | 1 |
| `u4p4c4-sat-stab` | 2D | 4 | 4 |
| `u4p4c4-sat-stab-red` | 2D | 4 | 1 |
| `u4p4c4-sat-stab-ax-red` | Axisymmetric | 4 | 1 |
| `u6p6c6-sat-stab` | 2D | 6 | 3 |
| `u6p6c6-sat-stab-ax` | Axisymmetric | 6 | 3 |
| `u8p8c8-sat-stab` | 2D | 8 | 9 |
| `u8p8c8-sat-stab-ax` | Axisymmetric | 8 | 9 |
| `u8p8c8-sat-3d-stab-red` | 3D | 8 | 1 |
