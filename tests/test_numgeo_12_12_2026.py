# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#                                                pynumgeo
#                              Python API for the finite element code numgeo
#                                     Copyright (C) 2026 Jan Machacek
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# Author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# pynumgeo writes, checks and runs numgeo input files and reads numgeo results. It follows the
# development of numgeo: new developments in the numgeo source code are taken over into the API, and a
# CI pipeline tests every change.
#
# License: BSD-3-Clause, see LICENSE.
#
# History
# 12.12.2026, J. Machacek - Check direct solves, nodal forces, thermal properties and timing reports
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Public input and output of numgeo-src db7d9c7, including checks against the source and executable."""

from __future__ import annotations

import hashlib
import os
import re
from pathlib import Path

import pytest

import pynumgeo as ng
from conftest import small_deck
from pynumgeo import catalogue as cat
from pynumgeo.deck import Keyword
from pynumgeo.results import parse_time_statistics, read_sta
from pynumgeo.solver.logs import parse_log
from pynumgeo.solver.messages import classify, rules_for_source


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Return all validation errors, including errors from the generic keyword checks
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def errors(deck):
    """Return all validation errors, including errors from the generic keyword checks."""
    return [issue.id for issue in ng.validate(deck) if issue.severity == "error"]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Keep local control independent of the existing global control and preserve the
#                           direct solver option
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("backend", ["Pardiso", "MUMPS"])
@pytest.mark.parametrize("replace", [False, True])
def test_new_options_round_trip(backend, replace):
    """Keep local control independent of the existing global control and preserve the direct solver option."""
    deck = small_deck()
    step = deck.steps[0]
    step.add("*Solver", options=[backend, "compact"])
    step.add("*Controls", options=["u", "modify"], data=[[0.01, 0.01, 0.01, 1e-6, 1e-6, 2.0]])
    flags = ["u", "local", "replace"] if replace else ["u", "local"]
    step.add("*Controls", options=flags, data=[[0.005]])
    assert not errors(deck)
    text = ng.write_text(deck)
    assert f"*Solver, {backend.lower()}, compact\n" in text
    assert "*Controls, " + ", ".join(flags) + "\n0.005\n" in text
    parsed = ng.parse_text(text)
    assert parsed.ok and parsed.deck == deck and not errors(parsed.deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Use the last strategy flag, as read_direct_solver_options does
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(
    ("backend", "options", "valid"),
    [
        ("Pardiso", ["compact", "iterative"], False),
        ("MUMPS", ["iterative", "compact"], False),
        ("Pardiso", ["iterative", "compact", "direct"], True),
        ("MUMPS", ["direct", "compact"], True),
        ("cuDSS", ["compact"], False),
        ("GMRES", ["compact"], False),
        ("Pardiso", ["compact=yes"], False),
        ("MUMPS", ["iterative"], True),
    ],
)
def test_solver_strategy(backend, options, valid):
    """Use the last strategy flag, as read_direct_solver_options does."""
    deck = small_deck()
    deck.steps[0].add("*Solver", options=[backend, *options])
    assert ("NG-STEP-140" not in errors(deck)) == valid


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Require one finite number strictly between zero and one
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("data", [[], [[]], [[0]], [[1]], [[-0.1]], [["nan"]], [["inf"]], [[0.1, 0.2]], [[0.1], [0.2]]])
def test_nodal_tolerance(data):
    """Require one finite number strictly between zero and one."""
    deck = small_deck()
    deck.steps[0].add("*Controls", options=["u", "local"], data=data)
    assert "NG-STEP-139" in errors(deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Reject local control for another field, or with an invalid third argument
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("options", [["pw", "local"], ["u", "replace"], ["u", "local", "modify"], ["u", "local=1"]])
def test_nodal_options(options):
    """Reject local control for another field, or with an invalid third argument."""
    deck = small_deck()
    deck.steps[0].add("*Controls", options=options, data=[[0.01]])
    assert "NG-STEP-107" in errors(deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Refuse duplicate controls, inactive displacement control and unsupported
#                           procedures
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("conflict", ["*Reduction", "*Explicit dynamic", "deactivate", "duplicate", "flow-only"])
def test_nodal_conflicts(conflict):
    """Refuse duplicate controls, inactive displacement control and unsupported procedures."""
    deck = small_deck()
    step = deck.steps[0]
    step.add("*Controls", options=["u", "local"], data=[[0.01]])
    if conflict.startswith("*"):
        step.procedure = Keyword.make(conflict, data=[[0.1, 1.0, 0.01, 1.0]])
    elif conflict == "flow-only":
        deck.mesh.blocks[0].type = "P4"
    elif conflict == "deactivate":
        step.add("*Controls", options=["u", "deactivate"])
    else:
        step.add("*Controls", options=["u", "local", "replace"], data=[[0.02]])
    assert "NG-STEP-139" in errors(deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Accept zero conductivity and stabilisation, require positive capacity and catch
#                           repeated definitions
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_thermal_materials():
    """Accept zero conductivity and stabilisation, require positive capacity and catch repeated definitions."""
    deck = small_deck()
    deck.mesh.blocks[0].type = "U4T4-SOLID-STAB"
    material = deck.materials[0]
    assert errors(deck).count("NG-MAT-136") == 3
    material.add("*Thermal conductivity", data=[[0.0]])
    material.add("*Specific heat", data=[[2.0]])
    material.add("*Thermal stabilisation", data=[[0.0]])
    assert "NG-MAT-136" not in errors(deck)
    for name in ("*Density", "*Thermal conductivity", "*Specific heat", "*Thermal stabilisation"):
        prop = material.property(name)
        original = prop.data
        for invalid in ("NaN", "Inf", -1.0):
            prop.data = [[invalid]]
            assert "NG-MAT-136" in errors(deck)
        prop.data = original
    material.add("*Specific heat", data=[[3.0]])
    assert "NG-MAT-108" in errors(deck)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Check the sign of the film coefficient and absolute temperature before amplitude
#                           scaling
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize(("h", "ambient", "valid"), [(0, 273, True), (-1, 273, False), (1, 0, False)])
def test_film_data(h, ambient, valid):
    """Check the sign of the film coefficient and absolute temperature before amplitude scaling."""
    deck = small_deck()
    deck.steps[0].add("*Dload", data=[["Soil", "FILM1", h, ambient]])
    assert ("NG-LOAD-119" not in errors(deck)) == valid


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Recognise both old log spellings and the current wall time
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.parametrize("clock", ["CPU", "wall-clock", "wall"])
def test_log_total(clock):
    """Recognise both old log spellings and the current wall time."""
    assert parse_log([f"   Total {clock} time =   1.25D+01 seconds"]).total_time == 12.5


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Read the elapsed time in the clock column identified by each step header
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_explicit_times(tmp_path):
    """Read the elapsed time in the clock column identified by each step header."""
    path = tmp_path / "run.sta"
    path.write_text(
        "".join(
            f"-> Step = {clock}\n   Type = EXPLICIT DYNAMIC\n"
            f"  Inc    {clock} time   Total time  Step time  Inc of time\n"
            "    1   0.125    0.002    0.001    0.001\n"
            for clock in ("CPU", "Wall")
        )
    )
    old, new = read_sta(path)
    assert (old.cpu_time, old.wall_time) == (0.125, None)
    assert (new.cpu_time, new.wall_time) == (None, 0.125)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Distinguish elapsed seconds, worker sums, overflow fields and discarded intervals
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_partial_and_complete_statistics():
    """Distinguish elapsed seconds, worker sums, overflow fields and discarded intervals."""
    lines = ["-> Step = Load", "   Compact solver matrix at end of step: entries=41 assembly entries=87"]
    report = parse_time_statistics(lines)
    assert report.total_seconds is None and not report.phases
    (matrix,) = report.compact_matrices
    assert (matrix.step, matrix.entries, matrix.assembly_entries) == ("Load", 41, 87)
    report = parse_time_statistics(
        [
            *lines,
            "-> Time Statistics",
            "   WARNING: incomplete timing data, discarded invalid intervals: 3",
            "    1.25  Total runtime",
            " ! + 0.5000 element assembling",
            " ! > 3.5 updating contact stress (thread-seconds)",
            " ! > 2.5D-01 PARDISO/MUMPS analysis (calls=2)",
            " ! > 0.7799639 contact: IPS (26400 evaluations of integration points,  2.954E-05 s each)",
            " ! > ********* other",
            "-> NUMGEO *END*",
        ]
    )
    assert report.total_seconds == 1.25 and report.invalid_intervals == 3
    assembly, worker, analysis, ips, other = report.phases
    assert assembly.seconds == 0.5 and not assembly.thread_seconds
    assert worker.seconds == 3.5 and worker.thread_seconds
    assert analysis.calls == 2 and analysis.seconds == 0.25 and analysis.label == "PARDISO/MUMPS analysis"
    assert ips.label == "contact: IPS" and ips.calls is None
    assert (ips.seconds, ips.evaluations, ips.seconds_per_evaluation) == (0.7799639, 26400, 2.954e-5)
    assert other.seconds is None


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Expose the options in the keyword help, per-solver table and rule lookup
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def test_catalogue_and_messages():
    """Expose the options in the keyword help, per-solver table and rule lookup."""
    assert cat.keyword("*Solver").option("compact").value_type == "flag"
    assert "LOCAL" in cat.keyword("*Controls").option("mode").values
    assert cat.keyword("*Controls").option("replace").value_type == "flag"
    supported = {
        spec["solver"]
        for spec in cat.load().section("step", "solver_options")
        if any(option["option"] == "COMPACT" for option in spec["options"])
    }
    assert supported == {"MUMPS", "PARDISO"}
    for message, rule in [
        ("The compact option requires direct Pardiso or MUMPS in step LOAD.", "NG-STEP-140"),
        ("The *CONTROLS, u, local statement is defined more than once in step LOAD.", "NG-STEP-139"),
        ("The *Specific heat command is given more than once in material SAND.", "NG-MAT-108"),
    ]:
        match = classify(message, "error")
        assert match is not None and rule in rules_for_source(match.file, match.line)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Verify every public source anchor, message id and element library entry against
#                           the checkout
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.skipif(not os.environ.get("NUMGEO_SRC"), reason="set NUMGEO_SRC")
@pytest.mark.source
def test_complete_catalogue_matches_source():
    """Verify every public source anchor, message id and element library entry against the checkout."""
    root = Path(os.environ["NUMGEO_SRC"])
    catalogue = cat.load()
    messages = catalogue.messages()
    assert len({m["id"] for m in messages}) == len(messages) == catalogue.section("runtime", "counts")["messages"]
    assert all(m["id"] == f"{m['file']}:{m['line']}" for m in messages)
    files = {}
    pending = [catalogue.data, messages]
    while pending:
        obj = pending.pop()
        if isinstance(obj, list):
            pending.extend(obj)
        elif isinstance(obj, dict):
            pending.extend(obj.values())
            if not {"file", "line", "anchor"} <= obj.keys() or obj["file"] == "<private source file>":
                continue
            path = root / obj["file"]
            if path not in files:
                files[path] = path.read_text(encoding="latin-1").splitlines()
            line = files[path][obj["line"] - 1]
            assert hashlib.sha256(line.strip().encode()).hexdigest()[:16] == obj["anchor"], obj
    definitions = {}
    for library in (root / "src/database").glob("library_elements*.txt"):
        for number, line in enumerate(library.read_text(encoding="latin-1").splitlines(), 1):
            if match := re.match(r"""^\s*self%eltype\(label\)%name\s*=\s*['"]([^'"]+)""", line, re.I):
                definitions[match[1].upper()] = (library.relative_to(root).as_posix(), number)
    assert definitions == {
        e.name: (e.raw["library_file"], e.raw["library_line"])
        for e in catalogue.element_types
        if e.raw.get("library_line")
    }


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Check a unit square in confined compression against the analytical plane strain
#                           displacement
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@pytest.mark.skipif(not os.environ.get("NUMGEO_EXE"), reason="set NUMGEO_EXE")
@pytest.mark.solver
@pytest.mark.parametrize(("backend", "mode"), [("Pardiso", "off"), ("Pardiso", "additional"), ("MUMPS", "replace")])
def test_plane_strain_column(tmp_path, backend, mode):
    """Check a unit square in confined compression against the analytical plane strain displacement."""
    deck = small_deck()
    step = deck.steps[0]
    step.items[0].data.append(["Top", "u1", 0.0])
    step.add("*Solver", options=[backend] if mode == "off" else [backend, "compact"])
    if mode != "off":
        step.add("*Controls", options=["u", "local", *(["replace"] if mode == "replace" else [])], data=[[0.01]])
    step.add("*Output", options=["print"], children=[Keyword.make("*Node output", options=["nset=Top"], data=[["U"]])])
    assert not errors(deck)
    run = ng.run(deck, tmp_path, job="square", timeout=60)
    assert run.status == "SUCCESS", run.reason
    result = ng.open_results(tmp_path, "square")
    report = result.time_statistics()
    assert report.total_seconds > 0 and not report.invalid_intervals
    assert all(t.seconds >= 0 for t in report.phases)
    calls = {t.label: t.calls for t in report.phases}
    assert calls["PARDISO/MUMPS numerical factorization"] > 0
    assert ("compact matrix preparation" in calls) == bool(report.compact_matrices) == (mode != "off")
    msg = result.msg_path.read_text(encoding="latin-1")
    assert ("Nodal force residual" in msg) == (mode != "off")
    assert ("replaces the global L2 force check" in msg) == (mode == "replace")
    # Two unit loads per unit area. Lateral strain vanishes, so sigma_yy = M * epsilon_yy.
    modulus = 1.0e4 * (1.0 - 0.3) / ((1.0 + 0.3) * (1.0 - 2.0 * 0.3))
    for node in (3, 4):
        assert result.print_series("TOP", "node", node).column("U2")[-1] == pytest.approx(-2.0 / modulus, rel=5e-6)
