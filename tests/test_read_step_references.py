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
# 20.11.2026, J. Machacek - Initial version
# 07.12.2026, J. Machacek - Line numbers of numgeo-src 415c09f (*Dynamic, initial; history= and remeshing units of
#                           *PFEM write)
# 12.12.2026, J. Machacek - Check source locations against numgeo-src db7d9c7
# 21.12.2026, J. Machacek - Update checked source lines and structural load coverage
# 22.12.2026, J. Machacek - Volumetric contraction of solid elements
# 23.12.2026, J. Machacek - Lines and numbers of messages of numgeo-src 38dbaf8
# 25.12.2026, J. Machacek - Line numbers of the numgeo-src working tree with the groundwater package
# 26.12.2026, J. Machacek - Line numbers of the numgeo-src working tree with *Solver, Schwarz, local=
# 27.12.2026, J. Machacek - Line numbers of numgeo-src 91ee2e9
# 28.12.2026, J. Machacek - Line numbers of numgeo-src c2541c2
# 30.12.2026, J. Machacek - Messages and options of *Reduction, arc-length, bounds and refine-mesh; *Cload, moving
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""References to ``src/input/read_step_.f90``: one line numbering, that of the build of 22.12.2026.

* the messages of the file have distinct ids, are listed in the order of their lines and lead to the rules that mirror
  their routine, not to rules on other routines;
* every reference ``{file, line, anchor}`` of the catalogue and every message of the file matches the source
  (``NUMGEO_SRC``).
"""

from __future__ import annotations

import hashlib
import os
from pathlib import Path

import pytest

from pynumgeo import catalogue as cat
from pynumgeo.solver.messages import rules_for_source

FILE = "src/input/read_step_.f90"


def _messages() -> list[dict]:
    return [m for m in cat.load().messages() if m["file"] == FILE]


def _references() -> list[dict]:
    """Every ``{file, line, anchor}`` of the catalogue that cites the file."""
    found: list[dict] = []

    def collect(node) -> None:
        if isinstance(node, dict):
            if {"anchor", "file", "line"} <= set(node) and node["file"] == FILE:
                found.append(node)
            for value in node.values():
                collect(value)
        elif isinstance(node, list):
            for value in node:
                collect(value)

    collect(cat.load().data)
    return found


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Check the complete updated inventory of step reader messages
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_message_ids_are_distinct_and_ordered():
    messages = _messages()
    # 225 and the four messages on bounds and refine-mesh of *Reduction, arc-length
    assert len(messages) == 225 + 4
    lines = [m["line"] for m in messages]
    assert lines == sorted(set(lines))
    assert all(m["id"] == f"{FILE}:{m['line']}" for m in messages)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Include the error for compact storage with iterative reuse
# 25.12.2026, J. Machacek - Values of the options of the direct solvers (NG-STEP-143)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_messages_lead_to_the_rules_of_their_routine():
    """Each rule cites the lines of the routine it mirrors: a message of another routine must not lie in them."""
    rules: dict[str, set[tuple[str, ...]]] = {}
    for m in _messages():
        rules.setdefault(m["routine"], set()).add(rules_for_source(m["file"], m["line"]))
    assert rules["read_pfem_remeshing_options"] == rules["check_pfem_remeshing_definition"] == {("NG-STEP-134",)}
    assert rules["read_reduction_options"] == {("NG-STEP-132",)}
    assert rules["read_nonlocal_options"] == {()}
    assert rules["read_direct_solver_options"] == {(), ("NG-STEP-140",), ("NG-STEP-143",)}
    assert rules_for_source(FILE, 4595) == ("NG-STEP-140",)
    assert rules["read_tendon_prestress"] == {("NG-LOAD-120",)}
    assert rules["read_submodel_options"] == {(), ("NG-STEP-115",)}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Check the updated number and hashes of step reader references
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="set NUMGEO_SRC")
@pytest.mark.source
def test_references_match_the_source():
    """All entries of read_step_.f90 cite lines of the build of 22.12.2026: their anchors must match it."""
    source = (Path(os.environ["NUMGEO_SRC"]) / FILE).read_text(encoding="latin-1").splitlines()
    references, messages = _references(), _messages()
    # 320, the options bounds and refine-mesh of *Reduction and the option moving of *Cload
    assert len(references) == 310 + 10 + 2 + 1
    for e in references + messages:
        assert hashlib.sha256(source[e["line"] - 1].strip().encode()).hexdigest()[:16] == e["anchor"], e
