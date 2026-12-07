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
                          and *Integration point in the field output (with help of Claude Opus 5.5)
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
                          reference pages of the numgeo documentation 59daf8e1 (with help of Claude Opus 5.5)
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

pynumgeo `2026.2.0.dev10` is a pre-release (hence `pip install --pre`) built against the numgeo developer
source `834564ed` (`numgeo2026-v2`), with `*Model change, friction` of `60fca8b5`, the Concrete model (`*Mechanical = Concrete`) of the numgeo developer source of 31.10.2026, `*Assign material, from-file` of `60135dc`, the VTK output `binary-zlib`, `SF` and `IP` of `7052b69` and the field output `*Integration point` of the numgeo developer source of 02.11.2026 and the softening of the Mohr-Coulomb friction (`*Friction, model=Mohr-Coulomb` and `*Model change, friction` with tan(δ_r), u_r) of the numgeo developer source of 06.11.2026, the arc-length control of the strength reduction (`*Reduction, arc-length`, its `.sta` output) and the strength reduction of embedded interfaces (`*Embedded region, interaction, ..., reduction`) of the numgeo developer source of 13.11.2026, and the pressure that varies linearly along a coordinate (`*Dload` `HPi`, `*Dsload` `HP`), the option `water-filled gap` of `*Normal` with the discretisation `IPS`, the optional parameters `TANGENT` and `E_MAX` and the automatic `Ei` of Hardening-Soil-MN(-Bricks), `*PFEM remeshing`, the 3D u-J elements and the rules for include lines and for lines that are too long of the numgeo developer source of 15.11.2026, and the small sliding of contact pairs with the discretisation `IPS` (`sliding=small` of `*Contact pair` and `*Model change, contact pair, sliding=small`) of the numgeo developer source of 19.11.2026 (`1f48283`), which also has the arc-length control as revised on 18.11.2026 (finite positive values of the options and of the data line of `*Reduction, arc-length`, the factor of safety of a step without a plateau is undetermined), and the integration of contact pairs with the discretisation `IPS` (`*Contact integration`, the options `integration` and `sliding distance` of `*Contact pair`), the option `stiffness` of `*PPP-stabilisation`, the options `formulation` of `*FPL-stabilisation` and `stiffness` of `*Damping`, the option `type` of `*Dsload`, `*Relative permeability = Tabular`, the model SANISAND-MS, the elements U10PP4 and U20PP8, the option `history` of `*PFEM write` and the initial velocity and acceleration of the first `*Dynamic` step (the option `initial` of `*Dynamic` is no longer accepted) of the numgeo developer source of 07.12.2026 (`415c09f`), with the reference pages of the numgeo documentation `59daf8e1`; every reference to the step reader (`src/input/read_step_.f90`) in the rules, the messages and the catalogue cites the lines of one numgeo developer source (`1f48283` in `2026.2.0.dev9`, `415c09f` since `2026.2.0.dev10`); `2026.2.0` will be released together with numgeo2026-v2. Every input file it writes starts with a header that names the
pynumgeo version, its author and the numgeo build it was written for.

Author: Jan Machacek. Licence: BSD-3-Clause (`LICENSE`). The numgeo reference texts bundled with the
package are covered by the numgeo copyright notice in `NOTICE`.
