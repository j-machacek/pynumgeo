# Three-phase porous solid elements (u-p elements) 

<div class="grid cards" markdown>

- __Taylor-Hood elements__

    ---

    Elements with different order of interpolation for displacement (quadratic) and pore water pressure (linear)

    [:octicons-arrow-right-24: Taylor-Hood elements](#taylor-hood-elements)


- __Stabilised elements__

    ---

    Elements with special stabilisation techniques to satisfy the LBB condition.

    [:octicons-arrow-right-24: Stabilised elements](#stabilized-equal-order-elements)

</div>

These elements are implemented for simulating the response of a three-phase solid-fluid fully coupled material, based on Theory of Porous Media. The porous medium is assumed to be composed of one solid phase (e.g. the grain skeleton) and two pore-fluids (e.g. water and air). The following elements only allow to **control one pore-fuild** and is referred to as the **"reduced" formulation**.

The reduced three-phase formulation solves for solid displacement `u` and pore water pressure `PW`. Pore air pressure is prescribed as zero, so $p^c=-p^w$. See the [Theory Manual](../../theory/elements/up-unsaturated.md).

## Stabilized equal-order elements

=== "2D and axisymmetric"

    <a href="./assets/numbering/reduced-2d.svg"><img src="./assets/numbering/reduced-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Equal-order triangles and quadrilaterals"/></a>

=== "3D"

    <a href="./assets/numbering/reduced-3d.svg"><img src="./assets/numbering/reduced-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="Equal-order tetrahedron and hexahedra with numbered faces"/></a>

All nodes carry independent `u` and `PW`. See [FPL stabilisation](../material/fpl-stabilisation.md) for the stabilisation term.

### 2D Elements

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Order** | **nIP\*** | **Remarks**  
---|---|---|---|---|---|---
``u3p3-stab``        | 2D            | triangle       | 3              | linear                    | 1             | (1), (5), (6)          
``u4p4-stab`` | 2D | rectangle | 4 | linear | 4 | (1), (5)
``u4p4-stab-red``    | 2D            | rectangle      | 4              | linear                    | 1             | (4), (5), (6) , (7) 
``u6p6-stab``        | 2D            | triangle       | 6              | quadratic                 | 3             | (1), (5) 
``u8p8-stab``        | 2D            | rectangle      | 8              | quadratic                 | 9             | (1), (5) 

### Axisymmetric Elements

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Order** | **nIP\*** | **Remarks**  
---|---|---|---|---|---|---        
``u3p3-stab-ax``     | axisym.       | triangle       | 3              | linear                    | 1             | (1), (5), (6)          
``u4p4-stab-ax`` | axisym. | rectangle | 4 | linear | 4 | (1), (5)
``u4p4-stab-ax-red`` | axisym.       | rectangle      | 4              | linear                    | 1             | (4), (5), (6), (7) 
``u8p8-stab-ax``     | axisym.       | rectangle      | 8              | quadratic                 | 9             | (1), (5)
``u8p8-stab-ax-red`` | axisym.       | rectangle      | 8              | quadratic                 | 4             | (4), (5)

### 3D Elements

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Interpolation Order** | **nIP*** | **Remarks**  
---|---|---|---|---|---|---                                     
``u8p8-3D-stab``      | 3D    | brick         | 8        | linear               | 8         | (1), (5)  
``u8p8-3D-stab-red``  | 3D    | brick         | 8        | linear               | 1         | (4), (5), (6), (7)   
``u20p20-stab``       | 3D    | brick         | 20       | quadratic            | 27        | (1), (5)    
``u20p20-stab-red``   | 3D    | brick         | 20       | quadratic            | 8         | (4), (5)
``u10p10-stab``       | 3D    | tetrahedron   | 10       | quadratic            | 4         | (1), (5)

----------------------------

## Taylor-Hood Elements

Only the corners carry independent pressure. Displacements are also independent at the edge midpoints.

<a href="./assets/numbering/reduced-mixed-2d.svg"><img src="./assets/numbering/reduced-mixed-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Mixed six-node triangle and eight-node quadrilateral"/></a>

### 2D Elements

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Interpolation Order** | **nIP*** | **Remarks**  
---|---|---|---|---|---|---                                     
``u6p3``        | 2D            | triangle       | 6              | quadratic                    | 3             | (1), (2)   
``u8p4``        | 2D            | rectangle      | 8              | quadratic                    | 9             | (1), (2)          

### Axisymmetric Elements

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Interpolation Order** | **nIP*** | **Remarks**  
---|---|---|---|---|---|---    
``u6p3-ax``     | axisym.       | triangle       | 6              | quadratic                    | 3             | (1), (2)          
``u8p4-ax``     | axisym.       | rectangle      | 8              | quadratic                    | 9             | (1), (2)          

----------------------------

## Unstabilised equal-order elements

These use the same local numbering as the equal-order drawings above. Both fields are independent at all nodes.

| Element label | Dim. | Shape | Nodes | Order | nIP | Remarks |
|---|---|---|---:|---|---:|---|
| `u3p3` | 2D | triangle | 3 | linear | 1 | (3) |
| `u4p4` | 2D | rectangle | 4 | linear | 4 | (3) |
| `u4p4-red` | 2D | rectangle | 4 | linear | 1 | (3) |
| `u6p6` | 2D | triangle | 6 | quadratic | 3 | (1), (3), (8) |
| `u8p8` | 2D | rectangle | 8 | quadratic | 9 | (1), (3) |
| `u4p4-ax` | axisym. | rectangle | 4 | linear | 4 | (3) |
| `u4p4-ax-red` | axisym. | rectangle | 4 | linear | 1 | (3) |
| `u8p8-ax` | axisym. | rectangle | 8 | quadratic | 9 | (1), (3) |

## Occluded air and swelling water

The `-EXT` elements interpolate water pressure from the corner nodes. For `-SW` elements the pressure interpolation depends on the number following `P`. For example, `U8P4-SW` has four pressure nodes and `U8P8-STAB-SW` has eight.

=== "Occluded air"

    <a href="./assets/numbering/occluded-mixed-2d.svg"><img src="./assets/numbering/occluded-mixed-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Occluded-air Taylor–Hood triangles and quadrilaterals"/></a>

=== "Swelling, mixed"

    <a href="./assets/numbering/swelling-mixed-2d.svg"><img src="./assets/numbering/swelling-mixed-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Swelling quadrilateral with four independent pressures"/></a>

=== "Swelling, equal order"

    <a href="./assets/numbering/swelling-2d.svg"><img src="./assets/numbering/swelling-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Swelling elements with independent pressure at every node"/></a>

## Remarks

\*   |  **nIP** = number of integration points
---|---
(1) | Due to the full integration, the element will behave badly for isochoric material behavior. This shortcoming is more pronounced for linear interpolated elements and less pronounced for quadratic interpolated ones.
(2) | Taylor-Hood formulation: The solid displacements $u$ are interpolated using quadratic shape functions, whereas the pore-fluid pressure $p^w$ is interpolated using linear shape functions. 
(3) | Unstabilised equal order interpolated elements which do not satisfy the LBB-condition. Significant pore water pressure oscillations near the undrained limit are to be expected.
(4) | Reduced integration: This element does not suffer from the same locking issues as fully integrated elements. In dynamic analyses the mass matrix is integrated with a full rule, see [Mass matrix in dynamic analyses](./index.md#mass-matrix-in-dynamic-analyses).
(5) | FPL-Stabilized equal order interpolated elements, stabilisation based on the Fluid Pressure Laplacian (FPL) approach
(6) | This element uses 1-point reduced integration for the balance of linear momentum of the mixture and calculation of stress. For the integration of the mass balance of water and the evaluation of degree of saturation and relative permeability a 3-point or 4-point full integration scheme is used for such triangular and rectangular elements, respectively. The strain of the quadrilaterals and hexahedra is the mean strain of the element (uniform strain formulation, see [*Hourglass](../material/hourglass.md#elements-with-one-integration-point)).
(7) | This element uses a selective augmented (or standard) integration rule for quadratic terms of the FPL stabilisation equation
(8) | The balance of mass of the pore water, the degree of saturation and the relative permeability are integrated with a 6-point rule (exact for polynomials of degree 4). With the 3 points of the mechanical part, the storage matrix of the quadratic pore water pressure would have zero-energy modes.

Notice that these elements require the definition of a three-phase material (``*Material,..., Phases=3``), as described in [*Material](../material/index.md) (although only two phases are active). In addition, a saturation-suction relation and relative permeability models have to be prescribed.











	

