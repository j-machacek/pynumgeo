# Three-phase porous solid elements (u-p-p elements) 

<p align="center">
  <img src="./assets/elements-upp.jpg" width=45%/><br>
</p>

These elements are implemented for simulating the response of a three-phase solid-fluid fully coupled material, based on Theory of Porous Media. The porous medium is assumed to be composed of one solid phase (e.g. the grain skeleton) and two pore-fluids (e.g. water and air). The following elements correspond to the **"full" formulation**, where both pore-fluids can be controlled

In the "full" formulation of the three-phase elements both pore-fluids are discretized at the nodes of the element. Thus, each node has 4 degrees of freedom in 2D, the solid displacements $u_1$ and $u_2$ as well as the pore-fluid pressures $p^w$ and $p^a$, and 5 degrees of freedom in 3D ($u_1$, $u_2$, $u_3$, $p^w$, $p^a$). The capillary pressure is calculated using $p^c=p^a-p^w$. The balance equations and their discretisation are given in the [Theory Manual](../../theory/elements/upp.md). The following elements are available:

## 2D Elements

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Interpolation Order** | **nIP*** | **Remarks**  
---|---|---|---|---|---|---                                         
``u6pp3``        | 2D            | triangle       | 6              | quadratic                    | 3             | (1), (2)          
``u8pp4``        | 2D            | rectangle      | 8              | quadratic                    | 9             | (1), (2)   

## Axisymmetric Elements  

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Interpolation Order** | **nIP*** | **Remarks**  
---|---|---|---|---|---|---                                
``u6pp3-ax``     | axisym.       | triangle       | 6              | quadratic                    | 3             | (1), (2)          
``u8pp4-ax``     | axisym.       | rectangle      | 8              | quadratic                    | 9             | (1), (2)          

## 3D Elements

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Interpolation Order** | **nIP*** | **Remarks**  
---|---|---|---|---|---|---
``u10pp4``       | 3D            | tetrahedron    | 10             | quadratic                    | 4             | (1), (2), (3)          
``u20pp8``       | 3D            | brick          | 20             | quadratic                    | 27            | (1), (2), (3)          

## Remarks 

\*   |  **nIP** = number of integration points
---|---
(1) | Due to the full integration, the element will behave badly for isochoric material behavior. This shortcoming is more pronounced for linear interpolated elements and less pronounced for quadratic interpolated ones.
(2) | Taylor-Hood formulation: The solid displacements $u$ are interpolated using quadratic shape functions, whereas the pore-fluid pressures $p^w$ and $p^a$ are interpolated using linear shape functions.
(3) | The vertical axis is $z$, as for the default initial conditions in 3D. Distributed fluxes (``FLOW-W``, ``DRAINAGE-W``) act on the corner nodes of the face. Compliant base boundaries and ground springs are not available for these elements (error message).

Notice that these elements require the definition of a three-phase material (``*Material,..., Phases=3``), as described in [*Material](../material/index.md). In addition, a saturation-suction relation and relative permeability models have to be prescribed.

The elements are verified in [u-p-p elements in 2D and 3D](../../benchmark/three-phase-flow/upp-verification.md); an application is the [air flow through dry sand](../../benchmark/three-phase-flow/kammerer-air-flow.md).









	

