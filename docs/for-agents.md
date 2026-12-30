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
13.11.2026, J. Machacek - Factor of safety of a strength reduction with arc-length control
14.11.2026, J. Machacek - fos_basis of the factor of safety with arc-length control
15.11.2026, J. Machacek - Pressure HPi/HP and water-filled gap
19.11.2026, J. Machacek - Small sliding of IPS contact pairs
20.11.2026, J. Machacek - Arc-length control of numgeo of 18.11.2026: factor of safety undetermined, data line
07.12.2026, J. Machacek - Line numbers of numgeo-src 415c09f
12.12.2026, J. Machacek - Update the source of the material assignment check
23.12.2026, J. Machacek - Exact option names of numgeo-src 38dbaf8
25.12.2026, J. Machacek - Solver lines in the validation example
26.12.2026, J. Machacek - Line numbers in the example of a finding
27.12.2026, J. Machacek - Line numbers of numgeo-src 91ee2e9
28.12.2026, J. Machacek - Line numbers of numgeo-src c2541c2 with the Maxwell damping of truss, beam and shell elements
30.12.2026, J. Machacek - bounds of *Reduction without arc-length; moving loads
=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
-->

# For agents

pynumgeo is meant to be used by LLM agents as well as by people. This page lists what an agent needs:
where the facts are, how to get machine-readable output, and a working loop.

## Facts come from the catalogue, not from memory

Do not guess numgeo keywords, options, parameter orders or defaults. Ask the catalogue:

```python
import pynumgeo as ng

spec = ng.catalogue.keyword("*Step")
print([o.name for o in spec.options][:3])
model = ng.catalogue.material_model("mohr-coulomb")
print([p.name for p in model.parameters])
```

```text
['NAME', 'INC', 'NLGEOM']
['E', 'nu', 'c', 'phi', 'psi', 'theta']
```

`ng.catalogue.describe(name)` renders the same facts as text (keywords, `material:<model>`,
`element:<type>`), followed by the page of the numgeo manual where there is one;
`ng.catalogue.suggest(name)` proposes the closest known names for a misspelling. The file `llms.txt`
at the root of the documentation site summarises the API in one page.

## A working loop

1. Build or change a `Deck` with the API (or read an input with `ng.parse`).
2. `ng.validate(deck)`; fix every `error`, read every `warning`.
3. `ng.run(deck, workdir, check_only=True)` lets numgeo itself read the input (fast).
4. `ng.run(deck, workdir)`; act on `res.status` and `res.errors`.
5. Read the results with `ng.open_results(workdir, job)`.

Issues are plain data:

```python
deck = ng.parse_text("*Node\n1, 0., 0.\n2, 1., 0.\n*Element, type=u2-truss\n1, 1, 2\n").deck
issues = ng.validate(deck)
print(issues[0].as_dict())
```

```text
{'id': 'NG-MESH-008', 'severity': 'error', 'message': '1 element(s) have no material (*Solid section), e.g. [1]', 'location': None, 'keyword': None, 'source': 'src/database/database.f90:547-555'}
```

`source` names the numgeo source lines the check mirrors.

## Command line with JSON output

Every command takes `--json` and prints one JSON document. Each document starts with `"pynumgeo"`:
`{"program", "version", "author", "numgeo_version", "numgeo_source_commit"}`, the pynumgeo that wrote it
and the numgeo build it was made for; the table lists the fields that follow. `pynumgeo --version` prints
the version. Exit status: 0 fine, 1 errors found or the run failed, 2 usage error (for example a missing
file).

| command | output |
|---|---|
| `pynumgeo validate model.inp --json` | `{"input", "errors", "issues": [issue, ...]}`, errors first |
| `pynumgeo run model.inp --workdir w --json` | `{"status", "reason", "workdir", "exit_code", "duration", "steps", "errors"}` |
| `pynumgeo run model.inp --check-only --json` | the same, status `INPUT_ACCEPTED` or `FAILED` |
| `pynumgeo info "*Initial conditions" --json` | `{"name", "entries": [entry, ...]}`, the catalogue entries of a keyword (`material:<m>`, `element:<t>` also work) |
| `pynumgeo roundtrip model.inp -o out.inp --json` | `{"input", "equal_after_reading_back", "read_issues", "output"}` |
| `pynumgeo catalogue --json` | numgeo version, source commit and counts (`--list` adds all names) |

## Things that are easy to get wrong

- **Option names must be exact.** numgeo stops at an option that it does not know (`*Nset, nset=Top, generat`);
  the reader reports it (`NG-READ-*`), and the validator checks keywords added in Python (`NG-KW-*`).
- **Material names containing `elset` or `phases`.** `*Solid section` searches for `elset` and `*Material`
  for `phases` in the whole line. The validator reports such names (`NG-NAME-002`), the writer refuses them, and
  `deck.safe_names()` renames them with all references.
- **Node labels** must be 1..N in the order of definition (`Mesh.add_nodes` does this).
- **Exit status 0** does not prove success (older executables return it also after errors); use
  `RunResult.status`.
- **Units** must be consistent; pynumgeo's examples use m, kN, kPa, t, s.
- **File names** in the input (amplitude tables, initial-condition files) are lower-cased by numgeo;
  keep them lower case and in the job folder.
- **Build profile.** The default validates for the current numgeo developer build; for a public numgeo
  build use `ng.validate(deck, profile=ng.BuildProfile.public_build())`.
- **Factor of safety with arc-length control.** With `*Reduction, arc-length` the factor of safety of the
  step is `open_results(...).arc_length_summaries()[i].fos` (`fos_basis`: plateau at the end of the step or
  first plateau), not the factor of the last increment. Without a confirmed plateau `fos` is `None` and
  `fos_basis` is `"undetermined"`: run further (`arc-increments`, `max-displacement`) instead of taking the last
  factor. The options of `*Reduction` are read only together with `arc-length`; `bounds` without `arc-length` is an
  error (`NG-STEP-132`). With `arc-length` the data line needs finite positive values with
  dFoS_min <= dFoS_0 <= dFoS_max (`NG-STEP-135`).
- **Moving loads.** `*Dsload, moving` (pressure or traction on a rectangle or box), `*Dsload, moving, line` (3D) and
  `*Cload, moving` (point) take no further option. The data lines are: surface, direction, value; sizes; then at least
  two lines of the path with time, coordinates and factor. The path starts at the time 0 and covers the step
  (`NG-LOAD-132`); the smallest time increment must be small enough to follow it (`NG-LOAD-133`).
- **Pressure that varies along a coordinate.** `*Dsload` `HP` and `*Dload` `HPi` need seven fields: set, label,
  coordinate (`x`, `y`, `z` or `1`, `2`, `3`), `p1`, `c1`, `p2`, `c2`. The pressure is zero outside `c1`..`c2`;
  the coordinate is not optional (`NG-LOAD-115`).
- **Water-filled gap.** `*Normal, mechanical=penalty, water-filled gap` works with the contact discretisations
  `IPS`, `element mortar` and `NTN`, not with `doublepass` of an `IPS` pair (`NG-CONT-128`, `NG-CONT-129`).
- **Small sliding of IPS contact pairs.** `sliding=small` on `*Contact pair, discretisation=IPS` keeps the paired
  points of the mesh; `*Model change, contact pair, sliding=small` in a step, with data lines
  `slave surface, master surface`, changes a pair with finite sliding at the beginning of that step. Give the
  surfaces in the order of `*Contact pair`. Not with `doublepass` or `general`, not in a step with
  `*PFEM remeshing`, and there is no way back to finite sliding; pairs whose slave surfaces share faces change in
  the same step (`NG-CONT-130` to `NG-CONT-134`).
