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
# 30.12.2026, J. Machacek - Initial version
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Bounds of the strength reduction, Mohr-Coulomb-2-nonlocal, HCA2, Hardening-Soil, BAW-eBSM and the embedded regions
with an interaction surface of numgeo-src ff1b151: catalogue, bundled pages, messages of numgeo and the rules
NG-STEP-132, 145 and 146, NG-MAT-114 and 145 to 152, NG-CONT-118 and 146 to 148, NG-LOAD-131. Also the values of the
*Step options (NG-STEP-101) and the option integration of *Contact pair (NG-CONT-136)."""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path

import pytest

import pynumgeo as ng
from pynumgeo import catalogue as cat
from pynumgeo.solver.messages import classify, rules_for_source

source = pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="set NUMGEO_SRC")
MODELS = "src/materials/models/"
LIBRARY = "src/materials/material_library.f90"

MC2 = [1.0e4, 0.3, 5, 30, 0, 0]
NONLOCAL = [5.0e4, 0.3, 50, 30, 5, 0, 20, 25, 0, 0.1, 2.0]
IGS = [33.06, 4.0e6, 0.27, 0.677, 1.054, 1.15, 0.14, 2.5, 2.4, 1.2, 1.0e-4, 0.1, 6.0]
ACCUMULATION = [2.95e-4, 0.41, 1.9e-5, 1.33, 0.6, 0.23, 1.68, 100, 1.054, 1.0e-4, 1209, 1.63, 0.5, 0.32, 33.06]
CONCRETE = [3.0e7, 0.2, 3.0e4, 3000, 37, 0, 0.15, 0.1, 0.1, 50, -0.001, 0, 0.1, 0.1]

PLANE = """*Node
1, 0, 0
2, 1, 0
3, 2, 0
4, 0, 1
5, 1, 1
6, 2, 1
*Element, type={element}
1, 1, 2, 5, 4
2, 2, 3, 6, 5
*Elset, elset=Soil
1, 2
*Nset, nset=Base
1, 2, 3
*Nset, nset=Top
4, 5, 6
*Solid section, elset=Soil, material=Sand
*Material, name=Sand, phases=1
{material}*Density
2.0
*Initial conditions, type=stress, geostatic
Soil, 0, -20, 1, 0, 0.5, 0.5
{model}*Step, name=Load, inc=100
{procedure}
*Body force, instant
Soil, grav, 10, 0, -1, 0
*Boundary
Base, u1, 0
Base, u2, 0
{step}*End step
*End input
"""
REDUCTION = "*Reduction{}\n1.0, 0.01, 0.05, 0.0001"


def lines(values: list[float]) -> str:
    """Data lines with eight values each."""
    return "".join(", ".join(map(str, values[i : i + 8])) + "\n" for i in range(0, len(values), 8))


def plane(
    mechanical: str = "Mohr-Coulomb-2",
    props: list[float] = MC2,
    optional: str = "",
    material: str = "",
    procedure: str = "*Static\n0.1, 1, 1e-5, 0.5",
    step: str = "",
    model: str = "",
    element: str = "u4-solid",
) -> ng.Deck:
    """Two plane elements with one material and one step."""
    text = f"*Mechanical = {mechanical}\n{lines(props)}"
    text += f"*Optional mechanical parameter\n{optional}\n" if optional else ""
    text = PLANE.format(element=element, material=text + material, model=model, procedure=procedure, step=step)
    return ng.parse_text(text).deck


def reduction(options: str, **kwargs: str) -> ng.Deck:
    """Strength reduction of a reducible Mohr-Coulomb-2 material with the text behind *Reduction."""
    kwargs.setdefault("material", "*Reducible strength\n")
    return plane(procedure=REDUCTION.format(options), **kwargs)  # type: ignore[arg-type]


def found(deck: ng.Deck, rule: str) -> list[str]:
    """Messages of one rule."""
    return [i.message for i in ng.validate(deck, select=[rule])]


def errors(deck: ng.Deck) -> list[str]:
    return [f"{i.id}: {i.message}" for i in ng.validate(deck) if i.severity == "error"]


def changed(values: list[float], **new: float) -> list[float]:
    """``p4=0.5`` changes the fourth value."""
    out = list(values)
    for name, value in new.items():
        out[int(name[1:]) - 1] = value
    return out


# ---------------------------------------------------------------------------------------------- catalogue

NEW_MODELS = {
    # name: parameters, optional parameters, state variables of the model, page
    "MOHR-COULOMB-2-NONLOCAL": (11, 5, 9, "mohr_coulomb.md"),
    "HCA2-HYPO-IGS": (28, 13, 273, "hca2.md"),
    "HCA2-HYPO-ISA": (31, 13, 273, "hca2.md"),
    "HCA2-HYPO-GIS": (33, 13, 273, "hca2.md"),
    "HARDENING-SOIL": (12, 12, 11, "hardening_soil.md"),
    "BAW-EBSM": (40, 13, 72, "baw_ebsm.md"),
}


@pytest.mark.parametrize("name", NEW_MODELS)
def test_new_models_in_the_catalogue(name):
    nprops, nopt, nstatev, page = NEW_MODELS[name]
    c = cat.load()
    model = cat.material_model(name.lower())
    assert model.name == name and model.nprops == len(model.parameters) == nprops and model.nstatev == nstatev
    assert [p.index for p in model.parameters] == list(range(1, nprops + 1))
    assert all(p.meaning and p.name for p in model.parameters if not name.startswith("HCA2"))
    assert len(model.optional_parameters) == nopt and all(o["meaning"] for o in model.optional_parameters)
    assert [o["position"] for o in model.optional_parameters] == list(range(1, nopt + 1))
    states = [s["statev_index"] for s in model.raw["statev_names"]]
    assert len(set(states)) == len(states) and max(states) <= nstatev
    assert model.raw["public"] and not c.is_private_name(name)
    text = c.doc_page(f"docs/reference/material/mechanical/{page}")
    assert text is not None and name in text.upper()
    # every page about a mechanical model is listed in the overview
    overview = c.doc_page("docs/reference/material/mechanical/index.md")
    assert overview is not None and f"./{page}" in overview
    keyword = next(k for k in c.data["keywords"] if k["keyword"] == "*MECHANICAL")
    assert name in keyword["options"][0]["values"]


def test_hca2_without_control_model():
    # numgeo replaces HCA2 by HCA2-HYPO-IGS; the control model gives the first parameters
    assert cat.material_model("hca2").name == "HCA2-HYPO-IGS"
    for control in ("HYPO-IGS", "HYPO-ISA", "HYPO-GIS"):
        first, model = cat.material_model(control), cat.material_model("HCA2-" + control)
        n = first.nprops or 0
        assert [p.name for p in model.parameters][:n] == [p.name for p in first.parameters]
        assert [p.name for p in model.parameters][n : n + 4] == ["C_N1", "C_N2", "C_N3", "C_ampl"]


def test_no_public_model_is_hidden():
    c = cat.load()
    hashes = c.data["private_name_hashes"]
    assert len(hashes) == len(set(hashes)) == c.data["excluded_entries"]
    names = [m["name"] for m in c.data["sections"]["materials"]["mechanical_models"]]
    assert [n for n in names if c.is_private_name(n)] == ["HYPOPLASTICITY"]  # also part of a name without a page
    assert not c.is_private_name("interaction-surface")


@source
def test_models_which_the_solver_does_not_offer():
    # a model with public = .false. is known only by the hash of its name, all others are described
    text = (Path(os.environ["NUMGEO_SRC"]) / LIBRARY).read_text(encoding="latin-1")
    blocks = re.split(r"\n\s*lib%material\(i\)%name = ", text)[1:]
    c = cat.load()
    names = {m["name"] for m in c.data["sections"]["materials"]["mechanical_models"]}
    unknown = []
    for block in blocks:
        name = block.split("'")[1]
        if re.search(r"\n\s*lib%material\(i\)%public = \.false\.", block):
            assert c.is_private_name(name) and name.upper() not in names
        elif name.upper() not in names:
            unknown.append(name)
    assert len(blocks) == c.data["sections"]["materials"]["summary"]["mechanical_library_models"]
    assert len(unknown) == 1 and c.is_private_name(unknown[0])  # public, but without a page in the manual


def test_reduction_options():
    keyword = next(k for k in cat.load().data["keywords"] if k["keyword"] == "*REDUCTION")
    options = {o["name"]: o for o in keyword["options"]}
    assert list(options)[-2:] == ["BOUNDS", "REFINE-MESH"]
    assert "DIRECT" in options["BOUNDS"]["values"] and options["REFINE-MESH"]["default"] == 0
    page = cat.load().doc_page("docs/reference/step/reduction.md")
    assert page is not None and "`bounds=direct`" in page and "`refine-mesh=<n>`" in page


def test_equation_options():
    keyword = next(k for k in cat.load().data["keywords"] if k["keyword"] == "*EQUATION")
    assert [o["name"] for o in keyword["options"]] == ["EQUALDOF", "LINEAR", "RELATIVE", "TOTAL"]
    page = cat.load().doc_page("docs/reference/equation.md")
    assert page is not None and "## Relative formulation" in page


def test_embedded_region_variants():
    types = cat.load().data["sections"]["interactions"]["embedded_region_types"]
    names = [t["variant"] for t in types]
    # numgeo compares the names in this order
    assert names == ["ABSORBED", "INTERACTION-SURFACE", "INTERACTION-SURFACE, SECTION=PLATE", "INTERACTION"]
    options = {t["variant"]: [o["name"] for o in t["options"]] for t in types}
    assert {"INTEGRATION", "HOST", "REDUCTION"} <= set(options["INTERACTION-SURFACE, SECTION=PLATE"])
    assert "REDUCTION" not in options["INTERACTION-SURFACE"]
    for page in ("interaction-surface.md", "interaction-surface-plate.md"):
        assert cat.load().doc_page(f"docs/reference/embedded-regions/{page}")


def test_texts_of_the_catalogue():
    # version of the solver instead of the state of a working copy, line numbers of ff1b151
    text = (Path(cat.__file__).parent / "data" / "catalogue.json").read_text(encoding="utf-8")
    assert not [w for w in ("working tree", "uncommitted", "line 1254") if w in text]
    static = next(k for k in cat.load().data["keywords"] if k["keyword"] == "*STATIC")
    assert "455-460" in str(static["data_lines"]) and static["notes"].startswith("Sets calc%static (453)")


def test_page_of_the_contact_penalty():
    c = cat.load()
    keyword = next(k for k in c.data["keywords"] if k["keyword"] == "*CONTACTPENALTY")
    page = c.doc_page(keyword["doc"])
    assert page is not None and page.startswith("# ") and "*Contact penalty" in page and "<!--" not in page
    overview = c.doc_page("docs/reference/contacts/index.md")
    assert overview is not None and "(./contact-penalty.md)" in overview


def test_anchors_of_the_bundled_pages():
    # the links within a page have a target
    docs = Path(cat.__file__).parent / "data" / "docs"
    for name in ("reference/solver.md", "reference/material/hydraulic/index.md"):
        page = (docs / name).read_text(encoding="utf-8")
        lines = [t.lower() for t in re.findall(r"(?m)^#+ (.*)$", page)]
        titles = {re.sub(r"[^\w -]", "", t).strip().replace(" ", "-") for t in lines}
        titles |= set(re.findall(r"\{ *#([\w-]+)", page)) | set(re.findall(r'id="([\w-]+)"', page))
        assert set(re.findall(r"\]\(#([\w-]+)\)", page)) <= titles, name
    # the page of the theory has no heading for trusses, beams and shells
    assert "material-damping.md#truss" not in (docs / "reference/material/damping.md").read_text(encoding="utf-8")


def test_hydraulic_evaluation():
    # the page and the catalogue name the same values and the same defaults
    keyword = next(k for k in cat.load().data["keywords"] if k["keyword"] == "*HYDRAULICEVALUATION")
    page = cat.load().doc_page("docs/reference/material/hydraulic/index.md")
    values = {v.lower() for o in keyword["options"] for v in o["values"]}
    assert page is not None and {"nodes", "profile", "integration-points"} <= values
    assert all(f"`{v}`" in page for v in values)
    # the profile is the default for all shapes and for the linear and the quadratic pore water pressure
    assert "with a linear or quadratic interpolation of the pore water pressure" in page
    assert "all element shapes with linear or quadratic pore water pressure" in keyword["notes"]
    assert "inclined by up to 45" in page and "inclined by up to 45" in keyword["notes"]


def _anchors(node: object) -> list[tuple[str, int, str]]:
    if isinstance(node, dict):
        own = [(node["file"], node["line"], node["anchor"])] if {"file", "line", "anchor"} <= set(node) else []
        return own + [a for v in node.values() for a in _anchors(v)]
    return [a for v in node for a in _anchors(v)] if isinstance(node, list) else []


@source
def test_lines_of_the_new_models():
    root = Path(os.environ["NUMGEO_SRC"])
    text: dict[str, list[str]] = {}
    count = 0
    models = [m.raw for m in map(cat.material_model, NEW_MODELS)]
    for file, line, anchor in _anchors(models):
        if file not in text:
            text[file] = (root / file).read_text(encoding="latin-1").splitlines()
        assert hashlib.sha256(text[file][line - 1].strip().encode()).hexdigest()[:16] == anchor, (file, line)
        count += 1
    assert count > 200
    for raw in models:
        assert f"'{raw['name']}'" in text[LIBRARY][raw["library_entry"]["line"]]


# ---------------------------------------------------------------------------------------------- messages

DIRECT = (
    "Direct calculation of the bounds of the factor of safety (*Reduction, arc-length, bounds=direct) in step Red: "
)
MESSAGES = [
    # text of numgeo, source file, rule which finds the cause before the run
    (
        "The option BOUNDS of the *REDUCTION command in step Red needs the arc-length control (*Reduction, arc-length, "
        "bounds).",
        "src/input/read_step_.f90",
        "NG-STEP-132",
    ),
    (
        "The bounds of the factor of safety (*Reduction, arc-length, bounds) in step Red need a Mohr-Coulomb-2 "
        "material with *Reducible strength in an active element.",
        "src/fem/reduction_bounds_.f90",
        "NG-STEP-145",
    ),
    (
        DIRECT + "not available for elements of type U4-BEAM-X. Use bounds without =direct.",
        "src/fem/limit_model_.f90",
        "NG-STEP-146",
    ),
    (
        "Mohr-Coulomb-2-nonlocal in material Sand: the peak and residual strength parameters (p3 to p9) must not be "
        "negative.",
        MODELS + "material_mohr_coulomb_2_nonlocal_.f90",
        "NG-MAT-145",
    ),
    ("HCA2 in material Sand: C_ampl must be positive.", MODELS + "material_hca2_.f90", "NG-MAT-146"),
    (
        "HCA2 in material Sand: step Load has no HCA analysis type. Assign it to *Implicit hca steps, *Recording hca "
        "steps or *Explicit hca steps.",
        MODELS + "material_hca2_.f90",
        "NG-MAT-147",
    ),
    ("ERROR in baw_ebsm: G0_ref must be positive", MODELS + "material_baw_ebsm_.f90", ""),
    ("ERROR in baw_ebsm: switch at parameter 19 must be in 0:3", MODELS + "material_baw_ebsm_.f90", ""),
]


@pytest.mark.parametrize(("text", "file", "rule"), MESSAGES)
def test_messages_of_the_solver(text, file, rule):
    match = classify(text)
    assert match is not None and match.message_id is not None and match.message_id.startswith(file)
    line = int(match.message_id.rpartition(":")[2])
    assert rule in rules_for_source(file, line) if rule else True


@pytest.mark.parametrize("options", ["", "BOUNDS, BOUNDS=DIRECT, REFINE-MESH=, "])
def test_message_of_older_and_newer_solvers(options):
    text = (
        "Unknown option MAX-DISP of the *REDUCTION, ARC-LENGTH command in step Red. Options: "
        + options
        + "MAX-DISPLACEMENT=, "
        "PLATEAU-TOLERANCE=, PLATEAU-INCREMENTS=, ARC-INCREMENTS=, PERTURBATION="
    )
    match = classify(text)
    assert match is not None and str(match.message_id).startswith("src/input/read_step_.f90:44")


# ---------------------------------------------------------------------------------------------- strength reduction


def test_reduction_with_bounds_is_valid():
    for options in ("", ", arc-length", ", arc-length, bounds", ", arc-length, bounds=direct", ", bounds, arc-length"):
        assert errors(reduction(options)) == [], options
    for number in (0, 4, 20):
        assert errors(reduction(f", arc-length, bounds=direct, refine-mesh={number}")) == []
    assert errors(reduction(", arc-length, refine-mesh=0")) == []  # no refinement needs no direct calculation
    deck = reduction(", arc-length, bounds=direct, refine-mesh=3")
    assert ng.parse_text(ng.write_text(deck)).deck == deck


@pytest.mark.parametrize(
    ("options", "text"),
    [
        (", bounds", "arc-length"),
        (", bounds=direct", "arc-length"),
        (", arc-length, bounds=twice", "bounds"),
        (", arc-length, refine-mesh=2", "bounds=direct"),
        (", arc-length, bounds, refine-mesh=2", "bounds=direct"),
        (", arc-length, bounds=direct, refine-mesh=21", "20"),
        (", arc-length, bounds=direct, refine-mesh=-1", "20"),
        (", arc-length, bounds=direct, refine-mesh=1.5", "20"),
        (", arc-length, bounds=direct, refine-mesh", "refine-mesh"),
    ],
)
def test_options_of_the_bounds(options, text):
    messages = found(reduction(options), "NG-STEP-132")
    assert len(messages) == 1 and text in messages[0]


def test_bounds_need_mohr_coulomb_2():
    options = ", arc-length, bounds"
    assert "needs a mohr-coulomb-2 material" in found(reduction(options, material=""), "NG-STEP-145")[0]
    other = {"mechanical": "Mohr-Coulomb-2-nonlocal", "props": NONLOCAL}
    messages = found(reduction(options, **other), "NG-STEP-145")
    assert any("mohr-coulomb-2-nonlocal" in m for m in messages)
    assert found(reduction(", arc-length", **other), "NG-STEP-145") == []


LOADS = [
    ("*Dload, instant\nSoil, p3, -10\n", ""),
    ("*Boundary\nTop, u1, 0\n", ""),
    ("*Equation, equaldof\nBase, Top, u1\n", ""),
    ("*Cload, instant\nTop, 2, -1\n", "*Cload"),
    ("*Rigid body, nset=Top, refnode=One\n", "*Rigid body"),
    ("*Equation\nBase, u1, Top, u1\n", ""),
    ("*Equation\nBase, u1, Top, u2\n", "*Equation"),
    ("*Equation, linear\nTop, u1, 1, u2, 2\n", "*Equation"),
]


@pytest.mark.parametrize(("step", "text"), LOADS)
def test_parts_which_the_limit_analysis_does_not_contain(step, text):
    direct = found(reduction(", arc-length, bounds=direct", step=step), "NG-STEP-146")
    assert len(direct) == bool(text) and all(text in m and "numgeo stops" in m for m in direct)
    # two further runs contain everything
    assert found(reduction(", arc-length, bounds", step=step), "NG-STEP-146") == []


def test_nodal_loads_and_the_order_of_the_elements():
    # nodal loads of quadratic elements are possible without a refinement
    load = "*Cload, instant\nTop, 2, -1\n"
    deck = reduction(", arc-length, bounds=direct", step=load)
    quadratic = reduction(", arc-length, bounds=direct", step=load)
    mesh = ng.Deck().mesh
    mesh.add_nodes([[0, 0], [2, 0], [2, 1], [0, 1], [1, 0], [2, 0.5], [1, 1], [0, 0.5]])
    mesh.add_elements("u8-solid", [[1, 2, 3, 4, 5, 6, 7, 8]])
    mesh.add_elset("Soil", [1])
    mesh.add_nset("Base", [1, 2, 5])
    mesh.add_nset("Top", [3, 4, 7])
    quadratic.mesh = mesh
    assert len(found(deck, "NG-STEP-146")) == 1 and found(quadratic, "NG-STEP-146") == []
    quadratic.steps[0].procedure.options.append(("REFINE-MESH", "2"))
    assert len(found(quadratic, "NG-STEP-146")) == 1


ABSORBED = """*Node
1, 0, 0
2, 4, 0
3, 4, 4
4, 0, 4
5, 1, 1
6, 3, 1
7, 3, 3
8, 1, 3
*Element, type=u4-solid
1, 1, 2, 3, 4
2, 5, 6, 7, 8
*Elset, elset=Soil
1
*Elset, elset=Core
2
*Nset, nset=Base
1, 2
*Nset, nset=Guests
5, 6, 7, 8
*Nset, nset=Part
5, 6
*Surface, name=Inner, type=element
Core, F1
*Solid section, elset=Soil, material=Sand
*Solid section, elset=Core, material=Steel
*Material, name=Sand, phases=1
*Mechanical = Mohr-Coulomb-2
1e4, 0.3, 5, 30, 0, 0
*Reducible strength
*Density
2.0
*Material, name=Steel, phases=1
*Mechanical = {mechanical}
*Density
7.8
*Embedded region, absorbed
Core, {nodes}, Soil
*Initial conditions, type=stress, geostatic
Soil, 0, -80, 4, 0, 0.5, 0.5
*Step, name=Load, inc=100
{procedure}
*Body force, instant
Soil, grav, 10, 0, -1, 0
*Boundary
Base, u1, 0
Base, u2, 0
{step}*End step
*End input
"""


def absorbed(nodes: str = "Guests", step: str = "", mechanical: str = "Concrete\n" + lines(CONCRETE)[:-1]) -> ng.Deck:
    """An absorbed element in one element of the soil, direct calculation of the bounds."""
    procedure = REDUCTION.format(", arc-length, bounds=direct")
    return ng.parse_text(ABSORBED.format(nodes=nodes, step=step, mechanical=mechanical, procedure=procedure)).deck


def test_absorbed_elements_are_no_part_of_the_limit_analysis():
    assert found(absorbed(), "NG-STEP-146") == []
    # numgeo stops if only a part of the nodes is absorbed, or if a load acts on the absorbed element
    assert "only a part of the nodes" in found(absorbed("Part"), "NG-STEP-146")[0]
    for load in ("*Dsload, instant\nInner, p, -10\n", "*Dload, instant\nCore, p1, -10\n"):
        messages = found(absorbed(step=load), "NG-STEP-146")
        assert len(messages) == 1 and "surfaces on elements of *Embedded region, absorbed" in messages[0]
    assert found(absorbed(step="*Dload, instant\nSoil, p3, -10\n"), "NG-STEP-146") == []
    messages = found(absorbed(step="*Cload, instant\nGuests, 2, -1\n"), "NG-STEP-146")
    assert len(messages) == 1 and "without an active element" in messages[0]


def test_absorbed_shell_in_the_limit_analysis():
    direct = REDUCTION.format(", arc-length, bounds=direct")
    text = SPACE.replace("13, 2, 3, 5\n14, 2, 1, 5", "13, 2, 3, 3\n14, 2, 1, 3").format(
        wall="u4-shell",
        nodes="11, 12, 13, 14",
        section="*Shell properties\n0.5, 3e7, 0.2\n",
        options="absorbed",
        row="Wall, Toe, Soil",
        procedure=direct,
    )
    assert any("only a part" in m for m in found(ng.parse_text(text).deck, "NG-STEP-146"))
    text = text.replace("nset=Toe\n11, 12", "nset=Toe\n11, 12, 13, 14")
    assert found(ng.parse_text(text).deck, "NG-STEP-146") == []


CONTACT = """*Node
1, 0, 0
2, 1, 0
3, 2, 0
4, 0, 1
5, 1, 1
6, 2, 1
7, 0, 1
8, 1, 1
9, 1, 2
10, 0, 2
*Element, type=u4-solid
1, 1, 2, 5, 4
2, 2, 3, 6, 5
3, 7, 8, 9, 10
*Elset, elset=Soil
1, 2
*Elset, elset=Left
1
*Elset, elset=Block
3
*Nset, nset=Base
1, 2, 3
*Nset, nset=Below
7, 8
*Surface, name=Ground, type=element
Left, F3
*Surface, name=Foot, type={kind}
*Solid section, elset=Soil, material=Sand
*Solid section, elset=Block, material=Steel
*Material, name=Sand, phases=1
*Mechanical = Mohr-Coulomb-2
1e4, 0.3, 5, 30, 0, 0
*Reducible strength
*Density
2.0
*Material, name=Steel, phases=1
*Mechanical = linear_elasticity
3e7, 0.2
*Density
7.8
*Interaction, name=Contact{options}
*Normal
1e6
*Friction, model={friction}
*Contact pair, interaction=Contact, discretisation=IPS
Foot, Ground
*Initial conditions, type=stress, geostatic
Soil, 0, -20, 1, 0, 0.5, 0.5
*Step, name=Load, inc=100
*Reduction, arc-length, bounds=direct
1.0, 0.01, 0.05, 0.0001
{step}*Body force, instant
Soil, grav, 10, 0, -1, 0
*Boundary
Base, u1, 0
Base, u2, 0
*End step
*End input
"""


@pytest.mark.parametrize("kind", ["element\nBlock, F1", "node\nBelow"])
@pytest.mark.parametrize(
    ("options", "friction"),
    [(", noseparation", "coulomb\n1e5, 0.3"), ("", "mohr-coulomb\n0.6, 0.1, 0, 0.3, 0.01")],
)
def test_contact_of_removed_elements(kind, options, friction):
    # numgeo skips a contact pair if all elements of one of its surfaces are removed
    values = {"kind": kind, "options": options, "friction": friction}
    kept = found(ng.parse_text(CONTACT.format(step="", **values)).deck, "NG-STEP-146")
    assert len(kept) == 1
    step = "*Model change, remove, type=element\nBlock\n"
    assert found(ng.parse_text(CONTACT.format(step=step, **values)).deck, "NG-STEP-146") == []


# ---------------------------------------------------------------------------------------------- step


def test_values_of_the_step_options():
    text = ng.write_text(plane())
    assert "inc=100" in text
    for option in ("inc=abc", "maxiter=abc", "miniter=1.5x"):
        deck = ng.parse_text(text.replace("inc=100", option)).deck
        (message,) = found(deck, "NG-STEP-101")
        assert f"cannot read the value of the *Step option '{option}'" in message
    (message,) = found(ng.parse_text(text.replace("inc=100", "inc=100, foo=1")).deck, "NG-STEP-101")
    assert "unknown *Step option 'foo=1'" in message


def test_equation_with_two_formulations():
    row = "\nBase, Top, u1\n"
    assert "both formulations" in found(plane(step="*Equation, equaldof, total, relative" + row), "NG-LOAD-131")[0]
    for options in ("", ", total", ", relative"):
        assert errors(plane(step=f"*Equation, equaldof{options}{row}")) == [], options


def test_contact_pair_with_the_option_integration():
    # numgeo looks at the name of the option only
    text = CONTACT.format(kind="element\nBlock, F1", options="", friction="coulomb\n1e5, 0.3", step="")
    assert found(ng.parse_text(text).deck, "NG-CONT-136") == []
    for option in ("integration", "integration=", "integration=gauss"):
        deck = ng.parse_text(text.replace("discretisation=IPS", f"discretisation=IPS, {option}")).deck
        assert len(found(deck, "NG-CONT-136")) == 1, option


# ---------------------------------------------------------------------------------------------- materials


def nonlocal_soil(optional: str = "", **new: float) -> ng.Deck:
    return plane("Mohr-Coulomb-2-nonlocal", changed(NONLOCAL, **new), optional)


def test_mohr_coulomb_2_nonlocal():
    assert errors(nonlocal_soil()) == [] and found(nonlocal_soil(), "NG-MAT-150") == []
    assert found(nonlocal_soil(p11=0.2), "NG-MAT-150")  # elements of 1 m
    assert found(nonlocal_soil(p11=1.49), "NG-MAT-150") and found(nonlocal_soil(p11=1.5), "NG-MAT-150") == []
    # reducible in a strength reduction without the bounds
    deck = nonlocal_soil()
    deck.materials[0].add("*Reducible strength")
    assert errors(deck) == []


@pytest.mark.parametrize(
    "new",
    [{"p1": 0}, {"p2": 0.5}, {"p3": -1}, {"p7": 51}, {"p8": 31}, {"p9": 6}, {"p10": 0}, {"p11": 0}, {"p6": -1}],
)
def test_mohr_coulomb_2_nonlocal_outside(new):
    assert found(nonlocal_soil(**new), "NG-MAT-145")
    assert not found(nonlocal_soil(p10=0.5), "NG-MAT-145")


def test_mohr_coulomb_2_nonlocal_optional_parameters():
    assert found(nonlocal_soil("cep_ratio_static, 1\nslip_peak, 0.01"), "NG-MAT-145") == []
    assert found(nonlocal_soil("cep_ratio_static, 1.1"), "NG-MAT-145")
    assert found(nonlocal_soil("slip_peak, -0.01"), "NG-MAT-145")


HCA2_STEPS = "*Implicit hca steps\nLoad\n"


def hca2(
    optional: str = "", material: str = HCA2_STEPS, name: str = "HCA2", props: tuple = (), **new: float
) -> ng.Deck:
    """``a4=0`` changes the fourth parameter of the accumulation."""
    first = list(props) or IGS
    return plane(name, first + changed(ACCUMULATION, **new), optional, material)


def test_hca2_is_valid():
    assert errors(hca2()) == [] and errors(hca2(name="HCA2-HYPO-IGS")) == []
    assert errors(hca2("n_law, 2", a2=0.5, a3=0)) == []
    isa = [*IGS[:8], 5.0, 1.0e-4, 0.1, 6.0, 8.0, 0.01, 300.0, 1.0]
    assert errors(hca2(name="HCA2-HYPO-ISA", props=tuple(isa))) == []
    # the number of parameters belongs to the control model
    assert errors(hca2(name="HCA2-HYPO-GIS")) and errors(hca2(name="HCA2-HYPO-XYZ"))


@pytest.mark.parametrize(
    ("optional", "new"),
    [
        *(("", new) for new in ({"a1": -1}, {"a4": 0}, {"a8": 0}, {"a5": 1.054}, {"a10": 0}, {"a11": 0}, {"a13": 1.1})),
        *(("", new) for new in ({"a14": 0.5}, {"a15": 60}, {"a15": 0})),
        *((text, {}) for text in ("min_pressure, 0", "integrator, 3", "proj_angle, 0.5", "dil_y0, 1", "hca_tol, 0.2")),
        *((text, {}) for text in ("tangent, 2", "n_law, 3", "n_law, 2", "erase_ga, -1", "m_factor, -1", "dil_d, -1")),
    ],
)
def test_hca2_outside(optional, new):
    assert found(hca2(optional, **new), "NG-MAT-146")
    assert found(hca2(), "NG-MAT-146") == []


@pytest.mark.parametrize(
    ("material", "text"),
    [
        ("", "has no HCA analysis type"),
        (HCA2_STEPS + "*Recording hca steps\nLoad\n", "more than one"),
        (HCA2_STEPS + "*Recording hca steps\nOther\n", "no step with the name Other"),
        ("*Explicit hca steps\nLoad\n", "*HCA cycle time) is missing"),
        ("*Explicit hca steps\nLoad\n*Hca cycle time\n1, 2\n", "2 value(s) for 1"),
        ("*Explicit hca steps\nLoad\n*Hca cycle time\n0\n", "must be positive"),
        (HCA2_STEPS + "*Hca recording time\n1\n", "does not support"),
        (HCA2_STEPS + "*Min pressure\n-1\n", "min_pressure"),
    ],
)
def test_hca2_steps(material, text):
    messages = found(hca2(material=material), "NG-MAT-147")
    assert len(messages) == 1 and text in messages[0]
    assert found(hca2(material="*Explicit hca steps\nLoad\n*Hca cycle time\n1\n"), "NG-MAT-147") == []


def test_adaptive_strain_amplitude():
    adaptive = "*Adaptive strain ampl\n"
    assert found(hca2(material=adaptive + HCA2_STEPS), "NG-MAT-151") == []
    # no effect for a model without accumulation: numgeo runs, therefore a warning
    deck = plane(material=adaptive)
    assert found(deck, "NG-MAT-151") and found(deck, "NG-MAT-114") == [] and errors(deck) == []
    # before *Mechanical numgeo reads outside of its list of models
    first = deck.materials[0]
    first.properties.insert(0, first.properties.pop([p.keyword for p in first.properties].index("*ADAPTIVESTRAINAMPL")))
    assert found(deck, "NG-MAT-114")


def concrete(optional: str = "", **new: float) -> ng.Deck:
    return plane("Concrete", changed(CONCRETE, **new), optional)


def test_concrete_time_dependency():
    assert errors(concrete()) == [] and errors(concrete("t_day, 86400\nphi_cr, 2.5\nt50_cr, 1.5")) == []
    # the values of the default are the same as without the line
    assert found(concrete("t_day, 0\nphi_cr, 0\nt_hydr, 28"), "NG-MAT-148") == []
    for line in ("phi_cr, 2.5", "e1_e28, 0.6", "age_0, 1", "eps_shr, 1e-4", "t_day, -1", "t_day, 0\nt_hydr, 14"):
        messages = found(concrete(line), "NG-MAT-148")
        assert len(messages) == 1 and "requires t_day > 0" in messages[0], line


@pytest.mark.parametrize(
    "new",
    [
        *({"p1": 0}, {"p2": 0.5}, {"p3": 0}, {"p4": 1.0e4}, {"p5": 90}, {"p6": 38}, {"p7": 0}),
        *({"p8": 1.1}, {"p9": 0.2}, {"p10": 0}, {"p11": 0}, {"p12": -1}, {"p13": 1.1}, {"p14": 0}),
    ],
)
def test_concrete_outside(new):
    assert found(concrete(**new), "NG-MAT-148")


def test_concrete_values_of_the_time_dependency():
    base = "t_day, 24\n"
    for line in (
        "age_0, -1",
        "t_hydr, 1",
        "e1_e28, 0",
        "fc1_fc28, 1.2",
        "eps_cp_1h, 0.01",
        "phi_cr, 2",
        "eps_shr, 1e-4",
    ):
        assert found(concrete(base + line), "NG-MAT-148"), line


def test_concrete_without_elements():
    # numgeo checks the optional parameters when an element uses the material, the others when it reads the material
    unused = "*Material, name=Wall, phases=1\n*Mechanical = Concrete\n{}*Optional mechanical parameter\nphi_cr, 2.5\n"
    unused += "*Density\n2.4\n"
    text = ng.write_text(plane())
    position = text.index("*Material, name=")

    def deck(values: list[float], step: str = "") -> ng.Deck:
        new = text[:position] + unused.format(lines(values)) + text[position:]
        return ng.parse_text(new.replace("*End step", step + "*End step")).deck

    assert found(deck(CONCRETE), "NG-MAT-148") == []
    assert len(found(deck(changed(CONCRETE, p1=0)), "NG-MAT-148")) == 1
    assert len(found(deck(CONCRETE, "*Model change, material\nSoil, Wall\n"), "NG-MAT-148")) == 1


BAW = [69e3, -100, 0.47, 0.14, 0.01, 33, 0.1, 0.93, 0.022, 0.7, 0.4, 0.8, 1.5, 90, 260, 0.47, 5, 0.44]
BAW += [0, 1000, 0.2, 0.1, 0, 0.12, 3, 4, 2, 600, 5, 0, 15, 2e-3, 0.1, 1, 2e-3, 7, 0, 0.65, 2, 0]


@pytest.mark.parametrize(
    "new",
    [
        *({"p1": 0}, {"p2": 0}, {"p4": 0.5}, {"p4": -1}, {"p5": 0}, {"p6": 90}, {"p6": 0}, {"p8": 0}, {"p9": -1}),
        *({"p10": 0}, {"p15": 0}, {"p18": 1}, {"p18": 0}, {"p19": 4}, {"p19": 1.5}, {"p23": -1}, {"p30": 4}),
        *({"p37": 2}, {"p19": 1, "p20": 0}, {"p19": 3, "p21": 0}, {"p19": 1, "p22": 0}, {"p30": 1, "p31": 0.5}),
        *({"p30": 1, "p32": 0}, {"p30": 2, "p35": 0}, {"p37": 1, "p38": 0.93}, {"p37": 1, "p39": 0}, {"p40": -1}),
    ],
)
def test_baw_ebsm_outside(new):
    messages = found(plane("BAW-eBSM", changed(BAW, **new)), "NG-MAT-152")
    assert len(messages) == 1 and next(iter(new)) in messages[0]


def test_baw_ebsm_inside():
    allowed = [{"p2": 100}, {"p3": 0.5}, {"p6": 0.6}, {"p9": 0}, {"p16": 1}, {"p19": 3}, {"p23": 3}, {"p30": 3}]
    for new in (*allowed, {"p37": 1}, {"p20": 0}, {"p21": 0}, {"p32": 0}, {"p35": 0}, {"p39": 0}):
        assert found(plane("BAW-eBSM", changed(BAW, **new)), "NG-MAT-152") == [], new
    for line in ("cap_c, 1", "cap_c, 0", "cap_mode, 1", "tangent, 1", "tangent, 0", "max_nsub, 10", "max_nsub, 0"):
        assert found(plane("BAW-eBSM", BAW, line), "NG-MAT-152") == [], line
    for line in ("cap_c, 0.5", "cap_assoc, 2", "cap_mode, -1", "tangent, 3", "max_nsub, 1.5"):
        assert len(found(plane("BAW-eBSM", BAW, line), "NG-MAT-152")) == 1, line
    # numgeo checks the parameters when an element uses the material
    deck = plane("BAW-eBSM", changed(BAW, p1=0))
    deck.sections[0].material = "Rock"
    assert found(deck, "NG-MAT-152") == []


@source
def test_ranges_of_baw_ebsm_in_the_source():
    text = (Path(os.environ["NUMGEO_SRC"]) / MODELS / "material_baw_ebsm_.f90").read_text(encoding="latin-1")
    start = text.index("subroutine validate_properties")
    body = text[start : text.index("end subroutine validate_properties", start)]
    assert text[:start].count("\n") + 1 == 3407
    # every parameter with a condition has an entry in the rule
    checked = {int(n) for n in re.findall(r"\bprops\((\d+)\)", body)} | {19, 23, 30, 37}
    assert checked == {1, 2, 4, 5, 6, 8, 9, 10, 15, 18, 19, 20, 21, 22, 23, 30, 31, 32, 35, 37, 38, 39, 40}
    assert {int(n) for n in re.findall(r"optprops\((\d+)\)", body)} == {2, 5, 10, 12, 13}


def test_hardening_soil_and_baw_ebsm():
    hardening = [38, 6, 1, 1.05e5, 1.05e5, 3.15e5, 0.55, 0.2, 0, 0, 100, 0]
    assert errors(plane("Hardening-Soil", hardening)) == []
    assert errors(plane("Hardening-Soil", hardening[:-1]))  # wrong number of parameters
    assert errors(plane("BAW-eBSM", BAW, "cap_assoc, 1")) == []
    assert errors(plane("BAW-eBSM", BAW, "cap_asso, 1"))  # unknown optional parameter


# ---------------------------------------------------------------------------------------------- embedded regions

SPACE = """*Node
1, 0, 0, 0
2, 4, 0, 0
3, 4, 4, 0
4, 0, 4, 0
5, 0, 0, 4
6, 4, 0, 4
7, 4, 4, 4
8, 0, 4, 4
11, 2, 1, 1
12, 2, 3, 1
13, 2, 3, 5
14, 2, 1, 5
21, 1, 1, 1
22, 1, 1, 5
*Element, type=u8-solid-3d
1, 1, 2, 3, 4, 5, 6, 7, 8
*Element, type={wall}
2, {nodes}
*Elset, elset=Soil
1
*Elset, elset=Wall
2
*Nset, nset=Base
1, 2, 3, 4
*Nset, nset=Toe
11, 12
*Solid section, elset=Soil, material=Sand
*Solid section, elset=Wall, material=Steel
*Material, name=Sand, phases=1
*Mechanical = Mohr-Coulomb-2
1e4, 0.3, 5, 30, 0, 0
*Reducible strength
*Density
2.0
*Material, name=Steel, phases=1
*Mechanical = linear_elasticity
2.1e8, 0.3
*Density
7.8
{section}*Embedded region, {options}
{row}
*Initial conditions, type=stress, geostatic
Soil, 0, -80, 4, 0, 0.5, 0.5
*Step, name=Load, inc=100
{procedure}
*Body force, instant
Soil, grav, 10, 0, 0, -1
*Boundary
Base, u1, 0
Base, u2, 0
Base, u3, 0
*End step
*End input
"""
SHELL = "Wall, Soil, none, 1e6, 1e6, 0, 50, -1"


def wall(options: str, row: str, procedure: str = "*Static\n0.1, 1, 1e-5, 0.5") -> ng.Deck:
    """A wall of one shell element in one element of the soil."""
    text = SPACE.format(
        wall="u4-shell",
        nodes="11, 12, 13, 14",
        section="*Shell properties\n0.5, 3e7, 0.2\n",
        options="interaction-surface, " + options,
        row=row,
        procedure=procedure,
    )
    return ng.parse_text(text).deck


def test_embedded_shell():
    plate = "section=plate, integration=material"
    assert found(wall(plate, SHELL), "NG-CONT-147") == []
    assert found(wall("section=plate", SHELL + ", 1e4, 0.3"), "NG-CONT-147") == []
    assert (
        found(wall("section=plate, type=mohr-coulomb, host=continuous", SHELL.replace("50", "5, 25")), "NG-CONT-147")
        == []
    )
    assert found(wall("section=plate, , integration=material,", SHELL), "NG-CONT-147") == []  # empty options
    # the data line belongs to the options
    assert "10 values" in found(wall("section=plate", SHELL), "NG-CONT-147")[0]
    assert "8 values" in found(wall(plate, SHELL + ", 1e4, 0.3"), "NG-CONT-147")[0]


@pytest.mark.parametrize(
    ("options", "row", "text"),
    [
        ("section=plate, integration=mean", SHELL + ", 1e4, 0.3", "integration=mean"),
        ("section=plate, integration=material, integration=material", SHELL, "more than once"),
        ("section=plate, integration=material, ghost=no", SHELL, "unknown option ghost=no"),
        ("section=plate, integration=material, host=continuous", SHELL, "host=split"),
        ("section=plate, integration=material, sigma=soil", SHELL, "type=mohr-coulomb"),
        ("section=plate, integration=material, reduction", SHELL.replace("50", "0"), "t_ult > 0"),
        ("section=plate, integration=material", SHELL.replace("1e6, 1e6", "1e6, 0"), "k_n"),
        ("section=plate, integration=material", SHELL.replace("none", "Toe"), "k_b"),
        ("section=plate, integration=material", SHELL.replace("Soil", "Rock"), "unknown element set Rock"),
        ("ghost=no, np=2", "Wall, Soil, none, 0.5, 1e6, 1e6, 0, 50, -1", "np=2"),
        ("ghost=no, reduction", "Wall, Soil, none, 0.5, 1e6, 1e6, 0, 50, -1", "unknown option reduction"),
        ("ghost=no", "Wall, Soil, none, 0, 1e6, 1e6, 0, 50, -1", "D = 0"),
    ],
)
def test_embedded_surface_outside(options, row, text):
    messages = found(wall(options, row), "NG-CONT-147")
    assert len(messages) == 1 and text in messages[0]


def test_embedded_shell_in_the_strength_reduction():
    arc = REDUCTION.format(", arc-length")
    standard = wall("section=plate", SHELL + ", 1e4, 0.3", arc)
    material = wall("section=plate, integration=material, reduction", SHELL, arc)
    assert [i.severity for i in ng.validate(standard, select=["NG-CONT-148"])] == ["warning"]
    assert found(material, "NG-CONT-148") == []
    assert found(wall("section=plate", SHELL + ", 1e4, 0.3"), "NG-CONT-148") == []  # no strength reduction
    # the limit analysis does not contain embedded shells
    direct = wall("section=plate, integration=material", SHELL, REDUCTION.format(", arc-length, bounds=direct"))
    assert any("section=plate" in m for m in found(direct, "NG-STEP-146"))


def test_interaction_surface_needs_three_dimensions():
    region = "*Embedded region, interaction-surface, ghost=no\nSoil, Soil, none, 0.5, 1e6, 1e6, 0, 50, -1\n"
    assert any("three-dimensional" in m for m in found(plane(model=region), "NG-CONT-147"))
