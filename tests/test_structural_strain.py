# author: Jan Machacek, jan-machacek@outlook.com
# 21.12.2026, J. Machacek - Signed strain, jacking and deck round trips
# 22.12.2026, J. Machacek - Volumetric contraction of solid elements
"""Structural load API and validation of manually written cards."""

import pytest

import pynumgeo as ng
from pynumgeo.deck import Keyword
from pynumgeo.io.reader import parse_text
from pynumgeo.solver.messages import classify, rules_for_source


def make(kind="u2-truss"):
    deck = ng.Deck()
    deck.mesh.add_nodes([[0, 0, 0], [4, 0, 0], [2, 0, 0], [2, 1, 0]])
    deck.mesh.add_elements(kind, [list(range(1, int(kind[1]) + 1))])
    deck.mesh.add_elset("Bar", [1])
    deck.mesh.add_elset("Alias", [1])
    deck.steps.append(ng.Step(name="Load", procedure=Keyword.make("*Static", data=[[1, 1, 0.1, 1]])))
    return deck


def errors(deck):
    return [i.message for i in ng.validate(deck) if i.id == "NG-LOAD-120"]


@pytest.mark.parametrize("kind", [f"u{n}-{k}{s}" for n in (2, 3) for k in ("beam", "truss") for s in ("", "-3d")])
@pytest.mark.parametrize("fraction", [0.0025, -0.0025])
def test_axial(kind, fraction):
    deck = make(kind)
    step = deck.steps[0]
    kw = step.contraction("Bar", fraction)
    assert kw.data == [["Bar", "CONTRACTION", "AXIAL", fraction]] and kw.has_option("ramp")
    assert not errors(deck)
    assert parse_text(ng.write_text(deck)).deck.steps[0].items == step.items


@pytest.mark.parametrize("axis", ["X", "y", "Z"])
def test_shell(axis):
    deck = make("u4-shell")
    kw = deck.steps[0].contraction("Bar", -0.003, axis=axis, gradient=0.001, datum=1.5, amplitude="Ramp")
    assert kw.data == [["Bar", "CONTRACTION", axis.upper(), -0.003, 0.001, 1.5]]
    assert kw.option("amplitude") == "Ramp"
    assert not errors(deck)
    assert parse_text(ng.write_text(deck)).deck.steps[0].items == [kw]


@pytest.mark.parametrize("force_first", [False, True])
def test_force_control(force_first):
    deck = make("u3-truss-3d")
    step = deck.steps[0]
    kw = step.tendon_prestress("Bar", 50)
    assert ng.catalogue.keyword(kw.keyword, "step").display == "*Tendon prestress"
    assert not errors(deck)
    assert parse_text(ng.write_text(deck)).deck.steps[0].items == [kw]
    step.contraction("Alias", 0.001)
    if not force_first:
        step.items.reverse()
    assert "overlap" in errors(deck)[0]


@pytest.mark.parametrize("value", [float("inf"), float("nan"), -2, 0, False])
def test_bad_target(value):
    deck = make()
    step = deck.steps[0]
    with pytest.raises(ValueError):
        step.tendon_prestress("Bar", value)
    if value != 0 or isinstance(value, bool):
        with pytest.raises(ValueError):
            step.contraction("Bar", value)
    assert not step.items


@pytest.mark.parametrize(
    "kw,row",
    [
        ("*Tendon prestress", ["Bar", 0]),
        ("*Tendon prestress", ["Bar", 1, 2]),
        ("*Tendon prestress", ["Bad", 1]),
        ("*Dsload", ["Bar", "CONTRACTION", "AXIAL", 0.01]),
        ("*Dload", ["Bar", "CONTRACTION", "AXIAL", 1]),
        ("*Dload", ["Bar", "CONTRACTION", "AXIAL", 0.01, 0, 0]),
        ("*Dload", ["Bar", "CONTRACTION", "X", 0.01]),
        ("*Dload", ["Bar", "CONTRACTION", "AXIAL", "NaN"]),
        ("*Dload", ["Bar", "CONTRACTION"]),
    ],
)
def test_raw_cards(kw, row):
    deck = make()
    deck.steps[0].add(kw, data=[row])
    assert errors(deck)


def test_tendon_restrictions():
    deck = make("u2-beam")
    deck.steps[0].tendon_prestress("Bar", 50)
    assert errors(deck)
    deck = make()
    step = deck.steps[0]
    step.tendon_prestress("Bar", 50)
    step.tendon_prestress("Alias", 50)
    assert "duplicate" in errors(deck)[0]
    step.items.pop()
    step.nlgeom = True
    assert errors(deck)


def test_bad_axis_and_application():
    step = make().steps[0]
    for args in (dict(axis="T"), dict(axis="X", datum=2), dict(gradient=1, datum=2),
                 dict(application="hold"), dict(amplitude=""), dict(amplitude="A", application="instant")):
        with pytest.raises(ValueError):
            step.contraction("Bar", 0.01, **args)


def solid(kind="u4-solid"):
    deck = ng.Deck()
    deck.mesh.add_nodes([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]])
    deck.mesh.add_elements(kind, [[1, 2, 3, 4]])
    deck.mesh.add_elset("Grout", [1])
    deck.steps.append(ng.Step(name="Curing", procedure=Keyword.make("*Static", data=[[1, 1, 0.1, 1]])))
    return deck


@pytest.mark.parametrize("kind", ["u4-solid", "u4-solid-ax", "u4-solid-3d", "u4", "u4-ax"])
@pytest.mark.parametrize("nlgeom", [False, True])
def test_volumetric(kind, nlgeom):
    deck = solid(kind)
    step = deck.steps[0]
    step.nlgeom = nlgeom
    kw = step.contraction("Grout", -0.003, axis="volumetric")
    assert kw.data == [["Grout", "CONTRACTION", "VOLUMETRIC", -0.003]] and kw.has_option("ramp")
    assert not errors(deck)
    assert parse_text(ng.write_text(deck)).deck.steps[0].items == step.items


def test_volumetric_restrictions():
    deck = solid("u4p4-solid-sat")
    deck.steps[0].contraction("Grout", -0.003, axis="VOLUMETRIC")
    assert "single-phase continuum elements" in errors(deck)[0]
    deck = make()
    deck.steps[0].contraction("Bar", 0.001, axis="VOLUMETRIC")
    assert "single-phase continuum elements" in errors(deck)[0]
    deck = solid()
    deck.steps[0].contraction("Grout", 0.001)
    assert "beams or trusses" in errors(deck)[0]
    deck = solid()
    deck.steps[0].contraction("Grout", 0.001, axis="VOLUMETRIC")
    deck.steps[0].procedure = Keyword.make("*Dynamic", data=[[1, 1, 0.1, 1]])
    assert "*Static or *Transient" in errors(deck)[0]
    for row in (["Grout", "CONTRACTION", "VOLUMETRIC", 1], ["Grout", "CONTRACTION", "VOLUMETRIC", 0.1, 0, 0],
                ["Grout", "CONTRACTION", "VOLUMETRIC"]):
        deck = solid()
        deck.steps[0].add("*Dload", data=[row])
        assert "invalid CONTRACTION" in errors(deck)[0]
    with pytest.raises(ValueError):
        deck.steps[0].contraction("Grout", 0.001, axis="VOLUMETRIC", gradient=1.0, datum=0.0)


def test_volumetric_messages():
    m = classify("*DLOAD CONTRACTION, VOLUMETRIC requires a set of single-phase continuum elements (u and u-solid elements), "
                 "element set GROUT, element 12.", "error")
    assert m is not None and m.routine == "read_dload" and "NG-LOAD-120" in rules_for_source(m.file, m.line)
    m = classify("Invalid volumetric strain in *DLOAD CONTRACTION, VOLUMETRIC in step CURING. Use a fraction with magnitude "
                 "below one.", "error")
    assert m is not None and "NG-LOAD-120" in rules_for_source(m.file, m.line)
