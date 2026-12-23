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
# 10.12.2026, J. Machacek - Initial version
# 21.12.2026, J. Machacek - Update checked source lines and structural load coverage
# 23.12.2026, J. Machacek - Lines and numbers of messages of numgeo-src 38dbaf8
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""numgeo-src d4f4389 (10.12.2026): numgeo chooses the integration of the faces of IPS contact pairs itself; options
of ``*Contact pair`` of numgeo-src 03d9a10 (07.12.2026).

* ``*Contact integration`` and the option ``integration=`` of ``*Contact pair`` are removed: numgeo stops with
  "numgeo chooses the integration of the contact faces itself." (NG-CONT-135, NG-CONT-136);
* ``nigp`` of ``*Contact pair`` (IPS) in 2D and 3D, with the numbers allowed for the faces of both surfaces
  (NG-CONT-136): edges of linear 2D elements 2 to 7, of quadratic 2D elements 3 to 7; faces of 4-node tetrahedra
  3, 6, 7, of 10-node tetrahedra 6, 7, of 8-node hexahedra 4, 9, of 20- and 27-node hexahedra 9;
* merged IPS pairs need the same ``nigp`` in 3D (NG-CONT-138);
* NG-MESH-102 (20-node hexahedra with contact) only for pairs that are not IPS;
* ``allocation=nearest|all|<radius>`` of ``*Contact pair`` (IPS; NG-CONT-137, merged pairs NG-CONT-139); ``nlgeom``
  and ``sliding distance`` of ``*Contact pair`` are removed (NG-KW-010 says what to write instead);
* the messages of these rules with the lines of numgeo-src d4f4389.
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

import pytest

import pynumgeo as ng
from conftest import small_deck
from pynumgeo import catalogue as cat
from pynumgeo.deck import Keyword
from pynumgeo.io.reader import parse_text
from pynumgeo.solver.messages import classify, rules_for_source

NODES = {"u4-solid-3d": 4, "u10-solid-3d": 10, "u8-solid-3d": 8, "u20-solid": 20, "u27-solid": 27}


def _ids(deck: ng.Deck, *rules: str) -> list[str]:
    return [i.id for i in ng.validate(deck) if i.id in rules]


def _messages(deck: ng.Deck, rule: str) -> list[str]:
    return [i.message for i in ng.validate(deck) if i.id == rule]


def _interaction() -> Keyword:
    return Keyword.make("*Interaction", options=[("name", "Int")], children=[Keyword.make("*Normal", data=[[1e6]])])


def _pair(*options: str, data=(("Slave", "Master"),)) -> Keyword:
    return Keyword.make("*Contact pair", options=["interaction=Int", *options], data=[list(r) for r in data])


def _solid(*etypes: str) -> ng.Deck:
    """One element per type (element sets E1, E2, ...), surfaces Slave (face S1 of the first element) and Master
    (face S2 of the last element)."""
    d = ng.Deck()
    m = ng.Material(name="Sand", phases=1)
    m.set_mechanical("linear_elasticity", [1.0e4, 0.3])
    m.add("*Density", data=[[2.0]])
    d.materials.append(m)
    for k, etype in enumerate(etypes, 1):
        n = NODES[etype]
        labels = d.mesh.add_nodes([[float(i), float(k), float(i * i)] for i in range(n)])
        d.mesh.add_elements(etype, [labels.tolist()])
        d.mesh.add_elset(f"E{k}", [k])
        d.assign(f"E{k}", "Sand")
    d.mesh.add_surface("Slave", [("E1", "S1")])
    d.mesh.add_surface("Master", [(f"E{len(etypes)}", "S2")])
    d.keywords.append(_interaction())
    st = ng.Step(name="Load", procedure=Keyword.make("*Static", data=[[0.1, 1.0, 1e-5, 0.5]]))
    d.steps.append(st)
    return d


def _plane(etype: str = "u4-solid") -> ng.Deck:
    d = small_deck()
    if etype != "u4-solid":
        d = ng.Deck()
        labels = d.mesh.add_nodes(
            [[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0], [0.5, 0], [1, 0.5], [0.5, 1], [0, 0.5]]
        )
        d.mesh.add_elements(etype, [labels.tolist()])
        d.mesh.add_elset("Soil", [1])
        m = ng.Material(name="Sand", phases=1)
        m.set_mechanical("linear_elasticity", [1.0e4, 0.3])
        d.materials.append(m)
        d.assign("Soil", "Sand")
    d.mesh.add_surface("Slave", [("Soil", "S1")])
    d.mesh.add_surface("Master", [("Soil", "S3")])
    d.keywords.append(_interaction())
    return d


# ------------------------------------------------------------------------------------------------------- catalogue
def test_catalogue_without_contact_integration():
    with pytest.raises(KeyError):
        cat.keyword("*Contact integration")
    pair = cat.keyword("*Contact pair")
    assert pair.option("INTEGRATION") is None
    assert "numgeo chooses the integration of the contact faces itself" in pair.option("NIGP").notes


# ------------------------------------------------------------------------------------- removed keyword and option
def test_contact_integration_keyword_removed():
    d = _plane()
    d.keywords.append(Keyword.make("*Contact integration", options=["name=E"], data=[["quad-lin", "gauss", 3]]))
    d.keywords.append(_pair("discretisation=IPS"))
    assert _messages(d, "NG-CONT-135") == [
        "*Contact integration is not read any more: numgeo chooses the integration of the contact faces itself "
        "(remove the keyword; nigp of *Contact pair selects the number of integration points)"
    ]
    assert _ids(d, "NG-KW-001", "NG-KW-012", "NG-KW-020", "NG-KW-021") == []


def test_reader_reports_the_removed_keyword():
    from pynumgeo.io.reader import parse_text

    res = parse_text("*Contact integration, name=E\nquad-lin, gauss, 3\n")
    assert [(i.id, i.message) for i in res.issues] == [
        (
            "NG-READ-INPUT-001",
            "*CONTACTINTEGRATION is not read any more: numgeo chooses the integration of the contact faces itself.",
        )
    ]
    assert res.deck.keywords[0].data == [["quad-lin", "gauss", 3]]


def test_contact_pair_integration_option_removed():
    d = _plane()
    d.keywords.append(_pair("discretisation=IPS", "integration=E"))
    assert _messages(d, "NG-CONT-136") == [
        "*Contact pair: the option integration= is not read any more: numgeo chooses the integration of the contact "
        "faces itself (nigp selects the number of integration points)"
    ]
    assert _ids(d, "NG-KW-010", "NG-KW-011") == []


# ------------------------------------------------------------------------------------------------- nigp in 3D
@pytest.mark.parametrize(
    ("etype", "allowed", "refused", "text"),
    [
        ("u4-solid-3d", 7, 4, "4-node tetrahedra; allowed: 3, 6, 7"),
        ("u10-solid-3d", 6, 3, "10-node tetrahedra; allowed: 6, 7"),
        ("u8-solid-3d", 9, 6, "8-node hexahedra; allowed: 4, 9"),
        ("u20-solid", 9, 8, "20-node hexahedra; allowed: 9"),
        ("u27-solid", 9, 4, "27-node hexahedra; allowed: 9"),
    ],
)
def test_nigp_3d_per_face_type(etype, allowed, refused, text):
    d = _solid(etype)
    d.keywords.append(_pair("discretisation=IPS", f"nigp={allowed}"))
    assert _ids(d, "NG-CONT-136") == []
    d = _solid(etype)
    d.keywords.append(_pair("discretisation=IPS", f"nigp={refused}"))
    assert _messages(d, "NG-CONT-136") == [
        f"nigp={refused} of the contact pair Slave, Master is not allowed for the faces of {text}"
    ]


def test_nigp_3d_without_option_and_converted_20_node_elements():
    d = _solid("u20-solid")
    d.keywords.append(_pair("discretisation=IPS"))
    assert _ids(d, "NG-CONT-136") == []
    d = _solid("u20-solid")
    d.mesh.blocks[0].options.append(("BI-QUADRATIC", None))
    d.keywords.append(_pair("discretisation=IPS", "nigp=4"))
    assert _messages(d, "NG-CONT-136") == [
        "nigp=4 of the contact pair Slave, Master is not allowed for the faces of 27-node hexahedra; allowed: 9"
    ]


def test_nigp_3d_both_surfaces_count():
    d = _solid("u4-solid-3d", "u10-solid-3d")
    d.keywords.append(_pair("discretisation=IPS", "nigp=3"))
    assert _messages(d, "NG-CONT-136") == [
        "nigp=3 of the contact pair Slave, Master is not allowed for the faces of 10-node tetrahedra; allowed: 6, 7"
    ]
    d = _solid("u4-solid-3d", "u8-solid-3d")
    d.keywords.append(_pair("discretisation=IPS", "nigp=3"))
    assert _messages(d, "NG-CONT-136") == [
        "nigp=3 of the contact pair Slave, Master: the pair has faces of tetrahedra and of hexahedra, for which no "
        "number of integration points is allowed in common; leave nigp out"
    ]


def test_nigp_3d_only_ips_and_positive():
    d = _solid("u8-solid-3d")
    d.keywords.append(_pair("discretisation=NTN", "nigp=4"))
    assert _messages(d, "NG-CONT-136") == [
        "*Contact pair: the option nigp is only available for discretisation=IPS in 3D analyses"
    ]
    d = _solid("u8-solid-3d")
    d.keywords.append(_pair("discretisation=IPS", "nigp=0"))
    assert _messages(d, "NG-CONT-136") == [
        "*Contact pair: the number of integration points nigp=0 is not a positive integer"
    ]


def test_nigp_3d_node_surface_checked_against_the_dimension():
    d = _solid("u8-solid-3d")
    d.mesh.add_nset("Top", [1, 2, 3])
    d.mesh.add_surface("Nodes", [("Top",)], type="node")
    d.keywords.append(_pair("discretisation=IPS", "nigp=5", data=[("Slave", "Nodes")]))
    assert _messages(d, "NG-CONT-136") == [
        "nigp=5 of the contact pair Slave, Nodes is not allowed for the faces of any element type of a 3D analysis; "
        "allowed: 3, 4, 6, 7, 9"
    ]


# ------------------------------------------------------------------------------------------------- nigp in 2D
def test_nigp_2d_linear_edges():
    d = _plane()
    d.keywords.append(_pair("discretisation=IPS", "nigp=12"))
    assert _ids(d, "NG-CONT-136") == []
    d = _plane()
    d.keywords.append(_pair("discretisation=IPS", "nigp=13"))
    assert _messages(d, "NG-CONT-136") == [
        "nigp=13 of the contact pair Slave, Master is not allowed for the faces of linear 2D elements; allowed: 2, 3, "
        "4, 5, 6, 7, 8, 9, 10, 11, 12, 20"
    ]


def test_nigp_2d_quadratic_edges():
    d = _plane("u8-solid")
    d.keywords.append(_pair("discretisation=IPS", "nigp=3"))
    assert _ids(d, "NG-CONT-136") == []
    d = _plane("u8-solid")
    d.keywords.append(_pair("discretisation=IPS", "nigp=2"))
    assert _messages(d, "NG-CONT-136") == [
        "nigp=2 of the contact pair Slave, Master is not allowed for the faces of quadratic 2D elements; allowed: 3, "
        "4, 5, 6, 7, 8, 9, 10, 11, 12, 20"
    ]


# ------------------------------------------------------------------------------------------------- merged pairs
def _merged(*first: str) -> ng.Deck:
    d = _solid("u8-solid-3d")
    d.mesh.add_surface("Slave-b", [("E1", "S3")])
    d.mesh.add_surface("Master-b", [("E1", "S4")])
    d.keywords.append(_pair("discretisation=IPS", *first))
    d.keywords.append(_pair("discretisation=IPS", data=[("Slave-b", "Master-b")]))
    return d


def test_merged_pairs_need_the_same_nigp_in_3d():
    assert _messages(_merged("nigp=9"), "NG-CONT-138") == [
        "IPS contact pair Slave-b, Master-b shares slave nodes with the pair Slave, Master and is merged into it, but "
        "has another option nigp (none instead of 9); give both pairs the same nigp or leave it out in both"
    ]
    assert _ids(_merged(), "NG-CONT-138") == []


# ------------------------------------------------------------------------------------------------- NG-MESH-102
def test_20_node_elements_with_ips_contact_need_no_conversion():
    d = _solid("u20-solid")
    d.keywords.append(_pair("discretisation=IPS"))
    assert _ids(d, "NG-MESH-102") == []
    d = _solid("u20-solid")
    d.keywords.append(_pair("discretisation=element mortar"))
    assert _ids(d, "NG-MESH-102") == ["NG-MESH-102"]


# ------------------------------------------------------------------------------- options of *Contact pair (03d9a10)
def test_catalogue_allocation_instead_of_nlgeom_and_sliding_distance():
    pair = cat.keyword("*Contact pair")
    assert pair.option("NLGEOM") is None and pair.option("SLIDINGDISTANCE") is None
    allocation = pair.option("ALLOCATION")
    assert allocation.values == ("NEAREST", "ALL") and allocation.default == "NEAREST"
    assert allocation.source["line"] == 199 and allocation.source["routine"] == "read_contact_pairing"


@pytest.mark.parametrize("value", ["nearest", "all", "0", "2.1"])
def test_allocation_accepted(value):
    d = _plane()
    d.keywords.append(_pair("discretisation=IPS", f"allocation={value}"))
    assert _ids(d, "NG-CONT-137", "NG-KW-010", "NG-KW-013", "NG-KW-014") == []


@pytest.mark.parametrize(
    ("options", "text"),
    [
        (("discretisation=IPS", "allocation="), "the option allocation requires a value: nearest, all or a radius"),
        (("discretisation=IPS", "allocation=far"), "the value 'far' of the option allocation is not valid"),
        (("discretisation=IPS", "allocation=-0.5"), "the radius -0.5 of the option allocation must not be negative"),
        (("discretisation=NTS", "allocation=all"), "the option allocation is only available for discretisation=IPS"),
    ],
)
def test_allocation_rejected(options, text):
    d = _plane()
    d.keywords.append(_pair(*options))
    assert [m for m in _messages(d, "NG-CONT-137") if text in m], _messages(d, "NG-CONT-137")


def test_merged_pairs_with_different_allocation():
    d = _solid("u8-solid-3d")
    d.mesh.add_surface("Slave-b", [("E1", "S3")])
    d.mesh.add_surface("Master-b", [("E1", "S4")])
    d.keywords.append(_pair("discretisation=IPS", "allocation=all"))
    d.keywords.append(_pair("discretisation=IPS", data=[("Slave-b", "Master-b")]))
    assert _messages(d, "NG-CONT-139") == [
        "IPS contact pair Slave-b, Master-b shares slave nodes with the pair Slave, Master and is merged into it, but "
        "has another option allocation; the merged pair uses the widest (all before the largest radius before nearest)"
    ]


DECK = """*Node
1, 0., 0.
2, 1., 0.
3, 1., 1.
4, 0., 1.
*Element, type=u4-solid
1, 1, 2, 3, 4
*Elset, elset=Soil
1
*Surface, name=A
Soil, S1
*Surface, name=B
Soil, S3
*Interaction, name=Int
*Normal
1e6
*Contact pair, interaction=Int, discretisation=IPS, {option}
A, B
*Step, name=Load, nlgeom
*Static
0.1, 1., 1e-5, 0.5
*End step
"""


@pytest.mark.parametrize(
    ("option", "text"),
    [
        ("nlgeom", "the option nlgeom of *Contact pair was removed in numgeo-src 03d9a10"),
        ("sliding distance", "write allocation=nearest for sliding distance without value"),
        ("sliding distance=0.5", "allocation=<d> for sliding distance=<d>"),
    ],
)
def test_removed_pair_options_say_what_to_write(option, text):
    found = [
        i
        for i in ng.validate(parse_text(DECK.format(option=option)).deck)
        if "nlgeom" in i.message.lower() or "sliding distance" in i.message.lower()
    ]
    assert [i.id for i in found] == ["NG-KW-010"], [i.message for i in found]
    assert text in found[0].message and "numgeo stops" in found[0].message


def test_nlgeom_of_the_step_is_untouched():
    deck = parse_text(DECK.format(option="allocation=nearest")).deck
    assert [i.message for i in ng.validate(deck) if "nlgeom" in i.message.lower()] == []


# ------------------------------------------------------------------------------------- messages of numgeo-src d4f4389
@pytest.mark.parametrize(
    ("text", "message_id", "rule"),
    [
        (
            "NIGP=8 of the contact pair A, B is not allowed for the faces of 20-node hexahedra; allowed: 9.",
            "src/contacts/contact_ips_library_.f90:658",
            "NG-CONT-136",
        ),
        (
            "NIGP=3 of the contact pair A, B: the pair has faces of tetrahedra and of hexahedra, for which no number "
            "of integration points is allowed in common; leave NIGP out.",
            "src/contacts/contact_ips_library_.f90:642",
            "NG-CONT-136",
        ),
        (
            "The option NIGP of *CONTACTPAIRING is only available for DISCRETISATION=IPS in 3D analyses.",
            "src/input/read_contact_pairing_.f90:279",
            "NG-CONT-136",
        ),
        (
            "The option ALLOCATION of *CONTACTPAIRING is only available for DISCRETISATION=IPS",
            "src/input/read_contact_pairing_.f90:236",
            "NG-CONT-137",
        ),
        (
            "The radius of the option ALLOCATION of *CONTACTPAIRING must not be negative.",
            "src/input/read_contact_pairing_.f90:218",
            "NG-CONT-137",
        ),
    ],
)
def test_messages_of_the_contact_rules(text, message_id, rule):
    m = classify(text, "error")
    assert m is not None and m.message_id == message_id
    assert rule in rules_for_source(m.file, m.line)


def test_message_of_the_removed_keyword_and_option():
    m = classify("numgeo chooses the integration of the contact faces itself.", "error")
    assert m is not None
    assert set(m.candidates) == {"src/input/read_input.f90:430", "src/input/read_contact_pairing_.f90:114"}
    assert {"NG-CONT-135", "NG-CONT-136"} <= {r for c in m.candidates for r in rules_for_source(*_split(c))}


def test_messages_of_removed_options_are_gone():
    templates = [m["template"] for m in cat.load().messages() if m["template"]]
    assert not [t for t in templates if "SLIDING DISTANCE" in t or "*CONTACT INTEGRATION" in t]
    m = classify("Unknown option NLGEOM for *CONTACTPAIRING keyword.", "error")
    assert m is not None and m.message_id == "src/input/read_contact_pairing_.f90:308"


def _split(message_id: str) -> tuple[str, int]:
    file, _, line = message_id.rpartition(":")
    return file, int(line)


@pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="set NUMGEO_SRC")
@pytest.mark.source
def test_entries_of_this_update_match_the_source():
    """The new messages and the option entries of *Contact pair cite lines of numgeo-src 38dbaf8."""
    root = Path(os.environ["NUMGEO_SRC"])
    ids = {
        "src/input/read_contact_pairing_.f90": (114, 207, 212, 218, 236, 279, 283),
        "src/input/read_input.f90": (430,),
        "src/contacts/contact_.f90": (296, 303, 351, 2556, 4219),
        "src/contacts/contact_ips_library_.f90": (642, 658),
    }
    entries = [m for m in cat.load().messages() if m["line"] in ids.get(m["file"], ())]
    assert len(entries) == 15
    for o in cat.keyword("*Contact pair").raw["options"]:
        entries += [o[k] for k in ("source", "default_source") if o.get(k)]
    for e in entries:
        line = (root / e["file"]).read_text(encoding="latin-1").splitlines()[e["line"] - 1]
        assert hashlib.sha256(line.strip().encode()).hexdigest()[:16] == e["anchor"], e
