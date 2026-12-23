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
# 27.10.2026, J. Machacek - Initial version
# 23.12.2026, J. Machacek - Only material names are misread since numgeo-src 38dbaf8
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Names numgeo would read as options: only material names with ELSET or PHASES since numgeo-src 38dbaf8."""

from __future__ import annotations

import pytest

import pynumgeo as ng
from pynumgeo.deck import Keyword
from pynumgeo.deck.names import _SHORT, RISKY_WORDS, risky_words, safe_name


def _rename_material(deck: ng.Deck, name: str) -> ng.Deck:
    deck.materials[0].name = name
    deck.sections[0].material = name
    return deck


@pytest.mark.parametrize("name", ["PhasesSand", "Sand-elset", "sand phases"])
def test_writer_refuses_risky_material_names(deck, name):
    with pytest.raises(ng.WriteError, match="material"):
        ng.write_text(_rename_material(deck, name))
    assert [i.id for i in ng.validate(deck) if i.id == "NG-NAME-002" and "reads as an option" in i.message]


def test_safe_names_renames_materials_and_their_references(deck):
    d = _rename_material(deck, "PhasesSand")
    assert d.safe_names() == {"PhasesSand": "PhsSand"}
    assert d.materials[0].name == d.sections[0].material == "PhsSand"
    assert [i for i in ng.validate(d) if i.id == "NG-NAME-002"] == []
    assert ng.parse_text(ng.write_text(d)).deck == d


@pytest.mark.parametrize("name", ["UserPile", "LongPile", "General_contact", "Refined", "Normal"])
def test_interaction_names_with_option_words_are_safe(deck, name):
    deck.mesh.add_surface("S1", [("Base",)], type="node")
    deck.mesh.add_surface("S2", [("Top",)], type="node")
    normal = Keyword.make("*Normal", options=["mechanical=penalty"])
    deck.keywords.append(Keyword.make("*Interaction", options=[("name", name)], children=[normal]))
    deck.keywords.append(
        Keyword.make("*Contact pair", options=[("interaction", name), ("discretisation", "ntn")], data=[["S1", "S2"]])
    )
    deck.keywords.append(Keyword.make("*Contact options", options=[("name", name), ("clearance", "1e-6")]))
    assert deck.safe_names() == {}
    found = [i for i in ng.validate(deck) if i.id.startswith(("NG-NAME", "NG-KW")) and i.severity == "error"]
    assert found == []
    assert ng.parse_text(ng.write_text(deck)).deck == deck


@pytest.mark.parametrize("name", ["FindFix", "Generated", "InternalNodes", "SoilInstance.All", "Cylinder"])
def test_set_names_with_option_words_are_safe(deck, name):
    deck.mesh.add_nset(name, [1, 2])
    deck.mesh.add_elset("Material" + name, [1])
    result = ng.parse_text(ng.write_text(deck))
    assert result.issues == [] and result.deck == deck
    assert result.deck.mesh.nset(name).kind == "list"


def test_short_forms_are_safe_for_every_kind():
    for words in RISKY_WORDS.values():
        for w in words:
            for kind in RISKY_WORDS:
                assert not risky_words(kind, _SHORT[w]), (w, kind)


def test_safe_name_handles_blanks_and_case():
    assert safe_name("material", "Sand pha ses") == "Sand phs"
    assert safe_name("material", "ELSET") == "ELST"
    assert safe_name("material", "sandPhases") == "sandPhs"
    assert safe_name("node set", "Find Fix") == "Find Fix"
