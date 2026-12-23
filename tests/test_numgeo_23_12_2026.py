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
"""Input of numgeo-src 38dbaf8 (23.12.2026): exact option names, undefined nodes of sets, new and changed rules."""

from __future__ import annotations

import pytest

import pynumgeo as ng
from conftest import small_deck
from pynumgeo import catalogue as cat
from pynumgeo.deck import Keyword
from pynumgeo.solver.messages import classify, rules_for_source

MESH = "*Node\n1, 0., 0.\n2, 1., 0.\n3, 1., 1.\n4, 0., 1.\n*Element, type=u4-solid\n1, 1, 2, 3, 4\n"


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def ids(deck, severity=None):
    """Rule ids of a deck."""
    return [i.id for i in ng.validate(deck) if severity in (None, i.severity)]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def read(text):
    """Deck and issue ids of an input text."""
    result = ng.parse_text(text)
    return result.deck, [i.id for i in result.issues]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("line", ["*Nset, nset=FindGenerate", "*Nset, internal, nset=FindGenerate"])
def test_option_words_inside_set_names(line):
    """A set may be called FindGenerate; the options stand in any order."""
    deck, issues = read(MESH + line + "\n1, 2, 3\n")
    assert issues == []
    assert deck.mesh.nset("FindGenerate").members.tolist() == [1, 2, 3]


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
    ("line", "issue"),
    [
        ("*Nset, nset=A, generat\n1, 3, 1\n", "NG-READ-MESH-031"),
        ("*Nset, name=A\n1, 3, 1\n", "NG-READ-MESH-030"),
        ("*Nset, nset=A, find\n0., 0.\n1., 0.\n", "NG-READ-MESH-033"),
        ("*Nset, nset=A, generate\n1, 3\n", "NG-READ-MESH-034"),
        ("*Elset, elset=A, internl\n1\n", "NG-READ-MESH-031"),
    ],
)
def test_set_errors(line, issue):
    """numgeo stops at unknown options and wrong data lines of sets."""
    result = ng.parse_text(MESH + line)
    assert [i.id for i in result.issues if i.severity == "error"][:1] == [issue]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_several_generate_lines():
    """All lines after generate are read; a repeated member is used once."""
    deck, issues = read(MESH + "*Nset, generate, nset=A\n1, 3, 2\n3, 4, 1\n")
    assert issues == [] and deck.mesh.nset("A").members.tolist() == [1, 3, 4]
    again, issues = read(ng.write_text(deck))
    assert issues == [] and again.mesh.nset("A").members.tolist() == [1, 3, 4]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_several_node_blocks():
    """The nodes of all *Node blocks belong to the model."""
    deck, issues = read("*Node\n1, 0., 0.\n2, 1., 0.\n*Node\n3, 1., 1.\n4, 0., 1.\n" + MESH.partition("0., 1.\n")[2])
    assert issues == []
    assert deck.mesh.node_labels.tolist() == [1, 2, 3, 4] and deck.mesh.coords[2].tolist() == [1.0, 1.0]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_element_options():
    """type= may stand behind the other options; unknown options are errors."""
    deck, issues = read(MESH.replace("*Element, type=u4-solid", "*Element, bi-quadratic, type=u4-solid"))
    assert issues == [] and deck.mesh.blocks[0].type.lower() == "u4-solid"
    assert read(MESH.replace("type=u4-solid", "type=u4-solid, biquadratic"))[1] == ["NG-READ-MESH-027"]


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
    ("option", "nlgeom", "issue"),
    [
        ("nlgeom", True, None),
        ("nlgeom=yes", True, None),
        ("nlgeom=no", False, None),
        ("nlgeom=maybe", None, "NG-READ-STEP-004"),
        ("nlgeo", None, "NG-READ-STEP-005"),
        ("scalefactor=fast", None, "NG-READ-STEP-007"),
    ],
)
def test_step_options(option, nlgeom, issue):
    """nlgeom=no switches nlgeom off; unknown options and values are errors."""
    deck, issues = read(MESH + f"*Step, name=Nlgeom_Load, {option}, inc=50\n*Static\n1., 1., 1., 1.\n*End step\n")
    assert issues == ([] if issue is None else [issue])
    assert deck.steps[0].name == "Nlgeom_Load" and deck.steps[0].inc == 50
    if nlgeom is not None:
        assert bool(deck.steps[0].nlgeom) is nlgeom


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
    ("members", "set_in_use", "expected"),
    [
        ([1, 9], True, ["NG-MESH-007"]),  # used in *Boundary
        ([1, 9], False, ["NG-MESH-009"]),  # numgeo ignores node 9
        ([9], False, ["NG-MESH-007"]),  # no node left
        ([1, 2], False, []),
    ],
)
def test_undefined_nodes(members, set_in_use, expected):
    """Undefined nodes are an error only if the set is used or has no other node."""
    deck = small_deck()
    deck.mesh.add_nset("Extra", members)
    if set_in_use:
        deck.steps[0].add("*Boundary", data=[["Extra", "u1", 0.0]])
    found = [i for i in ng.validate(deck) if i.id in ("NG-MESH-007", "NG-MESH-009")]
    assert [i.id for i in found] == expected
    assert [i.severity for i in found] == ["error" if e == "NG-MESH-007" else "warning" for e in expected]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_undefined_nodes_in_an_instance():
    """Within a part numgeo knows the set without the name of the instance; names of other objects do not count."""
    deck = small_deck()
    deck.mesh.add_nset("Wall-1.Extra", [1, 9])
    deck.steps[0].add("*Output", options=["print"], children=[Keyword.make("*Element output", options=["elset=Extra"])])
    assert "NG-MESH-009" in ids(deck)
    deck.steps[0].add("*Boundary", data=[["Extra", "u1", 0.0]])
    assert "NG-MESH-007" in ids(deck) and "NG-MESH-009" not in ids(deck)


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
    ("strategy", "valid"), [("linear", True), ("strategy=quadratic", True), ("none-pw", True), ("cubic", False)]
)
def test_extrapolation(strategy, valid):
    """Unknown strategies of *Extrapolation stop numgeo."""
    deck = small_deck()
    deck.steps[0].add("*Extrapolation", options=[strategy])
    assert ("NG-STEP-141" not in ids(deck, "error")) == valid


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
    ("options", "valid"),
    [
        (["type=velocity"], True),
        (["amplitude=Velocity-Ramp"], True),  # the name of the amplitude is not a type
        (["type=velocty"], False),
    ],
)
def test_boundary_type(options, valid):
    """The type of a boundary condition is compared by its name."""
    deck = small_deck()
    deck.amplitudes.append(ng.Amplitude(name="Velocity-Ramp", type="ramp"))
    deck.steps[0].add("*Boundary", options=options, data=[["Top", "u1", 0.0]])
    assert ("NG-BC-103" not in ids(deck, "error")) == valid


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(("direction", "valid"), [(2, True), (3, False), (0, False)])
def test_flexible_boundary_direction(direction, valid):
    """The direction of a moving hydrostatic boundary must exist in the model."""
    deck = small_deck()
    row = ["Top", "pw", direction, 1.0, 0.0, 0.0, 10.0, 1.0]
    deck.steps[0].add("*Boundary-flexible", options=["type=moving-hydrostatic"], data=[row])
    assert ("NG-BC-111" not in ids(deck, "error")) == valid


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_load_direction_in_plane_models():
    """A plane model has no load direction z."""
    deck = small_deck()
    assert "NG-LOAD-121" not in ids(deck)
    deck.steps[0].add("*Cload", options=["ramp"], data=[["Top", 3, -1.0]])
    assert "NG-LOAD-121" in ids(deck, "error")


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_reaction_force_of_an_earlier_step():
    """*Reaction force finds the forces saved in any earlier step, not in the same one."""
    deck = small_deck()
    first = deck.steps[0]
    first.add("*Save reaction force", data=[["Base", "u1"]])
    second = ng.Step(name="Pause", procedure=first.procedure)
    third = ng.Step(name="Release", procedure=first.procedure)
    third.add("*Reaction force", options=["ramp"], data=[["Base", "u1", 0.0]])
    deck.steps += [second, third]
    assert "NG-LOAD-108" not in ids(deck)
    del deck.steps[0].items[-1]
    assert "NG-LOAD-108" in ids(deck, "error")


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
    ("options", "rules"),
    [
        (["instant"], {"NG-LOAD-111"}),
        (["amplitude=Default"], {"NG-LOAD-111"}),
        (["amplitude=Wave"], set()),
    ],
)
def test_compliant_base_amplitude(options, rules):
    """A compliant base needs the amplitude of the incoming wave."""
    deck = small_deck()
    deck.amplitudes.append(ng.Amplitude(name="Wave", type="tabular", data=[[0.0, 0.0], [1.0, 0.0]]))
    deck.steps[0].add("*Dload", options=options, data=[["Soil", "COMPLIANT1", 1, 2.0, 100.0, 200.0]])
    assert set(ids(deck)) & {"NG-LOAD-111"} == rules


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_ground_springs_without_user():
    """Ground springs do not take the option user."""
    deck = small_deck()
    deck.steps[0].add("*Dload", options=["user"], data=[["Soil", "SPRING-GROUND1", 1, 100.0]])
    assert "NG-LOAD-122" in ids(deck, "error")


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
    ("keyword", "variable", "valid"),
    [
        ("*Node output", "U", True),
        ("*Node output", "RF", False),
        ("*Element output", "statev3", True),
        ("*Element output", "S", True),
        ("*Element output", "E", False),
    ],
)
def test_user_output(keyword, variable, valid):
    """*Output, user writes only the listed variables."""
    deck = small_deck()
    key = "nset=Top" if keyword == "*Node output" else "elset=Soil"
    child = Keyword.make(keyword, options=[key], data=[[variable]])
    deck.steps[0].add("*Output", options=["user"], children=[child])
    assert ("NG-OUT-106" not in ids(deck, "error")) == valid


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(("option", "valid"), [("sliding=small", True), ("sliding=large", False)])
def test_contact_pair_values(option, valid):
    """numgeo stops at an unknown value of an option of *Contact pair."""
    deck = small_deck()
    options = ["interaction=Int", "discretisation=IPS", option]
    deck.keywords.append(Keyword.make("*Contact pair", options=options, data=[["A", "B"]]))
    assert ("NG-KW-013" not in ids(deck, "error")) == valid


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
    ("options", "row", "valid"),
    [
        ([], [0.3, 3.0e7, 0.2], True),
        ([], [0.3, 3.0e7, 0.2, 0.8, 0.1], True),
        ([], [0.3, 3.0e7, 0.5], False),  # nu < 0.5
        ([], [0.3, 3.0e7], False),
        (["orthotropic"], [0.3, 3.0e7, 1.1e7, 0.27, 4.3e6, 2.9e6, 1.7e6], True),
        (["orthotropic"], [0.3, 3.0e7, 1.1e7, -0.27, 4.3e6, 2.9e6, 1.7e6, -30.0, 0.8, 0.1], True),
        (["orthotropic"], [0.3, 3.0e7, 1.1e7, 0.27, 4.3e6, 2.9e6, 0.0], False),  # G23 > 0
        (["orthotropic"], [0.3, 1.0e6, 9.0e6, 0.4, 4.3e6, 2.9e6, 1.7e6], False),  # nu12**2 * E2/E1 < 1
        (["orthotropic"], [0.3, 3.0e7, 0.2], False),
    ],
)
def test_shell_properties(options, row, valid):
    """Isotropic and orthotropic shell sections."""
    deck = small_deck()
    wall = ng.Material(name="Wall", phases=1)
    wall.add("*Shell properties", options=options, data=[row])
    deck.materials.append(wall)
    found = {i.id for i in ng.validate(deck) if "Wall" in i.message and i.severity == "error"}
    assert found == (set() if valid else {"NG-MAT-139"})
    parsed = ng.parse_text(ng.write_text(deck))
    assert parsed.ok and parsed.deck == deck


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_sections_in_parts():
    """A section in a part belongs to the set of this part, also if several parts use the same names."""
    part = "*Part, name=P{0}\n" + MESH + "*Elset, elset=Body\n1\n*Solid section, elset=Body, material=M{0}\n*End part\n"
    text = part.format(1) + part.format(2) + "*Assembly, name=A\n"
    text += "".join(f"*Instance, name=I{n}, part=P{n}\n{2 * n}., 0.\n*End instance\n" for n in (1, 2))
    deck, issues = read(text + "*End assembly\n")
    assert issues == []
    assert [(s.elset, s.material) for s in deck.sections] == [("I1.Body", "M1"), ("I2.Body", "M2")]
    assert "NG-MESH-008" not in ids(deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.6)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_isa_update():
    """The implicit update of the intergranular strain is an optional parameter of the Hypo-ISA models."""
    catalogue = cat.load()
    for model in ("HYPO-ISA", "HYPO-ISA-SF", "HCA-HYPO-ISA"):
        names = [str(p["name"]).upper() for p in catalogue.material_model(model).raw["optional_parameters"]]
        assert "ISA_UPDATE" in names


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
    ("message", "rule"),
    [
        ("Node nr. 9 in node set EXTRA is not defined. The set is used in the input line: EXTRA,U1,0.", "NG-MESH-007"),
        ("Node nr. 9 in node set EXTRA is not defined. The set has no defined node", "NG-MESH-007"),
    ],
)
def test_messages_lead_to_rules(message, rule):
    """The console message of numgeo leads to the rule that would have found the error."""
    match = classify(message, "error")
    assert match is not None and rule in rules_for_source(match.file, match.line)
