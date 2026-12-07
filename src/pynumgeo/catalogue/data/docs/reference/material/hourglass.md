# Hourglass stiffness:

```numgeo 
*Material, ...
*Hourglass, <Method> = c^HG [, c^fHG]
``` 

Use this command to control the applied artificial stiffness (so called
"Hourglass stiffness") constraining (spurious) hourglass modes
propagating in linear interpolated and reduced integrated elements.
Excitation of these modes may lead to severe mesh distortion, with no
stresses resisting the deformation. In `numgeo` this is done by
modifying the element stiffness matrix $K^e_{IiJj}$ by adding a small
artificial (hourglass) stiffness $K^{HG}_{IiJj}$ to the element that
acts to constrain the hourglass mode [@Belytschko1993; @Belytschko2013]:


$K^e_{IiJj}  = K^{e,1Pt}_{IiJj} + \kappa^{HG} \text{d}\Omega^e \sum^{\alpha} \gamma_{\alpha I} \gamma_{\alpha J} \delta_{ij}$
    

where $K^{e,1Pt}_{IiJj}$ is the conventional element stiffness matrix
evaluated at one integration point (located in the centre of the
element). $\kappa^{HG} > 0$ is a numerical parameter that controls the
stiffness of the hourglass resistance and can be chosen arbitrarily.
However, its magnitude has to be selected such that the parameter avoid
hour-glassing but at the same time does not influence the solution of
the problem. Since the parameter $\kappa^{HG}$ is not a true material
constant, it must be normalized to provide approximately the same degree
of stabilization for any geometry and material properties
[@Belytschko1993]. In `numgeo` two methods for the calculation of
$\kappa^{HG}$ are implemented, namely the `Stiffness` version and the
`Scaling` version:

-   `Method = Stiffness`: For the stiffness
    method, `numgeo` requires the user to prescribe directly the
    stiffness which should be applied prevent hourglass modes:

    $\kappa^{HG} = c^{HG} \frac{\partial N_I}{\partial x_i} \frac{\partial N_I}{\partial x_i}$

    The user should provide `numgeo` with a meaningful value for
    $c^{HG}$, which now represents a stiffness. The choice of $c^{HG}$
    however is not trivial, especially if nonlinear (inelastic)
    materials are modelled.
  
    Example single-phase material:
    `*Hourglass, Stiffness = 1000.`
  
    Example two-phase material:
    `*Hourglass, Stiffness = 1000., 10.`

-   `Method = Scaling` (single-phase material):
    For the scaling method an incremental shear modulus $G^\Delta_{el}$
    of an equivalent linear elastic material is computed based on the
    deviatoric parts of the current stress and strain increments
    $\Delta \sigma_{ij}^* = \Delta \sigma_{ij} - \Delta \sigma_{ii}/3$
    and
    $\Delta \varepsilon_{ij}^* = \Delta \varepsilon_{ij} - \Delta \varepsilon_{ii}/3$,
    respectively:

    $G^\Delta_{el} = \frac{1}{2} \sqrt{ \dfrac{ \frac{1}{2} \sum_{i=1}^3 \sum_{j=1}^3 \Delta \sigma_{ij}^* \Delta \sigma_{ij}^* }{ \frac{1}{2} \sum_{i=1}^3 \sum_{j=1}^3 \Delta\varepsilon_{ij}^* \Delta \varepsilon_{ij}^*}} = \frac{1}{2} \sqrt{ \dfrac{\sum_{i=1}^3 \sum_{j=1}^3 \Delta \sigma_{ij}^* \Delta \sigma_{ij}^* }{\sum_{i=1}^3 \sum_{j=1}^3 \Delta \varepsilon_{ij}^* \Delta \varepsilon_{ij}^*}}$

    The hourglass stiffness $\kappa^{HG}$ is then computed based on the
    following equation:
  - 
    $
        	  \kappa^{HG} = c^{HG} G^\Delta_{el} \frac{\partial N_I}{\partial x_i} \frac{\partial N_I}{\partial x_i}$

    $c^{HG}$ takes here the role of a dimensionless scaling factor for
    the hourglass stiffness. The user has to provide `numgeo` with a
    value for $c^{HG}$.


    Example single-phase material:
    `*Hourglass, Scaling = 0.1`

-   `Method = Scaling` (two-phase material): For a
    two-phase material, an additional hourglass scaling parameter
    $c^{f,HG}$ has to be given by the user. Contrary to the scaling
    parameter associated with the solid phase $c^{HG}$, the scaling
    factor $c^{f,HG}$ is associated with the fluid phase. The fluid
    hourglass stiffness $\kappa^{f,HG}$ is computed based on the bulk
    modulus of the fluid phase $K^f$:

    $\kappa^{f,HG} = c^{f,HG} K^f \frac{\partial N_I}{\partial x_i} \frac{\partial N_I}{\partial x_i}$

    The user has to provide `numgeo` with a value for $c^{f,HG}$.
  
    Example two-phase material:
    `*Hourglass, Scaling = 0.1, 0.01`

If the keyword is not given for a material, no hourglass stiffness is applied to its elements. Elements
with reduced integration then have no resistance against hourglass modes.

## Hourglass shape vectors

The hourglass shape vectors $\gamma_{\alpha I}$ of mode $\alpha$ and node $I$ follow Flanagan and Belytschko [@Flanagan1981]:

$$
\gamma_{\alpha I} = \frac{1}{n^{nodes}} \left( h_{\alpha I} - \sum_{k} \Big( \sum_{J} h_{\alpha J}\, x_{kJ} \Big) B_{Ik} \right)
$$

with the number of nodes $n^{nodes}$ of the element, the hourglass base vectors $h_{\alpha I}$ (one mode $(1,-1,1,-1)$ for the 4-node quadrilateral, four modes for the 8-node hexahedron), the nodal coordinates $x_{kJ}$ and the gradient operator $B_{Ik}$ of the element (node $I$, direction $k$, see below). The hourglass shape vectors are orthogonal to every linear displacement field,

$$
\sum_I \gamma_{\alpha I} = 0, \qquad \sum_I \gamma_{\alpha I}\, x_{kI} = 0 ,
$$

for every shape of the element. A homogeneous deformation and a rigid body motion therefore cause no hourglass force, and the solution of a problem with homogeneous strain (patch test) does not depend on $c^{HG}$. For parallelograms and parallelepipeds $\gamma_{\alpha I} = h_{\alpha I} / n^{nodes}$.

The factor $\frac{\partial N_I}{\partial x_i} \frac{\partial N_I}{\partial x_i}$ of the equations above is evaluated with the same operator, $B_{Ik} B_{Ik}$ (sum over the nodes and the directions), and $\text{d}\Omega^e$ is the volume of the element.

## Elements with one integration point

The strain of the linear quadrilaterals and hexahedra with one integration point is the mean strain of the element (uniform strain formulation [@Flanagan1981]). The gradient operator is the mean gradient of the shape functions,

$$
B_{Ik} = \frac{1}{\Omega^e} \int_{\Omega^e} \frac{\partial N_I}{\partial x_k}\, \text{d}\Omega ,
$$

with the volume $\Omega^e$ of the element. With axial symmetry ($\text{d}\Omega = 2 \pi r\, \text{d}A$) the hoop strain is $\varepsilon_{\theta} = \sum_I c_I\, u_{rI}$ with $c_I = \int N_I\, \text{d}A / \int r\, \text{d}A$. With this operator a state of constant stress is in equilibrium for every shape of the element. For the plane quadrilateral the mean gradient is identical to the gradient at the element centre. For the axisymmetric quadrilateral (also for rectangles, because of the weight $r$) and for hexahedra which are not parallelepipeds it is not.

Consistent with this operator,

-   nodal values are interpolated to the integration point of the axisymmetric quadrilateral with the volume mean of the shape functions, $\bar{N}_I = \frac{1}{\Omega^e} \int_{\Omega^e} N_I\, \text{d}\Omega$ (body forces, inertia, pore fluid pressures). The coordinates of the integration point remain those of the element centre.
-   distributed loads on the edges of axisymmetric elements with one integration point (quadrilaterals and linear triangles) are integrated with two integration points.

!!! note
    In earlier versions the hourglass shape vectors were orthogonal to linear displacement fields only for parallelograms and parallelepipeds, the axisymmetric quadrilateral and the hexahedron used the gradient at the element centre, and edge loads of axisymmetric elements with one integration point were integrated with one point. Results change for

    -   models with `*Hourglass` and quadrilaterals which are not parallelograms or hexahedra which are not parallelepipeds,
    -   axisymmetric models with quadrilaterals with one integration point,
    -   axisymmetric models with distributed edge loads on elements with one integration point (quadrilaterals and linear triangles),
    -   three-dimensional models with hexahedra with one integration point which are not parallelepipeds.

    Plane models with parallelograms are not affected.
