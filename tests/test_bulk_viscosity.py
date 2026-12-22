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
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""``*Mechanical viscosity=bulk_rate``: round trip, rules, catalogue and message."""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

import pytest

import pynumgeo as ng
from conftest import small_deck
from pynumgeo import catalogue as cat
from pynumgeo.solver.messages import classify

RULES = ("NG-MAT-109", "NG-MAT-138", "NG-KW-010", "NG-KW-011", "NG-KW-013")
MESSAGE = "*MECHANICAL VISCOSITY=BULK_RATE in material Sand: the two coefficients must not be negative."


def _deck(value: str, data: list[list[float]]) -> ng.Deck:
    deck = small_deck()
    deck.materials[0].add("*Mechanical viscosity", value=value, data=data)
    return deck


def test_round_trip():
    deck = _deck("bulk_rate", [[0.06, 1.2]])
    text = ng.write_text(deck)
    assert "*Mechanical viscosity=bulk_rate\n0.06, 1.2\n" in text.replace(" = ", "=")
    parsed = ng.parse_text(text)
    assert parsed.ok and parsed.deck == deck


@pytest.mark.parametrize(
    ("value", "data", "expected"),
    [
        ("bulk_rate", [[0.06, 1.2]], []),
        ("Bulk_Rate", [[0.0, 0.0]], []),
        ("bulk_rate", [[0.06]], ["NG-MAT-109"]),
        ("bulk_rate", [], ["NG-MAT-109"]),
        ("bulk_rate", [[-0.06, 1.2]], ["NG-MAT-138"]),
        ("bulk_rate", [[0.06, -1.2]], ["NG-MAT-138"]),
        ("bulk_explicit", [[0.06, 1.2]], []),
        ("bulk_rates", [[0.06, 1.2]], ["NG-KW-013"]),
    ],
)
def test_rules(value, data, expected):
    assert sorted(i.id for i in ng.validate(_deck(value, data)) if i.id in RULES) == expected


def test_catalogue():
    models = {m["name"]: m for m in cat.load().section("materials", "mechanical_viscosity_models")}
    assert [p["name"] for p in models["BULK_RATE"]["parameters"]] == ["b1", "b2"]
    assert models["BULK_RATE"]["nprops"] == 2 and models["BULK_RATE"]["nstatev"] == 0


def test_message():
    m = classify(MESSAGE)
    assert m is not None and m.message_id.startswith("src/input/read_material_.f90:")


@pytest.mark.skipif("NUMGEO_SRC" not in os.environ, reason="numgeo-src checkout not given")
def test_references_match_the_source():
    source = Path(os.environ["NUMGEO_SRC"])
    models = {m["name"]: m for m in cat.load().section("materials", "mechanical_viscosity_models")}
    refs = [models["BULK_RATE"]["library"], *(p["source"] for p in models["BULK_RATE"]["parameters"])]
    refs += [m for m in cat.load().messages() if "BULK_RATE" in (m["template"] or "")]
    assert len(refs) == 4
    for r in refs:
        line = (source / r["file"]).read_text(encoding="latin-1").splitlines()[r["line"] - 1]
        assert hashlib.sha256(line.strip().encode()).hexdigest()[:16] == r["anchor"], r
