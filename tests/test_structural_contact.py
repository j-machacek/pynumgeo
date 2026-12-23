# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#                                                pynumgeo
#                              Python API for the finite element code numgeo
#                                     Copyright (C) 2026 Jan Machacek
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# Author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# pynumgeo writes, checks and runs numgeo input files and reads numgeo results. It follows the
# development of numgeo: new developments in the numgeo source code are taken over into the API, and a
# CI pipeline tests every change.
#
# License: BSD-3-Clause, see LICENSE.
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Beam and shell surfaces in contact pairs (NG-CONT-140 to NG-CONT-145) and the residual saturation (NG-MAT-140)."""

from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

import pynumgeo as ng
from conftest import small_deck
from pynumgeo.deck import Keyword
from pynumgeo.solver.messages import rules_for_source
from pynumgeo.validation.engine import rules

NEW = {f"NG-CONT-{n}" for n in range(140, 146)}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def found(deck: ng.Deck) -> set[str]:
    """Ids of the rules of this file with an error."""
    return {i.id for i in ng.validate(deck) if i.id in NEW and i.severity == "error"}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def pair(deck: ng.Deck, slave: str, master: str, *options: str, discretisation: str = "IPS") -> None:
    """Add a *Contact pair with one line."""
    options = ("interaction=Law", f"discretisation={discretisation}", *options)
    deck.keywords.append(Keyword.make("*Contact pair", options=list(options), data=[[slave, master]]))


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def wall(dim: int, *, reverse: bool = False, soil: str = "") -> ng.Deck:
    """Two soil blocks (x < 0 and x > 0) and a wall at x = 0 with its own nodes, two elements high.

    F1 of the wall (WallR) looks to the right, F2 (WallL) to the left. With ``reverse`` the upper wall element has the
    opposite node order. ``soil="tet"``: the soil at the wall are the faces F1 of tetrahedra.
    """
    d = ng.Deck()
    for name, x0, x1 in (("Left", -1.0, 0.0), ("Right", 0.0, 1.0)):
        labels = []
        for z in (0.0, 1.0):
            if dim == 2:
                n = d.mesh.add_nodes([[x0, z], [x1, z], [x1, z + 1], [x0, z + 1]])
                labels += d.mesh.add_elements("u4-solid", [n]).tolist()
            elif soil == "tet":
                tip = [2 * (x0 + x1), 0.3, z + 0.3]
                corners = [[0.0, 0.0, z], [0.0, 1.0, z], [0.0, 0.0, z + 1.0]]
                if name == "Right":
                    corners[1:] = corners[:0:-1]
                n = d.mesh.add_nodes([corners[0], corners[2], corners[1], tip])
                labels += d.mesh.add_elements("u4-solid-3d", [n]).tolist()
            else:
                square = [[x0, 0.0], [x1, 0.0], [x1, 1.0], [x0, 1.0]]
                n = d.mesh.add_nodes([[*p, h] for h in (z, z + 1) for p in square])
                labels += d.mesh.add_elements("u8-solid-3d", [n]).tolist()
        d.mesh.add_elset(name, labels)
    if dim == 2:
        n = d.mesh.add_nodes([[0.0, 0.0], [0.0, 1.0], [0.0, 2.0]]).tolist()
        cells = [[n[0], n[1]], [n[2], n[1]] if reverse else [n[1], n[2]]]
        elements = d.mesh.add_elements("u2-beam", cells).tolist()
        faces = ("F2", "F4")
    else:
        n = d.mesh.add_nodes([[0.0, y, z] for z in (0.0, 1.0, 2.0) for y in (0.0, 1.0)]).tolist()
        cells = [[n[0], n[1], n[3], n[2]], [n[2], n[3], n[5], n[4]]]
        if reverse:
            cells[1] = cells[1][::-1]
        elements = d.mesh.add_elements("u4-shell", cells).tolist()
        faces = ("F1", "F1") if soil == "tet" else ("F4", "F6")
    d.mesh.add_elset("Wall", elements)
    d.mesh.add_elset("Lower", elements[:1])
    d.mesh.add_elset("Upper", elements[1:])
    d.mesh.add_surface("SoilL", [("Left", faces[0])])
    d.mesh.add_surface("SoilR", [("Right", faces[1])])
    d.mesh.add_surface("WallR", [("Wall", "F1")])
    d.mesh.add_surface("WallL", [("Wall", "F2")])
    normal = Keyword.make("*Normal", options=["mechanical=penalty"], data=[[1.0e5]])
    d.keywords.append(Keyword.make("*Interaction", options=["name=Law"], children=[normal]))
    d.steps.append(ng.Step(name="Load", procedure=Keyword.make("*Static", data=[[0.1, 1.0, 1e-5, 0.5]])))
    return d


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(("dim", "soil"), [(2, ""), (3, ""), (3, "tet")])
def test_valid_walls(dim, soil):
    """Soil on both sides, each with its own master surface; face 1 of tetrahedra is turned outwards."""
    deck = wall(dim, soil=soil)
    pair(deck, "SoilL", "WallL")
    pair(deck, "SoilR", "WallR")
    assert found(deck) == set()


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("dim", [2, 3])
@pytest.mark.parametrize(
    ("surfaces", "options", "discretisation", "text"),
    [
        (("WallL", "SoilL"), (), "IPS", "is the slave surface"),
        (("SoilL", "WallL"), ("doublepass",), "IPS", "doublepass"),
        (("SoilL", "WallL"), (), "element mortar", "not IPS"),
    ],
)
def test_role_of_the_wall(dim, surfaces, options, discretisation, text):
    """A beam or shell surface is the master of a single-pass IPS pair."""
    deck = wall(dim)
    pair(deck, *surfaces, *options, discretisation=discretisation)
    assert found(deck) == {"NG-CONT-140"}
    assert text in next(i.message for i in ng.validate(deck) if i.id == "NG-CONT-140")


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(("dim", "expected"), [(2, set()), (3, {"NG-CONT-141"})])
def test_water_filled_gap(dim, expected):
    """Shells have no pore water pressure; numgeo accepts the option with beams."""
    deck = wall(dim)
    deck.keywords[0].children[0].options.append(("WATER-FILLEDGAP", None))
    pair(deck, "SoilL", "WallL")
    assert found(deck) == expected


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(
    ("element", "face", "contact", "valid"),
    [
        ("u2-beam", "S1", True, True),
        ("u2-beam", "F3", True, False),
        ("u2-truss", "F1", True, False),
        ("u2-truss", "F1", False, True),
    ],
)
def test_faces_of_line_elements(element, face, contact, valid):
    """numgeo collects the faces of all surfaces as soon as the model has a contact pair."""
    deck = wall(2)
    nodes = deck.mesh.add_nodes([[5.0, 0.0], [5.0, 1.0]])
    deck.mesh.add_elset("Line", deck.mesh.add_elements(element, [nodes]))
    deck.mesh.add_surface("Loaded", [("Line", face)])
    if contact:
        pair(deck, "SoilL", "WallL")
    assert found(deck) == (set() if valid else {"NG-CONT-142"})


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_beam_surfaces_of_two_pairs():
    """Two pairs with a beam share neither the master nor the slave surface."""
    deck = wall(2)
    pair(deck, "SoilL", "WallL")
    pair(deck, "SoilR", "WallL")
    assert found(deck) == {"NG-CONT-143"}
    deck = wall(2)
    deck.mesh.add_surface("LowerL", [("Lower", "F2")])
    deck.mesh.add_surface("UpperL", [("Upper", "F2")])
    pair(deck, "SoilL", "LowerL")
    pair(deck, "SoilL", "UpperL")
    assert found(deck) == {"NG-CONT-143"}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_shell_master_of_two_pairs():
    """One shell master surface with two slave surfaces is refused, two surfaces with the same faces are not."""
    deck = wall(3)
    lower, upper = deck.mesh.elset("Left").members.tolist()
    deck.mesh.add_elset("LeftLower", [lower])
    deck.mesh.add_elset("LeftUpper", [upper])
    deck.mesh.add_surface("SoilLower", [("LeftLower", "F4")])
    deck.mesh.add_surface("SoilUpper", [("LeftUpper", "F4")])
    deck.mesh.add_surface("WallCopy", [("Wall", "F2")])
    pair(deck, "SoilLower", "WallL")
    pair(deck, "SoilUpper", "WallCopy")
    assert found(deck) == set()
    deck.keywords[-1].data[0][1] = "WallL"
    assert found(deck) == {"NG-CONT-143"}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("dim", [2, 3])
def test_both_faces_in_one_surface(dim):
    """F1 and F2 of an element belong to different surfaces."""
    deck = wall(dim)
    deck.mesh.add_surface("WallBoth", [("Wall", "F1"), ("Lower", "F2")])
    pair(deck, "SoilL", "WallBoth")
    assert found(deck) == {"NG-CONT-144"}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(
    ("dim", "common", "expected"),
    [(2, 1, set()), (2, 2, {"NG-CONT-144"}), (3, 1, {"NG-CONT-144"})],
)
def test_merged_pairs(dim, common, expected):
    """Pairs whose slave surfaces share nodes are merged, with beams from the second common node on."""
    deck = wall(dim)
    left, right = deck.mesh.blocks[0].connectivity, deck.mesh.blocks[2].connectivity
    # nodes of the lower soil elements at the wall: 2 and 3 on the left, 1 and 4 on the right
    for i, j in ((1, 0), (2, 3))[:common]:
        right[0, j] = left[0, i]
    pair(deck, "SoilL", "WallL")
    pair(deck, "SoilR", "WallR")
    assert found(deck) == expected


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("dim", [2, 3])
def test_wrong_side(dim):
    """The chosen face of the wall must face the soil."""
    deck = wall(dim)
    pair(deck, "SoilL", "WallR")
    assert found(deck) == {"NG-CONT-145"}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("dim", [2, 3])
def test_reversed_wall_element(dim):
    """Wall elements with another node order need the other face."""
    deck = wall(dim, reverse=True)
    pair(deck, "SoilL", "WallL")
    assert found(deck) == {"NG-CONT-145"}
    deck.mesh.add_surface("WallMixed", [("Lower", "F2"), ("Upper", "F1")])
    deck.keywords[-1].data[0][1] = "WallMixed"
    assert found(deck) == set()


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_slave_on_both_sides():
    """A slave surface on both sides of a shell wall passes through it on one side."""
    deck = wall(3)
    deck.mesh.add_surface("SoilBoth", [("Left", "F4"), ("Right", "F6")])
    pair(deck, "SoilBoth", "WallR")
    assert found(deck) == {"NG-CONT-145"}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_removed_elements():
    """numgeo checks the active elements only, again after each removal and activation."""
    deck = wall(3)
    pair(deck, "SoilL", "WallL")
    pair(deck, "SoilR", "WallL")  # shared master and wrong side while the soil on the right is active
    assert found(deck) == {"NG-CONT-143"}
    deck.steps[0].add("*Model change", options=["remove"], data=[["Right"]])
    assert found(deck) == set()
    refill = ng.Step(name="Refill", procedure=deck.steps[0].procedure)
    refill.add("*Model change", options=["add"], data=[["Right"]])
    deck.steps.append(refill)
    assert found(deck) == {"NG-CONT-143"}
    refill.add("*Model change", options=["remove"], data=[["Left"]])
    assert found(deck) == {"NG-CONT-145"}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(
    ("swr", "valid"),
    [("0", True), ("0.99", True), (0.1, True), ("1", False), ("1.0d0", False), ("-0.1", False), ("inf", False)],
)
def test_residual_saturation(swr, valid):
    """0 <= Swr < 1."""
    deck = small_deck()
    deck.materials[0].add("*Hydraulic", value="vanGenuchten", options=[("swr", swr)], data=[[0.1, 2.0]])
    assert ("NG-MAT-140" not in {i.id for i in ng.validate(deck) if i.severity == "error"}) == valid


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="set NUMGEO_SRC")
@pytest.mark.source
@pytest.mark.parametrize(
    ("rule", "file", "text"),
    [
        ("NG-CONT-140", "src/contacts/contact_.f90", "requires a 2D single-pass IPS pair"),
        ("NG-CONT-140", "src/contacts/contact_.f90", "requires a 3D single-pass IPS pair"),
        ("NG-CONT-141", "src/contacts/contact_.f90", "Water-filled gaps require continuum surfaces"),
        ("NG-CONT-142", "src/contacts/contact_.f90", "Use F1 or F2 of a plane"),
        ("NG-CONT-143", "src/contacts/contact_.f90", "Define separate slave and beam master"),
        ("NG-CONT-143", "src/contacts/contact_.f90", "is used in the ' // &"),
        ("NG-CONT-144", "src/contacts/contact_.f90", "Repeated shell element in one contact surface"),
        ("NG-CONT-144", "src/contacts/contact_.f90", "Repeated beam element"),
        ("NG-CONT-145", "src/contacts/contact_.f90", "' faces away from '"),
        ("NG-CONT-145", "src/contacts/contact_.f90", "' lies behind the chosen face of the shell master '"),
        ("NG-CONT-145", "src/contacts/contact_.f90", "' lie behind the chosen face of a shell element of '"),
        ("NG-MAT-140", "src/input/read_material_.f90", "Hydraulic residual saturation Swr"),
    ],
)
def test_sources(rule, file, text):
    """The cited lines hold the messages of numgeo."""
    source = (Path(os.environ["NUMGEO_SRC"]) / file).read_text(encoding="latin-1").splitlines()
    lines = [n for n, line in enumerate(source, 1) if text in line and not line.lstrip().startswith("!")]
    assert len(lines) == 1 and rule in rules_for_source(file, lines[0])


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("name", ["index.md", "llms.txt"])
def test_rule_count_in_the_documentation(name):
    """The documentation gives the number of rules."""
    text = (Path(__file__).parents[1] / "docs" / name).read_text(encoding="utf-8")
    text = re.sub("<!--.*?-->", "", text, flags=re.DOTALL)  # history
    assert re.findall(r"(\d+) rules", text) == [str(len(rules()))]
