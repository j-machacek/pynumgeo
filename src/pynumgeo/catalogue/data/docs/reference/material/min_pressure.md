# Minimum pressure:

```numgeo 
*Material, ...
*Min pressure
<minimum pressure>
``` 

This parameter is used to correct small effective pressures in case
barotropic constitutive models are used. Set this pressure to the
minimum allowed pressure (mechanical sign convention, i.e. give a
negative value). This parameter should be set for the following
materials:

| **Model** | **Reference** |
|---|---|
| Hypoplasticity + Intergranular Strain (model Hypoplasticity only; Hypo-IGS uses its optional parameter `min_pressure`) | [Hypoplasticity + IGS](./mechanical/hypoplasticity_igs.md) |
| Sanisand | [Sanisand](./mechanical/sanisand.md) |
| High Cycle Accumulation model for sand (coupled with Hypoplasticity + Intergranular Strain or Sanisand) | [HCA-Sand](./mechanical/hca-sand.md) |

[HCA2](./mechanical/hca2.md#optional-parameters) does not use `*Min pressure` and stops with an error message if it is defined.
Its minimum pressure is the optional parameter `min_pressure` (positive in compression).
