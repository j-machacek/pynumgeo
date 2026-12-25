# FPL stabilisation

```numgeo
*Material, ...
*FPL-stabilisation [, formulation = tensor | scalar]
alpha_fpl
```

Use this command to control the stabilisation of the pore water pressure in

- the stabilised u-p elements for [saturated soils](../element/elements-up-sat.md#stabilized-first-order-elements) and [partially saturated soils](../element/elements-up.md#stabilized-equal-order-elements), and
- the [pore water pressure elements](../element/elements-p.md).

`alpha_fpl` is the stabilisation factor $\alpha^{FPL}$. If the keyword is not defined, the stabilisation tensor described below is used with $\alpha^{FPL}=1$.

For these elements the conservation of mass of the free water is enhanced by a stabilisation term $f^{wf,\text{stab}}_K$, a modified version of the Fluid-Pressure-Laplacian (FPL) stabilisation [@Brezzi1984] for unsaturated materials [@truty2006]. It acts on the rate of the pore water pressure and vanishes in a steady state.

## Stabilisation tensor (default)

$$
f^{wf,\text{stab}}_K = \alpha^{FPL} \int_\mathfrak{B}  \dfrac{\partial N_K^p}{\partial x_i} \, T_{ij} \, \dfrac{\partial N_L^p}{\partial x_j}  \, \dot{p}^{wf}_L \, \mbox{d} v,
\qquad
T_{ij} = \left\langle S \, G_{ij} - \Delta t \, \dfrac{k^{wf} K_{ij}^{ref}}{\mu^{wf}} \right\rangle^{+}.
$$

**Therein are:**

- $G_{ij}$ the element length tensor, built from the $n_c$ corner nodes $x^a$ of the element and their mean $\bar{x}$:

    $$
    G_{ij} = \dfrac{c_G}{f_e^2} \sum_{a=1}^{n_c} \left(x^a_i - \bar{x}_i\right)\left(x^a_j - \bar{x}_j\right),
    $$

    with $c_G = 1$ for quadrilaterals, $1/2$ for hexahedra, $3/2$ for triangles and $6/5$ for tetrahedra. $f_e = 2$ if the pore water pressure is interpolated quadratically (distance of the nodes), otherwise $f_e = 1$. A rectangle with the edge lengths $h_x$ and $h_y$ parallel to the axes has $G = \mathrm{diag}(h_x^2, h_y^2)$: every direction gets the extent of the element in this direction as element length. The direction of the flow does not have to be estimated and the term does not depend on the orientation of the mesh.

- $S$ the storage coefficient

    $$
    S = \dfrac{\left(S^w\right)^2}{4 M} + \dfrac{c}{6},
    $$

    with the degree of saturation $S^w$, the constrained modulus $M$ of the material (approximated from the current material tangent stiffness $\frac{\partial \sigma_{ij}}{\partial \varepsilon_{kl}}$ assuming incremental linear elasticity) and the storage capacity of the pore water $c=\frac{\varphi^{wf}}{\bar{K}^{wf}} + \frac{\partial \varphi^w}{\partial \bar{p}^{w}}$. The pore water pressure elements use $S = c/6$.

- $\Delta t$ the time increment, $k^{wf}$ the relative permeability, $K_{ij}^{ref}$ the permeability and $\mu^{wf}$ the dynamic viscosity of the pore water.

- $\langle \cdot \rangle^{+}$ the positive part of a symmetric tensor: its negative principal values are set to zero. In a direction with the element length $h$ the term is therefore active as long as the time increment is smaller than the critical one, $\Delta t < S h^2 \mu^{wf} / (k^{wf} K^{ref})$, and vanishes for larger time increments. For a rigid soil skeleton this limit is the critical time increment $\Delta t_{\text{unsat}}$ of the [critical time step](../../theory/solution-method/critical-time-step.md#criteria-for-critical-time-increments).

- $\alpha^{FPL}$ the stabilisation factor, $0 \leq \alpha^{FPL} \leq 1$. With $\alpha^{FPL} = 1$ (default), linear elements and one-dimensional flow, the storage matrix of the pore water is replaced by the lumped one and the flow term is evaluated with the pore water pressure of the last increment, as long as the time increment is below the critical one. This removes the oscillations of the pore water pressure near draining boundaries. The term is not a diffusion of the pore water pressure: it acts on its rate, and its error is of second order in the element length, like the error of the elements without stabilisation. Smaller values allow oscillations again; $\alpha^{FPL} = 0$ switches the stabilisation off.

$S$ and $k^{wf}$ are taken from the last accepted increment. The stabilisation tensor is therefore constant during the iterations of an increment and the term is linear in the pore water pressure. $S$ can be requested as element output variable `FPL-STORAGE`.

!!! note
    Earlier versions used the scalar formulation with $\alpha^{FPL}=0.1$ if the keyword was not defined. Results of models with the elements listed above change. The earlier behaviour is obtained with

    ```numgeo
    *FPL-stabilisation, formulation = scalar
    0.1
    ```

## Scalar formulation

With `formulation = scalar` the stabilisation tensor is replaced by a scalar stabilisation factor $\kappa^{FPL}$,

$$
f^{wf,\text{stab}}_K = \int_\mathfrak{B}  \dfrac{\partial N_K^p}{\partial x_i}  \kappa^{FPL}    \dfrac{\partial N_L^p}{\partial x_i}  \dot{p}^{wf}_L \mbox{d} v,
\qquad
\kappa^{FPL} = \alpha^{FPL} \left(\dfrac{\left(S^w l_e\right)^2}{4 M} + \dfrac{l_e^2 c}{6} - \dfrac{\Delta t k}{\rho^w g}\right),
$$

with $\kappa^{FPL} \geq 0$ and

- $l_e$ the characteristic element length (approximated as the longest distance of the first node of the element to its other nodes),

- $k$ the representative hydraulic conductivity [@truty2001] $k = \frac{p^w_{,i}}{\parallel p^w_{,i}\parallel} \frac{k^{wf} K_{ij}^{ref}}{\mu^{wf}} \frac{p^w_{,j}}{\parallel p^w_{,j}\parallel}$,

- $S^w$, $M$, $c$ and $k^{wf}$ of the current iteration.

The scalar formulation uses one element length for all directions. In elements which are long perpendicular to the flow the diffusion is overestimated by the square of the aspect ratio, in elements with an aspect ratio near one $\alpha^{FPL}=0.1$ does not remove the oscillations. It is kept for the comparison with earlier results.

---

## References
