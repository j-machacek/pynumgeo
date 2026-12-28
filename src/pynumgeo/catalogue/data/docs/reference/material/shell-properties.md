# Shell Properties

## Syntax

```numgeo
*Shell properties
t, E, nu [, kappa [, drill]]
```

An orthotropic section uses the following form.

```numgeo
*Shell properties, orthotropic
t, E1, E2, nu12, G12, G13, G23 [, angle [, kappa [, drill]]]
```

## Description

This keyword defines the wall thickness and the elastic constants of [shell elements](../element/elements-shell.md). It is a sub-keyword of `*Material`; the material is assigned to the shell elements with `*Solid section` like any other material. The homogeneous linear elastic wall is isotropic by default. Select `orthotropic` for two perpendicular in-plane material axes and independent transverse shear stiffnesses.

## Parameters

| Parameter | Description | Units | Notes |
|-----------|-------------|-------|-------|
| `t` | Wall thickness | L (e.g., m) | $t>0$; distributed symmetrically about the surface defined by the nodes |
| `E` | Young's modulus | F/L² (e.g., kPa) | $E>0$ |
| `nu` | Poisson's ratio | -- | $-1<\nu<0.5$ |
| `kappa` | Shear correction factor | -- | optional, default $5/6$ (homogeneous wall) |
| `drill` | Drilling stiffness factor | -- | optional, default $0.1$; the penalty stiffness of the rotation about the shell normal is `drill`$\cdot G\,t$ |

The section stiffnesses which follow from these parameters are the membrane stiffness $Et/(1-\nu^2)$, the bending stiffness $Et^3/(12(1-\nu^2))$ and the transverse shear stiffness $\kappa G t$ with $G=E/(2(1+\nu))$.

### Orthotropic section

| Parameter | Meaning | Units |
|-----------|---------|-------|
| `E1`, `E2` | Young's moduli in material directions 1 and 2 | F/L² |
| `nu12` | Negative ratio of strain 2 to strain 1 under uniaxial stress 1 | — |
| `G12` | In-plane shear modulus | F/L² |
| `G13`, `G23` | Transverse shear moduli in material planes 1–3 and 2–3 | F/L² |
| `angle` | In-plane rotation from output axis 1 toward output axis 2, default 0 | degrees |

Thickness, shear correction and drilling factors have the same meaning and defaults as above. The data line holds 7 to 10 values without empty fields: to give `kappa`, the angle has to be given as well. The drilling penalty uses $G_{12}$. Use positive thickness, moduli and factors. Reciprocity gives $\nu_{21}=\nu_{12}E_2/E_1$. Positive strain energy requires $d=1-\nu_{12}\nu_{21}>0$.

Axis 3 is the positive shell normal (F1). Output axis 1 follows global Z projected onto the tangent plane. When the absolute Z component of the unit normal exceeds 0.999, numgeo projects global X instead. Output axis 2 is axis 3 crossed with axis 1. Positive angles follow the right-hand rule about axis 3. Thus zero degrees aligns $E_1$ with global Z on a vertical wall, and 90 degrees with the horizontal direction of the wall. The sense of other angles depends on the side to which the normal points: elements of a wall with opposite node numbering mirror the material direction. Check the axes with the output variable [`shell-axes`](../element/elements-shell.md#output). For a curved quadratic element the frame is evaluated locally. Check the axis switch on surfaces close to horizontal. The reported shell resultants stay in the output axes.

With engineering shear strain, the membrane, bending and transverse shear matrices in the material axes are

$$
\mathbf A = \frac{t}{d}
\begin{bmatrix}
E_1 & \nu_{12}E_2 & 0\\
\nu_{12}E_2 & E_2 & 0\\
0 & 0 & d G_{12}
\end{bmatrix},\qquad
\mathbf D = \frac{t^2}{12}\mathbf A,\qquad
\mathbf S = \kappa t\,\mathrm{diag}(G_{13},G_{23}).
$$

The mid-surface is the symmetry plane. These parameters provide no independent membrane and bending thicknesses or laminate coupling. An orthotropic shell has no specified through-thickness normal modulus. For automatic IPS penalty estimates the shell contributes the numerical scales $3K_\mathrm{ref}=\min(E_1,E_2)$ and $G_\mathrm{ref}=\min(G_{12},G_{13},G_{23})$. The corresponding normal scale is $(3K_\mathrm{ref}+4G_\mathrm{ref})/3$. The isotropic section contributes $3K_\mathrm{ref}=E/(1-2\nu)$ (with $\nu$ limited to $0.499$) and $G_\mathrm{ref}=G$. Since the smaller value of the soil element and of the shell is used, a section with strongly reduced $E_2$ or shear moduli can lower the automatic penalty of all contact pairs on the wall. These values are used only as reference moduli, outside the section stiffness calculation. Use explicit contact penalties when comparing interface laws.

A density assigned with `*Density` is used for the mass matrix and for body forces (load per unit area $\rho\,t\,g$), see [Shell elements](../element/elements-shell.md#notes-on-density-and-body-forces). numgeo requires a `*Density` for every material; use `0.0` for a weightless structure.

!!! note "Drilling stiffness"

    Shell nodes carry three rotations, but the shell theory provides no stiffness for the rotation about the normal. The elements tie this *drilling rotation* to the in-plane rotation of the membrane displacement field with the penalty stiffness `drill`$\cdot G\,t$ (see the [Theory Manual](../../theory/elements/shell.md#drilling-rotation)). The results are insensitive to the factor over several orders of magnitude; the default should only be changed for testing.

## Examples

Steel wall of a monopile with a thickness of 60 mm ($E=210$ GPa, $\nu=0.3$), units kN and m, weightless:

```numgeo
*Material, name=steel, phases=1
*Shell properties
0.06, 2.1e8, 0.3
*Density
0.0
*Solid section, elset=pile, material=steel
```

Reinforced concrete slab with a thickness of 0.4 m ($E=30$ GPa, $\nu=0.2$) with self weight ($\rho=2.5$ t/m³):

```numgeo
*Material, name=concrete, phases=1
*Shell properties
0.4, 3.0e7, 0.2
*Density
2.5
```

Vertical sheet pile wall with the strong direction along global Z, in kN and m (PLAXIS 3D Tutorial Manual, Tutorial 2, Table 2–5). For gravity of 10 m/s² the density below gives a unit weight of 2.55 kN/m³.

```numgeo
*Material, name=sheet, phases=1
*Density
0.255
*Shell properties, orthotropic
0.379, 1.46e7, 7.30e5, 0.0, 7.30e5, 1.27e6, 3.82e5
*Assign material, elset=sheet, material=sheet
```

## Notes

- Only single-phase materials (`phases=1`) can carry shell properties.
- The material of shell elements can be exchanged during the analysis with [`*Model change, material`](../model-change/material.md), e.g. to install a wall after the geostatic step.

## See Also

- [Shell Elements](../element/elements-shell.md)
- [Theory Manual: Shell Elements](../../theory/elements/shell.md)
- [Embedded shells](../embedded-regions/interaction-surface-plate.md)

<!-- author: Jan Machacek, jan-machacek@outlook.com -->
<!-- 21.12.2026, J. Machacek - Signed structural strain and tendon verification -->
<!-- 28.12.2026, J. Machacek - Damping -->

## Prescribed free strain

The section determines stiffness. Define shortening or expansion in the step with
[CONTRACTION](../boundary-conditions/dload.md#shell-contraction). The fraction is dimensionless.

## Damping

[`*Damping`](./damping.md) adds Rayleigh or Maxwell damping for dynamic analyses, see [truss, beam and shell elements](./damping.md#truss-beam-and-shell-elements).
