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
# 07.12.2026, J. Machacek - Initial version (with help of Claude Opus 5.5)
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""numgeo-src 415c09f (07.12.2026): the features since numgeo-src 1f48283.

* ``*Contact integration`` and the options ``integration=``, ``nigp`` and ``sliding distance`` of ``*Contact pair``
  (NG-CONT-135 to NG-CONT-138); ``contact_sdv`` and ``contact_diagnostic`` not with IPS pairs (NG-OUT-105);
* ``*PPP-stabilisation, stiffness=constant | variable | mixed`` with ``c [, f_max]`` (NG-MAT-116, NG-MAT-133),
  ``*FPL-stabilisation, formulation=`` and ``*Damping, stiffness=`` (option tables);
* ``*Dsload, type=follower | conservative`` (NG-LOAD-116), tabular ground springs in lower case (NG-LOAD-117),
  no compliant base or ground springs on u10pp4 and u20pp8 (NG-LOAD-118);
* ``*Relative permeability=tabular`` (NG-MAT-134), SANISAND-MS (NG-MAT-135);
* ``*PFEM write, history=`` and its remeshing units (NG-STEP-136, NG-STEP-137); ``*Dynamic, initial`` is an error
  (NG-STEP-138); initial velocity and acceleration with explicit steps and the HHT history (NG-IC-111 to NG-IC-113);
* the element types U10PP4 and U20PP8 (U4P4-SAT-MINI-RED and U4P4-SAT-MINI-AX-RED removed) and the new messages.
"""

from __future__ import annotations

import pytest

import pynumgeo as ng
from conftest import small_deck
from pynumgeo import catalogue as cat
from pynumgeo.deck import Keyword
from pynumgeo.solver.messages import rules_for_source

GOOD_MS = [101.3, 0.934, 0.019, 0.7, 1.25, 0.89, 0.01, 125.0, 0.05, 7.05, 0.968, 1.1, 0.704, 2.1, 260.0, 5e-4, 1.0, 1.5]


def _ids(deck: ng.Deck, *rules: str) -> list[str]:
    return [i.id for i in ng.validate(deck) if i.id in rules]


def _messages(deck: ng.Deck, rule: str) -> list[str]:
    return [i.message for i in ng.validate(deck) if i.id == rule]


def _triangle(etype: str) -> ng.Deck:
    """small_deck with one triangle of ``etype`` instead of the quad."""
    d = ng.Deck()
    d.mesh.add_nodes([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    d.mesh.add_elements(etype, [[1, 2, 3]])
    d.mesh.add_elset("Soil", [1])
    d.mesh.add_nset("Base", [1, 2])
    m = ng.Material(name="Sand", phases=1)
    m.set_mechanical("linear_elasticity", [1.0e4, 0.3])
    m.add("*Density", data=[[2.0]])
    d.materials.append(m)
    d.assign("Soil", "Sand")
    st = ng.Step(name="Load", procedure=Keyword.make("*Static", data=[[0.1, 1.0, 1e-5, 0.5]]))
    st.add("*Boundary", data=[["Base", "u1", 0.0], ["Base", "u2", 0.0]])
    d.steps.append(st)
    return d


# ------------------------------------------------------------------------------------------------------- catalogue
def test_catalogue_contact_integration_and_pair_options():
    spec = cat.keyword("*Contact integration")
    assert [o.name for o in spec.options] == ["NAME"] and spec.options[0].required
    assert spec.options[0].source["routine"] == "read_contact_integration"
    pair = cat.keyword("*Contact pair")
    assert pair.option("INTEGRATION") is not None and pair.option("SLIDINGDISTANCE") is not None


def test_catalogue_options_of_numgeo_07_12_2026():
    assert cat.keyword("*Dsload").option("TYPE").values == ("FOLLOWER", "CONSERVATIVE")
    assert cat.keyword("*PPP-stabilisation").option("STIFFNESS").values == ("CONSTANT", "MIXED", "VARIABLE")
    assert cat.keyword("*FPL-stabilisation").option("FORMULATION").values == ("SCALAR", "TENSOR")
    assert cat.keyword("*Damping").option("STIFFNESS").values == ("COMMITTED", "TANGENT")
    assert "TABULAR" in cat.keyword("*Relative permeability").options[0].values
    assert "Error since numgeo-src bf1f20c" in cat.keyword("*Dynamic", "step-procedure").option("INITIAL").notes
    models = {m["name"] for m in cat.load().section("materials", "relative_permeability_models")}
    assert "TABULAR" in models


def test_catalogue_sanisand_ms_and_element_types():
    spec = cat.material_model("SANISAND-MS")
    assert spec.nprops == 18 and spec.public
    for name in ("U10PP4", "U20PP8"):
        e = cat.load().element_type(name)
        assert e.ndim == 3 and "PA" in e.dofs and "PW" in e.dofs
    for name in ("U4P4-SAT-MINI-RED", "U4P4-SAT-MINI-AX-RED"):
        with pytest.raises(KeyError):
            cat.load().element_type(name)


def test_new_messages_lead_to_their_rules():
    cases = {
        ("src/input/read_contact_pairing_.f90", 608): "NG-CONT-135",
        ("src/input/read_contact_pairing_.f90", 287): "NG-CONT-136",
        ("src/input/read_contact_pairing_.f90", 214): "NG-CONT-137",
        ("src/contacts/contact_.f90", 3570): "NG-CONT-138",
        ("src/input/read_input.f90", 733): "NG-OUT-105",
        ("src/input/read_material_.f90", 1841): "NG-MAT-116",
        ("src/input/read_material_.f90", 1885): "NG-MAT-133",
        ("src/input/read_material_.f90", 849): "NG-MAT-134",
        ("src/input/read_dload_.f90", 1070): "NG-LOAD-116",
        ("src/input/read_step_.f90", 605): "NG-STEP-138",
        ("src/input/read_step_.f90", 3112): "NG-STEP-136",
        ("src/input/read_step_.f90", 3161): "NG-STEP-137",
        ("src/main.f90", 1301): "NG-IC-112",
        ("src/main.f90", 1330): "NG-IC-113",
    }
    lines = {(m["file"], m["line"]) for m in cat.load().messages()}
    for (file, line), rule in cases.items():
        assert (file, line) in lines, (file, line)
        assert rule in rules_for_source(file, line), (file, line)
    # the generic checks of the private model and the never called SANISAND-MS checks are not listed
    assert ("src/materials/models/material_sanisand_ms_.f90", 1859) not in lines


# --------------------------------------------------------------------------------------- *PPP-stabilisation
@pytest.mark.parametrize(
    ("options", "row", "text"),
    [
        (["method=elementwise"], [1.0], 'unknown option "method"'),
        (["stiffness=elementwise"], [1.0], 'unknown value "elementwise"'),
        (["constant"], [1.0], 'unknown option "constant"'),
        ([], [1.0, 2.0], "f_max (second value of *PPP-stabilisation) is only used with stiffness = variable or mixed"),
        (["stiffness=mixed"], [1.0, 2.0, 3.0], "holds the coefficient c and"),
        ([], [-0.5], "must not be negative"),
        (["stiffness=variable"], [1.0, 0.5], "f_max of *PPP-stabilisation must not be smaller than 1"),
        ([], [], "needs a data line with the coefficient c"),
    ],
)
def test_ppp_stabilisation_rejected(options, row, text):
    d = _triangle("u3j3-solid")
    d.materials[0].add("*PPP-stabilisation", options=options, data=[row] if row else [])
    assert any(text in m for m in _messages(d, "NG-MAT-116")), _messages(d, "NG-MAT-116")


@pytest.mark.parametrize(
    ("options", "row"), [([], [0.5]), (["stiffness=variable"], [1.0, 3.0]), (["stiffness=mixed"], [2])]
)
def test_ppp_stabilisation_accepted(options, row):
    d = _triangle("u3j3-solid")
    d.materials[0].add("*PPP-stabilisation", options=options, data=[row])
    assert _ids(d, "NG-MAT-116", "NG-MAT-133") == []


def test_ppp_stabilisation_variable_only_for_u_j_elements():
    d = _triangle("u3pmean3-solid")
    d.materials[0].add("*PPP-stabilisation", options=["stiffness=variable"], data=[[1.0]])
    assert _messages(d, "NG-MAT-116") == [
        "material Sand: stiffness = variable of *PPP-stabilisation is only available for the u-J elements, not for "
        "u3pmean3-solid"
    ]
    # u3pmean3-hyper-solid no longer needs the keyword (alpha = 0 without it)
    assert _ids(_triangle("u3pmean3-hyper-solid"), "NG-MAT-116") == []


def test_ppp_stabilisation_large_coefficient_warns():
    d = _triangle("u3j3-solid")
    d.materials[0].add("*PPP-stabilisation", data=[[6.0]])
    found = [i for i in ng.validate(d) if i.id == "NG-MAT-133"]
    assert len(found) == 1 and found[0].severity == "warning" and "c = 6" in found[0].message


# ------------------------------------------------------------------------------- *FPL-stabilisation, *Damping
def test_fpl_stabilisation_and_damping_options():
    d = small_deck()
    d.materials[0].add("*FPL-stabilisation", options=["form=scalar"], data=[[1.0]])
    d.materials[0].add("*Damping", options=["mode=x"], data=[[0.1, 0.01]])
    found = {i.id: i for i in ng.validate(d) if i.id in ("NG-KW-010", "NG-KW-011")}
    assert "'form=scalar'" in found["NG-KW-010"].message and "known: formulation" in found["NG-KW-010"].message
    assert "'mode=x'" in found["NG-KW-011"].message and found["NG-KW-011"].severity == "warning"
    d = small_deck()
    d.materials[0].add("*FPL-stabilisation", options=["formulation=vector"], data=[[1.0]])
    d.materials[0].add("*Damping", options=["stiffness=secant"], data=[[0.1, 0.01]])
    assert len(_messages(d, "NG-KW-013")) == 2
    d = small_deck()
    d.materials[0].add("*FPL-stabilisation", options=["formulation=scalar"], data=[[1.0]])
    d.materials[0].add("*Damping", options=["stiffness=tangent"], data=[[0.1, 0.01]])
    assert _ids(d, "NG-KW-010", "NG-KW-011", "NG-KW-013") == []


# ------------------------------------------------------------------------------------------- *Dsload, type=
def _dsload(*options: str, label: str = "P", keyword: str = "*Dsload") -> ng.Deck:
    d = small_deck()
    d.mesh.add_surface("Top_s", [("Soil", "S3")])
    d.steps[0].add(
        keyword, options=["ramp", *options], data=[["Top_s" if keyword == "*Dsload" else "Soil", label, 1.0]]
    )
    return d


def test_dsload_type_accepted():
    for value in ("follower", "conservative"):
        assert _ids(_dsload(f"type={value}"), "NG-LOAD-116", "NG-KW-010", "NG-KW-013") == []


def test_dsload_type_rejected():
    assert _ids(_dsload("type=dead"), "NG-LOAD-116", "NG-KW-013") == ["NG-KW-013"]
    assert _messages(_dsload("type=follower", label="HP"), "NG-LOAD-116") == [
        "step Load: *Dsload Top_s, HP: the option type= is only available for the load types P, T, X, Y and Z"
    ]
    assert _messages(_dsload("type=follower", keyword="*Dload"), "NG-LOAD-116") == [
        "step Load: the option type= is only available for *Dsload, not for *Dload"
    ]


def test_dsload_spring_table_in_lower_case():
    d = small_deck()
    d.mesh.add_surface("Base_s", [("Soil", "S1")])
    d.steps[0].add("*Dsload", data=[["Base_s", "spring-ground-y-tabular", "Springs.txt"]])
    found = [i for i in ng.validate(d) if i.id == "NG-LOAD-117"]
    assert len(found) == 1 and found[0].severity == "warning" and "'springs.txt'" in found[0].message


def test_compliant_base_not_on_3d_u_p_p_elements():
    d = small_deck()
    d.mesh.blocks[0].type = "u20pp8"
    d.mesh.add_surface("Base_s", [("Soil", "S1")])
    d.steps[0].add("*Dsload", data=[["Base_s", "spring-ground-z", 1.0e4]])
    assert _messages(d, "NG-LOAD-118") == [
        "step Load: *Dsload Base_s, spring-ground-z: compliant base boundaries and ground springs are not available "
        "for u20pp8 elements"
    ]


# --------------------------------------------------------------------------------------- *Contact integration
def _contact(pair_options, integrations=(), before: bool = True) -> ng.Deck:
    d = small_deck()
    d.mesh.add_surface("Slave", [("Soil", "S1")])
    d.mesh.add_surface("Master", [("Soil", "S3")])
    d.keywords.append(
        Keyword.make("*Interaction", options=[("name", "Int")], children=[Keyword.make("*Normal", data=[[1e6]])])
    )
    defs = [Keyword.make("*Contact integration", options=o, data=rows) for o, rows in integrations]
    pair = Keyword.make("*Contact pair", options=["interaction=Int", *pair_options], data=[["Slave", "Master"]])
    d.keywords.extend([*defs, pair] if before else [pair, *defs])
    return d


CI = ("NG-CONT-135", "NG-CONT-136", "NG-CONT-137")
EDGES = (["name=Edges"], [["quad-lin", "gauss", 3], ["tri-quad", "newton-cotes", 3]])


def test_contact_integration_accepted():
    d = _contact(["discretisation=IPS", "integration=Edges", "sliding distance=0.1"], [EDGES])
    assert _ids(d, *CI) == []
    assert _ids(_contact(["discretisation=IPS", "sliding distance", "nigp=20"]), *CI) == []


@pytest.mark.parametrize(
    ("options", "rows", "text"),
    [
        (["name=E", "x"], [["quad-lin", "gauss", 2]], "unknown option 'x' of *Contact integration"),
        ([], [["quad-lin", "gauss", 2]], "needs the name of the definition"),
        (["name=E"], [], "needs at least one data line"),
        (["name=E"], [["quad-lin", "gauss"]], "needs the element type, the integration rule and the number"),
        (
            ["name=E"],
            [["wedge-lin", "gauss", 2]],
            "unknown element type wedge-lin (available in this analysis: tri-lin",
        ),
        (["name=E"], [["hex-lin", "gauss", 4]], "the element type hex-lin does not exist in a 2D analysis"),
        (["name=E"], [["quad-lin", "gauss", 2], ["quad-lin", "gauss", 3]], "quad-lin is given more than once"),
        (["name=E"], [["quad-lin", "gauss", "two"]], "the number of integration points two of quad-lin is not a"),
        (["name=E"], [["quad-lin", "gauss", 13]], "gauss with 13 integration points is not available for the faces"),
    ],
)
def test_contact_integration_rejected(options, rows, text):
    d = _contact(["discretisation=IPS"], [(options, rows)])
    assert any(text in m for m in _messages(d, "NG-CONT-135")), _messages(d, "NG-CONT-135")


def test_contact_integration_rules_of_the_faces_in_the_message():
    d = _contact(["discretisation=IPS"], [(["name=E"], [["quad-lin", "lumped", 2]])])
    assert _messages(d, "NG-CONT-135")[0].endswith(
        "available rules (numbers of points): gauss (1-12, 20), newton-cotes (3)"
    )


def test_contact_pair_integration_option_rejected():
    found = _messages(_contact(["discretisation=NTS", "integration=Edges", "nigp=3"], [EDGES]), "NG-CONT-136")
    assert found == [
        "*Contact pair, integration=edges is only available for discretisation=IPS",
        "*Contact pair, integration=edges: the options nigp and integration= cannot be combined (the number of "
        "integration points is given in the *Contact integration)",
    ]
    late = _messages(_contact(["discretisation=IPS", "integration=Edges"], [EDGES], before=False), "NG-CONT-136")
    assert late == [
        "*Contact pair, integration=edges: the integration is not defined or defined after the contact pair "
        "(*Contact integration, name=edges)"
    ]


def test_contact_pair_nigp():
    assert _messages(_contact(["discretisation=IPS", "nigp=13"]), "NG-CONT-136") == [
        "*Contact pair: nigp=13 is not available for discretisation=IPS; in 2D only 1-12, 20 integration points are "
        "available"
    ]
    assert _ids(_contact(["discretisation=NTS", "nigp=13"]), "NG-CONT-136") == []


def test_contact_pair_sliding_distance():
    assert _messages(_contact(["discretisation=NTS", "sliding distance"]), "NG-CONT-137") == [
        "*Contact pair: the option sliding distance is only available for discretisation=IPS"
    ]
    assert _messages(_contact(["discretisation=IPS", "sliding distance=-1"]), "NG-CONT-137") == [
        "*Contact pair: the value -1 of the option sliding distance must not be negative"
    ]


def test_merged_pairs_need_the_same_integration():
    d = _contact(["discretisation=IPS", "integration=Edges"], [EDGES])
    d.mesh.add_surface("Slave-b", [("Soil", "S2")])
    d.mesh.add_surface("Master-b", [("Soil", "S4")])
    d.keywords.append(
        Keyword.make("*Contact pair", options=["interaction=Int", "discretisation=IPS"], data=[["Slave-b", "Master-b"]])
    )
    assert _messages(d, "NG-CONT-138") == [
        "IPS contact pair Slave-b, Master-b shares slave nodes with the pair Slave, Master and is merged into it, but "
        "refers to another *Contact integration (none instead of edges); give both pairs the same option integration="
    ]


def test_ips_contact_output():
    d = _contact(["discretisation=IPS"])
    d.steps[0].add(
        "*Output",
        options=["field", "vtk"],
        children=[
            Keyword.make("*Node output", data=[["u", "contact_sdv"]]),
            Keyword.make("*Element output", data=[["s", "contact_diagnostic"]]),
        ],
    )
    found = _messages(d, "NG-OUT-105")
    assert len(found) == 2 and "contact_sdv is not available for contact pairs with discretisation=IPS" in found[0]
    assert "(surfaces Slave, Master)" in found[1]
    assert _ids(_contact(["discretisation=NTS"]), "NG-OUT-105") == []


# ------------------------------------------------------------------------------------- materials
def test_relative_permeability_table():
    def deck(rows) -> ng.Deck:
        d = small_deck()
        d.materials[0].phases = 3
        d.materials[0].add("*Relative permeability", value="tabular", data=rows)
        return d

    assert _ids(deck([[0, 1e-4, 1], [0.5, 0.1, 0.2], [1, 1, 1e-3]]), "NG-MAT-134", "NG-KW-013", "NG-MAT-109") == []
    assert _messages(deck([[0, 1e-4, 1]]), "NG-MAT-134") == [
        "material Sand: *Relative permeability=tabular needs at least two data lines (Se, k^w, k^a)"
    ]
    found = _messages(deck([[0.1, 0.0, 1.0], [0.5, 0.1, 0.2], [0.9, 0.05, 0.3]]), "NG-MAT-134")
    assert len(found) == 3
    assert "strictly increasing order from Se = 0" in found[0] and "greater than zero and at most one" in found[1]
    assert "k^w must not decrease and k^a must not increase" in found[2]


def test_sanisand_ms_parameters():
    d = small_deck()
    d.materials[0].set_mechanical("sanisand-ms", GOOD_MS)
    assert _ids(d, "NG-MAT-135", "NG-MAT-003") == []
    bad = list(GOOD_MS)
    bad[6], bad[8], bad[17] = 2.0, 0.5, 1.0
    d.materials[0].set_mechanical("sanisand-ms", bad)
    found = [i for i in ng.validate(d) if i.id == "NG-MAT-135"]
    assert [f.severity for f in found] == ["warning"] * 3
    assert [f.message.split(":")[1].strip() for f in found] == [
        "SANISAND-MS p7 = 2",
        "SANISAND-MS p9 = 0.5",
        "SANISAND-MS p18 = 1",
    ]


# ------------------------------------------------------------------------------------- steps
def test_pfem_write_history_and_units():
    d = small_deck()
    d.steps.append(ng.Step(name="Two", procedure=Keyword.make("*Static", data=[[0.1, 1.0, 1e-5, 0.5]])))
    d.steps[0].add("*PFEM write", options=["history=deformation gradient"], data=[["Soil", "material=Sand"]])
    d.steps[1].add("*PFEM write", options=["history=hencky"], data=[["Soil", "x=1"], ["Soil", "a", "b"]])
    assert _messages(d, "NG-STEP-136") == [
        "step Two: *Pfem write, history=hencky differs from history=deformationgradient of step Load; the transfer of "
        "the deformation history must be the same for all remeshings",
        "step Two: *Pfem write: unknown option 'x=1' of the remeshing unit Soil; only the name of the element set is "
        "expected",
        "step Two: *Pfem write: wrong number of arguments in the remeshing unit Soil, a, b (element set only)",
    ]
    found = [i for i in ng.validate(d) if i.id == "NG-STEP-137"]
    assert len(found) == 1 and found[0].severity == "warning" and "material=sand" in found[0].message
    assert _ids(d, "NG-KW-013") == []


def test_dynamic_initial_is_an_error():
    d = small_deck()
    d.steps[0].procedure = Keyword.make(
        "*Dynamic", options=["initial"], data=[[0.01, 1.0, 1e-5, 0.01]], children=[Keyword.make("*HHT", value="-0.1")]
    )
    assert _ids(d, "NG-STEP-138") == ["NG-STEP-138"]
    d.steps[0].procedure.options = []
    assert _ids(d, "NG-STEP-138") == []


def _dynamic(acceleration: bool = True, alpha: str | None = "-0.1", etype: str = "u4-solid") -> ng.Deck:
    d = small_deck()
    d.mesh.blocks[0].type = etype
    kind = "acceleration" if acceleration else "velocity"
    d.keywords.append(Keyword.make("*Initial conditions", options=[("type", kind)], data=[["Top", "u2", 1.0]]))
    children = [Keyword.make("*HHT", value=alpha) if alpha is not None else Keyword.make("*BWE")]
    d.steps[0].procedure = Keyword.make("*Dynamic", data=[[0.01, 1.0, 1e-5, 0.01]], children=children)
    return d


def test_initial_kinematics_need_an_implicit_dynamic_step():
    d = _dynamic(acceleration=False)
    d.steps.insert(0, ng.Step(name="Expl", procedure=Keyword.make("*Explicit dynamic", data=[[1e-4, 1.0]])))
    assert _messages(d, "NG-IC-111") == [
        "step Expl: initial velocity require an implicit *Dynamic step; explicit and mixed time integration are not "
        "supported for these initial conditions"
    ]
    assert _ids(_dynamic(acceleration=False), "NG-IC-111") == []


def test_initial_acceleration_with_hht():
    d = _dynamic(etype="u4j4-solid")
    d.steps[0].add("*Modify", options=["amplitude=A"], data=[["Soil", "1", 1.0]])
    found = _messages(d, "NG-IC-112")
    assert len(found) == 2
    assert "can not be evaluated with *Modify in the same step" in found[0]
    assert "for elements with the degree of freedom J in the first step" in found[1]
    assert _ids(_dynamic(alpha=None, etype="u4j4-solid"), "NG-IC-112") == []  # backward Euler: alpha = 0
    assert _ids(_dynamic(acceleration=False, etype="u4j4-solid"), "NG-IC-112") == []


def test_initial_acceleration_with_contact_warns():
    d = _dynamic()
    d.mesh.add_surface("Slave", [("Soil", "S1")])
    d.mesh.add_surface("Master", [("Soil", "S3")])
    d.keywords.append(
        Keyword.make("*Contact pair", options=["interaction=Int", "discretisation=IPS"], data=[["Slave", "Master"]])
    )
    found = [i for i in ng.validate(d) if i.id == "NG-IC-113"]
    assert len(found) == 1 and found[0].severity == "warning" and "no forces of contact pairs" in found[0].message
    assert _ids(_dynamic(), "NG-IC-113") == []
