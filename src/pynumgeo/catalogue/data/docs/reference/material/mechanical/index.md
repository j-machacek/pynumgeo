# Mechanical - Mechanical constitutive model

```numgeo 
*Material, ... 
... 
*Mechanical = <mechanical model> 
<parameter 1>, ... , <parameter n> 
...
``` 

Set this parameter equal to the mechanical model to be used for the calculation of stresses. The subsequent lines `<parameter 1>, ... , <parameter n>` depend on the model chosen. This parameter is mandatory. The mechanical models available in numgeo are listed in the table below, grouped by their main application and in alphabetical order within the groups. The navigation bar on the left lists all models in alphabetical order, with the same names in the reference, theory and benchmark manual.

**Model** | **Section** 
---|---
**Elasticity** | 
[Barotropic Elasticity](./barotropic_elasticity.md) | Barotropic (stress dependent) and pyknotropic (void ratio dependent) elastic model
[Bathytropic Elasticity](./bathytropic-elasticity.md) | Bathytropic (depth dependent) elastic model
[Linear Elasticity](./linear_elasticity.md) | Linear elastic model
[Thermal Elasticity](./thermal_elasticity.md) | Isotropic linear thermoelasticity with an explicit temperature history
**Perfectly plastic models for simple analyses** | 
[Matsuoka-Nakai](./matsuoka_nakai.md) | Linear elastic - perfectly plastic model with Matsuoka-Nakai yield and failure criterion
[Mohr-Coulomb](./mohr_coulomb.md) | Linear elastic - perfectly plastic model with Mohr-Coulomb yield and failure criterion available in three different implementations 
[Mohr-Coulomb-2-nonlocal](./mohr_coulomb.md#mohr-coulomb-2-nonlocal) | Mohr-Coulomb-2 with strain softening from peak to residual strength, regularised with an internal length (nonlocal averaging[@galavi2010])
**Clay, silt and peat** | 
[AVHP](./avhp.md) | Anisotropic Visco-Hypoplasticity (AVHP) as proposed by Niemunis & Grandas (2009)[@NiemunisGrandas09]
[AVISA](./avisa.md) | Anisotropic Viscous ISA model after Tafili & Triantafyllidis (2020)[@Tafili20b]
[Hypoplasticity (Clay)](./hypo-clay.md) | Hypoplastic constitutive model for clays proposed by Masin (2005)[@masin2005]
[Modified Cam Clay](./modified-cam-clay.md) | Generalized Modified Cam-Clay model with control over the shape of the yield surface and the stress ratio at critical state
[Soft Soil](./soft-soil.md) | Elastoplastic model for the primary compression of soft clays, clayey silts and peat: logarithmic stiffness, compression cap and Mohr–Coulomb failure[@plaxis2026mm]
[Soft Soil Creep](./soft-soil-creep.md) | Viscoplastic extension of Soft Soil: secondary compression, influence of the strain rate and stress relaxation[@vermeer1999]
**Sand, gravel and stiff soils under loading and unloading, e.g. excavations** | 
[Hardening Soil](./hardening_soil.md) | Generalized Hardening Soil model with stress-dependent stiffness and optional small strain stiffness (HSsmall)
[Hardening Soil (MC)](./hardening_soil_MC.md) | Hardening Soil model with Mohr–Coulomb (MC) failure surface
[Hardening Soil (MC) Bricks](./hardening_soil_MC_bricks.md) | Hardening Soil model with Mohr–Coulomb (MC) failure surface and small strain (Bricks) extension
[Hardening Soil (MN)](./hardening_soil_MN.md) | Hardening Soil model with Matsuoka–Nakai (MN) failure surface
[Hardening Soil (MN) Bricks](./hardening_soil_MN_bricks.md) | Hardening Soil model with Matsuoka–Nakai (MN) failure surface and small strain (Bricks) extension
**Sand under monotonic and cyclic loading** | 
[BAW-eBSM](./baw_ebsm.md) | Extended bounding surface model
[BC-HYPO-IGS-SF](./bc-hypo-igs-sf.md) | Bio-Cemented Hypoplasticity + Intergranular Strain + Semi-Fluidized State and Fabric Change Effects
[CAM-S](./cam_s.md) | Constitutive anamnesis model for sand: hypoplasticity with historiotropic yield surface, strain memory and semi-fluidized state, from preshearing to liquefaction (Tafili et al.)[@tafili2026cams]
[Hypoplasticity + GIS](./hypoplasticity_gis.md) | Hypoplastic model for sand according to von Wollfersdorff (1996)[@wolffersdorff1996] with generalized intergranular strain anisotropy extension (Mugele et al. (2024)[@mugele2024])
[Hypoplasticity + IGS](./hypoplasticity_igs.md) | Hypoplastic model for sand according to von Wollfersdorff (1996)[@wolffersdorff1996] with intergranular strain extension (Niemunis and Herle, 1997)[@niemunis1997]
[Hypoplasticity + ISA](./hypoplasticity_isa.md) | Hypoplastic model for sand according to von Wollfersdorff (1996)[@wolffersdorff1996] with intergranular strain anisotropy extension (Fuentes et al., 2020)[@fuentes2020]
[Hypoplasticity + ISA-SF](./hypoplasticity_isa-sf.md) | Hypoplastic model for sand according to von Wollfersdorff (1996)[@wolffersdorff1996] with intergranular strain anisotropy (ISA) and semi-fluidized state (SF) extension (Tafili et al., 2024)[@tafili2024hypoplastic]
[Sanisand](./sanisand.md) | Critical state compatible bounding surface plasticity model according to Dafalias & Manzari (2004)[@dafalias2004] available in two different implementations
[Sanisand-F](./sanisand_f.md) | Extension of the Sanisand model[@dafalias2004] to incorporate effects of fabric by Petalas et al (2019)[@petalas2020]
[Sanisand-MS](./sanisand_ms.md) | Extension of the Sanisand model[@dafalias2004] by a memory surface for the accumulation of strains under cyclic loading (ratcheting) according to Liu et al. (2019)[@liu2019sanisandms]
[Sanisand-MSf](./sanisand_msf.md) | Extension of the Sanisand model[@dafalias2004] to incorporate effects of memory surface and semi-fluidized states according to Yang et al. (2022)[@yang2022]
[Ta-Ger](./ta-ger.md) | Elastoplastic sand model based on the Ta-Ger formulation of Tasiopoulou and Gerolymos [@tasiopoulou2016,@tasiopoulou2016a]
**High-cycle accumulation** | 
[HCA-Sand](./hca-sand.md) | High-Cycle Accumulation (HCA) model for sand as proposed by Niemunis et al. (2005)[@NiemunisWichtmann05_model]. The current implementation allows coupling with the following models: Hypo-IGS, Hypo-ISA, Sanisand, Linear Elasticity
[HCA2](./hca2.md) | Second implementation of the High-Cycle Accumulation (HCA) model for sand[@NiemunisWichtmann05_model] with Hypo-IGS, Hypo-ISA or Hypo-GIS as control model: error-controlled integration, consistent tangent, optional loss of the cyclic history by monotonic strain, optional power law of the number of cycles
**Concrete, grout and fluids** | 
[Bingham](./bingham.md) | Elasto-viscoplastic model with a yield stress and a plastic viscosity (Bingham fluid)
[Concrete](./concrete.md) | Elastoplastic model for concrete and grout (Schädlich & Schweiger, 2014): hardening and softening in compression, tension softening (cracking), crack band regularisation

---

## References
