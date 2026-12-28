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
# 27.12.2026, J. Machacek - Initial version
# 28.12.2026, J. Machacek - CAM-S: bulk_water of a material without phases=
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""CAM-S, ``*Contact penalty`` and the host elements of ``*Embedded region`` of numgeo-src 91ee2e9:
catalogue, parameters (NG-MAT-143), initial void ratio (NG-MAT-144), forms of ``*Contact penalty`` (NG-LOAD-130),
host elements without displacements (NG-CONT-146), options of ``*Boundary`` (NG-KW-010) and the messages of numgeo."""

from __future__ import annotations

import os
import re
from pathlib import Path

import numpy as np
import pytest

import pynumgeo as ng
from pynumgeo import catalogue as cat
from pynumgeo.solver.messages import classify, rules_for_source
from pynumgeo.validation import rules
from pynumgeo.validation.rules import behaviour

CAM_S_SOURCE = "src/materials/models/material_cam_s_.f90"
solver = pytest.mark.skipif(not os.environ.get("NUMGEO_EXE"), reason="set NUMGEO_EXE")
source = pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="set NUMGEO_SRC")

# Karlsruhe fine sand (Tafili et al.)
SAND = [0.02, 0.6455, 0.00193815186671, 33, 1.054, 0.27, 4.0e6, 1.1, 0.48, 8.4e6, 0.93, 0.2, 1.312, 0.2981, 100, 1, 1]
VOID_RATIO = "*Initial conditions, type=state variables\nSand, void_ratio, 0.95\n"
CAM_S = """*Node
1, 0, 0
2, 1, 0
3, 1, 1
4, 0, 1
*Element, type=u4-solid-ax
1, 1, 2, 3, 4
*Elset, elset=Sand
1
*Nset, nset=Left
1, 4
*Nset, nset=Bottom
1, 2
*Nset, nset=Top
3, 4
*Solid section, elset=Sand, material=Soil
*Material, name=Soil, phases={phases}
*Mechanical = CAM-S
{props}
{optional}*Density
1.8
{initial}*Initial conditions, type=stress, geostatic
Sand, 0, -200, 1, -200, 1, 1
*Amplitude, name=Increase, type=ramp
0, 0, 1, 1
*Step, name=Geostatic, inc=1
*Geostatic
*Body force, instant
Sand, grav, 0, 0, -1, 0
*Dload, instant
Sand, p3, -200
*Dload, instant
Sand, p2, -200
*Boundary
Left, u1, 0
Bottom, u2, 0
*End step
*Step, name=Loading, inc=100
*Static
0.001, 0.002, 1e-9, 0.001
*Body force, instant
Sand, grav, 0, 0, -1, 0
*Dload, instant
Sand, p2, -200
*Boundary
Left, u1, 0
Bottom, u2, 0
*Boundary, amplitude=Increase
Top, u2, -0.0001
*Output, print
*Element output, elset=Sand
S, E, void_ratio, p_b
*End step
*End input
"""


def cam_s(initial: str = VOID_RATIO, phases: int = 1, optional: str = "", **changed: float) -> ng.Deck:
    """One axisymmetric element; ``p4=0.5`` changes the fourth parameter."""
    props = list(SAND)
    for name, value in changed.items():
        props[int(name[1:]) - 1] = value
    data = "\n".join(", ".join(map(str, props[i : i + 7])) for i in (0, 7, 14))
    optional = f"*Optional mechanical parameter\n{optional}\n" if optional else ""
    return ng.parse_text(CAM_S.format(phases=phases, props=data, optional=optional, initial=initial)).deck


def errors(deck: ng.Deck, rule: str = "") -> list[str]:
    """Errors of the validation: messages of one rule or the ids of all of them."""
    found = [i for i in ng.validate(deck) if i.severity == "error"]
    return [i.message for i in found if i.id == rule] if rule else [i.id for i in found]


def test_cam_s_in_the_catalogue():
    model = cat.material_model("CAM-S")
    assert len(model.parameters) == 17 and model.nstatev == 37
    assert [p.name for p in model.parameters][:5] == ["alpha", "n", "c", "phic", "ec0"]
    assert [o["name"] for o in model.optional_parameters] == list(behaviour._CAM_S_OPTIONS)
    names = [s["name"] for s in model.raw["statev_names"]]
    assert names[0] == "VOID_RATIO" and names[-1] == "NSUB" and len(set(names)) == 37
    page = cat.load().doc_page("docs/reference/material/mechanical/cam_s.md")
    assert page is not None and "CAM-S" in page
    models = cat.load().data["sections"]["materials"]["mechanical_models"]
    # every model is a value of *Mechanical
    keywords = [k for k in cat.load().data["keywords"] if (k["keyword"], k["context"]) == ("*MECHANICAL", "material")]
    assert {m["name"] for m in models} <= set(keywords[0]["options"][0]["values"])


def test_cam_s_is_valid():
    assert errors(cam_s()) == []
    deck = cam_s(optional="jacobi, 1\nbulk_water, 2.0e6")
    assert errors(deck) == [] and ng.parse_text(ng.write_text(deck)).deck == deck


OUTSIDE = [
    *(("p1", -0.1), ("p1", 1), ("p2", 0), ("p2", 1), ("p3", 0), ("p4", 1.5), ("p4", 61), ("p4", 0.57), ("p5", 0)),
    *(("p6", 0), ("p6", 1), ("p7", 0), ("p8", 1.0), ("p9", 0), ("p9", 1), ("p10", 0), ("p11", -0.1), ("p12", -0.1)),
    *(("p13", -1), ("p14", 0), ("p14", 1.1), ("p15", -1), ("p16", 0), ("p17", 0)),
]
LIMITS = [("p1", 0), ("p4", 60), ("p8", 1.054), ("p11", 0), ("p12", 0), ("p13", 0), ("p14", 1), ("p15", 0)]


@pytest.mark.parametrize(("name", "value"), OUTSIDE)
def test_cam_s_parameter_outside(name, value):
    found = errors(cam_s(**{name: value}), "NG-MAT-143")
    assert len(found) == 1 and f"CAM-S {name} = {value:g}: " in found[0]


@pytest.mark.parametrize(("name", "value"), LIMITS)
def test_cam_s_parameter_at_the_limit(name, value):
    assert errors(cam_s(**{name: value})) == []


OPTIONS = {
    "tol_stress": ((0, 1), (0.5,)),
    "min_pressure": ((-1,), (0, 0.1)),
    "minimum_dh": ((0, 1.1), (1,)),
    "jacobi": ((0, 1.5, 3), (1, 2)),
    "frozen_fabric": ((0.5, 2), (0, 1)),
    "bulk_water": ((-1,), (0, 2.0e6)),
}


@pytest.mark.parametrize("name", OPTIONS)
def test_cam_s_optional_parameters(name):
    outside, admissible = OPTIONS[name]
    for value in outside:
        found = errors(cam_s(optional=f"{name}, {value}"), "NG-MAT-143")
        assert len(found) == 1 and f"CAM-S {name} = {value:g} must" in found[0]
    for value in admissible:
        assert errors(cam_s(optional=f"{name}, {value}")) == []


def test_cam_s_bulk_modulus_of_the_water_in_coupled_elements():
    found = errors(cam_s(phases=2, optional="bulk_water, 2e6"), "NG-MAT-143")
    assert len(found) == 1 and "requires phases=1 (phases=2)" in found[0]
    assert errors(cam_s(phases=2, optional="bulk_water, 0"), "NG-MAT-143") == []


def test_cam_s_bulk_modulus_of_the_water_without_phases():
    """numgeo reads a material without phases= as phases=1."""
    text = ng.write_text(cam_s(optional="bulk_water, 2e6"))
    assert text.count(", phases=1") == 1
    deck = ng.parse_text(text.replace(", phases=1", "")).deck
    assert deck.materials[0].phases is None and errors(deck) == []


NO_VOID_RATIO = {
    "none": "",
    "type=void ratio": "*Initial conditions, type=void ratio, default\nSand, 0.95\n",
    "zero": VOID_RATIO.replace("0.95", "0.0"),
    "other variable": VOID_RATIO.replace("void_ratio, 0.95", "p_b, 200"),
}


@pytest.mark.parametrize("initial", NO_VOID_RATIO)
def test_cam_s_needs_the_void_ratio_as_state_variable(initial):
    found = errors(cam_s(initial=NO_VOID_RATIO[initial]), "NG-MAT-144")
    assert len(found) == 1 and "'Sand, void_ratio, <e0>' and e0 > 0 (missing for 1 of 1 elements" in found[0]


def test_cam_s_void_ratio_from_a_subroutine():
    """State variables of a subroutine are not known to pynumgeo."""
    assert errors(cam_s(initial="*Initial conditions, type=state variables, user\n"), "NG-MAT-144") == []


CONTACT = """*Node
1, 0, 0
2, 1, 0
3, 1, 1
4, 0, 1
5, 0, 1
6, 1, 1
7, 1, 2
8, 0, 2
*Element, type=u4-solid
1, 1, 2, 3, 4
2, 5, 6, 7, 8
*Elset, elset=E1
1
*Elset, elset=E2
2
*Nset, nset=Bottom
1, 2
*Nset, nset=All
1, 2, 3, 4, 5, 6, 7, 8
*Nset, nset=Top
7, 8
*Material, name=M, phases=1
*Mechanical = Linear_Elasticity
1.0e4, 0.0
*Density
1.0
*Solid section, elset=E1, material=M
*Solid section, elset=E2, material=M
*Surface, type=element, name=Lower
E1, S3
*Surface, type=element, name=Upper
E2, S1
*Interaction, name=I
*Normal
1e5
{friction}*Contact pair, interaction=I, discretisation=IPS
Upper, Lower
*Amplitude, name=Shear-factor, type=ramp
0, 1, 1, 0.5
*Amplitude, name=Increase, type=ramp
0, 0, 1, 1
*Step, name=Press, inc=100
*Static
0.25, 1, 0.01, 0.25
*Boundary
Bottom, u2, 0
All, u1, 0
*Boundary, {top}
Top, u2, -0.01
{penalty}*Output, print
*Node output, nset=Top
U
*End step
*End input
"""
MC, COULOMB = "*Friction, model=mc\n1e4, 0, 20\n", "*Friction, model=coulomb\n1e4, 0.3\n"
#: options, data lines, friction -> text of the finding (empty: accepted by numgeo)
PENALTY = {
    "instant": ("instant", ["Upper, 5e4"], "", ""),
    "ramp": ("ramp", ["Upper, 5e4"], "", ""),
    "amplitude": ("amplitude=Shear-factor", ["Upper, 5e4"], "", ""),
    "stiffness": ("stiffness", [], "", ""),
    "stiffness and instant": ("stiffness, instant", [], "", ""),
    "shear, Mohr-Coulomb": ("shear, instant", ["Upper, 1e4"], MC, ""),
    "shear, Coulomb": ("shear, instant", ["Upper, 1e4"], COULOMB, ""),
    "shear, master surface": ("shear, instant", ["Lower, 1e4"], "", ""),
    "stiffness with data": ("stiffness", ["Upper, 5e4"], "", "takes no data line"),
    "no option": ("", ["Upper, 5e4"], "", "needs one of the options"),
    "shear alone": ("shear", ["Upper, 1e4"], MC, "needs one of the options"),
    "two data lines": ("instant", ["Upper, 5e4", "Lower, 5e4"], "", "exactly one data line"),
    "no factor": ("instant", ["Upper"], "", "needs the slave surface and the penalty factor"),
    "shear without friction": ("shear, instant", ["Upper, 1e4"], "", "needs a Coulomb or Mohr-Coulomb"),
}


def contact(options: str, data: list[str], friction: str = "", top: str = "amplitude=Increase") -> ng.Deck:
    penalty = "\n".join([", ".join(["*Contact penalty", *([options] if options else [])]), *data, ""])
    return ng.parse_text(CONTACT.format(penalty=penalty, friction=friction, top=top)).deck


@pytest.mark.parametrize("case", PENALTY)
def test_contact_penalty(case):
    *form, text = PENALTY[case]
    found = errors(contact(*form), "NG-LOAD-130")
    assert len(found) == bool(text) and all(text in m and "step Press: *Contact penalty" in m for m in found)
    assert errors(contact(*form)) == ["NG-LOAD-130"] * bool(text)


def test_contact_penalty_names():
    """Undefined surfaces and amplitudes; the corrected errors of numgeo are no longer reported."""
    assert errors(contact("instant", ["Middle, 5e4"])) == ["NG-REF-002"]
    assert errors(contact("amplitude=Unknown", ["Upper, 5e4"])) == ["NG-REF-002"]
    assert not {"NG-LOAD-101", "NG-LOAD-102"} & {r.id for r in rules()}


#: option of *Boundary in a step -> rule which reports it (empty: accepted by numgeo)
BOUNDARY = {
    "instant": "",
    "ampl=Increase": "",
    "type=displacement": "",
    "velocity, amplitude=Increase": "",
    "type=increment": "",
    "displacement increment": "",
    "op=new": "",
    "ramp": "NG-KW-010",
    "displacement": "NG-KW-010",
    "fixed": "NG-KW-010",
    "op=other": "NG-KW-013",
    "type=ramp": "NG-BC-103",
}


@pytest.mark.parametrize("option", BOUNDARY)
def test_options_of_boundary(option):
    assert errors(contact("instant", ["Upper, 5e4"], top=option)) == [BOUNDARY[option]] * bool(BOUNDARY[option])


SQUARE = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
CUBE = [(*x, z) for z in (0.0, 1.0) for x in SQUARE]
TETRA = [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)]
#: host element without displacements -> corners, solid element
FLOW = {"p4": (SQUARE, "u4-solid"), "p8-3d": (CUBE, "u8-solid-3d"), "p4-3d": (TETRA, "u8-solid-3d")}


def embedded(kind: str, host: str, inside: str = "flow") -> ng.Deck:
    """A flow element (set Flow), a solid element (set Solid) beside it and a small guest element in one of them."""
    corners, solid = FLOW[kind]
    box = SQUARE if len(corners[0]) == 2 else CUBE
    deck = ng.Deck()
    mesh = deck.mesh

    def block(name: str, element: str, points: list, material: str) -> None:
        nodes = mesh.add_nodes(points)
        mesh.add_nset(f"N{name}", nodes)
        mesh.add_elset(name, mesh.add_elements(element, [nodes]))
        deck.assign(name, material)

    block("Flow", kind, corners, "Soil")
    block("Solid", solid, [(x[0] + 5.0, *x[1:]) for x in box], "Steel")
    shift = 5.0 if inside == "solid" else 0.0
    block("Guest", solid, [tuple(0.1 + 0.1 * c + shift * (i == 0) for i, c in enumerate(x)) for x in box], "Steel")
    mesh.add_elset("Mixed", [*mesh.elset("Flow").members.tolist(), *mesh.elset("Solid").members.tolist()])
    steel = ng.Material(name="Steel", phases=1)
    steel.add("*Mechanical", value="Linear_Elasticity", data=[[1.0e6, 0.3]])
    steel.add("*Density", data=[[2.0]])
    soil = ng.Material(name="Soil", phases=2)
    soil.add("*Mechanical", value="Linear_Elasticity", data=[[1.0e4, 0.3]])
    soil.add("*Density", data=[[2.0, 1.0]])
    soil.add("*Bulk modulus", data=[[1.0e4]])
    soil.add("*Dynamic viscosity", data=[[1.0e-6]])
    soil.add("*Permeability", value="isotropic", data=[[1.0e-12]])
    deck.materials += [steel, soil]
    deck.keywords.append(ng.Keyword.make("*Embedded region", options=["absorbed"], data=[["Guest", "NGuest", host]]))
    step = ng.Step(name="Flow", procedure=ng.Keyword.make("*Transient", data=[[1.0e-3, 1.0e-3, 1.0e-6, 1.0e-3]]))
    step.add("*Boundary", data=[["NSolid", f"U{i + 1}", 0.0] for i in range(len(box[0]))])
    deck.steps.append(step)
    return deck


@pytest.mark.parametrize("kind", FLOW)
def test_host_elements_without_displacements(kind):
    only = errors(embedded(kind, "Flow"), "NG-CONT-146")
    assert len(only) == 1 and f"the elements of the host set Flow ({kind}) have no displacements" in only[0]
    mixed = errors(embedded(kind, "Mixed"), "NG-CONT-146")
    assert len(mixed) == 1 and "lies in element 1 of the host set Mixed" in mixed[0]
    # guests in the solid element of the same set
    assert errors(embedded(kind, "Mixed", inside="solid"), "NG-CONT-146") == []
    assert errors(embedded(kind, "Solid", inside="solid"), "NG-CONT-146") == []


@pytest.mark.parametrize("signs", [behaviour._QUAD, behaviour._HEXA], ids=["quadrilateral", "hexahedron"])
def test_point_in_a_distorted_element(signs):
    random = np.random.default_rng(1)
    dim = signs.shape[1]
    for _ in range(300):
        corners = 0.5 * signs + random.uniform(-0.12, 0.12, signs.shape)
        xi = random.uniform(-1.3, 1.3, dim)
        if abs(np.abs(xi).max() - 1.0) > 1.0e-3:
            point = (1.0 + signs * xi).prod(axis=1) / 2**dim @ corners
            assert behaviour._in_interior(corners, point) == bool(np.abs(xi).max() < 1.0)
    # points on a face and in the neighbouring element are not in the interior
    assert not behaviour._in_interior(signs, np.array([1.0, *[0.0] * (dim - 1)]))


MESSAGES = {
    "CAM-S in material SOIL: alpha (p1) must satisfy 0 <= alpha < 1.": "NG-MAT-143",
    "CAM-S in material SOIL: BULK_WATER requires phases = 1. In coupled elements the pore water pressure is a nodal "
    "variable.": "NG-MAT-143",
    "CAM-S: the initial void ratio is required (state variable VOID_RATIO, *Initial conditions, type = state "
    "variables), element 1, integration point 1.": "NG-MAT-144",
    '"*Embedded region": guest elements lie in element 1 of type P4 of the host element set. This element type has no '
    "displacements and cannot be a host element. Use coupled or solid elements around the guest "
    "elements.": "NG-CONT-146",
    "Unknown command following the *CONTACT PENALTY statement in step PRESS Use the INSTANT/RAMP command or link an "
    "amplitude using the AMPLITUDE= statement": "NG-LOAD-130",
    "The MUMPS solver is deactivated in this version of numgeo. Contact the developers for a version with MUMPS.": "",
}


@pytest.mark.parametrize("text", MESSAGES)
def test_messages(text):
    match = classify(text, "error")
    assert match is not None and match.terminates
    if MESSAGES[text]:
        assert MESSAGES[text] in rules_for_source(match.file, match.line)


@source
def test_sources():
    """Parameters and state variables in the order of numgeo; every check of numgeo is a known message."""
    root = Path(os.environ["NUMGEO_SRC"])
    text = (root / CAM_S_SOURCE).read_text(encoding="latin-1")
    body = text.split("subroutine collect_properties(")[1].split("end subroutine collect_properties")[0]
    names = [n for n, _ in sorted(re.findall(r"mat%(\w+)\s*=\s*props\((\d+)\)", body), key=lambda x: int(x[1]))]
    phic = re.search(r"mat%(\w+)\s*=[^\n]*props\(4\)", body)[1]
    model = cat.material_model("CAM-S")
    assert [p.name for p in model.parameters if p.name != phic] == [n for n in names if n != phic]
    library = (root / "src/materials/material_library.f90").read_text(encoding="latin-1")
    entry = library.split("%name = 'CAM-S'")[1].split("%matvar_names")[0]
    names = "".join(re.findall(r"'([A-Z0-9_,\-]+)'", entry)).removesuffix(",").split(",")
    assert [n for n in names if n] == [s["name"] for s in model.raw["statev_names"]]
    known = {m["line"] for m in cat.load().messages() if m["file"] == CAM_S_SOURCE}
    lines = [n for n, line in enumerate(text.splitlines(), 1) if "call fail(" in line]
    assert len(lines) == 26 and set(lines) <= known
    assert all(rules_for_source(CAM_S_SOURCE, n) == ("NG-MAT-143",) for n in lines)


SOLVER_CAM_S = {
    "valid": {},
    "jacobi": {"optional": "jacobi, 1"},
    "bulk water": {"optional": "bulk_water, 2e6"},
    "alpha": {"p1": 1},
    "angle in radians": {"p4": 0.57},
    "e_i0 < e_c0": {"p8": 1.0},
    "tolerance": {"optional": "tol_stress, 1"},
    **{f"void ratio, {k}": {"initial": v} for k, v in NO_VOID_RATIO.items()},
}


def same_verdict(deck: ng.Deck, folder: Path, rule: str) -> None:
    """numgeo stops with an error exactly if the rule reports one."""
    found = errors(deck)
    assert found in ([], [rule])
    run = ng.run(deck, folder, job="model", timeout=60)
    assert run.status == ("FAILED" if found else "SUCCESS"), run.reason


@solver
@pytest.mark.solver
@pytest.mark.parametrize("case", SOLVER_CAM_S)
def test_cam_s_in_numgeo(tmp_path, case):
    same_verdict(cam_s(**SOLVER_CAM_S[case]), tmp_path, "NG-MAT-144" if "void ratio" in case else "NG-MAT-143")


@solver
@pytest.mark.solver
@pytest.mark.parametrize("case", PENALTY)
def test_contact_penalty_in_numgeo(tmp_path, case):
    same_verdict(contact(*PENALTY[case][:3]), tmp_path, "NG-LOAD-130")


@solver
@pytest.mark.solver
@pytest.mark.parametrize("option", BOUNDARY)
def test_options_of_boundary_in_numgeo(tmp_path, option):
    same_verdict(contact("instant", ["Upper, 5e4"], top=option), tmp_path, BOUNDARY[option])


@solver
@pytest.mark.solver
@pytest.mark.parametrize("kind", FLOW)
@pytest.mark.parametrize(("host", "inside"), [("Flow", "flow"), ("Mixed", "flow"), ("Mixed", "solid")])
def test_embedded_region_in_numgeo(tmp_path, kind, host, inside):
    same_verdict(embedded(kind, host, inside), tmp_path, "NG-CONT-146")
