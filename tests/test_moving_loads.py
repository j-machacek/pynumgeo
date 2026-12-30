# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#                                                pynumgeo
#                              Python API for the finite element code numgeo
#                                     Copyright (C) 2026 Jan Machacek
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# Author: Jan Machacek
#
# pynumgeo writes, checks and runs numgeo input files and reads numgeo results. It follows the
# development of numgeo: new developments in the numgeo source code are taken over into the API, and a
# CI pipeline tests every change.
#
# License: BSD-3-Clause, see LICENSE.
#
# History
# 30.12.2026, J. Machacek - Initial version
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Moving loads: *Dsload, moving, *Dsload, moving, line and *Cload, moving (NG-LOAD-132 to NG-LOAD-134)."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

import pynumgeo as ng
from pynumgeo.deck import Keyword
from pynumgeo.solver.messages import classify, rules_for_source
from pynumgeo.validation.rules.keywords import moving_load

PATCH = [["Top", "P", -10.0], [1.0, 1.0], [0.0, 0.5, 1.0, 1.0], [1.0, 3.5, 1.0, 1.0]]
POINT = [["Top", "Y", -5.0], [0.25], [0.0, 0.5, 1.0, 1.0], [1.0, 3.5, 1.0, 1.0]]
BOX = [["Top", "P", -10.0], [1.0, 0.5, 0.2], [0.0, 0.5, 0.5, 1.0, 1.0], [1.0, 3.5, 0.5, 1.0, 1.0]]
LINE = [["Top", "Z", -5.0], [0.5, 0.25], [0.0, 0.5, 0.5, 1.0, 1.0], [1.0, 3.5, 0.5, 1.0, 1.0]]
LOADS = {
    "patch": (2, "*Dsload", ["moving"], PATCH),
    "point": (2, "*Cload", ["moving"], POINT),
    "box": (3, "*Dsload", ["moving"], BOX),
    "line": (3, "*Dsload", ["moving", "line"], LINE),
}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def column(ndim):
    """Four elements in a row from x = 0 to 4 with the surface Top at the height 1."""
    deck = ng.Deck()
    face = [[x, y] for x in range(5) for y in (0.0, 1.0)]
    if ndim == 2:
        deck.mesh.add_nodes(face)
        deck.mesh.add_elements("u4-solid", [[2 * i + 1, 2 * i + 3, 2 * i + 4, 2 * i + 2] for i in range(4)])
        side = "S3"
    else:
        deck.mesh.add_nodes([[x, y, z] for z in (0.0, 1.0) for x, y in face])
        bottom = [[2 * i + 1, 2 * i + 3, 2 * i + 4, 2 * i + 2] for i in range(4)]
        deck.mesh.add_elements("u8-solid-3d", [[*b, *(n + 10 for n in b)] for b in bottom])
        side = "S2"
    deck.mesh.add_elset("Soil", [1, 2, 3, 4])
    deck.mesh.add_nset("Base", list(range(1, 11, 2)) if ndim == 2 else list(range(1, 11)))
    deck.mesh.add_surface("Top", [("Soil", side)])
    sand = ng.Material(name="Sand", phases=1)
    sand.set_mechanical("linear_elasticity", [1.0e4, 0.3])
    sand.add("*Density", data=[[2.0]])
    deck.materials.append(sand)
    deck.assign("Soil", "Sand")
    step = ng.Step(name="Drive", procedure=Keyword.make("*Static", data=[[0.01, 1.0, 1e-5, 0.02]]))
    step.add("*Boundary", data=[["Base", f"u{i + 1}", 0.0] for i in range(ndim)])
    deck.steps.append(step)
    return deck


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def loaded(kind, **change):
    """The deck with one of the moving loads; ``change`` replaces lines of its data (``r0`` is the first one)."""
    ndim, keyword, options, data = LOADS[kind]
    deck = column(ndim)
    rows = [list(row) for row in data]
    for name, row in change.items():
        rows[int(name[1:])] = row
    deck.steps[0].add(keyword, options=options, data=[r for r in rows if r is not None])
    return deck


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def errors(deck, *rules):
    """Messages of the errors of a deck, of all or of some rules."""
    return [i.message for i in ng.validate(deck) if i.severity == "error" and (not rules or i.id in rules)]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("kind", sorted(LOADS))
def test_moving_load_is_accepted(kind):
    """No error for a moving load, also with angles, and the same deck after writing and reading."""
    deck = loaded(kind)
    assert errors(deck) == []
    back = ng.parse_text(ng.write_text(deck))
    assert back.ok and back.deck == deck and ng.diff(deck, back.deck) == []
    angles = [0.0] if LOADS[kind][0] == 2 else [30.0, 0.0, 0.0]
    if kind != "point":
        turned = loaded(kind, r2=[*LOADS[kind][3][2], *(0.0 for _ in angles)], r3=[*LOADS[kind][3][3], *angles])
        assert errors(turned) == []


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(
    ("keyword", "options", "kind"),
    [
        ("*Dsload", ["moving"], "patch"),
        ("*Dsload", ["Moving", "Line"], "line"),
        ("*Cload", ["MOVING"], "point"),
        ("*Dsload", ["line", "moving"], ""),
        ("*Dsload", ["moving", "ramp"], ""),
        ("*Dsload", ["moving=yes"], ""),
        ("*Cload", ["moving", "line"], ""),
        ("*Dload", ["moving"], ""),
        ("*Cload", ["ramp"], ""),
    ],
)
def test_kind_of_moving_load(keyword, options, kind):
    """numgeo compares the complete text of the options."""
    assert moving_load(Keyword.make(keyword, options=options)) == kind


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(
    ("keyword", "options", "text"),
    [
        ("*Dsload", ["moving", "ramp"], "or moving or moving, line without any other option"),
        ("*Dsload", ["moving", "side=1"], "or moving or moving, line without any other option"),
        ("*Dsload", ["moving", "type=follower"], "or moving or moving, line without any other option"),
        ("*Dsload", ["line"], "or moving or moving, line without any other option"),
        ("*Dsload", ["line", "moving"], "or moving or moving, line without any other option"),
        ("*Cload", ["moving", "instant"], "or moving without any other option"),
    ],
)
def test_other_forms_of_moving(keyword, options, text):
    """numgeo stops if another option stands beside moving."""
    deck = column(2)
    deck.steps[0].add(keyword, options=options, data=[["Top", "P" if keyword == "*Dsload" else "Y", 1.0]])
    (message,) = errors(deck, "NG-KW-012")
    assert text in message


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_moving_of_other_keywords():
    """*Dload has no moving loads and *Cload no line."""
    deck = column(2)
    deck.steps[0].add("*Dload", options=["moving"], data=[["Soil", "P3", 1.0]])
    assert any("'moving'" in m for m in errors(deck, "NG-KW-010"))
    deck = column(3)
    deck.steps[0].add("*Cload", options=["moving", "line"], data=LINE)
    assert any("'line'" in m for m in errors(deck, "NG-KW-010"))


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("procedure", ["*Geostatic", "*Reduction"])
def test_steps_without_moving_loads(procedure):
    """numgeo stops at moving loads in geostatic and strength reduction steps."""
    deck = loaded("patch")
    data = [] if procedure == "*Geostatic" else [[1.0, 0.1, 0.1, 0.001]]
    deck.steps[0].procedure = Keyword.make(procedure, data=data)
    (message,) = errors(deck, "NG-LOAD-132")
    assert message.startswith("step Drive: *Dsload, moving on Top: not available in a " + procedure)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(
    ("kind", "change", "text"),
    [
        ("patch", {"r0": ["Top", "P"]}, "the first line needs a surface, a direction and one value"),
        ("patch", {"r0": ["Top", "P", -10.0, 1.0]}, "the first line needs a surface, a direction and one value"),
        ("patch", {"r0": ["Top", "2", -10.0]}, "the direction 2 is not one of p, x, y"),
        ("patch", {"r0": ["Top", "Z", -10.0]}, "the direction Z is not one of p, x, y"),
        ("point", {"r0": ["Top", "P", -10.0]}, "the direction P is not one of x, y"),
        ("line", {"r0": ["Top", "P", -10.0]}, "the direction P is not one of x, y, z"),
        ("box", {"r0": ["Top", "P", "a"]}, "the value a is not a finite number"),
        ("patch", {"r1": [1.0]}, "the second line needs the 2 full sizes of the rectangle, 2 positive numbers (1.0)"),
        ("patch", {"r1": [1.0, 0.0]}, "the second line needs the 2 full sizes of the rectangle"),
        ("box", {"r1": [1.0, 1.0]}, "the second line needs the 3 full sizes of the box"),
        ("point", {"r1": [1.0, 1.0]}, "the second line needs the largest distance the point moves in one increment"),
        ("line", {"r1": [0.5]}, "the second line needs the length of the line"),
        ("patch", {"r3": None}, "the path needs at least two lines"),
        ("patch", {"r3": [1.0, 3.5, 1.0]}, "every line of the path needs the time, 2 coordinates and the factor"),
        ("box", {"r3": [1.0, 3.5, 0.5, 1.0, 1.0, 0.0]}, "5 numbers, or 8 with the three angles in all lines"),
        ("patch", {"r3": [1.0, 3.5, 1.0, 1.0, 5.0]}, "4 numbers, or 5 with the angle in all lines"),
        ("patch", {"r3": [1.0, "b", 1.0, 1.0]}, "a line of the path has an entry that is not a finite number"),
        ("patch", {"r2": [0.1, 0.5, 1.0, 1.0]}, "the first time of the path must be zero (0.1)"),
        ("patch", {"r3": [0.0, 3.5, 1.0, 1.0]}, "the times of the path must increase from line to line"),
        ("patch", {"r3": [0.9, 3.5, 1.0, 1.0]}, "the path ends at the time 0.9, before the end of the step (1)"),
        (
            "point",
            {"r2": [0.0, 0.5, 1.0, 1.0, 0.0], "r3": [1.0, 3.5, 1.0, 1.0, 10.0]},
            "the angles of a point must be zero",
        ),
        (
            "line",
            {"r2": [0.0, 0.5, 0.5, 1.0, 1.0, 0.0, 0.0, 0.0], "r3": [1.0, 3.5, 0.5, 1.0, 1.0, 0.0, 0.0, 5.0]},
            "the third angle of a line (roll) must be zero",
        ),
    ],
)
def test_data_of_moving_loads(kind, change, text):
    """numgeo stops at every other form of the data lines, with one message for each of them here."""
    (message,) = errors(loaded(kind, **change), "NG-LOAD-132")
    assert text in message and message.endswith("numgeo stops")
    assert errors(loaded(kind, **change), "NG-KW-020", "NG-LOAD-121") == []


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_moving_line_in_a_plane_model():
    """A moving line needs a three-dimensional model."""
    deck = column(2)
    deck.steps[0].add("*Dsload", options=["moving", "line"], data=[["Top", "Y", 1.0], *LINE[1:]])
    (message,) = errors(deck, "NG-LOAD-132")
    assert "a moving line needs a three-dimensional model" in message


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_surface_of_moving_loads():
    """All moving loads name a surface; the other data lines hold no names."""
    for kind in LOADS:
        deck = loaded(kind, r0=["Base", LOADS[kind][3][0][1], 1.0])
        assert errors(deck, "NG-REF-002") == ["surface set 'Base' is not defined"]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_ordinary_loads_are_still_checked():
    """The data lines of the option moving do not switch off the check of the other loads."""
    deck = column(2)
    deck.steps[0].add("*Cload", options=["ramp"], data=[["Base", 1]])
    deck.steps[0].add("*Cload", options=["ramp"], data=[["Base", 3, 1.0]])
    assert any("needs 3 values per data line, 2 given" in m for m in errors(deck, "NG-KW-020"))
    assert len(errors(deck, "NG-LOAD-121")) == 1


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(
    ("kind", "times", "change", "text"),
    [
        ("patch", [0.01, 1.0, 0.02, 0.05], {}, "the first increment is dt0=0.01"),
        # speed 3, at most half of the side 1: increments of 1/6
        ("patch", [0.2, 1.0, 0.17, 0.5], {}, "between the times 0 and 1 of its path (0.166667)"),
        ("patch", [0.2, 1.0, 0.16, 0.5], {}, None),
        ("point", [0.1, 1.0, 0.09, 0.5], {}, "between the times 0 and 1 of its path (0.0833333)"),
        ("point", [0.1, 1.0, 0.08, 0.5], {}, None),
        # a part of the path which is shorter than dtmin
        ("patch", [0.1, 1.0, 0.1, 0.5], {"r2": [0.0, 3.4, 1.0, 1.0]}, None),
        ("patch", [0.1, 1.001, 0.1, 0.5], {"r3": [1.001, 0.6, 1.0, 1.0]}, None),
        # turning by 180 degrees moves the corners by pi/2 sqrt(2): increments of 0.5/(3 + 2.22)
        (
            "patch",
            [0.2, 1.0, 0.1, 0.5],
            {"r2": [0.0, 0.5, 1.0, 1.0, 0.0], "r3": [1.0, 3.5, 1.0, 1.0, 180.0]},
            "between the times 0 and 1 of its path (0.0957",
        ),
    ],
)
def test_increments_of_moving_loads(kind, times, change, text):
    """numgeo stops if the path needs an increment below dtmin."""
    deck = loaded(kind, **change)
    deck.steps[0].procedure = Keyword.make("*Static", data=[times])
    found = errors(deck, "NG-LOAD-133")
    assert (len(found) == 1 and text in found[0]) if text else found == []


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_short_part_of_the_path():
    """A part of the path shorter than dtmin; *Termination can end the step before."""
    path = [[0.0, 0.5, 1.0, 1.0], [0.5, 0.6, 1.0, 1.0], [0.505, 0.6, 1.0, 1.0], [1.0, 0.6, 1.0, 1.0]]
    deck = column(2)
    deck.steps[0].procedure = Keyword.make("*Static", data=[[0.1, 1.0, 0.01, 0.1]])
    deck.steps[0].add("*Dsload", options=["moving"], data=[*PATCH[:2], *path])
    (message,) = errors(deck, "NG-LOAD-133")
    assert "between the times 0.5 and 0.505 of its path (0.005)" in message
    deck.steps[0].add("*Termination", data=[["Soil", "S22", -100.0]])
    assert errors(deck, "NG-LOAD-133") == []


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_position_of_point_and_line():
    """A point or line beside the surface stops numgeo, a rectangle or box does not."""
    away = [1.0, 9.0, 1.0, 1.0]
    (message,) = errors(loaded("point", r3=away), "NG-LOAD-134")
    assert "at the time 1 the point lies at (9, 1), outside the active faces of the surface" in message
    assert errors(loaded("patch", r3=away), "NG-LOAD-134") == []
    assert errors(loaded("point", r3=[1.0, 9.0, 1.0, 0.0]), "NG-LOAD-134") == []  # no load at the end
    # the load leaves the surface after the end of the step
    assert errors(loaded("point", r3=[3.0, 9.5, 1.0, 1.0]), "NG-LOAD-134") == []
    (message,) = errors(loaded("line", r1=[8.0, 0.25]), "NG-LOAD-134")
    assert "an end of the line lies at (" in message
    turned = {"r2": [*LINE[2], 90.0, 0.0, 0.0], "r3": [*LINE[3], 90.0, 0.0, 0.0]}
    assert errors(loaded("line", **turned), "NG-LOAD-134") == []


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_removed_elements_take_no_moving_load():
    """The faces of removed elements are not loaded."""
    deck = loaded("point")
    deck.mesh.add_elset("Rest", [4])
    deck.steps[0].items.insert(0, Keyword.make("*Model change", options=["remove"], data=[["Rest"]]))
    assert errors(deck, "NG-LOAD-134") == []  # the point ends beside the third element
    deck.steps[0].items[0].data = [["Soil"]]
    (message,) = errors(deck, "NG-LOAD-134")
    assert "acts on a surface without active elements" in message


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(
    ("element", "keyword", "options", "found"),
    [
        ("u2-beam", "*Dsload", ["moving"], False),
        ("u2-beam", "*Cload", ["moving"], True),
        ("u2-beam-3d", "*Dsload", ["moving"], True),
        ("u2-beam-3d", "*Dsload", ["moving", "line"], True),
    ],
)
def test_moving_loads_on_beams(element, keyword, options, found):
    """Beams take a moving pressure in plane models only."""
    nd = 3 if "3d" in element else 2
    deck = ng.Deck()
    deck.mesh.add_nodes([[0.0] * nd, [4.0] + [0.0] * (nd - 1)])
    deck.mesh.add_elements(element, [[1, 2]])
    deck.mesh.add_elset("Beam", [1])
    deck.mesh.add_surface("Top", [("Beam", "S1")])
    deck.steps.append(ng.Step(name="Drive", procedure=Keyword.make("*Static", data=[[0.01, 1.0, 1e-5, 0.02]])))
    sizes = [0.5] * nd if options == ["moving"] and keyword == "*Dsload" else [0.5] * (2 if "line" in options else 1)
    path = [[t, 1.0 + t, *[0.0] * (nd - 1), 1.0] for t in (0.0, 1.0)]
    deck.steps[0].add(keyword, options=options, data=[["Top", "Y", 1.0], sizes, *path])
    assert errors(deck, "NG-LOAD-132", "NG-LOAD-133") == []
    messages = errors(deck, "NG-LOAD-134")
    assert (len(messages) == 1 and f"acts on faces of {element}" in messages[0]) if found else messages == []


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(
    ("text", "rule"),
    [
        ("*DSLOAD, MOVING on TOP - provide at least two waypoints.", "NG-LOAD-132"),
        ("*DSLOAD, MOVING on TOP - the path must cover the entire step.", "NG-LOAD-132"),
        ("*DSLOAD, MOVING requires a static, transient or dynamic step.", "NG-LOAD-132"),
        (
            "*DSLOAD, MOVING on TOP requires a smaller minimum time increment. Check waypoint spacing, speed and "
            "footprint sizes.",
            "NG-LOAD-133",
        ),
        (
            "Moving POINT on TOP at time 0.1 - no active face at the prescribed position. Check path, activation and "
            "units.",
            "NG-LOAD-134",
        ),
    ],
)
def test_messages_of_moving_loads(text, rule):
    """The messages of numgeo lead to the rule which finds the fault before the calculation."""
    message = classify(text)
    assert message is not None and message.file and rule in rules_for_source(message.file, message.line)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_catalogue_of_moving_loads():
    """Options, data lines and pages of the moving loads."""
    cat = ng.catalogue.load()
    for keyword, options in (("*Dsload", ("moving", "line")), ("*Cload", ("moving",))):
        spec = cat.keyword(keyword, "step")
        assert all(spec.option(o) is not None for o in options)
        assert len(spec.data_lines) == 4
        page = cat.doc_page(spec.doc)
        assert page is not None and "waypoint" in page
    lines = "".join(d.description for d in cat.keyword("*Dsload", "step").data_lines)
    assert "MOVING, LINE" in lines
    line = next(t for t in cat.section("loads", "load_types") if "MOVING, LINE" in t["notes"])
    assert [p["unit"] for p in line["parameters"]] == ["force/length"]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="needs the numgeo source (NUMGEO_SRC)")
def test_sources_of_moving_loads():
    """The lines of the numgeo source named by the rules."""
    src = Path(os.environ["NUMGEO_SRC"])
    lines = (src / "src/input/read_dload_.f90").read_text(encoding="latin-1").splitlines()
    assert "== 'MOVING,LINE'" in lines[130] and "return" in lines[150]
    assert "subroutine read_moving_path" in lines[1349] and "end subroutine read_moving_path" in lines[1481]
    lines = (src / "src/load/load_moving_.f90").read_text(encoding="latin-1").splitlines()
    assert "subroutine limit_moving_increment" in lines[48] and "end subroutine limit_moving" in lines[88]
