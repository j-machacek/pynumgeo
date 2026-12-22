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
=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
-->

# Deck

<!-- author: Jan Machacek, jan-machacek@outlook.com -->
<!-- 21.12.2026, J. Machacek - Signed structural strain and tendon verification -->
<!-- 22.12.2026, J. Machacek - Volumetric contraction of solid elements -->

## Structural loads

`Step.contraction` takes a signed **fraction**. Positive shortens and negative
extends the free length. The default ramp starts at zero.

```python
# The sets and steps belong to an existing deck.
step = deck.step("Loading")
step.contraction("Tie", 0.0025)                         # 0.25% axial shortening
step.contraction("Strut", -0.0025, application="instant")
step.contraction("Ring", 0.0025, axis="Y")             # transverse to Y
step.contraction("Taper", 0.0025, axis="Y", gradient=-0.0005, datum=4.0)
step.contraction("Grout", -0.003, axis="VOLUMETRIC")    # solid elements expand by 0.3 % of their volume
```

`AXIAL` is the default for 2D and 3D beams and trusses. The shell's longitudinal
axis is X, Y or Z. Its gradient and datum are a pair in inverse length and length.
`VOLUMETRIC` is the total volumetric strain of single-phase solid elements (u and
u-solid, plane strain, axisymmetric and 3D), one third in each direction.
For a named amplitude use `amplitude="Travel"` with an amplitude defined on the deck.
A later step needs its own load. Repeat with `application="instant"` to hold.
For a continuous change, add an instant starting value and a ramped difference
on the same set. Use one method call per card.

```python
deck.step("Jack").tendon_prestress("FreeLength", 50.0)
deck.step("Hold").tendon_prestress("FreeLength", 50.0)
# Omit the target from the lock-off step.
```

`tendon_prestress` prescribes positive force per truss in the model's force unit.
The ends need independent support during jacking. The truss carries its locked
extension into subsequent steps. A beam takes axial strain only.
Use small-displacement static or transient steps for both member controls.
`pynumgeo.validate(deck)` checks the targets and overlapping explicit element sets
under `NG-LOAD-120`. The solver also resolves set queries, activity, section
capacity and the geometry of three-node tendons.

For a 4 m bar with `EA = 20,000 kN` and `c = 0.0025`, expect 10 mm of free shortening
or 50 kN in tension under full restraint. Check `stress-truss` or `beam-force-n`.
The permanent solver benchmark group `structural-strain` covers both signs, all
four shell types and force control through lock-off.


## API reference

::: pynumgeo.deck

