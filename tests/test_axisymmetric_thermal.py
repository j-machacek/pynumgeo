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
# 22.12.2026, J. Machacek - Initial version, axisymmetric flag of all element types
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Axisymmetric solid elements with displacement and temperature."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from conftest import small_deck

from pynumgeo import catalogue, parse_text, validate, write_text
from pynumgeo.mesh.convert import numgeo_element_type

LIBRARY = "src/database/library_elements_ut_solid_.txt"
PLANE = {
    "U3T3-SOLID-AX": "U3T3-SOLID",
    "U3T3-SOLID-STAB-AX": "U3T3-SOLID-STAB",
    "U4T4-SOLID-AX": "U4T4-SOLID",
    "U4T4-SOLID-STAB-AX": "U4T4-SOLID-STAB",
    "U6T3-SOLID-AX": "U6T3-SOLID",
    "U8T4-SOLID-AX": "U8T4-SOLID",
    "U9T4-SOLID-AX": "U9T4-SOLID",
}
# the entries that differ between the axisymmetric and the plane strain element
OWN = {"accepted_as", "axisymmetric", "doc", "library_label", "library_line", "name"}


def test_axisymmetric_flag_follows_the_name():
    for spec in catalogue.load().element_types:
        assert spec.axisymmetric == ("AX" in spec.name.upper().split("-")), spec.name


@pytest.mark.parametrize(("name", "plane"), PLANE.items())
def test_catalogue_entry_follows_the_plane_strain_element(name, plane):
    spec, reference = catalogue.element_type(name.lower()), catalogue.element_type(plane)
    assert spec.axisymmetric and not reference.axisymmetric
    assert spec.dofs == ("U1", "U2", "TT")
    assert {k: v for k, v in spec.raw.items() if k not in OWN} == {
        k: v for k, v in reference.raw.items() if k not in OWN
    }


@pytest.mark.parametrize(
    ("topology", "variant", "expected"),
    [
        ("tri3", ["SOLID"], "u3t3-solid-ax"),
        ("tri3", ["SOLID", "STAB"], "u3t3-solid-stab-ax"),
        ("quad4", ["SOLID"], "u4t4-solid-ax"),
        ("quad4", ["SOLID", "STAB"], "u4t4-solid-stab-ax"),
        ("tri6", ["SOLID"], "u6t3-solid-ax"),
        ("quad8", ["SOLID"], "u8t4-solid-ax"),
        ("quad9", ["SOLID"], "u9t4-solid-ax"),
    ],
)
def test_element_type_from_topology(topology, variant, expected):
    assert numgeo_element_type(topology, ["U1", "U2", "TT"], variant=variant, axisymmetric=True) == expected


def test_connectivity_round_trip():
    text = (
        "*Node\n1, 1, 0\n2, 2, 0\n3, 2, 1\n4, 1, 1\n5, 1.5, 0\n6, 2, .5\n7, 1.5, 1\n8, 1, .5\n9, 1.5, .5\n"
        "*Element, Type=u9t4-solid-ax\n1, 1, 2, 3, 4, 5, 6, 7, 8, 9\n*End input\n"
    )
    original = parse_text(text)
    assert original.ok, original.issues
    result = parse_text(write_text(original.deck))
    assert result.ok, result.issues
    (block,) = result.deck.mesh.blocks
    assert block.type.upper() == "U9T4-SOLID-AX"
    assert block.connectivity.tolist() == [list(range(1, 10))]


@pytest.mark.parametrize(("name", "missing"), [("U4T4-SOLID-AX", 2), ("U4T4-SOLID-STAB-AX", 3)])
def test_thermal_material_is_required(name, missing):
    """Conductivity and specific heat are required, the stabilised element also needs its factor."""
    deck = small_deck()
    deck.mesh.blocks[0].type = name
    errors = [issue.id for issue in validate(deck) if issue.severity == "error"]
    assert errors.count("NG-MAT-136") == missing


@pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="set NUMGEO_SRC")
@pytest.mark.source
def test_library_lines_match_the_source():
    source = (Path(os.environ["NUMGEO_SRC"]) / LIBRARY).read_text(encoding="latin-1").splitlines()
    entries = [e.raw for e in catalogue.load().element_types if e.raw.get("library_file") == LIBRARY]
    assert len(entries) == 21
    for e in entries:
        assert source[e["library_line"] - 1].strip() == f"self%eltype(label)%name = '{e['name']}'"
