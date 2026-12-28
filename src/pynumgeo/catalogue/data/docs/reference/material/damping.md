<!-- author: Jan Machacek, jan-machacek@outlook.com -->
<!-- 22.12.2026, J. Machacek - Maxwell damping; committed and tangent stiffness of the Rayleigh damping -->
<!-- 28.12.2026, J. Machacek - Damping of coupled elements; Maxwell damping of truss, beam and shell elements -->

# Damping

The sub-keyword `*Damping` adds material damping for dynamic analyses. Two types are available:

| Type | Damping ratio | Input |
|---|---|---|
| [Rayleigh](#rayleigh-damping) (default) | prescribed at two frequencies, higher outside | `alpha_R, beta_R` |
| [Maxwell](#maxwell-damping) | nearly constant within a chosen range of frequencies | one line `xi_k, f_k` per component |

A material can have only one of the two. The theory of both types is described in [material damping](../../theory/solution-method/material-damping.md).

---

## Rayleigh damping

```numgeo
*Material, ...
*Damping [, type = Rayleigh] [, stiffness = committed | tangent]
alpha_R, beta_R
```

The first value is the mass-proportional coefficient $\alpha_R$ in s⁻¹; the second is the stiffness-proportional coefficient $\beta_R$ in s. For a linear mechanical system,

$$
\begin{aligned}
\boldsymbol C&=\alpha_R\boldsymbol M+\beta_R\boldsymbol K,\\
\zeta(\omega)&=\frac{1}{2}\left(\frac{\alpha_R}{\omega}+\beta_R\omega\right),\\
\omega&=2\pi f.
\end{aligned}
$$

Here $\boldsymbol M$, $\boldsymbol K$ and $\boldsymbol C$ are the mass, stiffness and damping matrices, $f$ is frequency in Hz and $\zeta$ is the fraction of critical damping. The coefficients are constants; the damping ratio varies with frequency.

### Calibration at two frequencies

For an equal target damping ratio $\zeta_0$ at two positive frequencies $\omega_1<\omega_2$,

$$
\begin{aligned}
\alpha_R&=2\zeta_0\frac{\omega_1\omega_2}{\omega_1+\omega_2},\\
\beta_R&=\frac{2\zeta_0}{\omega_1+\omega_2}.
\end{aligned}
$$

For an earthquake-loaded soil layer, determine a relevant loading frequency from the input spectrum and estimate the fundamental frequency of the layer. For a homogeneous layer over a rigid base with a free surface, the latter is $f_s\approx V_s/(4H)$. Use these frequencies to establish the calibration interval; either can be the lower frequency. The choice must account for both the excitation and the soil response. Inspect the resulting damping over the other frequencies contributing to the required output.

Rayleigh damping equals the target at the two selected frequencies; it falls below the target between them and increases outside this range. The minimum occurs at $\omega=\sqrt{\alpha_R/\beta_R}$ and is $\zeta_{\min}=\sqrt{\alpha_R\beta_R}$ when both coefficients are positive.

For 3% damping, use $\zeta_0=0.03$. The earthquake benchmark uses a loading-spectrum peak at 1.505445 Hz and the 1 Hz fundamental frequency of a 50 m layer, giving:

```numgeo
*Damping
0.22652240560274, 0.0038114170212188
```

The [earthquake benchmark](../../benchmark/dynamics/rayleigh-damping.md) derives these values from the input record and layer properties, demonstrates the input, and checks damping and complete response histories with separate time and mesh refinement. Choosing calibration frequencies does not replace the higher-frequency resolution checks needed to select the element size and time increment.

### Calibration at one frequency

With **mass-proportional damping only**, choose $\alpha_R=2\zeta_0\omega_0$ and $\beta_R=0$. With **stiffness-proportional damping only**, choose $\alpha_R=0$ and $\beta_R=2\zeta_0/\omega_0$.

These are alternative single-term choices. Entering both nonzero values together would give $2\zeta_0$ at $\omega_0$, twice the intended damping ratio.

### Stiffness of the stiffness-proportional part

In a nonlinear analysis the element stiffness $\boldsymbol K$ changes. The option `stiffness` selects the stiffness of the term $\beta_R\boldsymbol K$:

| Option | Stiffness of $\beta_R\boldsymbol K$ |
|---|---|
| `committed` (default) | element stiffness of the last converged increment, constant during the iterations of an increment |
| `tangent` | current stiffness of the element, updated in every iteration |

With `committed` the damping matrix belongs to the converged state at the start of the increment, as the committed stiffness (`betaKcomm`) of OpenSees. The damping force $\beta_R\boldsymbol K\dot{\boldsymbol u}$ and its contribution to the system matrix then do not change with the tangent of the material from one iteration to the next. With `tangent` they change with every change of the tangent, for example when a plasticity model switches between loading and unloading within an increment, which can prevent convergence; Hall[@hall2006] and Jehel et al.[@jehel2014] discuss the choice of the stiffness for Rayleigh damping in nonlinear analyses.

For a linear material without geometric nonlinearity both options give the same damping. Until an element has completed its first converged increment, `committed` uses the stiffness of the current iteration: at the start of the analysis, in the first increment after a [restart](../restart.md) (the committed stiffness is not part of the restart files) and for elements created by a remeshing. In coupled elements the solid skeleton is damped. Each element with `committed` damping stores two matrices of its damped degrees of freedom.

The stiffness of a [mechanical viscosity](./mechanical_viscosity.md) is not part of $\boldsymbol K$. Rayleigh damping has no effect in steps with [explicit time integration](../step/explicit-dynamic.md); use [Maxwell damping](#maxwell-damping) there.

Up to version 2026.09 numgeo used the current stiffness; inputs that need this behaviour specify `stiffness=tangent`.

---

## Maxwell damping

```numgeo
*Material, ...
*Damping, type = Maxwell
xi_1, f_1
xi_2, f_2
...
```

Each data line defines one Maxwell component, a spring in series with a dashpot, parallel to the constitutive model:

| Parameter | Meaning |
|---|---|
| `xi_k` | damping ratio of the component at its frequency $f_k$ (-), $0 < \xi_k < 1$, as a fraction: 0.02 for 2 % |
| `f_k` | frequency at which the component has its largest damping (cycles per unit of time: Hz if the unit of time is s), $f_k > 0$ |

At least one component is required, the number is not limited. The components overlap: their damping ratios are smaller than the damping ratio of the material.

### Parameters for a constant damping ratio

The following three components give a nearly constant damping ratio between 0.5 Hz and 25 Hz. The values are those recommended in the [FLAC documentation](https://docs.itascacg.com/itasca910/flac3d/docproject/source/options/dynamic/damping/damping.html). The last columns contain the stiffness during vibration related to the static stiffness.

| Damping ratio | $\xi_1$ at 0.5 Hz | $\xi_2$ at 3.5 Hz | $\xi_3$ at 25 Hz | Range between 0.5 Hz and 25 Hz | Stiffness at 1 Hz | at 5 Hz | at 25 Hz |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 0.5 % | 0.0039 | 0.0029 | 0.0041 | 0.49 % to 0.51 % | 1.013 | 1.024 | 1.035 |
| 1 % | 0.0080 | 0.0060 | 0.0085 | 0.99 % to 1.03 % | 1.028 | 1.050 | 1.073 |
| 2 % | 0.0160 | 0.0120 | 0.0180 | 1.96 % to 2.05 % | 1.056 | 1.101 | 1.150 |
| 3 % | 0.0235 | 0.0190 | 0.0284 | 2.96 % to 3.06 % | 1.083 | 1.153 | 1.232 |
| 4 % | 0.0311 | 0.0260 | 0.0398 | 3.93 % to 4.07 % | 1.111 | 1.208 | 1.319 |
| 5 % | 0.0385 | 0.0335 | 0.0520 | 4.90 % to 5.08 % | 1.139 | 1.263 | 1.410 |

For another range of frequencies multiply all three frequencies by the same factor: with 0.1, 0.7 and 5 Hz the damping ratio is constant between 0.1 Hz and 5 Hz.

Example for a damping ratio of 2 %:

```numgeo
*Material, name=Sand, phases=1
*Mechanical = Linear_Elasticity
1.0e5, 0.3
*Density
1.8
*Damping, type=Maxwell
0.0160,  0.5
0.0120,  3.5
0.0180, 25.0
```

For other damping ratios and ranges, and to approximate a given Rayleigh damping, the components can be calculated with the function [`MaxwellDamping` of pynumgeo](https://github.com/j-machacek/pynumgeo) or in the material editor of the numgeo workbench of FreeCAD.

### Stiffness

The components increase the stiffness of the material during vibration, see the table and the [theory](../../theory/solution-method/material-damping.md#stiffness-of-the-maxwell-components). If the stiffness parameters of the constitutive model were determined from the shear wave velocity or from vibration tests, divide the stiffness by the factor at the relevant frequency, usually the natural frequency of the system. Otherwise the natural frequencies are too high: by 3.4 % for a damping ratio of 2 % and a natural frequency of 1.6 Hz.

### Notes

- The components act in steps with `*Dynamic` and `*Explicit Dynamic`. In all other steps their stresses are zero.
- The damping stress is part of the output variable `S`. It is available separately with the variable [`Phantom-viscosity`](../output/print.md) (sum of all components and of a [mechanical viscosity](./mechanical_viscosity.md)).
- The components can be combined with every constitutive model and with a mechanical viscosity. In coupled elements they act on the effective stress.
- The components are available for solid, [truss, beam and shell elements](#truss-beam-and-shell-elements). The hyperelastic mixed elements are not supported: numgeo stops with an error message.
- In explicit steps the critical time increment decreases with the stiffness of the components, by 8 % for a damping ratio of 2 % and by 19 % for 5 % (table above).
- The stresses of the components are part of the [restart](../restart.md) files. They start from zero after a [change of the material](../model-change/material.md) and after a remeshing (PFEM). In a restarted analysis a material can receive Maxwell damping which it did not have before; the number of its components must otherwise stay the same.
- Each component stores one stress vector per integration point; in beam and shell elements one vector of the degrees of freedom per element.

### Truss, beam and shell elements

`*Damping` is entered in the material of the section, together with [`*Truss properties`](./truss-properties.md), [`*Beam properties`](./beam-properties.md) or [`*Shell properties`](./shell-properties.md). The example gives a steel beam a damping ratio of 2 % between 0.5 Hz and 25 Hz:

```numgeo
*Material, name=Steel_beam, phases=1
*Density
7.85
*Beam properties
0.0239, 2.1e8, 8.08e7, 1.07e-3, 1.07e-3, 2.14e-3, 0.5, 0.5
*Damping, type=Maxwell
0.0160,  0.5
0.0120,  3.5
0.0180, 25.0
```

| Element | Damped quantities |
|---|---|
| [Truss](../element/elements-u-truss.md) | axial stress |
| [Beam](../element/elements-beam.md) | axial force, shear forces, bending moments and torsional moment |
| [Shell](../element/elements-shell.md) | membrane forces, bending and twisting moments, transverse shear forces |

All of these quantities have the same damping ratio ([theory](../../theory/solution-method/material-damping.md#truss-beam-and-shell-elements)).

- The forces, moments and stresses in the output contain the damping part, the strains do not. [`Phantom-viscosity`](../output/print.md) contains the damping part of the stresses: the axial stress of a truss, the mean axial and shear stresses in the cross-section of a beam, the mean stresses over the thickness of a shell.
- A truss with `tension-only` carries no compressive force with damping either: the sum of the axial stress and of the damping stress is limited to tension.
- The tensile strength `f_t` of a truss limits the stress without damping. During loading the damping stress is added to it, so that the axial force can exceed $A\,f_t$ for a short time. It decays while the truss yields.
- Truss elements have no mass. Define the vibrating mass with [mass points](../boundary-conditions/mass_point.md) or with the adjacent elements.
- Shell elements are not available in explicit steps, with or without damping.

The [benchmark](../../benchmark/dynamics/maxwell-damping.md) compares both types of damping with exact solutions; the [tutorial](../../tutorial/dynamics/material-damping.md) shows their use for a sand column under earthquake loading.

---

## Relation to time integration

Rayleigh and Maxwell damping define material damping and are distinct from the parameters of the [dynamic time integrator](../step/dynamic.md). In particular, the HHT parameter $\alpha_{\mathrm{HHT}}$ is not the mass-proportional coefficient $\alpha_R$.

The calibration of the Rayleigh coefficients assumes a linear system with fixed mass and stiffness. If stiffness changes during a nonlinear analysis, the modal frequencies and damping ratios need to be reassessed. The earthquake benchmark uses linear elasticity and `*HHT=0` to examine Rayleigh damping without algorithmic damping of the undamped modes.
