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
"""Options without a value, unknown options and names, and values numgeo cannot read."""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pytest

import pynumgeo as ng
from conftest import small_deck
from pynumgeo.deck import Keyword
from pynumgeo.io.reader import parse_text

MODEL = """*Node
1, 0., 0.
2, 1., 0.
3, 1., 1.
4, 0., 1.
*Element, type=u4-solid
1, 1, 2, 3, 4
*Elset, elset=Soil
1
*Nset, nset=Base
1, 2
*Material, name=Sand, phases=1
*Mechanical=linear_elasticity
1e4, 0.3
*Density
2.
*Solid section, elset=Soil, material=Sand
*Step, name=Load, inc=10
*Static
0.1, 1., 1e-5, 0.5
*Boundary
Base, u1, 0.
Base, u2, 0.
*End step
"""


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def ids(deck, severity=None):
    """Ids of the issues of a deck."""
    return {i.id for i in ng.validate(deck) if severity in (None, i.severity)}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def read(old="", new=""):
    """Deck and issues of the reader for the model text with one replacement."""
    assert old in MODEL
    res = parse_text(MODEL.replace(old, new, 1))
    return res.deck, {(i.id, i.severity) for i in res.issues}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def with_model(*keywords):
    """The small deck with further model keywords."""
    deck = small_deck()
    deck.keywords += keywords
    return deck


INTERACTION = Keyword.make("*Interaction", options=["name=Int"])


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("option", ["foo", "foo=1", "clearence=0.1"])
def test_unknown_option_of_contact_options(option):
    """numgeo stops at an unknown option of *Contact options."""
    deck = with_model(INTERACTION, Keyword.make("*Contact options", options=["name=Int", option]))
    assert "NG-KW-010" in ids(deck, "error")


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_known_options_of_contact_options():
    deck = with_model(INTERACTION, Keyword.make("*Contact options", options=["name=int", "clearance=0.1"]))
    assert not {i for i in ids(deck) if i.startswith(("NG-KW", "NG-REF"))}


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
    ("before", "name", "after", "text"),
    [
        ([], "Int", [], "is not defined"),
        ([INTERACTION], "Other", [], "is not defined"),
        ([], "Int", [INTERACTION], "is defined after this line"),
        ([INTERACTION], "INT", [], None),
    ],
)
@pytest.mark.parametrize("keyword", ["*Contact options", "*Contact pair"])
def test_interaction_must_be_defined_before(keyword, before, name, after, text):
    """numgeo looks for the interaction among those it has read so far and stops if there is none."""
    if keyword == "*Contact options":
        kw = Keyword.make(keyword, options=[f"name={name}", "clearance=0.1"])
    else:
        kw = Keyword.make(keyword, options=[f"interaction={name}", "discretisation=IPS"], data=[["A", "B"]])
    found = [i for i in ng.validate(with_model(*before, kw, *after)) if i.id == "NG-REF-003"]
    assert [i.severity for i in found] == (["error"] if text else [])
    assert all(text in i.message for i in found)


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
    ("options", "expected"),
    [
        (["interaction=Int", "discretisation"], "NG-KW-013"),
        (["interaction=Int", "discretisation=IPS", "sliding"], "NG-KW-013"),
        (["interaction=Int", "discretisation=IPS", "gap"], "NG-KW-013"),
        (["interaction=Int", "discretisation=IPS", "allocation"], "NG-KW-013"),
        (["interaction", "discretisation=IPS"], "NG-KW-012"),
        (["interaction=Int", "discretisation=IPS", "sliding=small", "gap=mesh", "allocation=all"], None),
    ],
)
def test_contact_pair_options_without_value(options, expected):
    """numgeo compares the missing value with the allowed ones and stops."""
    deck = with_model(INTERACTION, Keyword.make("*Contact pair", options=options, data=[["A", "B"]]))
    assert {i for i in ids(deck, "error") if i.startswith("NG-KW")} == ({expected} if expected else set())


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
    ("keyword", "options", "expected"),
    [
        ("*Contact options", ["name"], "NG-KW-012"),
        ("*Contact options", ["clearance=0.1"], "NG-KW-012"),
        ("*Fluid section", [], "NG-KW-001"),
    ],
)
def test_model_keywords_numgeo_stops_at(keyword, options, expected):
    assert expected in ids(with_model(INTERACTION, Keyword.make(keyword, options=options)), "error")


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_boundary_op_without_value():
    deck = small_deck()
    deck.steps[0].items[0].options.append(("OP", None))
    assert "NG-KW-013" in ids(deck, "error")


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
    ("keyword", "value", "options", "data", "expected"),
    [
        ("*Hydraulic", "vanGenuchten", ["foo"], [[0.1, 2.0]], ("NG-KW-010", "error")),
        ("*Hydraulic", "vanGenuchten", ["foo=0.2", "swr=0.1"], [[0.1, 2.0]], ("NG-KW-010", "error")),
        ("*Hydraulic", "vanGenuchten", ["swr=0.1", "foo"], [[0.1, 2.0]], ("NG-KW-011", "warning")),
        ("*Hydraulic", "vanGenuchten", ["swr=0.1"], [[0.1, 2.0]], None),
        ("*Hydraulic evaluation", "nodes", ["foo"], [], ("NG-KW-010", "error")),
        ("*Bishop effective stress", "saturation", ["foo"], [], ("NG-KW-010", "error")),
        ("*Permeability", "isotropic", ["foo"], [[1e-10]], ("NG-KW-011", "warning")),
        ("*Adaptive strain ampl", None, ["foo=1"], [], ("NG-KW-011", "warning")),
        ("*Adaptive strain ampl", None, ["foo"], [], None),  # not a keyword of numgeo without '=' (NG-KW-002)
        ("*Hourglass", None, ["stiffness=1", "foo"], [], ("NG-KW-010", "error")),
        ("*Hourglass", None, ["stiffness=1", "0.5"], [], None),
        ("*Hourglass", None, ["stiffness=0.1", "scaling=0.2"], [], ("NG-KW-010", "error")),
        ("*Hourglass", None, ["stiffness=1", "2", "3"], [], ("NG-KW-010", "error")),
        ("*Hourglass", None, ["10.0", "stiffness=4.0", "2.0"], [], ("NG-KW-011", "warning")),
    ],
)
def test_options_of_material_keywords(keyword, value, options, data, expected):
    """Unknown options that numgeo reads as a part of the value stop it, the others are ignored."""
    deck = small_deck()
    deck.materials[0].properties.append(Keyword.make(keyword, value, options=options, data=data))
    found = {(i.id, i.severity) for i in ng.validate(deck) if i.id in ("NG-KW-010", "NG-KW-011")}
    assert found == ({expected} if expected else set())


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
    ("keyword", "options", "expected"),
    [
        ("*Restart write", ["foo"], ("NG-KW-010", "error")),
        ("*Restart write", ["stress"], None),
        ("*Accelerator", ["linear", "foo"], ("NG-KW-011", "warning")),
        ("*Accelerator", ["linear"], None),
        ("*Output", ["field=1", "vtk"], ("NG-KW-011", "warning")),
        ("*Execute command", ["frequency=10."], None),
        ("*Execute command", ["frequency=abc"], ("NG-KW-014", "error")),
        ("*Dload", ["instant", "side=1."], None),
        ("*Dload", ["instant", "side=3"], ("NG-KW-013", "error")),
        ("*Dload", ["instant", "side=1e400"], ("NG-KW-013", "error")),
    ],
)
def test_options_of_step_keywords(keyword, options, expected):
    deck = small_deck()
    deck.steps[0].add(keyword, options=options)
    ids_of_options = ("NG-KW-010", "NG-KW-011", "NG-KW-013", "NG-KW-014")
    found = {(i.id, i.severity) for i in ng.validate(deck) if i.id in ids_of_options}
    assert found == ({expected} if expected else set())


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
    ("options", "expected"),
    [
        (["bounds"], {"NG-STEP-132"}),
        (["bounds=direct"], {"NG-STEP-132"}),
        (["bounds=twice"], {"NG-KW-011"}),
        (["refine-mesh=2"], {"NG-KW-011"}),
        (["arc-length", "bounds=twice"], {"NG-STEP-132"}),
    ],
)
def test_bounds_of_reduction(options, expected):
    """Without arc-length numgeo stops at bounds and bounds=direct and ignores everything else."""
    deck = small_deck()
    deck.steps[0].procedure = Keyword.make("*Reduction", options=options, data=[[1.0, 0.01, 0.01, 0.001]])
    assert ids(deck) & {"NG-KW-011", "NG-KW-013", "NG-STEP-132"} == expected


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("formulation", ["relative", "total"])
def test_formulation_of_equation(formulation):
    """relative and total are options of *Equation, but not with a value: numgeo ignores relative=yes."""
    data = [[2], ["Top", 1, 1.0, "Base", 1, -1.0]]
    for option, expected in ((formulation, set()), (f"{formulation}=yes", {("NG-KW-011", "warning")})):
        deck = small_deck()
        deck.steps[0].add("*Equation", options=[option], data=data)
        assert {(i.id, i.severity) for i in ng.validate(deck) if i.id in ("NG-KW-011", "NG-KW-013")} == expected


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(("output", "expected"), [("print", set()), ("field", {"NG-KW-013"})])
def test_value_of_unweighted(output, expected):
    """numgeo searches the word unweighted in the line of the print output; for the field output it compares it."""
    deck = small_deck()
    card = Keyword.make("*Node output", options=["nset=Top", "unweighted=yes"], data=[["U"]])
    deck.steps[0].add("*Output", options=[output], children=[card])
    assert ids(deck, "error") & {"NG-KW-010", "NG-KW-013"} == expected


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
    "use",
    [
        ("*Output", ["print"], [], [("*Node output", ["nset=Extra"], [["U"]])]),
        ("*Equation", [], [[2], ["Extra", 1, 1.0, "Base", 1, -1.0]], []),
        ("*Penalty", ["stiffness=1e6"], [[2], ["Extra", 1, 1.0, "Base", 1, -1.0]], []),
        ("*Output", ["print"], [], [("*Node output", ["nset=Base"], [["Extra"]])]),
    ],
)
def test_undefined_nodes_of_a_set_in_use(use):
    """numgeo looks for the set in every line of the input, also in those below the cards of *Output."""
    deck = small_deck()
    deck.mesh.add_nset("Extra", [1, 9])
    assert "NG-MESH-009" in ids(deck, "warning")
    keyword, options, data, children = use
    cards = [Keyword.make(k, options=o, data=d) for k, o, d in children]
    deck.steps[0].add(keyword, options=options, data=data, children=cards)
    assert "NG-MESH-007" in ids(deck, "error") and "NG-MESH-009" not in ids(deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_undefined_nodes_of_a_set_in_a_model_keyword():
    """A data line of a material or an amplitude with the name of the set counts as well."""
    deck = small_deck()
    deck.mesh.add_nset("Extra", [1, 9])
    deck.materials[0].add("*Optional mechanical parameter", data=[["Extra", 1.0]])
    assert "NG-MESH-007" in ids(deck, "error") and "NG-MESH-009" not in ids(deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("option", ["amplitude", "ampl"])
@pytest.mark.parametrize(("name", "text"), [("=Quake", "is not defined"), ("", "needs the name"), ("=A", None)])
def test_amplitude_of_boundary(option, name, text):
    """*Boundary reads the amplitude also from ampl= and stops if it is not defined or has no name."""
    deck = small_deck()
    deck.amplitudes.append(ng.Amplitude(name="A", type="tabular", data=[[0.0, 0.0], [1.0, 1.0]]))
    deck.steps[0].add("*Boundary", options=[option + name], data=[["Top", "u1", 0.0]])
    found = [i for i in ng.validate(deck) if i.id == "NG-REF-002"]
    assert [i.severity for i in found] == (["error"] if text else [])
    assert all(text in i.message for i in found)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_short_amplitude_of_other_loads():
    """*Cload does not know ampl=."""
    deck = small_deck()
    deck.steps[0].add("*Cload", options=["ampl=A"], data=[["Top", 1, 1.0]])
    assert "NG-KW-010" in ids(deck, "error") and "NG-REF-002" not in ids(deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_text_of_the_used_up_increments():
    """numgeo stops with an error when the increments are used up."""
    deck = small_deck()
    deck.steps[0].inc = 1
    (issue,) = [i for i in ng.validate(deck) if i.id == "NG-STEP-012"]
    assert issue.severity == "warning"
    assert "numgeo stops with an error" in issue.message and "23.12.2026" in issue.message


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
    ("option", "field", "value"),
    [
        ("inc=abc", "inc", None),
        ("inc", "inc", None),
        ("inc=1e400", "inc", None),
        ("inc=1e3", "inc", 1000),
        ("maxiter=abc", "maxiter", None),
        ("maxiter", "maxiter", None),
        ("maxiter=99999999999", "maxiter", None),
        ("maxiter=10.5", "maxiter", 10),
        ("maxiter=10.", "maxiter", 10),
        ("maxiter=1e2", "maxiter", 100),
        ("maxiter=1.5d1", "maxiter", 15),
        ("maxiter=12", "maxiter", 12),
        ("miniter=x", "miniter", None),
        ("miniter=2.9", "miniter", 2),
        ("miniter=2", "miniter", 2),
    ],
)
def test_numbers_of_step(option, field, value):
    """numgeo reads every number and cuts off the decimals; it stops at everything else."""
    deck, found = read("inc=10", option)
    assert getattr(deck.steps[0], field) == value
    assert (("NG-READ-STEP-008", "error") in found) == (value is None)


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
    ("old", "new", "expected"),
    [
        ("nset=Base\n1, 2", "nset=Base, generate\n1, x, 1", "NG-READ-MESH-034"),
        ("elset=Soil\n1", "elset=Soil, generate\na, 1, 1", "NG-READ-MESH-034"),
        ("nset=Base\n1, 2", "nset=Base, generate\n1, 2, 0", "NG-READ-MESH-034"),
        ("nset=Base\n1, 2", "nset=Base, generate\n4, 1, 1", "NG-READ-MESH-034"),
        ("nset=Base\n1, 2", "nset=Base, generate\n1, 2000000000, 1", "NG-READ-MESH-034"),
        ("nset=Base\n1, 2", "nset=Base, generate\n1, 99999999999999999999, 1", "NG-READ-MESH-034"),
        ("nset=Base\n1, 2", "nset=Base\n1, 99999999999999999999", "NG-READ-MESH-035"),
        ("nset=Base\n1, 2", "nset=Base, find, boundingbox\n0., x, 0., 1., 0., 0.", "NG-READ-MESH-045"),
        ("1, 0., 0.", "99999999999999999999, 0., 0.", "NG-READ-MESH-012"),
        ("1, 0., 0.", "1, abc, 0.", "NG-READ-MESH-012"),
        ("1, 0., 0.", "1, 1e400, 0.", "NG-READ-MESH-012"),
        ("1, 0., 0.", "1, 0.", "NG-READ-MESH-044"),
        ("1, 1, 2, 3, 4", "1, 1, 2, 3, 99999999999999999999", "NG-READ-MESH-022"),
    ],
)
def test_values_numgeo_cannot_read(old, new, expected):
    """The reader reports the line, it does not raise."""
    _, found = read(old, new)
    assert (expected, "error") in found


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_further_coordinates():
    """numgeo ignores further coordinates in a 2D model."""
    deck, found = read("1, 0., 0.\n", "1, 0., 0., 0., 5., 6.\n")
    assert ("NG-READ-MESH-044", "warning") in found
    np.testing.assert_allclose(deck.mesh.coords[0, :2], [0.0, 0.0])


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_generate_with_several_lines():
    """The members keep the order of the lines, repeated ones are used once."""
    deck, found = read("nset=Base\n1, 2", "nset=Base, generate\n3, 4, 1\n1, 3, 1")
    assert not found
    np.testing.assert_array_equal(deck.mesh.nset("Base").members, [3, 4, 1, 2])


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def instance(row, element="u2-truss", z=""):
    """Model of one instance with this data line."""
    lines = ["*Part, name=P", "*Node", f"1, 0., 0.{z}", f"2, 1., 0.{z}", f"*Element, type={element}", "1, 1, 2"]
    lines += ["*End part", "*Assembly, name=A", "*Instance, name=I, part=P", row, "*End instance", "*End assembly"]
    return parse_text("\n".join(lines) + "\n")


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("row", ["1., x", "0., 0., 0., 0., 0., 1., 1e400"])
def test_line_of_instance(row):
    res = instance(row)
    assert "NG-READ-PART-014" in {i.id for i in res.issues}
    np.testing.assert_allclose(res.deck.mesh.coords, [[0.0, 0.0], [1.0, 0.0]])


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
    ("row", "element", "z", "first"),
    [
        ("1., 2.", "u2-truss", "", [1.0, 2.0]),
        ("1., 2., 0.", "u2-truss", "", None),
        ("1., 2., 0.", "u2-truss", ", 0.", None),  # nodes with a third coordinate do not make a 3D model
        ("1., 2.", "u2-truss", ", 0.", [1.0, 2.0]),
        ("1., 2., 3.", "u2-truss-3D", ", 0.", [1.0, 2.0, 3.0]),
        ("1., , 3.", "u2-truss-3D", ", 0.", [1.0, 0.0, 3.0]),
        ("1., 2.", "u2-truss-3D", ", 0.", None),
        ("1.", "u2-truss", "", None),
    ],
)
def test_translation_of_instance(row, element, z, first):
    """numgeo needs one value per dimension of the model."""
    res = instance(row, element, z)
    found = [(i.id, i.severity) for i in res.issues if i.id == "NG-READ-PART-008"]
    assert found == ([] if first else [("NG-READ-PART-008", "error")])
    if first:
        np.testing.assert_allclose(res.deck.mesh.coords[0], first)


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
    ("options", "severity", "text"),
    [
        ("name=Sand, phases=1", None, ""),
        ("name=Sand", None, ""),
        ("name=Sand, phases=1, foo", "warning", "numgeo ignores it"),
        ("name=Sand, foo", "error", "the name 'sand,foo'"),
        ("name=Sand, foo=3, phases=1", "error", "the number of phases '3'"),
        ("phases=1, name=Sand", "error", "the name '1' and the number of phases 'SAND'"),
        ("name=ThreePhases", "error", "the number of phases ''"),
        ("name=Größe, phases=1", None, ""),
        ("name=Schluff_gräu", None, ""),
        ("name=Maß, foo", "error", "the name 'maß,foo'"),
    ],
)
def test_options_of_material(options, severity, text):
    """numgeo does not split the options of *Material."""
    res = parse_text(MODEL.replace("name=Sand, phases=1", options, 1))
    found = [i for i in res.issues if i.id == "NG-READ-MAT-003"]
    assert [i.severity for i in found] == ([severity] if severity else [])
    assert all(text in i.message for i in found)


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
    ("inc", "times", "warned"),
    [
        (9, [0.1, 1.0, 1e-5, 0.1], False),
        (8, [0.1, 1.0, 1e-5, 0.1], True),
        (0, [1.0, 1.0, 1e-5, 1.0], False),
        (0, [0.5, 1.0, 1e-5, 1.0], True),
        (2, [0.1, 1.0, 1e-5, 0.45], False),
        (2, [0.1, 1.0, 1e-5, 0.44], True),
        (3, [0.25, 1.0, 1e-5, 0.1], False),
        (999999, [1e-6, 1.0, 1e-8, 1e-6], False),
    ],
)
def test_increments_needed_for_a_step(inc, times, warned):
    """The first increment is dt0, inc further increments of at most dtmax follow."""
    deck = small_deck()
    deck.steps[0].inc = inc
    deck.steps[0].procedure = Keyword.make("*Static", data=[times])
    assert ("NG-STEP-012" in ids(deck, "warning")) is warned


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
    ("procedure", "expected", "text"),
    [
        ("*Static\n0.1, 1., 1e-5, 0.5", ("NG-STEP-101", "error"), "numgeo stops"),
        ("*Explicit dynamic\n1e-4, 1.", ("NG-STEP-012", "warning"), "numgeo calculates at most 1000000 increments"),
        ("*Reduction\n0.1, 2., 1e-5, 0.5", ("NG-STEP-012", "warning"), "without calculating an increment"),
    ],
)
def test_inc_outside_the_range(procedure, expected, text):
    """numgeo reads inc into a real and converts it to an integer with 4 bytes."""
    deck, found = read("inc=10)\n*Static\n0.1, 1., 1e-5, 0.5".replace(")", ""), f"inc=1e10\n{procedure}")
    assert deck.steps[0].inc == 10_000_000_000 and not any(i.startswith("NG-READ-STEP") for i, _ in found)
    issues = [i for i in ng.validate(deck) if i.id in ("NG-STEP-101", "NG-STEP-012")]
    assert [(i.id, i.severity) for i in issues] == [expected]
    assert "inc=10000000000 is outside the range of numgeo's integers" in issues[0].message
    assert text in issues[0].message
    assert ng.parse_text(ng.write_text(deck)).deck == deck


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("field", ["maxiter", "miniter"])
def test_iterations_outside_the_range(field):
    deck = small_deck()
    setattr(deck.steps[0], field, 2**31)
    assert "NG-STEP-101" in ids(deck, "error")
    setattr(deck.steps[0], field, 2**31 - 1)
    assert "NG-STEP-101" not in ids(deck)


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
    ("value", "accepted"),
    [
        ("10", True),
        ("10.", True),
        ("1e1", True),
        ("2.9", True),
        ("1.5d1", True),
        ("0", True),
        ("0.5", True),
        ("-1", True),
        ("1e10", False),
        ("abc", False),
        (None, False),
    ],
)
def test_frequency_of_output(value, accepted):
    """numgeo reads every number and cuts off the decimals."""
    deck = small_deck()
    output = deck.steps[0].add("*Output", options=["field", "vtk"])
    output.children += [Keyword.make("*Frequency", value), Keyword.make("*Node output", data=[["U"]])]
    assert ("NG-OUT-102" not in ids(deck)) is accepted
    assert ("NG-OUT-107" in ids(deck)) is (value in ("0", "0.5", "-1"))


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
    ("keyword", "options", "accepted"),
    [
        ("*Dsload", ["side=1"], True),
        ("*Dsload", ["type=follower"], True),
        ("*Dsload", ["side=2", "type=follower"], True),
        ("*Dload", ["side=2"], True),
        ("*Dsload", ["instant", "side=1"], True),
        ("*Dload", ["type=follower"], False),
        ("*Dsload", [], False),
        ("*Dload", [], False),
        ("*Cload", ["side=1"], False),
    ],
)
def test_loads_with_side_or_type_only(keyword, options, accepted):
    """numgeo uses instant if only side= or type= is given."""
    deck = small_deck()
    deck.steps[0].add(keyword, options=options, data=[["Soil", "P3" if keyword == "*Dload" else "P", 1.0]])
    assert (not ids(deck, "error") & {"NG-KW-010", "NG-KW-012", "NG-LOAD-116"}) is accepted


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_names_with_other_letters():
    """numgeo writes only the letters a to z in upper case."""
    text = MODEL.replace("Base", "Grün").replace("*Material", "*Nset, nset=GRÜN\n3, 4\n*Material")
    res = parse_text(text)
    assert res.ok and not any(i.severity == "error" for i in ng.validate(res.deck))
    assert [s.name for s in res.deck.mesh.nsets] == ["Grün", "GRÜN"]
    assert list(res.deck.mesh.nset("gRün").members) == [1, 2]
    assert list(res.deck.mesh.nset("grÜn").members) == [3, 4]
    assert ng.parse_text(ng.write_text(res.deck)).deck == res.deck
    # another letter than in the definition
    res.deck.steps[0].add("*Boundary", data=[["grÜN", "u1", 0.0]])
    assert "NG-REF-002" not in ids(res.deck)
    deck, _ = read("Base, u1", "BASÉ, u1")
    assert "NG-REF-002" in ids(deck, "error")
    # one set for numgeo
    twice = parse_text(MODEL.replace("*Material", "*Nset, nset=straße\n1\n*Nset, nset=STRASSE\n2\n*Material")).deck
    assert not {"NG-NAME-003", "NG-NAME-001"} & ids(twice)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_materials_with_other_letters():
    """Maß and MASS are two materials, Maß and MAß one."""
    for name, twice in (("MASS", False), ("MAß", True)):
        deck = small_deck()
        for m in ("Maß", name):
            deck.materials.append(deck.materials[0].model_copy(deep=True, update={"name": m}))
        assert ("NG-NAME-003" in ids(deck)) is twice
    deck = small_deck()
    deck.materials[0].name = "grÖsse"
    deck.sections[0].material = "GRöSSE"
    assert "NG-REF-001" in ids(deck, "error")
    deck.sections[0].material = "GRÖSSE"
    assert "NG-REF-001" not in ids(deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(("direction", "accepted"), [("1", True), ("X", True), ("1.", False), ("1.0", False)])
def test_direction_of_a_compliant_base(direction, accepted):
    """numgeo compares the text of the direction."""
    deck = small_deck()
    deck.mesh.add_surface("Bottom", [("Soil", "S1")])
    row = ["Bottom", "COMPLIANT", direction, 2.0, 100.0, 200.0]
    deck.steps[0].add("*Dsload", options=["instant"], data=[row])
    assert ("NG-LOAD-110" not in ids(deck)) is accepted


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="set NUMGEO_SRC")
@pytest.mark.source
@pytest.mark.parametrize(
    ("file", "text"),
    [
        ("src/input/read_contact_options_.f90", "case default"),
        ("src/input/read_step_.f90", "case ('AMPLITUDE', 'AMPL')"),
        ("src/input/read_input.f90", "function line_with_node_set(set_name)"),
        ("src/main.f90", "The maximum number of increments of step"),
    ],
)
def test_sources(file, text):
    source = (Path(os.environ["NUMGEO_SRC"]) / file).read_text(encoding="latin-1")
    assert text in source


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_set_name_with_underscore():
    """1_2 is a name, although Python reads it as the number 12."""
    text = "*Node\n1,0,0\n2,1,0\n*Nset,nset=1_2\n2\n*Step,name=S\n*Static\n1,1,1,1\n*Boundary\n1_2,u1,0.\n*End step\n"
    deck = ng.parse_text(text).deck
    assert "1_2, u1, 0.0" in ng.write_text(deck)
    assert deck.steps[0].keywords("*Boundary")[0].data[0][0] == "1_2"


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("encoding", ["utf-8", "latin-1"])
def test_names_with_other_letters_in_files(tmp_path, encoding):
    """Names of a file are the names written in Python; the written file is UTF-8 and is read again unchanged."""
    text = (
        "*Node\n1,0,0\n2,1,0\n*Nset,nset=Böschung\n2\n*Step,name=Aushub_Süd\n*Static\n1,1,1,1\n"
        "*Boundary\nböschung,u1,0.\n*End step\n"
    )
    source = tmp_path / "source.inp"
    source.write_bytes(text.encode(encoding))
    deck = ng.read(source)
    assert deck.steps[0].name == "Aushub_Süd"
    assert "NG-REF-001" not in ids(deck)
    written = ng.write(deck, tmp_path / "written.inp")
    assert "nset=Böschung" in written.read_text(encoding="utf-8")
    assert ng.write_text(ng.read(written)) == ng.write_text(deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_length_of_a_line_counts_bytes(tmp_path):
    """numgeo counts the bytes of a line: ü has two of them in a UTF-8 file."""
    source = tmp_path / "source.inp"
    source.write_bytes(("*Heading\n" + "ü" * 200 + "\n").encode("utf-8"))
    assert any(i.id == "NG-READ-INPUT-LINE-TOO-LONG" for i in ng.parse(source).issues)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 30.12.2026
#
# History
# 30.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_negative_number_of_increments():
    """With inc below 0 the loop over the increments is never entered."""
    deck = small_deck()
    deck.steps[0].inc = -1
    found = [i.message for i in ng.validate(deck) if i.id == "NG-STEP-012"]
    assert len(found) == 1 and "calculates no increment" in found[0]
