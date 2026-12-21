# Water flow (p)

The only nodal unknown is the pore water pressure `PW`. In a quadratic triangle or quadrilateral, include the edge midpoint when prescribing pressure along the entire edge. For example, `F2` of `P6` contains nodes 2, 3 and 5.

<a href="./assets/numbering/flow-2d.svg"><img src="./assets/numbering/flow-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Local nodes and boundary edges of the P3, P6, P4 and P8 flow elements"/></a>

## Element labels

| Element | Model | Nodes | Integration points |
|---|---|---:|---:|
| `p3` | 2D | 3 | 3 |
| `p6` | 2D | 6 | 3 |
| `p4` | 2D | 4 | 4 |
| `p8` | 2D | 8 | 9 |

See [unsaturated flow](../../theory/solution-method/unsaturated-flow.md) and [FPL stabilisation](../material/fpl-stabilisation.md).
