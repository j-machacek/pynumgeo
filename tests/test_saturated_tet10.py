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
# 21.12.2026, J. Machacek - Check the saturated quadratic tetrahedron and its connectivity
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Saturated ten-node tetrahedron with equal-order interpolation."""

from pynumgeo import catalogue, parse_text, write_text

MESH = """*Node
1, 0, 0, 0
2, 1, 0, 0
3, 0, 1, 0
4, 0, 0, 1
5, .5, 0, 0
6, .5, .5, 0
7, 0, .5, 0
8, 0, 0, .5
9, .5, 0, .5
10, 0, .5, .5
*Element, Type=u10p10-sat-stab
1, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10
*End input
"""


def test_saturated_tet10_catalogue():
    spec = catalogue.element_type("u10p10-sat-stab")
    assert (spec.shape, spec.interpolation, spec.ndim, spec.nnodes) == ("tetrahedral", "quadratic", 3, 10)
    assert spec.dofs == ("U1", "U2", "U3", "PW")
    assert not spec.axisymmetric
    entry = spec.raw
    assert entry["library_file"] == "src/database/library_elements_up_sat_stab_.txt"
    assert entry["formulation_routine"] == "element_UP_sat_stab"
    assert (entry["ndof_element"], entry["ngp"], entry["ngp_add"]) == (40, 4, 0)
    assert (entry["nfaces"], entry["nface_nodes"], entry["vtk_type"]) == (4, 6, 24)
    assert entry["elvar_names"] == ["DARCY_W1", "DARCY_W2", "DARCY_W3", "SAT_EFF", "FPL-STORAGE"]


def test_saturated_tet10_connectivity():
    original = parse_text(MESH)
    assert original.ok, original.issues
    result = parse_text(write_text(original.deck))
    assert result.ok, result.issues
    (block,) = result.deck.mesh.blocks
    assert block.type.upper() == "U10P10-SAT-STAB"
    assert block.connectivity.tolist() == [list(range(1, 11))]


def test_saturated_tet10_requires_all_edge_nodes():
    result = parse_text(MESH.replace(", 9, 10\n", ", 9\n"))
    assert not result.ok
    assert any(issue.id == "NG-READ-MESH-023" for issue in result.issues)
