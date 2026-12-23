# Single phase elements

The solid displacement `u` is independent at every node. The same numbering applies to the porous variants. In 3D the small face drawings give the nodes of each face in local order.

=== "2D and axisymmetric"

    <a href="./assets/numbering/solid-2d.svg"><img src="./assets/numbering/solid-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Linear and quadratic triangles and quadrilaterals"/></a>

=== "3D"

    <a href="./assets/numbering/solid-3d.svg"><img src="./assets/numbering/solid-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="Tetrahedra and hexahedra with all faces and their node numbers"/></a>

The single phase solid elements (denoted by the extension ``solid``) are general purpose elements implemented for simulating the response of a solid material. In addition, a set of porous elements (without ``solid``) exists. These elements account for the porosity of a material on the element level, i.e. the density of the material is a function of void ratio and may change during the simulation due to compaction or expansion. The displacements of the solid are discretised at each node. For the practical application this means that:

* **Solid elements** interpret the assigned density as the density of the continuum (for the geotechnical engineer this means, that e.g. the dry density has to be prescribed). The density remains constant throughout the simulation.
* **Porous elements** on the other hand interpret the prescribed density as the density of the solid grains $\rho^s$. The density of the continuum $\rho$ is calculated based on the assigned porosity $n$ (or void ratio) and $\rho^s$:

    $$
    \rho = (1-n) \cdot \rho^s
    $$

    It is obvious that although $\rho^s$ remains constant during the simulation, $\rho$ changes according to volume changes.

The balance equations and their discretisation are given in the Theory Manual for the [solid elements](../../theory/elements/solid.md) and the [porous elements](../../theory/elements/porous-single-phase.md).


## 2D Elements

|**Element label** | **Dim.** | **Shape** | **Nodes** | **Order** |**nIP\*** | **Remarks**|
|---|---|---|---|---|---|---|
|``u6`` / ``u6-solid``          | 2D            | triangle       | 6              | quadratic      | 3             | (1)
|``u4`` / ``u4-solid``           | 2D            | rectangle      | 4              | linear         | 4             | (1) |              
|``u4-solid-red``               | 2D            | rectangle      | 4              | linear         | 1             | (2)  |             
|``u8`` / ``u8-solid``          | 2D            | rectangle      | 8              | quadratic      | 9             | (1) |              

## Axisymmetric Elements

|**Element label** | **Dim.** | **Shape** | **Nodes** | **Order** |**nIP\*** | **Remarks**|
|---|---|---|---|---|---|---|
|``u4-ax`` / ``u4-solid-ax``     | axisym.            | rectangle      | 4              | linear         | 4             | (1)        |       
|``u6-ax`` / ``u6-solid-ax``     | axisym.       | triangle       | 6              | quadratic      | 3             | (1)  |             
|``u8-ax`` / ``u8-solid-ax``     | axisym.       | rectangle      | 8              | quadratic      | 9             | (1)  |             

## 3D Elements

|**Element label** | **Dim.** | **Shape** | **Nodes** | **Order** |**nIP\*** | **Remarks**|
|---|---|---|---|---|---|---|
|``u4-solid-3D``                 | 3D            | tetrahedron    | 4              | linear         | 4             | (1) |    
|``u8-solid-3D``     | 3D            | brick          | 8              | linear         | 8             | (1) |
|``u8-solid-3D-red``             | 3D            | brick          | 8              | linear         | 1             | (2) |    
|``u10-solid-3D``                | 3D            | tetrahedron    | 10             | quadratic         | 4             | (1) |        
|``u20-solid``         | 3D            | brick          | 20             | quadratic      | 27            | (1), (3)     |
|``u20-solid-red`` | 3D            | brick          | 20             | quadratic      | 8             | (3)  |
|``u27-solid``         | 3D            | brick          | 27             | quadratic      | 27            | (1)    |

## Remarks
  
\*   |  **nIP** = number of integration points
---|---
(1)   |   Due to the full integration, the element will behave badly for isochoric material behaviour. This shortcoming is more pronounced for linear interpolated elements and less pronounced for quadratic interpolated ones.
(2)   |   Reduced integration: This element does not suffer from the same locking issues as fully integrated elements. However, due to the rank deficiency of the element stiffness matrix, hourglass stiffness has to be applied to prevent spurious zero-energy modes. For more information, see [*Material](../material/index.md), [*Hourglass](../material/hourglass.md) and the Theory Manual. The strain is the mean strain of the element (uniform strain formulation, see [*Hourglass](../material/hourglass.md#elements-with-one-integration-point)). In dynamic analyses the mass matrix is integrated with a full rule, see [Mass matrix in dynamic analyses](./index.md#mass-matrix-in-dynamic-analyses).
(3)   |   With ``discretisation=IPS``, 20-node elements are suitable for contact analyses (3 x 3 Gauss points on their faces). For the other discretisations, the option ``bi-quadratic`` can be used to automatically transform ``u20-solid`` into ``u27-solid`` elements

---
