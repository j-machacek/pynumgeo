# Soft Soil

Use `Soft-Soil` for primary compression, unloading and shear failure in a small-strain effective stress analysis. The model supports plane strain, axisymmetry and 3D. For consolidation, use a coupled element and supply hydraulic properties.

## Material input

Enter eight values in this order. The example uses kPa for cohesion and the pressure floor.

```numgeo
*Mechanical = Soft-Soil
** lambda*, kappa*, nu_ur, c, phi, psi, K0nc, p_min
0.05, 0.01, 0.15, 1, 25, 0, 0, 1
```

| Parameter | Meaning |
|---|---|
| `lambda*` | Modified compression index, greater than `kappa*` |
| `kappa*` | Positive modified swelling index |
| `nu_ur` | Poisson ratio for unloading and reloading, from zero to less than 0.5 |
| `c` | Effective cohesion in pressure units |
| `phi` | Effective friction angle in degrees |
| `psi` | Dilatancy angle in degrees, between zero and `phi` |
| `K0nc` | At-rest coefficient on normal compression. Zero selects Jaky's expression |
| `p_min` | Positive pressure floor for the initial cap and elastic bulk modulus |

## Initial state

Use negative normal stresses for compression. For an overconsolidated soil, set `STRESS-PRECON` to the positive isotropic cap intercept in pressure units. Omit it for a normally consolidated start above the pressure floor.

```numgeo
*Initial conditions, type=state variables, default
clay, stress-precon, 127.44685512
```
