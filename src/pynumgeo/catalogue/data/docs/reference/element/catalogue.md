# Element catalogue

Select a drawing to see the local node and face numbers. Labels in the same row share a layout. Axisymmetric and reduced-integration variants retain the same local numbering.

Node colours identify independent fields. Every displacement node of a Taylor–Hood element carries `u`. Only its corner nodes also carry an independent pressure. A dashed circle marked `b` is an internal bubble condensed within the element. Omit it from the connectivity.

| Symbol | Independent field |
|---|---|
| `u` | Solid displacement (`U1`, `U2` and, in 3D, `U3`) |
| `w` | Water displacement (`W1`, `W2` and, in 3D, `W3`) |
| `r` | Rotation (`R3` in 2D, `R1`, `R2`, `R3` in 3D) |
| `PW`, `PA` | Pore water and pore air pressure |
| `TT` | Temperature |
| `JJ` | Volume ratio |
| `PM` | Mean pressure |
| `CC` | Concentration |

For a [surface](../surface.md), `F1`, `F2` and so on are local face labels. The small 3D face drawings start with the first corner at the lower left. Read corners counter-clockwise, then edge nodes in the same direction, then the face centre.

## Trusses

[Element reference](elements-u-truss.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/truss-2d.svg">2D · Line · 2</a> | `u2-truss` |
| <a href="./assets/numbering/truss-2d.svg">2D · Line · 3</a> | `u3-truss` |
| <a href="./assets/numbering/truss-3d.svg">3D · Line · 2</a> | `u2-truss-3d` |
| <a href="./assets/numbering/truss-3d.svg">3D · Line · 3</a> | `u3-truss-3d` |

## Beams

[Element reference](elements-beam.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/beam-2d.svg">2D · Line · 2</a> | `u2-beam` |
| <a href="./assets/numbering/beam-2d.svg">2D · Line · 3</a> | `u3-beam` |
| <a href="./assets/numbering/beam-3d.svg">3D · Line · 2</a> | `u2-beam-3d` |
| <a href="./assets/numbering/beam-3d.svg">3D · Line · 3</a> | `u3-beam-3d` |

## Shells

[Element reference](elements-shell.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/shell.svg">3D · Triangle · 3</a> | `u3-shell` |
| <a href="./assets/numbering/shell.svg">3D · Quadrilateral · 4</a> | `u4-shell` |
| <a href="./assets/numbering/shell.svg">3D · Triangle · 6</a> | `u6-shell` |
| <a href="./assets/numbering/shell.svg">3D · Quadrilateral · 8</a> | `u8-shell` |

## Solid and porous elements

[Element reference](elements-u.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/solid-2d.svg">2D · Quadrilateral · 4</a> | `u4`, `u4-ax`, `u4-ax-red`, `u4-solid`, `u4-solid-red`, `u4-solid-ax`, `u4-solid-ax-red` |
| <a href="./assets/numbering/solid-2d.svg">2D · Quadrilateral · 8</a> | `u8`, `u8-ax`, `u8-ax-red`, `u8-solid`, `u8-solid-red`, `u8-solid-ax`, `u8-solid-ax-red` |
| <a href="./assets/numbering/solid-2d.svg">2D · Triangle · 6</a> | `u6`, `u6-ax`, `u6-solid`, `u6-solid-ax` |
| <a href="./assets/numbering/solid-2d.svg">2D · Triangle · 3</a> | `u3-solid`, `u3-solid-ax` |
| <a href="./assets/numbering/solid-3d.svg">3D · Hexahedron · 8</a> | `u8-solid-3d`, `u8-solid-3d-red` |
| <a href="./assets/numbering/solid-3d.svg">3D · Tetrahedron · 4</a> | `u4-solid-3d` |
| <a href="./assets/numbering/solid-3d.svg">3D · Tetrahedron · 10</a> | `u10-solid-3d` |
| <a href="./assets/numbering/solid-3d.svg">3D · Hexahedron · 20</a> | `u20-solid`, `u20-solid-red` |
| <a href="./assets/numbering/solid-3d.svg">3D · Hexahedron · 27</a> | `u27-solid`, `u27-solid-red` |

## Mixed solids with volume ratio

[Element reference](elements-mixed.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/volume-2d.svg">2D · Triangle · 3</a> | `u3j3-solid`, `u3j3-solid-ax` |
| <a href="./assets/numbering/volume-mini-2d.svg">2D · Triangle · 3</a> | `u3j3-solid-mini`, `u3j3-solid-mini-ax` |
| <a href="./assets/numbering/volume-2d.svg">2D · Quadrilateral · 4</a> | `u4j4-solid`, `u4j4-solid-ax` |
| <a href="./assets/numbering/volume-mixed-2d.svg">2D · Quadrilateral · 8</a> | `u8j4-solid`, `u8j4-solid-ax` |
| <a href="./assets/numbering/volume-mixed-2d.svg">2D · Triangle · 6</a> | `u6j3-solid-ax`, `u6j3-solid` |
| <a href="./assets/numbering/volume-3d.svg">3D · Tetrahedron · 4</a> | `u4j4-solid-3d` |
| <a href="./assets/numbering/volume-mini-3d.svg">3D · Tetrahedron · 4</a> | `u4j4-solid-mini-3d` |
| <a href="./assets/numbering/volume-mixed-3d.svg">3D · Tetrahedron · 10</a> | `u10j4-solid-3d` |
| <a href="./assets/numbering/volume-3d.svg">3D · Hexahedron · 8</a> | `u8j8-solid-3d` |
| <a href="./assets/numbering/volume-mixed-3d.svg">3D · Hexahedron · 20</a> | `u20j8-solid-3d` |
| <a href="./assets/numbering/volume-mixed-3d.svg">3D · Hexahedron · 27</a> | `u27j8-solid-3d` |

## Mixed solids with mean pressure

[Element reference](elements-mixed.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/mean-2d.svg">2D · Triangle · 3</a> | `u3pmean3-solid`, `u3pmean3-hyper-solid`, `u3pmean3-solid-ax`, `u3pmean3-hyper-solid-ax` |
| <a href="./assets/numbering/mean-mini-2d.svg">2D · Triangle · 3</a> | `u3pmean3-solid-mini`, `u3pmean3-solid-mini-ax` |
| <a href="./assets/numbering/mean-2d.svg">2D · Quadrilateral · 4</a> | `u4pmean4-solid` †, `u4pmean4-solid-ax` † |

† These names are registered but have no active element routine. They cannot be used in an analysis.

## Displacement and temperature

[Element reference](elements-ut.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/thermal-2d.svg">2D · Triangle · 3</a> | `u3t3-solid`, `u3t3-solid-stab`, `u3t3-solid-ax`, `u3t3-solid-stab-ax` |
| <a href="./assets/numbering/thermal-2d.svg">2D · Quadrilateral · 4</a> | `u4t4-solid`, `u4t4-solid-stab`, `u4t4-solid-ax`, `u4t4-solid-stab-ax` |
| <a href="./assets/numbering/thermal-mixed-2d.svg">2D · Triangle · 6</a> | `u6t3-solid`, `u6t3-solid-ax` |
| <a href="./assets/numbering/thermal-mixed-2d.svg">2D · Quadrilateral · 8</a> | `u8t4-solid`, `u8t4-solid-ax` |
| <a href="./assets/numbering/thermal-mixed-2d.svg">2D · Quadrilateral · 9</a> | `u9t4-solid`, `u9t4-solid-ax` |
| <a href="./assets/numbering/thermal-3d.svg">3D · Tetrahedron · 4</a> | `u4t4-solid-3d`, `u4t4-solid-3d-stab` |
| <a href="./assets/numbering/thermal-3d.svg">3D · Hexahedron · 8</a> | `u8t8-solid-3d`, `u8t8-solid-3d-stab` |
| <a href="./assets/numbering/thermal-mixed-3d.svg">3D · Tetrahedron · 10</a> | `u10t4-solid-3d` |
| <a href="./assets/numbering/thermal-mixed-3d.svg">3D · Hexahedron · 20</a> | `u20t8-solid` |
| <a href="./assets/numbering/thermal-mixed-3d.svg">3D · Hexahedron · 27</a> | `u27t8-solid` |

## Saturated soil, u–p

[Element reference](elements-up-sat.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/saturated-mixed-2d.svg">2D · Line · 3</a> | `u3p2-sat` |
| <a href="./assets/numbering/saturated-mini-2d.svg">2D · Triangle · 3</a> | `u3p3-sat-mini`, `u3p3-sat-mini-ax` |
| <a href="./assets/numbering/saturated-mixed-2d.svg">2D · Triangle · 6</a> | `u6p3-sat`, `u6p3-sat-ax` |
| <a href="./assets/numbering/saturated-mixed-2d.svg">2D · Quadrilateral · 8</a> | `u8p4-sat`, `u8p4-sat-red`, `u8p4-sat-ax`, `u8p4-sat-ax-red` |
| <a href="./assets/numbering/saturated-2d.svg">2D · Quadrilateral · 4</a> | `u4p4-sat-ax`, `u4p4-sat`, `u4p4-sat-ax-red`, `u4p4-sat-red`, `u4p4-sat-stab`, `u4p4-sat-stab-red`, `u4p4-sat-stab-ax-red` |
| <a href="./assets/numbering/saturated-mini-2d.svg">2D · Quadrilateral · 4</a> | `u4p4-sat-mini`, `u4p4-sat-mini-ax` |
| <a href="./assets/numbering/saturated-mini-3d.svg">3D · Tetrahedron · 4</a> | `u4p4-sat-3d-mini` |
| <a href="./assets/numbering/saturated-mixed-3d.svg">3D · Tetrahedron · 10</a> | `u10p4-sat` |
| <a href="./assets/numbering/saturated-3d.svg">3D · Hexahedron · 8</a> | `u8p8-sat-3d`, `u8p8-sat-3d-stab-red` |
| <a href="./assets/numbering/saturated-mixed-3d.svg">3D · Hexahedron · 20</a> | `u20p8-sat`, `u20p8-sat-red` |
| <a href="./assets/numbering/saturated-mixed-3d.svg">3D · Hexahedron · 27</a> | `u27p8-sat`, `u27p8-sat-red` |
| <a href="./assets/numbering/saturated-2d.svg">2D · Triangle · 3</a> | `u3p3-sat-stab`, `u3p3-sat-stab-ax` |
| <a href="./assets/numbering/saturated-2d.svg">2D · Triangle · 6</a> | `u6p6-sat-stab`, `u6p6-sat-stab-ax` |
| <a href="./assets/numbering/saturated-2d.svg">2D · Quadrilateral · 8</a> | `u8p8-sat-stab`, `u8p8-sat-stab-ax` |
| <a href="./assets/numbering/saturated-3d.svg">3D · Tetrahedron · 10</a> | `u10p10-sat-stab` |

## Saturated soil with transport, u–p–c

[Element reference](elements-transport.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/transport-2d.svg">2D · Triangle · 3</a> | `u3p3c3-sat-stab`, `u3p3c3-sat-stab-ax` |
| <a href="./assets/numbering/transport-2d.svg">2D · Quadrilateral · 4</a> | `u4p4c4-sat-stab`, `u4p4c4-sat-stab-red`, `u4p4c4-sat-stab-ax-red` |
| <a href="./assets/numbering/transport-2d.svg">2D · Triangle · 6</a> | `u6p6c6-sat-stab`, `u6p6c6-sat-stab-ax` |
| <a href="./assets/numbering/transport-2d.svg">2D · Quadrilateral · 8</a> | `u8p8c8-sat-stab`, `u8p8c8-sat-stab-ax` |
| <a href="./assets/numbering/transport-3d.svg">3D · Hexahedron · 8</a> | `u8p8c8-sat-3d-stab-red` |

## Solid and water displacements, u–U

[Element reference](elements-uU-sat.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/water-2d.svg">2D · Quadrilateral · 4</a> | `u4u4`, `u4u4-red`, `u4u4-ax`, `u4u4-ax-red` |
| <a href="./assets/numbering/water-2d.svg">2D · Quadrilateral · 8</a> | `u8u8`, `u8u8-red`, `u8u8-ax`, `u8u8-ax-red` |
| <a href="./assets/numbering/water-3d.svg">3D · Hexahedron · 8</a> | `u8u8-3d`, `u8u8-3d-red` |
| <a href="./assets/numbering/water-3d.svg">3D · Hexahedron · 20</a> | `u20u20` |

## Two displacements and water pressure, u–p–U

[Element reference](elements-upU-sat.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/coupled-mixed-2d.svg">2D · Triangle · 6</a> | `u6p3u6-sat`, `u6p3u6-sat-ax` |
| <a href="./assets/numbering/coupled-mixed-2d.svg">2D · Quadrilateral · 8</a> | `u8p4u8-sat`, `u8p4u8-sat-red`, `u8p4u8-sat-ax`, `u8p4u8-sat-ax-red` |
| <a href="./assets/numbering/coupled-2d.svg">2D · Quadrilateral · 8</a> | `u8p8u8-sat`, `u8p8u8-sat-ax` |
| <a href="./assets/numbering/coupled-2d.svg">2D · Quadrilateral · 4</a> | `u4p4u4-sat`, `u4p4u4-sat-ax` |
| <a href="./assets/numbering/coupled-mixed-3d.svg">3D · Hexahedron · 20</a> | `u20p8u20-sat` |
| <a href="./assets/numbering/coupled-mixed-3d.svg">3D · Hexahedron · 27</a> | `u27p8u27-sat` |

## Three phases, u–p

[Element reference](elements-up.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/reduced-2d.svg">2D · Triangle · 3</a> | `u3p3`, `u3p3-stab`, `u3p3-stab-ax` |
| <a href="./assets/numbering/reduced-mixed-2d.svg">2D · Triangle · 6</a> | `u6p3`, `u6p3-ax` |
| <a href="./assets/numbering/reduced-2d.svg">2D · Triangle · 6</a> | `u6p6`, `u6p6-stab` |
| <a href="./assets/numbering/reduced-mixed-2d.svg">2D · Quadrilateral · 8</a> | `u8p4`, `u8p4-red`, `u8p4-ax`, `u8p4-ax-red` |
| <a href="./assets/numbering/reduced-2d.svg">2D · Quadrilateral · 8</a> | `u8p8`, `u8p8-ax`, `u8p8-stab`, `u8p8-stab-ax`, `u8p8-stab-ax-red` |
| <a href="./assets/numbering/reduced-2d.svg">2D · Quadrilateral · 4</a> | `u4p4`, `u4p4-red`, `u4p4-ax-red`, `u4p4-ax`, `u4p4-stab`, `u4p4-stab-red`, `u4p4-stab-ax-red`, `u4p4-stab-ax` |
| <a href="./assets/numbering/reduced-3d.svg">3D · Hexahedron · 8</a> | `u8p8-3d-stab`, `u8p8-3d-stab-red` |
| <a href="./assets/numbering/reduced-3d.svg">3D · Tetrahedron · 10</a> | `u10p10-stab` |
| <a href="./assets/numbering/reduced-3d.svg">3D · Hexahedron · 20</a> | `u20p20-stab`, `u20p20-stab-red` |

## Three phases, u–p–p

[Element reference](elements-upp.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/air-mixed-2d.svg">2D · Triangle · 6</a> | `u6pp3`, `u6pp3-ax` |
| <a href="./assets/numbering/air-mixed-2d.svg">2D · Quadrilateral · 8</a> | `u8pp4`, `u8pp4-ax` |
| <a href="./assets/numbering/air-mixed-3d.svg">3D · Tetrahedron · 10</a> | `u10pp4` |
| <a href="./assets/numbering/air-mixed-3d.svg">3D · Hexahedron · 20</a> | `u20pp8` |

## Occluded air

[Element reference](elements-up.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/occluded-mixed-2d.svg">2D · Triangle · 6</a> | `u6p3-ext`, `u6p3-ax-ext` |
| <a href="./assets/numbering/occluded-mixed-2d.svg">2D · Quadrilateral · 8</a> | `u8p4-ext`, `u8p4-red-ext`, `u8p4-ax-ext` |

## Swelling water

[Element reference](elements-up.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/swelling-2d.svg">2D · Quadrilateral · 4</a> | `u4p4-sw`, `u4p4-ax-sw`, `u4p4-red-sw`, `u4p4-ax-red-sw`, `u4p4-stab-sw`, `u4p4-stab-red-sw`, `u4p4-stab-ax-red-sw`, `u4p4-stab-ax-sw` |
| <a href="./assets/numbering/swelling-2d.svg">2D · Quadrilateral · 8</a> | `u8p8-stab-sw`, `u8p8-stab-ax-sw`, `u8p8-stab-red-sw`, `u8p8-stab-ax-red-sw` |
| <a href="./assets/numbering/swelling-2d.svg">2D · Triangle · 3</a> | `u3p3-stab-sw` |
| <a href="./assets/numbering/swelling-mixed-2d.svg">2D · Quadrilateral · 8</a> | `u8p4-sw`, `u8p4-red-sw`, `u8p4-ax-sw`, `u8p4-ax-red-sw` |

## Water flow

[Element reference](elements-p.md)

| Drawing | Element labels |
|---|---|
| <a href="./assets/numbering/flow-2d.svg">2D · Triangle · 3</a> | `p3` |
| <a href="./assets/numbering/flow-2d.svg">2D · Triangle · 6</a> | `p6` |
| <a href="./assets/numbering/flow-2d.svg">2D · Quadrilateral · 4</a> | `p4` |
| <a href="./assets/numbering/flow-2d.svg">2D · Quadrilateral · 8</a> | `p8` |
| <a href="./assets/numbering/flow-3d.svg">3D · Tetrahedron · 4</a> | `p4-3d` |
| <a href="./assets/numbering/flow-3d.svg">3D · Tetrahedron · 10</a> | `p10-3d` |
| <a href="./assets/numbering/flow-3d.svg">3D · Hexahedron · 8</a> | `p8-3d` |
| <a href="./assets/numbering/flow-3d.svg">3D · Hexahedron · 20</a> | `p20-3d` |

## Input aliases

| Alias | Element |
|---|---|
| `C3D20R` | `u20-solid` |
| `C3D20` | `u20-solid` |
| `C3D8R` | `u8-solid-3d-red` |
| `C3D8` | `u8-solid-3d` |
