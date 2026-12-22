# Robin

```numgeo
*Robin [, type=moving-hydrostatic]
<node set name>, <dof>, <value> [, <penalty>]
```

This command connects a degree of freedom of all nodes of a node set to a prescribed value through a linear spring (penalty). Unlike [`*Boundary`](./boundary.md), it does not remove the degree of freedom from the system of equations: the node may deviate from the prescribed value, depending on the penalty. It is possible to define more than one `*Robin` command per step and several data lines per command. The conditions are only active in the step for which they are defined.

At each node $i$ of the node set, the nodal force

$$
\begin{equation}
f_i = k_\mathrm{p}\,\left(\bar{u} - u_i\right)
\end{equation}
$$

is applied, where $\bar{u}$ is the prescribed value, $u_i$ the current total value of the degree of freedom and $k_\mathrm{p}$ the penalty. For a pore pressure, $f_i$ is a volume of fluid per time that flows into the soil (positive) or out of it (negative).

- `<node set name>` = name of the node set to which the condition is applied
- `<dof>` = the degree of freedom to be constrained, e.g. `u1`, `u2`, `u3`, `pw` or `pa`. It has to be active at all nodes of the node set. The temperature `tt` is not available, use the [film condition](./dload.md#film-condition) instead.
- `<value>` = prescribed value $\bar{u}$
- `<penalty>` = penalty $k_\mathrm{p}$ **per node**, for a displacement in units of force per length (e.g. kN/m), for a pore pressure in units of volume per time and pressure (e.g. $\mathrm{m^3/(s\,kPa)}$). Optional, the default is $10^{10}$.

!!! note " "

    * The prescribed value acts with its full magnitude from the beginning of the step. `*Robin` does not support an [amplitude](../amplitude.md): the options `amplitude`, `ramp` and `instant` are ignored.

    * The penalty refers to a node, not to an area. To represent an elastic bedding with the modulus of subgrade reaction $k_s$, multiply $k_s$ by the area assigned to each node, or use the [springs of `*Dsload`](./dsload.md#springs), which are defined per area.

    * The nodal force $f_i$ is an external force. It is not part of the reactions `RF`, `RPW` and `RPA`.

---------------

## 1. Displacements

The penalty of a displacement is the stiffness of an elastic support. A penalty that is large compared with the stiffness of the adjacent elements enforces the prescribed value; a smaller penalty yields a flexible support.

Example: elastic support of the nodes `bottom` with 500 kN/m per node in vertical direction (units kN and m):

```numgeo
*Robin
bottom, u2, 0.0, 500.0
```

## 2. Pore water and pore air pressure

For `pw` and `pa`, `*Robin` describes a **leakage boundary**: the fluid flows through a thin layer of low permeability (e.g. the clogged bed of a river, a sealing membrane) which is not modelled with elements. The value is the pressure on the outer side of the layer, the nodal inflow is proportional to the pressure difference across the layer. The penalty per node is

$$
\begin{equation}
k_\mathrm{p} = \frac{K_\mathrm{l}}{\mu\,d_\mathrm{l}}\,A_i
\end{equation}
$$

with the permeability $K_\mathrm{l}$ and the thickness $d_\mathrm{l}$ of the layer, the dynamic viscosity $\mu$ of the fluid and the area $A_i$ assigned to the node (length times 1 m in plane strain, full circumference in axisymmetric models). For elements with a linear interpolation of the pore pressure (e.g. `u4p4-sat`, `u8p4-sat`), $A_i$ is half of the area of each adjacent edge. For a quadratic interpolation (e.g. `p8`, `u8p8-sat-stab`), it is 1/6 of the edge for a corner node and 4/6 for a mid-side node.

With a penalty that is large compared with the hydraulic conductance $K A/(\mu L)$ of the adjacent elements ($K$ permeability, $A$ area of the flow per node, $L$ element size), the value is prescribed at the node.

!!! note " "

    * To prescribe a value, a penalty of $10^3$ to $10^6$ times the conductance is suitable. In a one-dimensional flow with two nodes on the boundary, a factor of $10^3$ between the penalty per node and the conductance of the element gives a deviation of 0.05 % of the pressure difference.

    * Specify the penalty. The default of $10^{10}$ can prevent the convergence, since it exceeds the conductance of soils by many orders of magnitude (units kN, m, s).

    * The gravity in the layer is neglected: the value refers to the elevation of the node. If the nodes have different elevations, define one data line per elevation or use [`type=moving-hydrostatic`](#3-moving-hydrostatic).

    * The condition acts in both directions. For a surface which only drains, use the [drainage condition](./dsload.md#drainage-seepage-condition).

Example: river bed with the water pressure 20 kPa and a clogged layer of 0.2 m thickness with the permeability $10^{-14}$ $\mathrm{m^2}$. The nodes `bed` have a spacing of 1 m, the two nodes `bed-ends` belong to one edge only. With $\mu = 10^{-6}$ kPa s, the penalty is $10^{-14}/(10^{-6}\cdot 0.2) = 5\cdot 10^{-8}$ $\mathrm{m^3/(s\,kPa)}$ per $\mathrm{m^2}$ of the bed (units kN, m and s):

```numgeo
*Robin
bed, pw, 20.0, 5.0e-8
bed-ends, pw, 20.0, 2.5e-8
```

---------------

## 3. Moving Hydrostatic

If `type=moving-hydrostatic` is used, the prescribed value is a hydrostatic distribution with a zero-level that changes with time. The command takes the form:

```numgeo
*Robin, type=moving-hydrostatic
<node set name>, <dof>, <dir>, <slope>, <zero-level 0>, <t0>, <zero-level 1>, <t1> [, <penalty>]
```

- `<dir>` = direction of the distribution in global coordinates (x=1, y=2, z=3)
- `<slope>` = slope of the hydrostatic distribution, e.g. the unit weight of water for the pore water pressure
- `<zero-level 0>` = coordinate of the initial zero-level at time `t0`
- `<t0>` = initial time `t0` (step time)
- `<zero-level 1>` = coordinate of the final zero-level at time `t1`
- `<t1>` = final time `t1` (step time)
- `<penalty>` = penalty, see above

The prescribed value of a node with the coordinate $x$ in the direction `<dir>` is $\bar{u} = \mathrm{slope}\cdot\left(z(t) - x\right)$ with the current zero-level $z(t)$. The zero-level varies linearly between `t0` and `t1`. For times smaller than `t0` it is `<zero-level 0>`, for times larger than `t1` it is `<zero-level 1>`.

!!! note " "

    The condition is only active at nodes with $\bar{u} \geq 0$. For a positive slope, the nodes above the zero-level are released, as with [`*Boundary-Flexible, type=moving-hydrostatic`](./flexible-boundary.md#2-moving-hydrostatic).

Example: the water level at the nodes `upstream` rises from 1 m to 3 m within the first 10000 s of the step (units kN, m and s):

```numgeo
*Robin, type=moving-hydrostatic
upstream, pw, 2, 10.0, 1.0, 0.0, 3.0, 1.0e4, 1.0
```
