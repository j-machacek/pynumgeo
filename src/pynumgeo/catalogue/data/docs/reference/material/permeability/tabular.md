#Tabular

The input lines for a table of the relative permeabilities take the following form:

	*Relative permeability = Tabular
	Se_1, k^w_1, k^a_1
	Se_2, k^w_2, k^a_2
	...

One data line per point: the effective degree of saturation $S_e$ (-), the relative permeability of the pore water $k^w$ (-) and that of the pore air $k^a$ (-). The water and the air permeability are given independently of each other, e.g. laws fitted separately to measurements, as in the back-calculation of [Touma & Vauclin](../../../benchmark/three-phase-flow/touma-vauclin.md).

The table has to fulfil these conditions; otherwise numgeo stops with an error message:

* three values per data line and at least two data lines;
* $S_e$ in strictly increasing order, from $S_e=0$ in the first to $S_e=1$ in the last data line;
* $0 < k^w \le 1$ and $0 < k^a \le 1$: instead of zero, give the minimum relative permeability. The table contains the minimum relative permeabilities; there are no separate parameters $k^\beta_{min}$;
* $k^w$ does not decrease and $k^a$ does not increase with $S_e$.

Between two points $i$ and $i+1$, $\ln k^\beta$ is interpolated linearly in $S_e$ (log-linear interpolation, $\beta=\{w,a\}$):

$$
k^\beta(S_e) = k^\beta_i \exp\left(m^\beta_i\,(S_e-S_{e,i})\right), \qquad m^\beta_i = \frac{\ln\left(k^\beta_{i+1}/k^\beta_i\right)}{S_{e,i+1}-S_{e,i}}, \qquad S_{e,i} \le S_e \le S_{e,i+1}
$$

The relative permeability may therefore span several orders of magnitude between two points. Unlike the other models, the values at $S_e=1$ (pore water) and $S_e=0$ (pore air) are taken from the table, not set to one.

The derivative $dk^\beta/dS_e = m^\beta_i\,k^\beta$ is used like the derivatives of the other models; it enters the element matrix only with [`*Hydraulic iteration = Newton`](../hydraulic/index.md). It changes stepwise at the points of the table. Where the relative permeability changes by orders of magnitude, e.g. for the pore air close to $S_e=1$, use more points: the Touma & Vauclin benchmark uses 270 points (201 equidistant and 69 more towards $S_e=1$), which reproduce the closed-form laws within 0.19 % (pore water) and 0.72 % (pore air).

Example:

```numgeo
*Relative permeability = Tabular
0.0, 1.0e-6, 1.0
0.5, 1.0e-2, 0.2
0.8, 0.2, 2.0e-2
1.0, 1.0, 1.0e-6
```
