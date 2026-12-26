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
# 26.12.2026, J. Machacek - Initial version
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""``*Hydraulic evaluation = profile | nodes | integration-points`` of the numgeo-src working tree of 25.12.2026:
values, elements, retention laws and steps (NG-MAT-141) and the messages of numgeo."""

from __future__ import annotations

import os
import re
from pathlib import Path

import pytest

import pynumgeo as ng
from pynumgeo import catalogue as cat
from pynumgeo.solver.messages import classify, rules_for_source

QUAD = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
NODES = {
    3: [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)],
    6: [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0), (0.5, 0.0), (0.5, 0.5), (0.0, 0.5)],
    4: QUAD,
    8: [*QUAD, (0.5, 0.0), (1.0, 0.5), (0.5, 1.0), (0.0, 0.5)],
}
SPACE = {
    "p4-3d": [(0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0)],
    "p8-3d": [(*c, z) for z in (0.0, 1.0) for c in QUAD],
    "u8p8-3d-stab": [(*c, z) for z in (0.0, 1.0) for c in QUAD],
}
LAWS = {
    "van Genuchten": [[0.2, 2.0]],
    "Brooks-Corey": [[2.0, 1.5]],
    "Fredlund-Xing": [[3000.0, 5.0, 2.0, 1.0]],
    "Exponential": [[0.2]],
    "Gallipoli": [[0.2, 1.0, 2.0, 0.5]],
}
PROFILE = ("p4", "p8-3d", "u4p4", "u4p4-red", "u4p4-ax", "u4p4-ax-red", "u4p4-stab", "u4p4-stab-red", "u4p4-stab-ax",
           "u4p4-stab-ax-red", "u8p8-3d-stab", "u8p8-3d-stab-red")  # fmt: skip
NODAL = ("p3", "p4-3d", "u3p3", "u3p3-stab", "u3p3-stab-ax", "u6p3", "u6p3-ax", "u8p4", "u8p4-red", "u8p4-ax",
         "u8p4-ax-red")  # fmt: skip


def model(*blocks: tuple[str, str], steps: tuple[str, ...] = ("*Transient",), **materials: tuple[str, str]) -> ng.Deck:
    """One element per block (element type, material), sets B1, B2, ...; materials: value of *Hydraulic evaluation
    (empty: not given) and retention law."""
    deck = ng.Deck()
    for i, (kind, material) in enumerate(blocks):
        number = int(re.search(r"\d+", kind)[0])
        corners = SPACE.get(kind.removesuffix("-red")) or NODES[number]
        labels = deck.mesh.add_nodes([(x[0] + 3.0 * i + 1.0, *x[1:]) for x in corners])
        deck.mesh.add_elset(f"B{i + 1}", deck.mesh.add_elements(kind, [labels]))
        deck.assign(f"B{i + 1}", material)
    deck.mesh.add_nset("NALL", range(1, len(deck.mesh.node_labels) + 1))
    for name, (value, law) in materials.items():
        m = ng.Material(name=name, phases=3)
        m.add("*Mechanical", value="Linear_Elasticity", data=[[1.0e4, 0.3]])
        m.add("*Density", data=[[2.0, 1.0, 0.0]])
        m.add("*Bulk modulus", data=[[1.0e4, 100.0]])
        m.add("*Dynamic viscosity", data=[[1.0e-6, 1.0e-8]])
        m.add("*Permeability", value="isotropic", data=[[1.0e-12]])
        m.add("*Hydraulic", value=law, options=[] if law == "Fredlund-Xing" else [("Swr", 0.1)], data=LAWS[law])
        m.add("*Relative permeability", value="van Genuchten", data=[[0.0, 0.0, 2.0]])
        if value:
            m.add("*Hydraulic evaluation", value=value)
        m.add("*Bishop effective stress", value="Saturation")
        deck.materials.append(m)
    pressure = [["NALL", 0.0, -5.0, 1.0, -5.0]]
    deck.keywords.append(
        ng.Keyword.make("*Initial conditions", options=[("type", "pore water pressure"), "default"], data=pressure)
    )
    for i, procedure in enumerate(steps, 1):
        data = [[1.0e-4, 1.0e-3, 1.0e-6, 1.0e-3]]
        deck.steps.append(ng.Step(name=f"S{i}", procedure=ng.Keyword.make(procedure, data=data)))
    return deck


def change(deck: ng.Deck, step: int, elset: str, material: str) -> None:
    deck.steps[step - 1].add("*Model change", options=["material"], data=[[elset, material]])


def found(deck: ng.Deck) -> list[str]:
    return [i.message for i in ng.validate(deck) if i.id == "NG-MAT-141"]


VG = "van Genuchten"


@pytest.mark.parametrize("value", ["profile", "nodes", "integration-points", "Profile"])
def test_value(value):
    deck = model(("p4", "Soil"), Soil=(value, VG))
    assert not [i for i in ng.validate(deck) if i.keyword and "evaluation" in i.keyword.lower()]
    text = ng.write_text(deck)
    assert f"*Hydraulic evaluation={value.lower()}\n" in text
    again = ng.parse_text(text)
    assert again.issues == [] and again.deck == deck
    assert again.deck.material("Soil").property("*Hydraulic evaluation").value.lower() == value.lower()


def test_unknown_value():
    issues = [i for i in ng.validate(model(("p4", "Soil"), Soil=("element", VG))) if i.severity == "error"]
    assert [i.id for i in issues] == ["NG-KW-013"]
    assert all(v in issues[0].message for v in ("profile", "nodes", "integration-points"))


@pytest.mark.parametrize("kind", [*PROFILE, *NODAL, "p8", "u4p4-sat"])
def test_element_types(kind):
    """Elements with the saturation profile, elements which are evaluated at the nodes only and others."""
    profile, nodes = (found(model((kind, "Soil"), Soil=(v, VG))) for v in ("profile", "nodes"))
    assert found(model((kind, "Soil"), Soil=("integration-points", VG))) == found(model((kind, "S"), S=("", VG))) == []
    assert bool(profile) is (kind not in PROFILE)
    assert bool(nodes) is (kind not in PROFILE + NODAL)
    if kind in NODAL:
        assert "needs 4-node quadrilaterals or 8-node hexahedra; the elements" in profile[0]
        assert f"are {kind} (use nodes)" in profile[0]
    elif kind not in PROFILE:
        assert f"= profile is not available for the element types {kind};" in profile[0]
        assert f"= nodes is not available for the element types {kind};" in nodes[0]


def test_mixed_elements():
    """One quadrilateral is sufficient; the triangles are evaluated at the nodes. Every element has to be suitable."""
    assert not found(model(("p4", "Soil"), ("p3", "Soil"), Soil=("profile", VG)))
    assert "element types p8;" in found(model(("p4", "Soil"), ("p8", "Soil"), Soil=("profile", VG)))[0]


@pytest.mark.parametrize("value", ["profile", "nodes"])
@pytest.mark.parametrize("law", LAWS)
def test_retention_laws(value, law):
    messages = found(model(("p4", "Soil"), Soil=(value, law)))
    assert len(messages) == (law == "Gallipoli")
    assert not messages or f"= {value} needs a retention law which depends on the suction alone" in messages[0]


def test_steps():
    """*Transient-critical is an error as long as the material is used; without a quadrilateral, numgeo stops for
    profile unless a step excludes the evaluation at the nodes as default."""
    critical, explicit = "*Transient-critical", "*Explicit dynamic"
    for kind in ("p4", "p3"):
        for steps in ((critical,), ("*Transient", critical)):
            messages = found(model((kind, "Soil"), steps=steps, Soil=("profile", VG)))
            assert len(messages) == 1 and f"*Transient-critical (step S{len(steps)})" in messages[0]
        assert not found(model((kind, "Soil"), steps=("*Transient", critical), Soil=("", VG)))
        assert not found(model((kind, "Soil"), steps=("*Transient", explicit), Soil=("profile", VG)))


def test_material_of_a_later_step():
    """*Model change, material: elements, laws and steps of the new material are checked as well."""

    def changed(kind: str, old: tuple[str, str], new: tuple[str, str], *steps: str) -> ng.Deck:
        deck = model((kind, "A"), (kind, "A"), steps=("*Transient", *steps), A=old, B=new)
        change(deck, 2, "B2", "B")
        return deck

    point = ("integration-points", VG)
    assert not found(changed("p4", point, ("profile", VG), "*Transient"))
    assert "elements of the material are p3" in found(changed("p3", point, ("profile", VG), "*Transient"))[0]
    assert "element types p8;" in found(changed("p8", point, ("nodes", VG), "*Transient"))[0]
    assert "material B: " in found(changed("p4", point, ("profile", "Gallipoli"), "*Transient"))[0]
    assert "(step S2)" in found(changed("p4", point, ("profile", VG), "*Transient-critical"))[0]
    assert "(step S3)" in found(changed("p4", point, ("profile", VG), "*Transient", "*Transient-critical"))[0]
    deck = changed("p4", point, ("profile", VG), "*Transient", "*Transient-critical")
    change(deck, 3, "B2", "A")
    assert not found(deck)


def test_previous_material():
    """The water content of the first increment follows from the retention law of the previous material."""

    def changed(step: int) -> ng.Deck:
        old = ("integration-points", "Gallipoli")
        deck = model(("p4", "A"), ("p4", "A"), steps=("*Transient", "*Transient"), A=old, B=("profile", VG))
        change(deck, step, "B2", "B")
        return deck

    assert not found(changed(1))
    assert "from the material A to B with *Hydraulic evaluation = profile" in found(changed(2))[0]
    # elements without water content: removed in an earlier step
    for step, valid in ((1, True), (2, False)):
        deck = changed(2)
        deck.steps[step - 1].add("*Model change", options=["remove"], data=[["B2"]])
        assert (not found(deck)) is valid


def test_unknown_elements():
    """No finding on the elements of a material if a set is not known from the deck."""
    deck = model(("p3", "Soil"), Soil=("profile", VG))
    assert found(deck)
    deck.assign("LATER", "Soil")
    assert not found(deck)


def test_catalogue():
    at_nodes = cat.load().data["sections"]["materials"]["evaluation_at_nodes"]
    assert {t.lower() for t in at_nodes["profile"]["element_types"]} == set(PROFILE)
    assert {t.lower() for t in at_nodes["element_types"]} == {*PROFILE, *NODAL}
    text = cat.describe("*Hydraulic evaluation").lower()
    assert all(v in text for v in ("profile", "nodes", "integration-points"))
    page = cat.load().doc_page("docs/reference/material/hydraulic/index.md")
    assert "[*Hydraulic evaluation = profile | nodes | integration-points]" in page


END = "\n   -> The calculation has been terminated.\n      See the Keyword Manual for more information."
MESSAGES = [
    ("src/database/database.f90", "check_hydraulic_evaluation", "error",
     "*Hydraulic evaluation = profile of the material SAND is not available in the step S2 with *Transient-critical. "
     "Use *Transient: the evaluation at the nodes has no lower limit of the time increment." + END),
    ("src/database/database.f90", "check_hydraulic_evaluation", "error",
     "*Hydraulic evaluation = nodes of the material SAND is not available for the element type P8. It requires an "
     "element for partially saturated soils with linear interpolation of the pore water pressure." + END),
    ("src/database/database.f90", "check_hydraulic_evaluation", "error",
     "*Hydraulic evaluation = profile of the material SAND requires a retention law which depends on the suction alone "
     "(Van Genuchten, Brooks-Corey, Fredlund-Xing or Exponential)."),
    ("src/database/database.f90", "set_hydraulic_defaults", "error",
     "*Hydraulic evaluation = profile of the material SAND requires 4-node quadrilaterals or 8-node hexahedra, element "
     "type P3"),
    ("src/fem/fem_global_model_change_material_.f90", "model_change_material", "error",
     "*Model change, material: the change from the material A to the material B with *Hydraulic evaluation = profile "
     "or nodes requires that the retention law of both materials depends on the suction alone (Van Genuchten, "
     "Brooks-Corey, Fredlund-Xing or Exponential)."),
    ("src/input/read_material_.f90", "read_material", "error",
     'Unknown value "ELEMENT" of "*Hydraulic evaluation" in material SAND. Valid values: profile, nodes, '
     "integration-points."),
    ("src/fem/fem_global_water_table_check_.f90", "report_material", "warning",
     "Step DAY60, material SAND: the water table moves by about 2.13E-01, less than the height 5.25E-01 of the "
     "elements (element 432). Such a movement is not resolved by the mesh. It can be wrong by one half of the element "
     "height, and the settlement caused by it accordingly. If the position of the water table is important, use lower "
     "elements in the zone in which it moves, or quadrilaterals (hexahedra) with vertical edges, linear interpolation "
     'of the pore water pressure and "*Hydraulic evaluation = profile". The material is reported once.'),
]  # fmt: skip


@pytest.mark.parametrize(("file", "routine", "severity", "text"), MESSAGES)
def test_messages(file, routine, severity, text):
    match = classify(text, severity)
    assert match is not None and (match.file, match.routine) == (file, routine)


@pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="set NUMGEO_SRC")
@pytest.mark.source
def test_sources():
    """The element types of numgeo and the lines cited by the rule."""
    root = Path(os.environ["NUMGEO_SRC"])
    at_nodes = cat.load().data["sections"]["materials"]["evaluation_at_nodes"]
    for file, routine, expected in (
        ("src/materials/saturation_profile_.f90", "nodal_evaluation_element", at_nodes["element_types"]),
        ("src/materials/soil_water_retention_curve_.f90", "nodal_evaluation_law", at_nodes["retention_laws"]),
    ):
        source = (root / file).read_text(encoding="latin-1")
        body = source.split(f"pure function {routine}(")[1].split(f"end function {routine}")[0]
        cases = body.split("select case")[1].split("available")[0]
        assert re.findall(r"'([^']+)'", cases) == expected
    # the profile: elements of the list with one node per corner, 4-node quadrilaterals and 8-node hexahedra
    corners = {"P4", "P8-3D"}
    assert at_nodes["profile"]["element_types"] == [
        e for e in at_nodes["element_types"] if e in corners or e.startswith(("U4P4", "U8P8-3D"))
    ]
    for file, text in (
        ("src/database/database.f90", "requires a retention law which depends"),
        ("src/database/database.f90", "'requires 4-node quadrilaterals or 8-node hexahedra, element type"),
        ("src/fem/fem_global_model_change_material_.f90", "'requires that the retention law of both materials depends"),
        ("src/materials/saturation_profile_.f90", "eltype%nnodes == 2**eltype%ndim"),
    ):
        lines = (root / file).read_text(encoding="latin-1").splitlines()
        cited = [n for n, line in enumerate(lines, 1) if text in line and not line.lstrip().startswith("!")]
        assert len(cited) == 1 and "NG-MAT-141" in rules_for_source(file, cited[0])


@pytest.mark.skipif(not os.environ.get("NUMGEO_EXE"), reason="set NUMGEO_EXE")
@pytest.mark.solver
@pytest.mark.parametrize("value", ["profile", "nodes", ""])
@pytest.mark.parametrize("kinds", [("p4",), ("p3",), ("p4", "p3"), ("p8-3d",), ("p4-3d",), ("p8",)])
def test_same_verdict_as_numgeo(tmp_path, kinds, value):
    """numgeo refuses the inputs with a finding, names the evaluation in the log file and runs the others."""
    deck = model(*((k, "Soil") for k in kinds), Soil=(value, VG))
    run = ng.run(deck, tmp_path, job="flow", timeout=60)
    if found(deck):
        assert run.status == "FAILED" and "*Hydraulic evaluation" in run.reason
        return
    assert run.status == "SUCCESS", run.reason
    log = (tmp_path / "flow.log").read_text(encoding="latin-1")
    text = re.search(r"SOIL: (.*)", log)[1].strip()
    profile = set(kinds) & set(PROFILE) and value != "nodes"
    nodes = "integration points" if kinds == ("p8",) else "nodes"
    assert text.startswith("saturation profile between the nodes" if profile else nodes)
    assert ("elements of the type P3: nodes" in text) is (bool(profile) and "p3" in kinds)
