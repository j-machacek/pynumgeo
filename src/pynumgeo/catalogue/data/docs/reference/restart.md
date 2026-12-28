# Restart 

## Restart write

```numgeo
*Restart write [, stress]
```

The `*Restart write` keyword has to be specified in the step environment. The requested output is written at the end of the step in which the keyword is defined.

### Complete restart

```numgeo
*Restart write
```

Without an additional option, the command generates all files required to continue the analysis using the `*Restart read` command described below. For u-T solids, this includes nodal temperatures and increments, integration-point state and the constitutive temperature `TEMP_MAT` of Thermal elasticity. These values are stored in double precision. The solution of all degrees of freedom (displacements, rotations, pore pressures, fluid displacements, volume ratio, mean pressure, concentration, with their velocities and accelerations) and the reference state of the [relative ground springs](boundary-conditions/dsload.md#relative-displacement-installation-formulation) are written in double precision to `<job>_restart/_solution_step_<n>.dat`.

### Stress field

```numgeo
*Restart write, stress
```

The `stress` option writes the final committed stress field at all integration points to a binary file. The file is written to

```text
<job name>_restart/stress_step_<step number>.bin
```

For example, step 1 of a job named `mc_equilibrium` creates

```text
mc_equilibrium_restart/stress_step_1.bin
```

A separate file is written for every step containing `*Restart write, stress`. The file can be imported as the initial stress field of another analysis using

```numgeo
*Initial conditions, Type=stress, File=<filename>, Mesh=matching
```

as described in the [initial stress documentation](initial-conditions/stress.md#file).

The stress file contains only the integration-point stress vectors and the information required to verify a matching mesh. It does not contain strains, void ratio, temperatures, constitutive state variables or other material-specific history. It therefore cannot resume a coupled thermal analysis. Consequently, it is not a complete restart file and cannot be read using `*Restart read`.

To write both a complete restart state and a stress field at the end of the same step, specify both commands:

```numgeo
*Restart write
*Restart write, stress
```

---

## Restart read

```numgeo
*Restart read, step = <step number>
```

With this option a restart of a previous calculation is performed. The new analysis starts after the step number specified with `<step number>`. Note that the restart files have to be written beforehand in the specified step using the `*Restart write` command without the `stress` option. The input file specified in the restart analysis has to define the complete database the previous job has used and has to contain the same number of steps the original job had. Technically, the exact same input file can be used again with the addition of the `*Restart read` command. It is also possible to redefine the model (e.g. change material properties). However, the same mesh has to be used. The model changes of the skipped steps (`*Model change` of [elements](model-change/elements.md#restart), [materials](model-change/material.md), [friction parameters](model-change/friction.md) and [contact pairs](model-change/contact-pair.md#restart)) are applied from the input deck before the restart files are read (log message `Model change of the skipped step ... replayed (restart)`).

The restart analysis has to be specified in the command line using `oldjob=<old job name>`, where `<old job name>` is the job name of the analysis the restart is performed for. `*Restart read` without `oldjob` stops with an error message. A missing restart file stops the analysis with the name of the file; a warning is written if the input file has no step after `<step number>`.

!!! warning "Name of the restarted job"

    The restarted job needs another name than the job which it continues (`out=<new job name>`), if it writes restart files itself: a job deletes the content of its directory `<job>_restart` at the start. numgeo stops with an error message before any file is deleted if both names are equal.

!!! note "Restart files of earlier versions"

    Restart files written before `_solution_step_<n>.dat` was introduced hold no rotations, fluid displacements, volume ratio, mean pressure and concentration. Models with such degrees of freedom other than rotations and models with relative ground springs which continue in the next step are refused with an error message. For models with beams or shells a warning is written: the rotations start from zero, and the section forces of beams and shells that are activated or reset after the restart are wrong. Write the restart files again with the current version. The elements `U3P3-SAT-MINI-AX` and `U3PMEAN3-SOLID-MINI-AX` have six integration points since then; their earlier restart files cannot be used.

!!! note "Maxwell damping"

    The stresses of the [Maxwell components](material/damping.md#maxwell-damping) are part of the element records. A material that receives Maxwell damping only in the restarted analysis starts without damping stresses. For beam and shell elements this requires restart files of this version: files of earlier versions do not hold the reference values, and numgeo stops with an error message.

!!! note "Temperature and material history"

    The temperature `TT` of [u-T solid elements](element/elements-ut.md) is part of the node records of the restart files, and the material temperature is part of the state variables of the integration points. No separate thermal restart file is written. Keep the mesh, the element types and the material models unchanged; the time increment may change.

!!! note "Dynamic steps"

    The HHT time integration of a [`*Dynamic`](step/dynamic.md) step uses the forces of the last converged increment. The element forces are part of the element records; the external forces of the last converged increment (loads, contact and interaction forces) are written to `<job>_restart/_RHS_step_<n>.dat.f_ext` (`_RHS_step_<n>_submodel.dat.f_ext` for a submodel) in double precision. A dynamic step that continues from restart files without this file (restart files written before 07.12.2026) stops with an error message: write the restart files again with the current version. A static step can continue from such files.

!!! note "Wells"

    The water levels of [wells](boundary-conditions/well.md) are written to `<job>_restart/_wells_step_<n>.dat`. A well of the continued analysis starts with the level of the well with the same name.

!!! note "IPS contact"

    The converged state of the integration points of [IPS contact pairs](contacts/contact-pair.md#discretisation) is written to `<job>_restart/_ips_contact_step_<n>.dat` (`_ips_contact_step_<n>_submodel.dat` for a submodel) and restored by `*Restart read`: contact status, contact stresses, gap, state variables of the friction model (e.g. the plastic normal displacement of Mohr-Coulomb friction and, with [softening](contacts/interaction.md#softening-of-friction-and-dilatancy), the accumulated plastic slip), penalty factors, the reference gap of [`gap=activation`](contacts/contact-pair.md#gap) and `adjust`, the partner node and projection history of each point, and the reference of [small sliding](contacts/contact-pair.md#small-sliding-with-ips) (partner, normal and tangents, gap, relative displacement and integration measure of the reference configuration, and the step of its capture). Merged contact pairs ([slave surfaces with common nodes](contacts/contact-pair.md#several-contact-pairs-on-one-slave-surface)) are included. The restarted analysis continues with the penalty factors of the restart step; they are not initialised again. The contact pairs, surfaces, interactions and numbers of integration points of the restarted model must be those of the original model; a difference stops the analysis. The analysis also stops if

    - the restart directory holds no such file (restart files written before 07.11.2026): the contact state cannot be restored;
    - a surface pair used small sliding before the restarted step, but the file holds no reference for its integration points (files written before 19.11.2026, or a restarted input whose `sliding=small` and [`*Model change, contact pair`](model-change/contact-pair.md#restart) definitions differ from the original ones);
    - the step with which the analysis continues removes or activates elements ([`*Model change, remove/add`](model-change/elements.md#restart)): the contact topology is rebuilt at the beginning of such a step, which the restart does not reproduce. Write the restart files in a step that is not followed by such a step.

!!! note "Continued step"

    The node and element records of the restart files hold the values in double precision (17 significant digits). The step that follows the restart starts with the initial time increment of its own step definition, like the same step of an uninterrupted analysis; the last time increment before the restart is not used. Except in dynamic steps, its first increment starts from the restored state without extrapolation, as in the uninterrupted analysis. Only a step continued after a PFEM remeshing starts differently.

!!! note "Embedded regions"

