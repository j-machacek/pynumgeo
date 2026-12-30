<!--
=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
                                               pynumgeo
                             Python API for the finite element code numgeo
                                    Copyright (C) 2026 Jan Machacek
=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~

Author: Jan Machacek

pynumgeo writes, checks and runs numgeo input files and reads numgeo results. It follows the
development of numgeo: new developments in the numgeo source code are taken over into the API, and a
CI pipeline tests every change.

License: BSD-3-Clause, see LICENSE.

History
26.10.2026, J. Machacek - Initial version
27.10.2026, J. Machacek - Version 2026.2.0.dev2
29.10.2026, J. Machacek - Logo, links to PyPI and the documentation, documentation built with Zensical,
                          installation of the pre-releases from PyPI, NOTICE
30.10.2026, J. Machacek - Version 2026.2.0.dev3 with *Model change, friction
31.10.2026, J. Machacek - Version 2026.2.0.dev4 with the Concrete model
03.11.2026, J. Machacek - Version 2026.2.0.dev5 with *Assign material, from-file, binary-zlib, SF and IP
                          and *Integration point in the field output
07.11.2026, J. Machacek - Version 2026.2.0.dev6 with the softening of the Mohr-Coulomb friction
13.11.2026, J. Machacek - *Reduction, arc-length and *Embedded region, interaction, reduction
15.11.2026, J. Machacek - Version 2026.2.0.dev7 with the pressure HPi/HP, the water-filled gap with IPS, TANGENT
                          and E_MAX of Hardening-Soil-MN, *PFEM remeshing, 3D u-J elements, include and line
                          length rules of the reader
19.11.2026, J. Machacek - Small sliding of IPS contact pairs: sliding=small of *Contact pair and *Model change,
                          contact pair
20.11.2026, J. Machacek - Version 2026.2.0.dev8 with the small sliding of IPS contact pairs and the arc-length
                          control of numgeo of 18.11.2026 (values of the options and of the data line, factor
                          of safety undetermined without a plateau); version 2026.2.0.dev9 with the line
                          numbers of read_step_.f90 of numgeo-src 1f48283 in all references
07.12.2026, J. Machacek - Version 2026.2.0.dev10 with the numgeo developer source of 07.12.2026 (415c09f):
                          *Contact integration, integration= and sliding distance of *Contact pair, stiffness
                          of *PPP-stabilisation, *Relative permeability=tabular, SANISAND-MS, U10PP4 and
                          U20PP8, history= of *PFEM write, initial velocity and acceleration of *Dynamic;
                          reference pages of the numgeo documentation 59daf8e1
10.12.2026, J. Machacek - numgeo of 10.12.2026: numgeo chooses the integration of the IPS contact faces;
                          *Contact integration and integration= of *Contact pair removed, nigp in 2D and 3D
                          with the numbers allowed for the face types of both surfaces;
                          allocation= of *Contact pair instead of nlgeom and sliding distance (numgeo-src d4f4389)
12.12.2026, J. Machacek - Version 2026.2.0.dev11 for numgeo-src db7d9c7. Compact matrix storage,
                          nodal force control, u-T material checks and solver timings.
20.12.2026, J. Machacek - Version 2026.2.0.dev12 for numgeo-src 783321b. Soil models, initial
                          state profiles, Coulomb adhesion and pressure-controlled termination.
21.12.2026, J. Machacek - Version 2026.2.0.dev13 for numgeo-src 463db620. Saturated quadratic
                          tetrahedra, signed member and shell strain, and tendon prestress.
22.12.2026, J. Machacek - Version 2026.2.0.dev14 for numgeo-src 463db620 with the Soft Soil Creep model.
                        - Version 2026.2.0.dev15: numgeo-src eefd3b41 with Maxwell damping
                          (*Damping, type=Maxwell), axisymmetric u-T solid elements, volumetric contraction of
                          solid elements, ageing, creep and shrinkage of the Concrete model and bulk viscosity of
                          explicit steps (*Mechanical viscosity=bulk_rate)
23.12.2026, J. Machacek - numgeo-src 38dbaf8: options are read by their exact names, unknown options are errors;
                          reference pages of the numgeo documentation b2f90ddd
25.12.2026, J. Machacek - Groundwater: *Well, *Hydraulic evaluation, three-dimensional flow elements
                        - *Solver, Schwarz (domain decomposition)
26.12.2026, J. Machacek - *Hydraulic evaluation = profile, default of 4-node quadrilaterals and 8-node hexahedra
                        - *Solver, Schwarz, local=pardiso|mumps: library which factorizes the subdomains
                        - *Frequency = <n>, first increment: output of the first increment of a step
                        - *Controls, pw, balance [, deactivate]: water balance of the increment
27.12.2026, J. Machacek - numgeo-src 2169cec6: *Hydraulic evaluation = profile of all element shapes, error with
                          explicit dynamics
                        - numgeo-src 91ee2e9: constitutive model CAM-S, host elements of *Embedded region need
                          displacements, amplitude= and stiffness of *Contact penalty, options of *Boundary
28.12.2026, J. Machacek - numgeo-src c2541c2: *Damping, type=Maxwell of truss, beam and shell
                          elements
                        - numgeo-src ff1b151: line numbers of Mohr-Coulomb-2
30.12.2026, J. Machacek - Version 2026.2.0.dev16: strength reduction with bounds, constitutive models
                          Mohr-Coulomb-2-nonlocal, HCA2, Hardening-Soil and BAW-eBSM, *Embedded region with an
                          interaction surface, moving loads, further checks; reference pages of the numgeo
                          documentation f3f43d74; numgeo builds that the features need
=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
-->

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pynumgeo-logo-dark.svg">
    <img src="docs/assets/pynumgeo-logo.svg" alt="pynumgeo" height="80">
  </picture>
</p>

# pynumgeo

[PyPI](https://pypi.org/project/pynumgeo/) ·
[Documentation](https://j-machacek.github.io/pynumgeo/) ·
[numgeo](https://www.numgeo.de) ·
[numgeo documentation](https://j-machacek.github.io/numgeo/)

Python API for the finite element code [numgeo](https://www.numgeo.de): the object model of a numgeo
input deck, reading and writing input files, validation against what the solver accepts, running the
solver, and reading its results — headless, on Windows and Linux.

```python
import pynumgeo as ng

deck = ng.read("model.inp")              # numgeo input -> Deck (mesh, materials, steps, ...)
issues = ng.validate(deck)               # what numgeo would reject or read differently
ng.write(deck, "job/model.inp")          # normal-case, deterministic numgeo input
res = ng.run(deck, "job", job="model")   # run numgeo, judge the outcome from its report files
frames = ng.open_results("job", "model").frames()
```

```console
pip install --pre pynumgeo               # Python 3.11+; runtime dependencies: numpy, pydantic 2
pynumgeo validate model.inp              # every command also has --json
pynumgeo run model.inp --workdir runs/m1
pynumgeo info "*Initial conditions"
pynumgeo --version
```

The [documentation](https://j-machacek.github.io/pynumgeo/) is built with [Zensical](https://zensical.org)
from `docs/` (`pip install -e ".[docs]"`, then `zensical serve`); `docs/llms.txt` is a one-page summary for
agents.

pynumgeo `2026.2.0.dev16` is a pre-release for `numgeo2026-v2` and is developed for numgeo of 28.12.2026
(source `ff1b1510`).

New in this version:

- strength reduction with bounds of the factor of safety: `*Reduction, arc-length` with `bounds`, `bounds=direct`
  and `refine-mesh=<n>`
- constitutive models `Mohr-Coulomb-2-nonlocal`, `HCA2`, `Hardening-Soil` and `BAW-eBSM`
- beams and shells embedded in the soil with an interaction surface: `*Embedded region, interaction-surface`, for
  shells with `section=plate`
- moving loads: `*Dsload, moving`, `*Dsload, moving, line` and `*Cload, moving`
- further checks of options, names and numbers in the input file

Some features need a recent numgeo build:

| numgeo build from | needed for |
|---|---|
| 20.12.2026 | moving loads |
| 22.12.2026 | `Soft-Soil-Creep`, Maxwell damping and volumetric contraction of solid elements |
| 26.12.2026 | `*Well`, `*Hydraulic evaluation`, three-dimensional flow elements, `*Solver, Schwarz`, `*Frequency = <n>, first increment` |
| 27.12.2026 | `*Hydraulic evaluation = profile` for all element shapes |
| 28.12.2026 | bounds of the factor of safety, `Mohr-Coulomb-2-nonlocal`, `HCA2`, `CAM-S`, `integration=material` and `reduction` of embedded shells, Maxwell damping of truss, beam and shell elements |

Builds before 23.12.2026 misread names that contain option words, for example a node set `FindFix`. pynumgeo does
not rename such names.

The bundled reference pages come from the numgeo documentation, version `a689073e` with later updates. Among others
the pages on the strength reduction, embedded regions, contact penalty factors, equations, surface loads,
concentrated loads, `Mohr-Coulomb`, `Hardening-Soil`, `BAW-eBSM` and `HCA2` have the state of 28.12.2026
(`f3f43d74`). `NOTICE` lists the origin of the pages. The input file header records the pynumgeo version, author and
target numgeo build.

Use `Step.contraction()` for signed axial or directional shell strains and
`Step.tendon_prestress()` to jack a truss to a specified force. Validation checks the
selected elements and flags conflicting strain and force targets in the same step.

The catalogue describes the constitutive models with their parameters, defaults and state variables, among them
`Mohr-Coulomb-2-nonlocal`, the high-cycle accumulation model `HCA2` (`HCA2-Hypo-IGS`, `HCA2-Hypo-ISA`,
`HCA2-Hypo-GIS`), `CAM-S`, `Hardening-Soil`, `Hardening-Soil-MC`, `BAW-eBSM`, `Soft-Soil` and `Soft-Soil-Creep`.
Validation covers spatial initial state profiles, directional conductivity tables and pressure-dependent Coulomb
adhesion.

A step that `*Termination` ends early at an excess pore pressure (`PEX`) counts as completed if the `.log` confirms
the set, the limit and the time. For a stress or strain component numgeo writes no record: the step is reported as
incomplete, and its note names the criterion.

### Material damping

`pynumgeo.damping` calculates the coefficients of Rayleigh damping and the components of Maxwell
damping (`*Damping, type=Maxwell`), which give a nearly constant damping ratio between two
frequencies or follow the curve of an existing Rayleigh damping.

```python
from pynumgeo.damping import MaxwellDamping, rayleigh_coefficients

d = MaxwellDamping.constant(0.03, 0.5, 25.0)             # 3 % between 0.5 and 25 Hz
material.properties.append(d.keyword())
print(d.deviation, d.stiffness(1.0))                     # deviation from 3 %, stiffness factor at 1 Hz

alpha, beta = rayleigh_coefficients(0.03, 1.0, 9.0)      # Rayleigh damping, 3 % at 1 and 9 Hz
d = MaxwellDamping.from_rayleigh(alpha, beta, 1.0, 9.0)  # Maxwell components that follow it
```

### Compact direct solves and nodal force control

For an implicit step with displacements, the following example enables compact matrix storage
and checks force equilibrium at each node in addition to the global criterion.

```python
step.add("*Solver", options=["Pardiso", "compact"])
step.add("*Controls", options=["u", "local"], data=[[0.01]])
```

Compact storage is optional for direct Pardiso and MUMPS. It cannot be combined with `iterative`.
For IPS contact the `allocation` option takes `nearest`, `all` or a non-negative radius.
Use `nigp` to set the number of integration points per face. The old `*Contact integration`,
`integration=` and `sliding distance` options have been removed.

Use `["u", "local", "replace"]` to replace the global force check. The correction or energy
criterion still applies. The tolerance must be strictly between zero and one. Local control
is unavailable for reduction or explicit dynamic steps. For initial velocities or accelerations
use initial conditions and a regular `*Dynamic` step.

`ng.open_results(directory, job).time_statistics()` reads the total seconds, phase timings,
solver call counts, compact matrix sizes and number of discarded intervals. Parent timings
include their subphases. Worker sums (`thread_seconds=True`) can exceed elapsed time.
Explicit dynamic increments expose `wall_time` for the current format and `cpu_time` for
older files with a CPU time column.

Author: Jan Machacek. Licence: BSD-3-Clause (`LICENSE`). The numgeo reference texts bundled with the
package are covered by the numgeo copyright notice in `NOTICE`.
