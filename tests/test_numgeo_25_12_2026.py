# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#                                                pynumgeo
#                              Python API for the finite element code numgeo
#                                     Copyright (C) 2026 Jan Machacek
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
#
# pynumgeo writes, checks and runs numgeo input files and reads numgeo results. It follows the
# development of numgeo: new developments in the numgeo source code are taken over into the API, and a
# CI pipeline tests every change.
#
# License: BSD-3-Clause, see LICENSE.
#
# History
# 25.12.2026, J. Machacek - Initial version
#                         - Mesh around wells (NG-LOAD-128, NG-LOAD-129), values of *Permeability (NG-MAT-142), options
#                           of *Solver (NG-STEP-143)
#                         - *Solver, Schwarz
# 26.12.2026, J. Machacek - *Solver, Schwarz, local= and the solvers of a build
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Groundwater of the numgeo-src working tree of 25.12.2026: ``*Well``, ``*Hydraulic evaluation``, flow elements in
three dimensions and elements without explicit time integration; options of ``*Solver`` and ``*Permeability``."""

from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
import pytest

import pynumgeo as ng
from pynumgeo import catalogue as cat
from pynumgeo.results import read_well_file
from pynumgeo.solver.messages import rules_for_source
from pynumgeo.validation import BuildProfile
from pynumgeo.validation.rules.behaviour import _mobility
from pynumgeo.validation.rules.well_mesh import WellElements, well_mesh

SOIL = """*Material, name=Soil, phases=2
*Hydraulic = van Genuchten, Swr=0.1
0.5, 2.0
*Hydraulic evaluation = nodes
*Density
2.0, 1.0
*Dynamic viscosity
1e-6
*Permeability = isotropic
1e-12
"""


def model(kind: str = "p4", n: int = 4) -> ng.Deck:
    """Block of n elements per direction; vertical screens at x = 2 (WELL) and x = 3 (SECOND), node P, layer TOP."""
    dim = 3 if kind == "p8-3d" else 2
    axes = np.meshgrid(*[np.arange(n + 1.0)] * dim, indexing="ij")
    xyz = np.stack([a.ravel(order="F") for a in axes], axis=1)
    deck = ng.parse_text(SOIL).deck
    labels = deck.mesh.add_nodes(xyz)
    lattice = labels.reshape((n + 1,) * dim, order="F")
    cells = []
    for index in np.ndindex(*(n,) * dim):
        corner = [(0, 0), (1, 0), (1, 1), (0, 1)]
        corners = [(*c, k) for k in (0, 1) for c in corner] if dim == 3 else corner
        cells.append([int(lattice[tuple(i + o for i, o in zip(index, c, strict=True))]) for c in corners])
    elements = deck.mesh.add_elements(kind, cells)
    deck.mesh.add_elset("ALL", elements)
    deck.assign("ALL", "Soil")
    line = (2, 2) if dim == 3 else (2,)
    deck.mesh.add_nset("WELL", lattice[line])
    deck.mesh.add_nset("SECOND", lattice[(3, *line[1:])])
    deck.mesh.add_nset("P", lattice[line][:1])
    deck.mesh.add_nset("GAP", np.delete(lattice[line], 1))
    deck.mesh.add_nset("BENT", [*lattice[line][:-1], lattice[(3, *line[1:])][-1]])
    deck.mesh.add_nset("AXIS", lattice[0].ravel()[:2])
    around = [e for e, c in zip(elements, cells, strict=True) if set(c) & set(lattice[line].tolist())]
    deck.mesh.add_elset("AROUND", around)
    return deck


def step(deck: ng.Deck, name: str = "Flow", procedure: str = "*Transient") -> ng.Step:
    st = ng.Step(name=name, procedure=ng.Keyword.make(procedure, data=[[1.0, 100.0, 0.001, 10.0]]))
    deck.steps.append(st)
    return st


def well(st: ng.Step, *options, name: str = "W1", data=("WELL", 0.002, 1.0, 10.0)) -> None:
    st.add("*Well", options=[("name", name), *options], data=[list(data)])


def errors(deck: ng.Deck) -> dict[str, str]:
    return {i.id: i.message for i in ng.validate(deck) if i.severity == "error"}


@pytest.mark.parametrize(
    ("kind", "options"),
    [
        ("p4", ["ramp"]),
        ("p4", [("radius", 0.1), ("spacing", 5.0), ("casing-area", 0.05), "instant"]),
        ("p8-3d", [("radius", 0.05), ("type", "extraction")]),
    ],
)
def test_valid_well(kind, options):
    deck = model(kind)
    well(step(deck), *options)
    assert errors(deck) == {}
    again = ng.parse_text(ng.write_text(deck))
    assert not [i for i in again.issues if i.severity == "error"]
    assert again.deck == deck
    assert "*Well, name=" in ng.write_text(deck)


@pytest.mark.parametrize(
    ("options", "data", "rule"),
    [
        ([("skin", 3)], None, "NG-KW-010"),
        ([("type", "pump")], None, "NG-KW-013"),
        ([("casing-area", "abc")], None, "NG-KW-014"),
        ([("amplitude", "XY")], None, "NG-REF-002"),
        ([("casing-area", 0)], None, "NG-LOAD-123"),
        (["casing-area"], None, "NG-LOAD-123"),
        (["instant", "ramp"], None, "NG-LOAD-123"),
        ([], ("WELL", -0.002, 1.0, 10.0), "NG-LOAD-123"),
        ([], ("WELL", 0.002, 1.0, 0.0), "NG-LOAD-123"),
        ([], ("WELL", 0.002, 1.0), "NG-KW-020"),
        ([], ("WELL", "a", 1.0, 10.0), "NG-KW-020"),
        ([], ("NONE", 0.002, 1.0, 10.0), "NG-REF-002"),
    ],
)
def test_input_of_a_well(options, data, rule):
    deck = model()
    well(step(deck), *options, data=data or ("WELL", 0.002, 1.0, 10.0))
    assert set(errors(deck)) == {rule}


def test_name_of_a_well():
    deck = model()
    st = step(deck)
    st.add("*Well", data=[["WELL", 0.002, 1.0, 10.0]])
    assert set(errors(deck)) == {"NG-KW-012"}
    st.items.clear()
    well(st, name="A/B")
    assert "part of a file name" in errors(deck)["NG-LOAD-123"]
    st.items.clear()
    well(st, name="W" * 245)
    assert "too long (245 characters)" in errors(deck)["NG-LOAD-123"]
    st.items.clear()
    well(st, name="W" * 244)
    assert errors(deck) == {}
    st.items.clear()
    well(st)
    well(st, name="w1", data=("SECOND", 0.002, 1.0, 10.0))
    assert "used twice" in errors(deck)["NG-LOAD-123"]


def test_steps_without_wells():
    deck = model()
    well(step(deck, procedure="*Explicit dynamic"))
    assert "NG-LOAD-124" in errors(deck)
    deck = model()
    st = step(deck)
    st.add("*PFEM remeshing")
    well(st)
    assert "NG-LOAD-124" in errors(deck)


@pytest.mark.parametrize("model_level", [False, True])
def test_prescribed_pressure(model_level):
    """A *Boundary of the model acts in the first step only."""
    deck = model()
    first, second = step(deck), step(deck, "Second")
    if model_level:
        deck.keywords.append(ng.Keyword.make("*Boundary", data=[["P", "PW", 0.0]]))
        well(second)
        assert "NG-LOAD-125" not in errors(deck)
    else:
        first.add("*Boundary", data=[["P", "PW", 0.0]])
    well(first)
    assert "prescribed by *Boundary" in errors(deck)["NG-LOAD-125"]


def test_nodes_of_wells():
    deck = model()
    st = step(deck)
    well(st)
    well(st, name="W2", data=("P", 0.001, 1.0, 10.0))
    assert "belongs to *Well W1, too" in errors(deck)["NG-LOAD-125"]
    st.items.clear()
    st.add("*Model change", options=["remove"], data=[["AROUND"]])
    well(st)
    assert "no node with a pore water pressure" in errors(deck)["NG-LOAD-125"]


def test_elements_without_wells():
    deck = model("u4p4u4-sat")
    well(step(deck))
    assert "wells are not available for elements of the type" in errors(deck)["NG-LOAD-125"]


@pytest.mark.parametrize(
    ("kind", "options", "data", "text"),
    [
        ("p4", [("radius", 0.1)], "WELL", "needs the option spacing"),
        ("p4", [("spacing", 5.0)], "WELL", "needs the option radius"),
        ("p4", [("radius", 1.0), ("spacing", 5.0)], "WELL", "circumference"),
        ("p4", [("radius", 0.1), ("spacing", 5.0)], "P", "at least two nodes"),
        ("p4", [("elevation", 1.0)], "WELL", "single node"),
        ("p4", [("elevation", 1.0)], "P", None),
        ("p4", [("radius", 0.1)], "P", None),
        ("p8-3d", [("radius", 0.1)], "P", "at least two nodes"),
        ("p8-3d", [("radius", 0.1), ("spacing", 5.0)], "WELL", "plane strain models only"),
        ("u4p4-ax", [("radius", 0.1)], "WELL", "not available in axisymmetric"),
        ("u4p4-ax", [], "AXIS", "axis of symmetry"),
        ("u4p4-ax", [], "WELL", None),
    ],
)
def test_options_and_model(kind, options, data, text):
    deck = model(kind)
    well(step(deck), *options, data=(data, 0.002, 1.0, 10.0))
    found = {k: v for k, v in errors(deck).items() if k.startswith("NG-LOAD-12")}
    assert set(found) == ({"NG-LOAD-126"} if text else set())
    assert text is None or text in found["NG-LOAD-126"]


@pytest.mark.parametrize(("limit", "valid"), [(-0.5, False), (0.0, True)])
def test_limit_of_infiltration(limit, valid):
    deck = model()
    well(step(deck), ("type", "infiltration"), data=("WELL", 0.002, limit, 10.0))
    assert ("NG-LOAD-126" not in errors(deck)) is valid


@pytest.mark.parametrize(
    ("nset", "text"),
    [
        ("WELL", None),
        ("GAP", "lie on the axis of the screen"),
        ("BENT", "straight line"),
        ("DIAGONAL", "lie on a diagonal of element"),
    ],
)
def test_screen_with_radius(nset, text):
    deck = model("p8-3d")
    deck.mesh.add_nset("DIAGONAL", [1 + 6 * i for i in range(5)])
    well(step(deck), ("radius", 0.05), data=(nset, 0.002, 1.0, 10.0))
    found = errors(deck)
    assert set(found) == ({"NG-LOAD-127"} if text else set())
    assert text is None or text in found["NG-LOAD-127"]


# Equivalent radius of a regular mesh with square elements of the size 1: bilinear elements have the conductances 1/3
# to the eight neighbours, right-angled triangles 1 to the four neighbours on the edges (finite differences, Peaceman
# 1978).
RE_SQUARE = 2**0.25 * math.exp(-0.75 * math.pi)  # 0.1127
RE_TRIANGLE = math.exp(-0.5 * math.pi)  # 0.2079


def test_equivalent_radius():
    xyz = {3 * j + i + 1: (float(i), float(j)) for j in range(3) for i in range(3)}
    square = [[1, 2, 5, 4], [2, 3, 6, 5], [4, 5, 8, 7], [5, 6, 9, 8]]
    triangles = [t for a, b, c, d in square for t in ([a, b, c], [a, c, d])]
    for cells, ngp, expected in ((square, 4, RE_SQUARE), (square, 9, RE_SQUARE), (triangles, 3, RE_TRIANGLE)):
        group = WellElements(np.arange(len(cells)), np.array(cells), ngp, False, np.full((len(cells), 2), 1.0e-6))
        mesh = well_mesh([5], [group], xyz, 0.05, False)
        assert mesh.r_e == pytest.approx([expected], rel=1e-12)
        double = {n: (2.0 * x, 2.0 * y) for n, (x, y) in xyz.items()}
        assert well_mesh([5], [group], double, 0.05, False).r_e == pytest.approx([2.0 * expected], rel=1e-12)
        assert well_mesh([5], [group], xyz, None, False).r_e is None


@pytest.mark.parametrize(("kind", "nset"), [("p4", "P"), ("p8-3d", "WELL"), ("u8p4-sat", "P"), ("p8", "P")])
@pytest.mark.parametrize(("radius", "valid"), [(0.112, True), (0.113, False)])
def test_mesh_too_fine(kind, nset, radius, valid):
    if kind in ("p8", "u8p4-sat"):
        deck = ng.parse_text(SOIL.replace("*Hydraulic evaluation = nodes\n", "")).deck
        xyz = np.array([(x, y) for y in range(5) for x in range(5) if x % 2 == 0 or y % 2 == 0], dtype=float) / 2.0
        labels = deck.mesh.add_nodes(xyz)
        at = {tuple(p): int(n) for p, n in zip(xyz.tolist(), labels, strict=True)}
        steps = [(0, 0), (1, 0), (1, 1), (0, 1), (0.5, 0), (1, 0.5), (0.5, 1), (0, 0.5)]
        cells = [[at[x + a, y + b] for a, b in steps] for x in (0, 1) for y in (0, 1)]
        deck.mesh.add_elset("ALL", deck.mesh.add_elements(kind, cells))
        deck.assign("ALL", "Soil")
        deck.mesh.add_nset("P", [at[1.0, 1.0]])
    else:
        deck = model(kind)
    well(step(deck), ("radius", radius), data=(nset, 0.002, 1.0, 10.0))
    found = {k: v for k, v in errors(deck).items() if k.startswith("NG-LOAD")}
    if kind == "p8":
        assert "p8 interpolates it quadratically" in found["NG-LOAD-129"]
    else:
        assert set(found) == (set() if valid else {"NG-LOAD-129"})
        assert valid or "equivalent radius 0.1127 at node" in found["NG-LOAD-129"]


@pytest.mark.parametrize(
    ("kind", "nset", "values", "valid"),
    [
        ("p8-3d", "WELL", [1e-12, 1e-12, 1e-13], True),
        ("p8-3d", "WELL", [1e-12, 2e-12, 1e-12], False),
        ("p4", "P", [1e-12, 2e-12, 1e-12], False),
        ("p4", "P", [1e-12, 1e-12, 5e-12], True),
    ],
)
def test_isotropic_plane(kind, nset, values, valid):
    deck = model(kind)
    p = deck.materials[0].property("*Permeability")
    p.value, p.data = "anisotropic", [values]
    well(step(deck), ("radius", 0.05), data=(nset, 0.002, 1.0, 10.0))
    assert set(errors(deck)) == (set() if valid else {"NG-LOAD-129"})


def test_neighbours_of_the_screen():
    deck = model()
    deck.mesh.add_nset("ALLNODES", range(1, 26))
    well(step(deck), data=("ALLNODES", 0.002, 1.0, 10.0))
    assert "no neighbouring node outside of the well" in errors(deck)["NG-LOAD-128"]
    # triangles with an obtuse angle at the other node of the screen
    deck = ng.parse_text(SOIL.replace("*Hydraulic evaluation = nodes\n", "")).deck
    deck.mesh.add_nodes([(0.0, 0.0), (0.0, 1.0), (1.0, 1.5), (-1.0, 1.5)])
    deck.mesh.add_elset("ALL", deck.mesh.add_elements("p3", [[1, 3, 2], [1, 2, 4]]))
    deck.assign("ALL", "Soil")
    deck.mesh.add_nset("WELL", [1, 2])
    well(step(deck))
    assert "to the nodes [1] of the well" in errors(deck)["NG-LOAD-128"]


def test_permeability_at_the_screen():
    """Laws of the void ratio: known in the first step and for elements without displacements."""
    for kind in ("p4", "u4p4"):
        deck = model(kind)
        p = deck.materials[0].property("*Permeability")
        p.value, p.data = "Kozeny-Carman", [[1.0, 1.0e-5]]
        first, second = step(deck), step(deck, "Second")
        well(second, ("radius", 0.2), data=("P", 0.002, 1.0, 10.0))
        found = errors(deck)
        assert ("is zero" in found.get("NG-LOAD-128", "")) is (kind == "p4")
        initial = ng.Keyword.make("*Initial conditions", options=[("type", "void ratio")], data=[["ALL", 0.5]])
        deck.keywords.append(initial)
        assert ("NG-LOAD-129" in errors(deck)) is (kind == "p4")
        well(first, ("radius", 0.2), data=("P", 0.002, 1.0, 10.0))
        assert "step Flow" in errors(deck)["NG-LOAD-129"] or "step Second" in errors(deck)["NG-LOAD-129"]
        assert "NG-LOAD-128" not in errors(deck)


@pytest.mark.parametrize(
    ("law", "data", "expected"),
    [
        ("isotropic", [[2e-12]], [2e-6] * 3),
        ("anisotropic", [[1e-12, 2e-12, 3e-12]], [1e-6, 2e-6, 3e-6]),
        ("Kozeny-Carman", [[2.0, 1e-5]], [0.5e-10 * 0.125 / 1.5 / 1e-6] * 3),
        ("carrier", [[1e-5, 3.0]], [1e-5 * 0.125 / 1.5 / 10.0] * 3),
        ("somogyi", [[1e-5, 3.0]], [1e-5 * 0.125 / 10.0] * 3),
        ("tabular", [[0.4, 1e-6], [0.6, 1e-4]], [1e-5 / 10.0] * 3),
        ("tabular", [[0.6, 1e-6, 2e-6, 3e-6], [0.8, 1e-4, 1e-4, 1e-4]], [1e-7, 2e-7, 3e-7]),
        ("tabular", [[0.4, 1e-6], [0.4, 1e-4]], None),
        ("isotropic", [["k"]], None),
    ],
)
def test_mobility(law, data, expected):
    soil = ng.Material(name="Soil", phases=2)
    soil.add("*Dynamic viscosity", data=[[1e-6]])
    soil.add("*Permeability", value=law, options=[("specific weight", 10.0)], data=data)
    assert _mobility(soil, 0.5) == (None if expected is None else pytest.approx(expected, rel=1e-12))


@pytest.mark.parametrize(
    ("law", "weight", "data", "text"),
    [
        ("tabular", 10.0, [[0.4, 1e-6], [0.6, 1e-4]], None),
        ("tabular", None, [[0.4, 1e-6], [0.6, 1e-4]], "needs the option specific weight="),
        ("carrier", 0.0, [[1e-5, 3.0]], "needs the option specific weight="),
        ("somogyi", 10.0, [[1e-5, 0.0]], "have to be positive"),
        ("tabular", 10.0, [[0.6, 1e-6], [0.4, 1e-4]], "strictly increasing"),
        ("tabular", 10.0, [[0.4, 1e-6], [0.6, 0.0]], "conductivities of the table have to be positive"),
        ("Kozeny-Carman", None, [[1.0, 1e-5]], None),
    ],
)
def test_values_of_permeability(law, weight, data, text):
    deck = model()
    p = deck.materials[0].property("*Permeability")
    p.value, p.data = law, data
    p.options = [] if weight is None else [("SPECIFICWEIGHT", str(weight))]
    assert set(errors(deck)) == ({"NG-MAT-142"} if text else set())
    assert text is None or text in errors(deck)["NG-MAT-142"]


def test_viscosity_of_void_ratio_laws():
    deck = ng.parse_text(SOIL.replace("isotropic\n1e-12", "carrier, specific weight=10\n1e-5, 3.0")).deck
    assert "NG-MAT-142" not in errors(deck)
    viscosity = deck.materials[0].property("*Dynamic viscosity")
    viscosity.data = [[0.0]]
    assert "positive dynamic viscosity" in errors(deck)["NG-MAT-142"]
    deck.materials[0].properties.remove(viscosity)
    assert "needs *Dynamic viscosity" in errors(deck)["NG-MAT-142"]


@pytest.mark.parametrize(
    ("line", "text"),
    [
        ("BiCGStab", None),
        ("BiCGStab, max_iter=500, tol=1e-6, pc=ilu0, check_rel_solution", None),
        ("BiCGStab, maxiter=500", "unknown option maxiter=500"),
        ("BiCGStab, pc=milu", "pc=milu is not admissible"),
        ("BiCGStab(2)", "bicgstab(l), l=2"),
        ("BiCGStab(l), l=2", None),
        ("BiCGStab(l), l=9", "an integer from 2 to 8"),
        ("BiCGStab(l), check_solution", "unknown option check_solution"),
        ("GMRES, droptol=0, fill=1, restart=50, fallback=no", None),
        ("GMRES, droptol=1", "0 <= droptol < 1"),
        ("GMRES, fallback=lis", "pardiso, mumps or no"),
        ("AMGCL, device=gpu, tol=1e-9", None),
        ("AMGCL, direct set=WALL", "amgcl=direct"),
        ("Schwarz", None),
        ("Schwarz, tol=1e-9, max_iter=200, restart=50, subdomain=8000, overlap=2, coarse=300, fallback=no", None),
        ("Schwarz, overlap=0", None),
        ("Schwarz, overlap=-1", "an integer >= 0"),
        ("Schwarz, subdomain=50", "an integer >= 100"),
        ("Schwarz, coarse=99", "an integer >= 100"),
        ("Schwarz, tol=1", "0 < tol < 1"),
        ("Schwarz, fallback=lis", "pardiso, mumps or no"),
        ("Schwarz, local=pardiso", None),
        ("Schwarz, local=mumps, fallback=pardiso", None),
        ("Schwarz, local=lis", "pardiso or mumps"),
        ("Schwarz, device=gpu", "unknown option device=gpu"),
        ("FGMRES, pc=ilut, tol=1e-9", None),
        ("FGMRES, pc=none", "ilu0 or ilut"),
        ("Pardiso, iterative, max_iter=0", "an integer >= 1"),
        ("Pardiso, device=gpu", "an option of MUMPS only"),
        ("Pardiso, something", None),  # ignored with a warning
        ("MUMPS, device=gpu, iterative, tol=1e-9", None),
        ("cuDSS, fallback=mumps", None),
        ("cuDSS, tol=1", "0 < tol < 1"),
        ("LIS=$-i gmres$", None),
        ("external, exe=solve, mpi=2", None),
    ],
)
def test_solver_options(line, text):
    deck = model()
    solver = ng.parse_text(f"*Step, name=a\n*Static\n1, 1, 1, 1\n*Solver, {line}\n*End step\n").deck.steps[0].items[0]
    step(deck).items.append(solver)
    found = errors(deck)
    assert set(found) == ({"NG-STEP-143"} if text else set())
    assert text is None or text in found["NG-STEP-143"]


@pytest.mark.parametrize(
    ("line", "solvers", "text"),
    [
        ("Schwarz", {"PARDISO"}, None),
        ("Schwarz", {"MUMPS"}, None),
        ("Schwarz", {"LIS"}, "*Solver, schwarz is not available"),
        ("Schwarz, local=mumps", {"MUMPS"}, None),
        ("Schwarz, local=mumps", {"PARDISO"}, "*Solver, schwarz, local=mumps is not available"),
        ("Schwarz, local=pardiso", {"MUMPS"}, "*Solver, schwarz, local=pardiso is not available"),
        ("MUMPS", {"PARDISO"}, "*Solver, mumps is not available"),
    ],
)
def test_solver_of_the_build(line, solvers, text):
    deck = model()
    solver = ng.parse_text(f"*Step, name=a\n*Static\n1, 1, 1, 1\n*Solver, {line}\n*End step\n").deck.steps[0].items[0]
    step(deck).items.append(solver)
    profile = BuildProfile("build", solvers=frozenset(solvers))
    found = [i.message for i in ng.validate(deck, profile=profile) if i.id == "NG-STEP-123"]
    assert len(found) == (1 if text else 0)
    assert text is None or text in found[0]


@pytest.mark.parametrize(
    ("kind", "law", "procedure", "text"),
    [
        ("p4", "van Genuchten", "*Transient", None),
        ("u4p4-stab", "van Genuchten", "*Transient", None),
        ("u4p4-sat", "van Genuchten", "*Transient", "element types u4p4-sat"),
        ("p4", "Gallipoli", "*Transient", "suction alone"),
        ("p4", "van Genuchten", "*Transient-critical", "*Transient-critical"),
    ],
)
def test_evaluation_at_the_nodes(kind, law, procedure, text):
    deck = model(kind)
    deck.material("Soil").property("*Hydraulic").value = law
    step(deck, procedure=procedure)
    found = errors(deck).get("NG-MAT-141")
    assert (found is None) if text is None else (text in found)


def test_change_of_the_material():
    """The saturation of the first increment follows from the retention law of the previous material."""
    deck = model()
    other = ng.parse_text(SOIL.replace("name=Soil", "name=Old").replace("*Hydraulic evaluation = nodes\n", "")).deck
    deck.materials.append(other.materials[0])
    deck.sections[0].material = "Old"
    step(deck)
    step(deck, "Second").add("*Model change", options=["material"], data=[["ALL", "Soil"]])
    assert "NG-MAT-141" not in errors(deck)
    deck.material("Old").property("*Hydraulic").value = "Gallipoli"
    assert "from the material OLD to SOIL" in errors(deck)["NG-MAT-141"]


@pytest.mark.parametrize(("kind", "wrong"), [("u4", False), ("u4-ax", True)])
def test_explicit_time_integration(kind, wrong):
    deck = model(kind)
    step(deck, procedure="*Explicit dynamic")
    assert ("NG-STEP-142" in errors(deck)) is wrong


@pytest.mark.parametrize(
    ("name", "nodes", "faces", "vtk"),
    [("P4-3D", 4, 4, 10), ("P10-3D", 10, 4, 24), ("P8-3D", 8, 6, 12), ("P20-3D", 20, 6, 25)],
)
def test_flow_elements_in_three_dimensions(name, nodes, faces, vtk):
    e = cat.element_type(name)
    assert (e.nnodes, e.ndim, e.dofs, e.raw["nfaces"], e.vtk_type, e.usable) == (nodes, 3, ("PW",), faces, vtk, True)
    assert e.raw["doc"][0]["row"]


def test_library_labels():
    types = cat.load().data["sections"]["model"]["element_types"]
    labels = [e["library_label"] for e in types if e.get("library_label")]
    assert sorted(labels) == list(range(1, 217))


def test_catalogue_entries():
    assert "extraction" in cat.describe("*Well").lower()
    assert "water level" in cat.load().doc_page("docs/reference/boundary-conditions/well.md")
    assert "nodes" in cat.describe("*Hydraulic evaluation").lower()


RESULT = """** well W1, step PUMP
** status R: prescribed discharge, L: level at the limit, O: pump off
** step, increment, total time, step time, status, water level, discharge (positive: extraction), volume pumped in the step, flow from the soil to the well at the nodes 1422 275
2 1  3.0E+010  1.0E+002 R  2.9E+001  8.0E-003  8.0E-001  4.5E-003  3.5E-003
2 2  3.1E+010  3.0E+002 L  2.8E+001  6.0E-003  2.0E+000  4.0E-003  2.0E-003
** well W1, step REST
** status R: prescribed discharge, L: level at the limit, O: pump off
** step, increment, total time, step time, status, water level, discharge (positive: extraction), volume pumped in the step, flow from the soil to the well at the nodes 275
3 1  3.2E+010  1.0E+002 O  2.8E+001  0.0E+000  0.0E+000  0.0E+000
"""  # noqa: E501


def test_results_of_a_well(tmp_path):
    (tmp_path / "sim-well-W1.res").write_text(RESULT)
    (tmp_path / "sim.sta").write_text("")
    results = ng.open_results(tmp_path, "sim")
    assert results.well_names() == ["W1"]
    pump, rest = results.well("w1")
    assert (pump.step, pump.step_name, pump.nodes, pump.status) == (2, "PUMP", [1422, 275], ["R", "L"])
    assert pump.level.tolist() == [29.0, 28.0]
    assert np.allclose(pump.node_flow.sum(axis=1), pump.discharge)
    assert (rest.step, rest.nodes, rest.node_flow.shape) == (3, [275], (1, 1))
    with pytest.raises(FileNotFoundError, match="W1"):
        results.well("W2")
    (tmp_path / "bad.res").write_text(RESULT.replace("  3.5E-003", ""))
    with pytest.raises(ValueError, match=r"bad\.res:4"):
        read_well_file(tmp_path / "bad.res")


@pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="set NUMGEO_SRC")
@pytest.mark.source
@pytest.mark.parametrize(
    ("rule", "file", "text"),
    [
        ("NG-LOAD-123", "src/input/read_well_.f90", "the unit weight of water has to be positive"),
        ("NG-LOAD-124", "src/fem/fem_global_wells_.f90", "wells are not available with PFEM remeshing"),
        ("NG-LOAD-125", "src/fem/fem_global_wells_.f90", "contains no node with a pore water pressure"),
        ("NG-LOAD-126", "src/fem/fem_global_wells_.f90", "needs the option spacing"),
        ("NG-LOAD-127", "src/fem/fem_global_wells_.f90", "lies on the axis of the screen"),
        ("NG-LOAD-127", "src/fem/fem_global_wells_.f90", "two successive nodes of the screen are no edge"),
        ("NG-LOAD-128", "src/fem/fem_global_wells_.f90", "at the screen is zero"),
        ("NG-LOAD-128", "src/fem/fem_global_wells_.f90", "has no neighbouring"),
        ("NG-LOAD-129", "src/fem/fem_global_wells_.f90", "for a linear interpolation of the pore water"),
        ("NG-LOAD-129", "src/fem/fem_global_wells_.f90", "is not larger than the radius of the well"),
        ("NG-LOAD-129", "src/fem/fem_global_wells_.f90", "isotropic in the plane normal to the well"),
        ("NG-MAT-142", "src/input/read_material_.f90", 'The option "specific weight=" with the'),
        ("NG-STEP-143", "src/input/read_step_.f90", "specified in *Solver, BiCGStab, xxx is not supported"),
        ("NG-STEP-143", "src/input/read_step_.f90", "The FGMRES solver command got a wrong input"),
        ("NG-STEP-143", "src/input/read_step_.f90", "The AMGCL solver command got a wrong value"),
        ("NG-STEP-143", "src/input/read_step_.f90", "specified in *Solver, Schwarz, xxx is not supported"),
        ("NG-STEP-143", "src/input/read_step_.f90", "The Schwarz solver command got a wrong value"),
        ("NG-STEP-143", "src/input/read_step_.f90", "The device option is supported only by MUMPS"),
        ("NG-MAT-141", "src/database/database.f90", "requires a retention law which depends"),
        ("NG-STEP-142", "src/fem/fem_global_assemble_elements_.f90", "axisymmetric elements ("),
    ],
)
def test_sources(rule, file, text):
    """The cited lines hold the messages of numgeo."""
    source = (Path(os.environ["NUMGEO_SRC"]) / file).read_text(encoding="latin-1").splitlines()
    lines = [n for n, line in enumerate(source, 1) if text in line and not line.lstrip().startswith("!")]
    assert len(lines) == 1 and rule in rules_for_source(file, lines[0])
