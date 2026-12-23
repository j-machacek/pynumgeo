# Two-phase saturated porous elements with pore water pressure dof (u-p elements) 

<div class="grid cards" markdown>

- __Taylor-Hood elements__

	---

	Elements with different order of interpolation for displacement (quadratic) and pore water pressure (linear)

	[:octicons-arrow-right-24: Taylor-Hood elements](#taylor-hood-elements)


- __Stabilised elements__

	---

	Elements with special stabilisation techniques to satisfy the LBB condition.

	[:octicons-arrow-right-24: Stabilised elements](#stabilised-elements)

</div>

The balance equations and their discretisation are given in the [Theory Manual](../../theory/elements/up-saturated.md).

These elements are implemented for simulating the response of a two-phase solid-fluid fully coupled material, based on Biot's theory of porous medium:

* The porous medium is composed of one solid phase (e.g. soil skeleton) and one pore-fluid (e.g. water) and is assumed to be always saturated. 
* Each node carries the solid displacement `u`. The interpolation determines which nodes have an independent pore water pressure `PW`.
* The prescribed densities are the density of the solid grains $\rho^s$ and the pore fluid $\rho^w$. The density of the continuum $\rho$ is calculated based on the assigned porosity $n$ (or void ratio):

	$$
	\rho = (1-n) \cdot \rho^s + n \cdot \rho^w
	$$


## Taylor-Hood Elements

Water pressure is independent at the end nodes of the line and at the corners of the continuum elements. Mid-edge, face-centre and interior pressures are interpolated. The colours show the independent unknowns.

=== "2D and axisymmetric"

    <a href="./assets/numbering/saturated-mixed-2d.svg"><img src="./assets/numbering/saturated-mixed-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Saturated Taylor–Hood line, triangle and quadrilateral"/></a>

=== "3D"

    <a href="./assets/numbering/saturated-mixed-3d.svg"><img src="./assets/numbering/saturated-mixed-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="Saturated Taylor–Hood tetrahedron and hexahedra with local face numbering"/></a>

### 2D Elements

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Order** | **nIP\*** | **Remarks**  
---|---|---|---|---|---|---
``u3p2-sat`` | 2D | line | 3 | quadratic | 3 | (2)
``u6p3-sat``        | 2D            | triangle       | 6              | quadratic                    | 3             | (1), (2)          
``u8p4-sat``        | 2D            | rectangle      | 8              | quadratic                    | 9             | (1), (2)          
``u8p4-sat-red``    | 2D            | rectangle      | 8              | quadratic                    | 4             | (2), (3)          

### Axisymmetric Elements  

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Order** | **nIP\*** | **Remarks**  
---|---|---|---|---|---|---        
``u6p3-sat-ax``     | axisym.       | triangle       | 6              | quadratic                    | 3             | (1), (2)          
``u8p4-sat-ax``     | axisym.       | rectangle      | 8              | quadratic                    | 9             | (1), (2)          
``u8p4-sat-ax-red`` | axisym.       | rectangle      | 8              | quadratic                    | 4             | (2), (3)          

### 3D Elements 

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Order** | **nIP\*** | **Remarks**  
---|---|---|---|---|---|---        
``u10p4-sat``       | 3D            | tetrahedron | 10             | quadratic                    | 4             | (1), (2) 
``u20p8-sat``       | 3D            | brick       | 20             | quadratic                    | 27            | (1), (2), (4)     
``u20p8-sat-red``   | 3D            | brick       | 20             | quadratic                    | 8             | (2), (3)          
``u27p8-sat``       | 3D            | brick       | 27             | quadratic                    | 27            | (1), (2)

## Unstabilised equal-order elements

All nodes carry independent `u` and `PW`. The four-node quadrilateral and the eight-node hexahedron use the same local numbering as their stabilised counterparts below.

| Element label | Dim. | Shape | Nodes | Order | nIP | Remarks |
|---|---|---|---:|---|---:|---|
| `u4p4-sat` | 2D | rectangle | 4 | linear | 4 | (1), (6) |
| `u4p4-sat-red` | 2D | rectangle | 4 | linear | 1 | (6) |
| `u4p4-sat-ax` | axisym. | rectangle | 4 | linear | 4 | (1), (6) |
| `u4p4-sat-ax-red` | axisym. | rectangle | 4 | linear | 1 | (6) |
| `u8p8-sat-3d` | 3D | hexahedron | 8 | linear | 8 | (6) |

<a id="stabilized-first-order-elements"></a>

## Stabilised elements

=== "2D and axisymmetric"

    <a href="./assets/numbering/saturated-2d.svg"><img src="./assets/numbering/saturated-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Equal-order triangles and quadrilaterals with independent water pressure at all nodes"/></a>

=== "3D"

    <a href="./assets/numbering/saturated-3d.svg"><img src="./assets/numbering/saturated-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="The 10-node saturated tetrahedron and 8-node hexahedron with numbered faces"/></a>

=== "MINI in 2D"

    <a href="./assets/numbering/saturated-mini-2d.svg"><img src="./assets/numbering/saturated-mini-2d.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Internal displacement bubbles in the triangle and quadrilateral"/></a>

=== "MINI in 3D"

    <a href="./assets/numbering/saturated-mini-3d.svg"><img src="./assets/numbering/saturated-mini-3d.svg" width="95%" style="display: block; margin: auto; max-width: 40em" alt="Internal displacement bubble in the four-node tetrahedron"/></a>

The stabilised elements use the same interpolation order for displacement and pore water pressure. The [Fluid Pressure Laplacian (FPL) stabilisation](../material/fpl-stabilisation.md) limits pressure oscillations near the undrained limit. MINI elements use an additional displacement shape function. The internal bubble `b` is condensed at element level.

### 2D Elements 

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Order** | **nIP\*** | **Remarks**  
---|---|---|---|---|---|---
``u3p3-sat-mini``        | 2D            | triangle       | 3              | linear                    | 3             | (1), (5)          
``u4p4-sat-mini``        | 2D            | rectangle      | 4              | linear                    | 4             | (1), (5)           
``u3p3-sat-stab``        | 2D            | triangle       | 3              | linear                    | 1             | (1), (7)          
``u6p6-sat-stab`` | 2D | triangle | 6 | quadratic | 3 | (1), (7)
``u8p8-sat-stab`` | 2D | rectangle | 8 | quadratic | 9 | (1), (7)
``u4p4-sat-stab-red`` | 2D | rectangle | 4 | linear | 1 | (3), (7), (8), (9)
``u4p4-sat-stab``        | 2D            | rectangle      | 4              | linear                    | 4             | (1), (7)          

### Axisymmetric Elements  

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Order** | **nIP\*** | **Remarks**  
---|---|---|---|---|---|---       
``u3p3-sat-mini-ax``     | axisym.       | triangle       | 3              | linear                    | 6             | (1), (5)          
``u4p4-sat-mini-ax``     | axisym.       | rectangle      | 4              | linear                    | 4             | (1), (5)          
``u3p3-sat-stab-ax``     | axisym.       | triangle       | 3              | linear                    | 1             | (1), (7)          
``u6p6-sat-stab-ax`` | axisym. | triangle | 6 | quadratic | 3 | (1), (7)
``u8p8-sat-stab-ax`` | axisym. | rectangle | 8 | quadratic | 9 | (1), (7)
``u4p4-sat-stab-ax-red`` | axisym.       | rectangle      | 4              | linear                    | 1             | (3), (7), (8), (9)

### 3D Elements

**Element label**   | **Dim.** | **Shape** | **Nodes** | **Order** | **nIP\*** | **Remarks**  
---|---|---|---|---|---|---
``u4p4-sat-3d-mini`` | 3D | tetrahedron | 4 | linear | 4 | (1), (5)
``u8p8-sat-3d-stab-red``  | 3D            | brick      | 8              | linear                    | 1             | (3), (7), (8), (9)
``u10p10-sat-stab``       | 3D            | tetrahedron | 10             | quadratic                 | 4             | (1), (7)

<a id="u10p10-sat-stab"></a>

The `U10P10-SAT-STAB` tetrahedron uses quadratic interpolation for displacement and pore water pressure. Each of its ten nodes carries `U1`, `U2`, `U3` and `PW`, giving 40 degrees of freedom per element. Both balance equations use four integration points.

```numgeo
*Element, Type=U10P10-SAT-STAB
1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
```

List the four corners first. Nodes 5 to 10 lie on edges 1–2, 2–3, 3–1, 1–4, 2–4 and 3–4, in that order.

<a href="./assets/u10p10-sat-stab.svg"><img src="./assets/u10p10-sat-stab.svg" width="90%" style="display: block; margin: auto; max-width: 40em" alt="Drained face F1 of U10P10-SAT-STAB"/></a>

**Drainage boundaries.** Prescribe `PW` at all six nodes of a drained face. For example, on F1 a zero pressure boundary applies to nodes 1, 2, 3, 5, 6 and 7. With `U10P4-SAT` the three edge pressures follow the corner values by linear interpolation. With `U10P10-SAT-STAB` they are independent.

| Face | Corners | Edge nodes |
|---|---|---|
| F1 | 1, 2, 3 | 5, 6, 7 |
| F2 | 1, 2, 4 | 5, 9, 8 |
| F3 | 2, 3, 4 | 6, 10, 9 |
| F4 | 3, 1, 4 | 7, 8, 10 |

Specify the water bulk modulus, dynamic viscosity and permeability. Saturation is fixed at one and no soil-water retention curve is required. The default [FPL stabilisation](../material/fpl-stabilisation.md) uses the tensor formulation with a factor of 1.

The element variables at each integration point are `DARCY_W1`, `DARCY_W2`, `DARCY_W3`, `SAT_EFF` and `FPL-STORAGE`. See the [saturated u–p equations](../../theory/elements/up-saturated.md) and the [road embankment example](../../benchmark/constitutive-models/soft-soil.md#road-embankment).

## Remarks
  
\*   |  **nIP** = number of integration points
---|---
(1) | Due to the full integration, the element will behave badly for isochoric material behavior. This shortcoming is more pronounced for linear interpolated elements and less pronounced for quadratic interpolated ones.
(2) | Taylor-Hood formulation: The solid displacements $u$ are interpolated using quadratic shape functions, whereas the pore-fluid pressure $p^w$ is interpolated using linear shape functions. 
(3) | Reduced integration: This element does not suffer from the same locking issues as fully integrated elements. In dynamic analyses the mass matrix is integrated with a full rule, see [Mass matrix in dynamic analyses](./index.md#mass-matrix-in-dynamic-analyses).
(4) | With ``discretisation=IPS``, 20-node elements are suitable for contact analyses (3 x 3 Gauss points on their faces). For the other discretisations, the option ``bi-quadratic`` can be used to automatically transform ``u20p8`` into ``u27p8`` elements
(5) | MINI-Elements use an additional shape ("bubble") function to satisfy the LBB-condition
(6) | Unstabilised equal order interpolated elements which do not satisfy the LBB-condition. Significant pore water pressure oscillations near the undrained limit are to be expected.
(7) | FPL-Stabilized equal order interpolated elements, stabilisation based on the Fluid Pressure Laplacian (FPL) approach
(8) | This element uses a selective augmented (or standard) integration rule for quadratic terms of the FPL stabilisation equation
(9) | This element uses 1-point reduced integration for the balance of linear momentum of the mixture and the calculation of stress; the strain is the mean strain of the element (uniform strain formulation, see [*Hourglass](../material/hourglass.md#elements-with-one-integration-point)). The balance of mass of the pore water (storage, permeability, coupling to the volumetric strain and FPL stabilisation) is integrated with the full rule (4 or 8 points). With one integration point an alternating pattern of the nodal pore water pressures would cause no flow and no change of storage.

Notice that these elements require the definition of a two-phase material (``*Material,..., Phases=2``), as described in [*Material](../material/index.md).

The solid grains of these elements are compressible with a fixed bulk modulus $K^s = 1.5 \cdot 10^{7}$ in the stress unit of the model (15 GPa if stresses are given in kPa). The bulk modulus of the pore water is defined with [`*Bulk modulus`](../material/bulk_modulus.md).

---
