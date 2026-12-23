# Soft Soil Creep

Use `Soft-Soil-Creep` for soft clay, clayey silt and peat whose deformation depends on time. The model extends Soft Soil by a creep rate and reproduces secondary compression, the influence of the strain rate and stress relaxation. It supports plane strain, axisymmetry and 3D. For consolidation, use a coupled element and supply hydraulic properties.

## Material input

Enter ten values in this order. The example uses kPa and seconds.

```numgeo
*Mechanical = Soft-Soil-Creep
** lambda*, kappa*, mu*, nu_ur, c, phi, psi, K0nc
** p_min, tau
0.05, 0.01, 0.002, 0.15, 1, 25, 0, 0
1, 86400
```

| Parameter | Meaning |
|---|---|
| `lambda*` | Modified compression index, greater than `kappa*` |
| `kappa*` | Positive modified swelling index |
| `mu*` | Positive modified creep index: volumetric strain over the natural logarithm of time in secondary compression |
| `nu_ur` | Poisson ratio for unloading and reloading, from zero to less than 0.5 |
| `c` | Effective cohesion in pressure units, zero or positive |
| `phi` | Effective friction angle in degrees, greater than 0 and less than 90 |
| `psi` | Dilatancy angle in degrees, between zero and `phi` |
| `K0nc` | Earth pressure coefficient at rest of the normally consolidated soil, from zero to less than 1. Zero selects `1 - sin(phi)` |
| `p_min` | Positive lower bound of the mean stress in the stiffness and of the initial preconsolidation pressure |
| `tau` | Positive reference time: one day in the time unit of the analysis, i.e. 1 for days, 24 for hours and 86400 for seconds |

There are no optional parameters. The model is not available for strength reduction (`*Reducible strength`).

## Time

Creep takes place during the time of every `*Static` and `*Transient` step in which the soil is present. These step times are real durations in the unit of `tau`. Use a very short step for a stage without creep. A `*Geostatic` step causes no creep.

## Initial state

Use negative normal stresses for compression. Set `STRESS-PRECON` to the positive preconsolidation pressure, i.e. the mean stress at which the ellipse through the preconsolidation stress intersects the isotropic axis. If it is omitted or too small, numgeo uses the larger of the value that belongs to the initial stress and `p_min`.

```numgeo
*Initial conditions, type=state variables, default
clay, stress-precon, 127.44685512
```

Always prescribe an overconsolidation. A normally consolidated soil creeps with the volumetric rate `mu*/tau` from the beginning, also without an additional load. For natural clay an overconsolidation ratio of at least 1.2 to 1.4 is appropriate.

## State variables

| Name | Meaning |
|---|---|
| `stress-precon` | Preconsolidation pressure, positive |
| `stress-p` | Mean effective stress, compression positive |
| `stress-q` | Deviatoric stress |
| `stress-peq` | Equivalent pressure: isotropic stress with the same creep rate |
| `ocr` | Ratio of `stress-precon` to `stress-peq` |
| `strain-vol-cr` | Volumetric creep strain, negative in compression |
| `strain-dev-pl` | Accumulated plastic shear strain of the Mohr-Coulomb surface |
| `e-ur` | Current Young's modulus for unloading and reloading |
| `rate-vol-cr` | Current volumetric creep rate, positive in compression |
