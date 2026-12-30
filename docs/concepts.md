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
27.10.2026, J. Machacek - diff, text tokens, include files, comments, fragments; safe names of
                          interactions
13.11.2026, J. Machacek - Results of a strength reduction with arc-length control
14.11.2026, J. Machacek - Factor of safety of the plateau at the end of the step (fos_basis)
15.11.2026, J. Machacek - Include lines and lines that are too long as numgeo reads them since 31.10.2026
20.11.2026, J. Machacek - Factor of safety undetermined without a plateau (numgeo of 18.11.2026); line
                          numbers of read_step_.f90 of numgeo-src 1f48283
07.12.2026, J. Machacek - Line numbers of numgeo-src 415c09f
12.12.2026, J. Machacek - Update the step reader lines in the validation example
23.12.2026, J. Machacek - numgeo-src 38dbaf8 compares options by their names
25.12.2026, J. Machacek - Results of wells
27.12.2026, J. Machacek - Line numbers of numgeo-src 91ee2e9
28.12.2026, J. Machacek - Line numbers of numgeo-src c2541c2
30.12.2026, J. Machacek - A step that uses up its increments is an error since 23.12.2026; early end of a step by
                          *Termination; bounds of the factor of safety; names with other letters than a to z
=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
-->

# Concepts

## Two layers: syntax and deck

pynumgeo reads an input file in two steps.

1. **Syntax** ([`pynumgeo.io.lexer`](api/io.md), [`pynumgeo.io.syntax`](api/io.md)): numgeo's
   preprocessing is emulated line by line, and the lines are grouped into keyword blocks
   (`KeywordBlock`: keyword, options, data lines, child blocks, source position).
2. **Deck** ([`pynumgeo.deck`](api/deck.md), [`pynumgeo.mesh`](api/mesh.md)): the blocks are
   interpreted as numgeo interprets them: a `Mesh` (numpy arrays of coordinates and connectivity, node
   and element sets, surfaces), materials, sections, amplitudes and steps. Keywords pynumgeo has no
   typed model for stay generic `Keyword` objects (keyword, options, data, children), so nothing is
   lost.

Decks compare by meaning: `deck_a == deck_b` ignores source positions, the spelling case of keywords
and options, and `1` versus `1.0`. `ng.diff(deck_a, deck_b, rtol=1e-9)` lists where two decks differ, with a relative
tolerance for reals.

```python
import pynumgeo as ng

a = ng.parse_text("*Node\n1, 0., 0.\n2, 1., 0.\n*Element, type=u2-truss\n1, 1, 2\n").deck
b = ng.parse_text("*NODE\n1,0.0,0.0\n2,1,0\n*ELEMENT,TYPE=U2-TRUSS\n1,1,2\n").deck
print(a == b)
```

```text
True
```

## The reader reads like numgeo

numgeo copies the input into an internal file before it parses it
(`src/input/input_create_internal_input_.f90`). pynumgeo emulates every rule: lines are read into 1024
characters, `**` starts a comment, a line that starts with `*Include` is an include, ASCII letters
are upper-cased, blanks are removed (except between `$` signs), a trailing comma is dropped, and the
line `*AMPLITUDE,NAME=DEFAULT,TYPE=RAMP` is prepended. Names with letters such as `ü` are read as UTF-8, or as
Latin-1 if the file is not UTF-8; pynumgeo writes UTF-8.

numgeo stops if a line is too long, and the reader reports it as an error: a line that fills the 1024
characters without a `**` (`NG-READ-INPUT-LINE-TOO-LONG`), and a line that has more than 256 characters
after its blanks and its comment are removed (same id). One case has no message in numgeo: if the 1024th
character of a line is a blank, the data behind it is not read. The reader warns
(`NG-READ-INPUT-LINE-CUT`).

numgeo compares the options of most keywords by their exact names and stops at an option that it does not
know. The reader reports such options as errors:

```python
text = "*Node\n1, 0., 0.\n2, 1., 0.\n*Nset, nset=Fix, generat\n1, 2, 1\n"
result = ng.parse_text(text, name="model.inp")
print(result.issues[0])
```

```text
NG-READ-MESH-031 error  model.inp:4  unknown option 'generat'
```

numgeo executables built before 23.12.2026 search for the option words inside the option text instead: a set
named `FindFix` switches on their `find` option. Avoid option words inside names if a deck has to run with such
an executable; pynumgeo does not report them, because it follows the numgeo source given in its version.

Reader issues have ids `NG-READ-*`; `parse` returns them with the deck, `read` raises `ReadError` if
one of them is an error.

## Node and element labels

numgeo uses the members of node sets as positions in its node array. Node labels must therefore be
1..N in the order of definition; with other labels numgeo computes wrong results or stops. The validator
reports such meshes (`NG-MESH-*`), and `Mesh.renumbered()` returns a copy numbered 1..N together with
the maps from the old labels.

## Writing: normal case and one canonical form

The writer emits one canonical form per construct, in normal case: keywords in sentence case as in the
numgeo manual (`*Initial conditions`, `*Solid section`), option keys and words in lower case, names in
the spelling of the deck (`*Nset, nset=Top`). numgeo upper-cases every line, so the spelling does not
change the meaning. It converts only the letters a to z: `Grün` and `GRÜN` are two names. Reals are
written with Python's shortest exact representation (`repr`), so a value survives writing and reading
unchanged. No line is longer than 256 characters; element records that would be longer are split over
two lines, as numgeo allows. The same deck gives the same bytes on every platform.

Text tokens are tokens as numgeo reads them: `Keyword.make("*Density", data=[["2.0"]])` holds the number
`2.0`, and option values compare by value (`frequency=1` equals `frequency=1.0`).

**Include files.** `ng.write_texts(deck, includes={"mesh": "model-mesh", "materials": "material-definitions"})`
writes the numgeo-GiD layout: the main file includes `model-mesh.inp` (nodes, elements, sets, surfaces) and
`material-definitions.inp` where those parts stood. numgeo copies an include into the input before reading it,
so the files mean the same as one file; `ng.write(deck, path, includes=...)` writes them next to `path`, and
`ng.parse` (or `ng.parse_text(text, includes={name: text})`) reads them back as the same deck.

**Comments.** Every object of a deck (keyword, element block, set, surface, material, amplitude, section, step,
and `Mesh.comment` for `*Node`) has an optional `comment` that the writer puts above it as `**` lines;
`Deck.end_comment` goes above `*End input`. Comments are not part of comparisons; the reader does not fill them.

**Fragments.** `ng.parse_fragment(text, "step")` reads keyword lines that a user types for a step (or a
`"material"`, or the `"model"`), preprocessed and grouped like a whole deck; `ng.data_tokens(line)` gives the
tokens of one data line as numgeo reads it (`None` for a blank or comment line); `ng.format_keyword(kw)` and
`ng.format_material(m)` render single objects, e.g. for a preview.

Parts and instances are read into one flat model; their sets are named `<instance>.<set>`, as numgeo
names them internally. The writer refuses names that numgeo would read as options (`WriteError`). Only material
names are affected: `*Solid section` searches for the word `elset` and `*Material` for `phases` in the whole line.
`deck.safe_names()` renames every such material together with all references and returns the mapping
(`{"ElsetSand": "ElstSand"}`).

## Validation

`ng.validate(deck)` runs every registered rule and returns `Issue` objects, sorted errors first:

| field | meaning |
|---|---|
| `id` | stable rule id, `NG-<AREA>-<nnn>` (`MESH`, `NAME`, `REF`, `MAT`, `STEP`, `BC`, `LOAD`, `IC`, `CONT`, `OUT`, `AMPL`, `KW`) |
| `severity` | `error` (numgeo stops, or reads the input differently from what it says), `warning`, `info` |
| `message` | what is wrong, in the words of the input |
| `location` | `file:line` when the deck was read from a file |
| `source` | the numgeo source lines the rule mirrors |

```python
from pynumgeo.validation import rules

r = {x.id: x for x in rules()}["NG-STEP-128"]
print(r.severity, "|", r.title, "|", r.source)
```

```text
warning | a step should have a *Boundary | src/input/read_step_.f90:3590,3622; src/soe/soe_apply_boundary_conditions_.f90:92
```

The validator targets a numgeo build. The default, `BuildProfile.full()`, is the current developer
build; `BuildProfile.public_build()` is a build with `public_version = .true.`, which rejects the
non-public constitutive and contact models.

## Running numgeo and judging the outcome

Older numgeo executables return exit status 0 also after an error, and the current one still does in a few
cases. `ng.run` therefore decides the outcome from the report
files: the end markers of the `.log`, the step blocks of the `.sta` (was every step completed?), the
error and warning messages of `.log`, `.msg` and the console. Each solver message is matched against
the message inventory of the catalogue, so `RunResult.errors` names the source line that wrote it.

| status | meaning |
|---|---|
| `SUCCESS` | end marker written, no error, every step reached its end time |
| `FAILED` | numgeo reported an error (or stopped without its end marker) |
| `INCOMPLETE` | no error, but a step did not reach its end time or was not run |
| `TIMEOUT` | the time limit was reached and the process was stopped |
| `CRASHED` | the process died abnormally (signal, Fortran runtime error) without a numgeo error |
| `INPUT_ACCEPTED` | `check_only=True`: numgeo read the input and built the model |

A step that uses up its increments (`inc=`) before its end time is an error of numgeo builds from 23.12.2026 on, and
the run is `FAILED`. Older builds end such a step without a message and start the next one; `ng.run` finds this in the
`.sta` and reports `INCOMPLETE`.

A step that a `PEX` criterion of `*Termination` ends early counts as completed if the `.log` confirms it. For a stress
or strain component numgeo writes no record: the step stays incomplete, and its `note` names the criterion.

## Results

`ng.open_results(workdir, job)` gives access to the VTK frames (`frames()`, with point and cell data as
numpy arrays), the print files (`print_series()`, one time series per set member), the wells (`well()`, water level and
discharge per step) and the `.sta` rows.
Column names of print files are built in numgeo's data order; where numgeo's header disagrees with the
data, the reader says so in `issues`.

A strength reduction step with arc-length control (`*Reduction, arc-length`) continues into the failure
mechanism. Its `.sta` rows carry the control of each increment (`StaRow.control`: `F` factor of safety
prescribed, `A` arc-length control), and `arc_length_summaries()` returns the summary numgeo writes at the
end of the step (`ArcLengthSummary`): why the step ended, the increment and factor of safety at the switch
to the arc-length control, the first plateau (`first_plateau_*`), the factor of safety of the step (`fos`,
with `fos_min` and `fos_max`) and the peak. `fos_basis` says what `fos` is: the mean over the windows at
the end of the step if they agree (`"plateau at the end"`, the normal case), else the first plateau
(`"first plateau"`). If no plateau was confirmed, numgeo gives no factor of safety: `fos_basis` is
`"undetermined"` and `fos` is `None`; the factor of the last increment (`last_fos`) and the means of the
windows remain for inspection. (numgeo before 18.11.2026 wrote the mean over the windows at the end of the
step in this case, `"no plateau"`.) The factor of safety of the step is `fos`, not the factor of the last
increment. With `bounds=direct` numgeo also writes a table of the limit analysis (one row per mesh) into the
`.sta`, before the first increment; `sta()` skips it.

## The catalogue

Everything numgeo-specific - keywords and their options and data lines, element types, constitutive
models and their parameters, output variables, messages, units - comes from the catalogue
([`pynumgeo.catalogue`](api/catalogue.md)). It is generated from the numgeo source; every entry
records the source lines it comes from, and an anchor (a hash of the source line) shows when numgeo has
changed. `describe()` renders an entry
for people and agents, together with the page of the numgeo manual where there is one.

## Units

numgeo has no unit system of its own; the values must be consistent. pynumgeo's examples and defaults
use metres, kilonewtons, kilopascals, tonnes and seconds (m, kN, kPa, t, s). 38 constants inside numgeo
presuppose a unit system (for example the bulk modulus of the solid grains in some saturated u-p
elements, `15e6`, i.e. 15 GPa in kPa); the catalogue lists them with their source lines under `units`.

<!-- author: Jan Machacek, jan-machacek@outlook.com -->
<!-- 21.12.2026, J. Machacek - Signed structural strain and tendon verification -->

## Signed strain or jacking force

Use [Step.contraction and Step.tendon_prestress](api/deck.md#structural-loads) in a step.
A positive fraction shortens the member or the shell's transverse direction, and a negative fraction
extends it. Tendon jacking takes a positive tensile force per truss. Repeat the force target to hold it
and omit it to lock off. Each strain load needs its own time law in each step.
