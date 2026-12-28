# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#                                                pynumgeo
#                              Python API for the finite element code numgeo
#                                     Copyright (C) 2026 Jan Machacek
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# Author: Jan Machacek, jan-machacek@outlook.com
# date: 22.12.2026
#
# pynumgeo writes, checks and runs numgeo input files and reads numgeo results. It follows the
# development of numgeo: new developments in the numgeo source code are taken over into the API, and a
# CI pipeline tests every change.
#
# License: BSD-3-Clause, see LICENSE.
#
# History
# 22.12.2026, J. Machacek - Initial version
# 28.12.2026, J. Machacek - Truss, beam and shell elements, messages of the restart
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""``*Damping, type=Maxwell``: components of ``pynumgeo.damping``, round trip, rules, catalogue and messages."""

from __future__ import annotations

import hashlib
import math
import os
from pathlib import Path

import numpy as np
import pytest

import pynumgeo as ng
from conftest import small_deck
from pynumgeo import catalogue as cat
from pynumgeo.damping import MaxwellDamping, rayleigh_coefficients, rayleigh_ratio
from pynumgeo.solver.messages import classify

# Components for 0.5, 3.5 and 25 Hz of the FLAC documentation
FLAC = {
    0.005: (0.0039, 0.0029, 0.0041),
    0.01: (0.0080, 0.0060, 0.0085),
    0.02: (0.0160, 0.0120, 0.0180),
    0.03: (0.0235, 0.0190, 0.0284),
    0.04: (0.0311, 0.0260, 0.0398),
    0.05: (0.0385, 0.0335, 0.0520),
}
BAND = np.geomspace(0.5, 25.0, 300)
RULES = ("NG-MAT-105", "NG-MAT-137", "NG-KW-010", "NG-KW-011", "NG-KW-013")


def _found(deck: ng.Deck) -> list[str]:
    return sorted(i.id for i in ng.validate(deck) if i.id in RULES)


def _deck(*cards: tuple[list[str], list[list[float]]]) -> ng.Deck:
    deck = small_deck()
    for options, data in cards:
        deck.materials[0].add("*Damping", options=options, data=data)
    return deck


# ------------------------------------------------------------------------------------------------- components
def test_single_component_against_the_closed_form():
    """Spring alpha*K in series with a dashpot, parallel to K: xi_k is the largest damping ratio, reached at f_k."""
    d = MaxwellDamping(((0.05, 2.0),))
    f = np.geomspace(0.1, 40, 4001)
    r = d.ratio(f)
    assert r.max() == pytest.approx(0.05, rel=1e-6) and f[r.argmax()] == pytest.approx(2.0, rel=2e-3)
    alpha = 8 * 0.05**2 + 4 * 0.05 * math.sqrt(4 * 0.05**2 + 1)
    assert d.high_frequency_stiffness == pytest.approx(1 + alpha)
    assert d.stiffness(1e-6) == pytest.approx(1.0) and d.stiffness(1e6) == pytest.approx(1 + alpha)


@pytest.mark.parametrize("ratio", FLAC)
def test_constant_ratio_and_published_components(ratio):
    published = MaxwellDamping(tuple(zip(FLAC[ratio], (0.5, 3.5, 25.0), strict=True)))
    assert np.abs(published.ratio(BAND) / ratio - 1).max() < 0.035
    fit = MaxwellDamping.constant(ratio, 0.5, 25.0)
    error = np.abs(fit.ratio(BAND) / ratio - 1).max()
    assert error < 0.02 and fit.deviation == pytest.approx(error, abs=1e-3)
    assert error <= np.abs(published.ratio(BAND) / ratio - 1).max()


def test_rayleigh_curve():
    alpha, beta = rayleigh_coefficients(0.02, 1.64, 8.2)
    assert (alpha, beta) == pytest.approx((0.343481, 0.000646971), rel=1e-5)
    assert rayleigh_ratio(alpha, beta, 1.64) == pytest.approx(0.02) == rayleigh_ratio(alpha, beta, 8.2)
    fit = MaxwellDamping.from_rayleigh(alpha, beta, 1.64, 8.2)
    f = np.geomspace(1.64, 8.2, 200)
    error = np.abs(fit.ratio(f) / rayleigh_ratio(alpha, beta, f) - 1).max()
    assert error < 0.1 and fit.deviation == pytest.approx(error, abs=1e-3)


@pytest.mark.parametrize(
    "call",
    [
        lambda: MaxwellDamping(()),
        lambda: MaxwellDamping(((3.0, 1.0),)),
        lambda: MaxwellDamping(((0.03, 0.0),)),
        lambda: MaxwellDamping.constant(3.0, 0.5, 25.0),
        lambda: MaxwellDamping.constant(0.03, 25.0, 0.5),
        lambda: MaxwellDamping.constant(0.03, 0.5, 25.0, components=0),
        lambda: MaxwellDamping.from_rayleigh(0.0, 0.0, 1.0, 9.0),
        lambda: rayleigh_coefficients(-0.01, 1.0, 9.0),
    ],
)
def test_wrong_arguments(call):
    with pytest.raises(ValueError):
        call()


# ------------------------------------------------------------------------------------------------ input files
def test_round_trip():
    deck = small_deck()
    deck.materials[0].properties.append(MaxwellDamping(((0.016, 0.5), (0.012, 3.5), (0.018, 25.0))).keyword())
    text = ng.write_text(deck)
    assert "*Damping, type=maxwell\n0.016, 0.5\n0.012, 3.5\n0.018, 25.0\n" in text.replace("Maxwell", "maxwell")
    parsed = ng.parse_text(text)
    assert parsed.ok and parsed.deck == deck and _found(parsed.deck) == []


@pytest.mark.parametrize(
    ("cards", "expected"),
    [
        ([(["type=Maxwell"], [[0.02, 1.0]])], []),
        ([(["type=Rayleigh"], [[0.2, 0.001]])], []),
        ([(["type=Rayleigh", "stiffness=tangent"], [[0.2, 0.001]])], []),
        ([([], [[0.2, 0.001]])], []),
        ([([], [[0.2]])], ["NG-MAT-105"]),
        ([(["type=Maxwell"], [])], ["NG-MAT-105"]),
        ([(["type=Maxwell"], [[0.02, 1.0, 3.0]])], ["NG-MAT-105"]),
        ([(["type=Maxwell"], [[2.0, 1.0]])], ["NG-MAT-105"]),
        ([(["type=Maxwell"], [[0.02, 0.0]])], ["NG-MAT-105"]),
        ([(["type=Kelvin"], [[0.2, 0.001]])], ["NG-KW-013"]),
        ([(["model=x"], [[0.2, 0.001]])], ["NG-KW-010"]),
        ([(["type=Maxwell", "stiffness=tangent"], [[0.02, 1.0]])], ["NG-MAT-137"]),
        ([(["type=Maxwell"], [[0.02, 1.0]]), ([], [[0.2, 0.001]])], ["NG-MAT-137"]),
        ([([], [[0.2, 0.001]]), (["type=Maxwell"], [[0.02, 1.0]])], ["NG-MAT-137"]),
        ([(["type=Maxwell"], [[0.02, 1.0]]), (["type=Maxwell"], [[0.02, 1.0]])], ["NG-MAT-137"]),
    ],
)
def test_rules(cards, expected):
    assert _found(_deck(*cards)) == expected


@pytest.mark.parametrize(
    ("word", "refused"), [("-TRUSS", False), ("-BEAM", False), ("-SHELL", False), ("-HYPER-", True)]
)
def test_element_types(word, refused):
    """Truss, beam and shell elements evaluate the Maxwell damping, the hyperelastic mixed elements do not."""
    names = [t.name for t in cat.load().element_types if word in t.name.upper()]
    assert names
    for name in names:
        deck = _deck((["type=Maxwell"], [[0.02, 1.0]]))
        deck.mesh.blocks[0].type = name
        assert ("NG-MAT-137" in _found(deck)) is refused, name


# ----------------------------------------------------------------------------------- catalogue and messages
def test_catalogue():
    spec = cat.keyword("*Damping")
    assert spec.option("TYPE").values == ("RAYLEIGH", "MAXWELL")
    kinds = [d["kind"] for d in cat.load().section("materials", "damping") if d["keyword"] == "*DAMPING"]
    assert kinds == ["Rayleigh", "Maxwell"]


@pytest.mark.parametrize(
    "text",
    [
        "The option TYPE of *DAMPING in material Sand must be RAYLEIGH or MAXWELL.",
        "The option STIFFNESS of *DAMPING in material Sand belongs to Rayleigh damping, not to TYPE=MAXWELL.",
        "The material Sand has Rayleigh and Maxwell damping. Only one type of *DAMPING can be assigned to a material.",
        "*DAMPING, TYPE=MAXWELL in material Sand has to be followed by at least one line with a damping ratio and a "
        "frequency.",
    ],
)
def test_messages(text):
    m = classify(text)
    assert m is not None and m.message_id.startswith("src/input/read_material_.f90:")


@pytest.mark.parametrize(
    "text",
    [
        "The restart files hold no reference values for the Maxwell damping of the beam and shell elements with the "
        "material Steel (restart files of an earlier numgeo version). Write the restart files again with this version.",
        "The record of the Maxwell damping of a beam or shell element with the material Steel in the restart files is "
        "not valid.",
        "The restart files hold a different number of Maxwell damping components than the material Steel.",
    ],
)
def test_messages_of_the_restart(text):
    m = classify(text)
    assert m is not None and m.message_id.startswith("src/output/restart_.f90:")


@pytest.mark.skipif("NUMGEO_SRC" not in os.environ, reason="numgeo-src checkout not given")
@pytest.mark.parametrize("name", ["read_material_.f90", "database.f90", "restart_.f90"])
def test_messages_match_the_source(name):
    checked = 0
    for m in cat.load().messages():
        if not m["file"].endswith("/" + name) or "axwell" not in m["template"].lower():
            continue
        line = (Path(os.environ["NUMGEO_SRC"]) / m["file"]).read_text(encoding="latin-1").splitlines()[m["line"] - 1]
        assert hashlib.sha256(line.strip().encode()).hexdigest()[:16] == m["anchor"], m["id"]
        checked += 1
    assert checked >= 1
