# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#                                                pynumgeo
#                              Python API for the finite element code numgeo
#                                     Copyright (C) 2026 Jan Machacek
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# Author: Jan Machacek
#
# License: BSD-3-Clause, see LICENSE.
#
# History
# 30.12.2026, J. Machacek - Initial version
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Files of a run as numgeo of 28.12.2026 writes them: the limit analysis in the status file of a strength reduction,
the mean of the Hencky strain in the print files, the results of wells of an earlier run, the early end of a step."""

from __future__ import annotations

import dataclasses
import re
import sys
from pathlib import Path

import pytest

import pynumgeo as ng
from conftest import DATA, small_deck
from pynumgeo import catalogue
from pynumgeo.deck import Keyword
from pynumgeo.results import open_results, sta
from pynumgeo.results.printfiles import read_print_file
from pynumgeo.solver import assess, logs, runner

REDUCTION = DATA / "arc-length-reduction" / "numgeo-e15b379" / "pruska" / "pruska-2009-case1.sta"
DOCS = Path(__file__).parents[1] / "docs"

# ------------------------------------------------------------------------ status file with bounds=direct
# src/fem/reduction_bounds_.f90:373-376 and src/fem/limit_analysis_.f90:107-278, before the first increment of the step
SMALL_DISPLACEMENTS = (
    "the bounds hold for small displacements. With NLGEOM the factor of safety changes with the geometry of the "
    "mechanism."
)
TITLE = "Bounds of the factor of safety by limit analysis (bounds=direct)"
HEADER = "    mesh  elements equations       upper       lower    time [s]"
FINER = "the finer meshes are not evaluated, the bounds belong to mesh 1."
NEEDS_TWO = "an extrapolation to a fine mesh needs REFINE-MESH=2 or more."


def _mesh_row(k: int, elements: int, equations: int, upper: float | None, lower: float | None, time: float) -> str:
    """Format ``(3x,I8,2(1x,I9),2(1x,F11.6),1x,F11.2)``; ``-`` for both values without a mechanism."""
    values = "".join(" " + (f"{v:11.6f}" if v is not None else "-".rjust(11)) for v in (upper, lower))
    return f"   {k:8d} {elements:9d} {equations:9d}{values} {time:11.2f}"


TABLES = {
    "extrapolated": (  # example of the numgeo manual (docs/reference/step/reduction.md)
        [
            "          0       423      1698    1.946129    1.858517        1.06",
            "          1       544      2196    1.915089    1.825989        1.36",
            "          2       866      3508    1.872683    1.781462        2.49",
            "          3      1540      6212    1.857417    1.765408        3.93",
            "          4      3083     12402    1.850946    1.758598        9.75",
            "   extrapolated:                  1.844474    1.751788",
        ],
        [],
    ),
    "coarse mesh without mechanism": (
        [
            _mesh_row(0, 1520, 9120, None, None, 0.84),
            _mesh_row(1, 2210, 13260, 1.231111, 1.209876, 1.31),
            f"   Note: {NEEDS_TWO}",
        ],
        [NEEDS_TWO],
    ),
    "not all meshes": (
        [
            _mesh_row(0, 1520, 9120, 1.254321, 1.221234, 0.84),
            _mesh_row(1, 2210, 13260, 1.231111, 1.209876, 1.31),
            f"   Note: {FINER}",
        ],
        [FINER],
    ),
    "large model": ([_mesh_row(0, 123456789, 987654321, 1.25, 1.22, 12345.67)], []),
}


def _with_limit_analysis(table: list[str]) -> list[str]:
    lines = REDUCTION.read_text(encoding="utf-8").splitlines()
    first = max(i for i, ln in enumerate(lines) if ln.startswith("   The system of equations has"))
    return [*lines[:first], f"   Note: {SMALL_DISPLACEMENTS}", f"   {TITLE}", f"   {HEADER}", *table, *lines[first:]]


def _write(path: Path, lines: list[str]) -> Path:
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


@pytest.mark.parametrize("name", TABLES)
def test_table_of_the_meshes_is_no_increment(tmp_path: Path, name: str):
    table, notes = TABLES[name]
    path = _write(tmp_path / "job.sta", _with_limit_analysis(table))
    rows = sta.read_sta(path)
    assert rows == sta.read_sta(REDUCTION)
    assert [r.increment for r in rows if r.step_type == "REDUCTION"][:3] == [1, 2, 3]

    plain, summary = sta.read_arc_length_summaries(REDUCTION)[0], sta.read_arc_length_summaries(path)[0]
    assert summary.notes == (*plain.notes, SMALL_DISPLACEMENTS, *notes)
    assert dataclasses.replace(summary, notes=plain.notes) == plain
    assert summary.fos == plain.fos and summary.fos is not None


def test_job_that_is_still_in_the_limit_analysis(tmp_path: Path):
    lines = _with_limit_analysis(TABLES["extrapolated"][0][:2])
    lines = lines[: lines.index(f"   {HEADER}") + 3]
    rows = sta.read_sta(_write(tmp_path / "job.sta", lines))
    assert rows and {r.step_type for r in rows} == {"STATIC"}


def test_bounds_at_the_end_of_the_step(tmp_path: Path):
    """src/fem/reduction_bounds_.f90:620-650, after the summary of the arc-length control."""
    lines = _with_limit_analysis(TABLES["extrapolated"][0])
    end = max(i for i, ln in enumerate(lines) if "Step sucessfully terminated" in ln)
    lines[end - 1 : end - 1] = [
        "   " + "-" * 73,
        "   Bounds of the factor of safety, step STEP2",
        "   " + "Lower value, stress state fully rotated:".ljust(52) + "  1.204000",
        "   " + "Factor of safety, flow rule of the input:".ljust(52) + "  1.212000",
        "   " + "Upper bound, associated flow (psi = phi):".ljust(52) + "  1.220000",
        "   The bounds belong to the refined mesh, the factor of safety with the flow rule of the input to the mesh of "
        "the model.",
    ]
    path = _write(tmp_path / "job.sta", lines)
    assert sta.read_sta(path) == sta.read_sta(REDUCTION)
    assert sta.read_arc_length_summaries(path)[0].fos == sta.read_arc_length_summaries(REDUCTION)[0].fos


def test_filter_of_the_rows_set_from_outside(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """The FreeCAD workbench puts a condition in front of the pattern of the rows; it must stay without effect."""
    path = _write(tmp_path / "job.sta", _with_limit_analysis(TABLES["extrapolated"][0]))
    rows, summaries = sta.read_sta(path), sta.read_arc_length_summaries(path)
    monkeypatch.setattr(sta, "_STANDARD", re.compile(r"(?!\s+\d+\s+\d+\s+\d+\s)" + sta._STANDARD.pattern))
    assert sta.read_sta(path) == rows
    assert sta.read_arc_length_summaries(path) == summaries


def test_judgement_of_a_run_with_limit_analysis(tmp_path: Path):
    log = "-> NUMGEO *START*\n-> PREPROCESSING *END*\n-> NUMGEO *END*\n"
    reports = []
    for name, lines in (
        ("plain", REDUCTION.read_text(encoding="utf-8").splitlines()),
        ("bounds", _with_limit_analysis(TABLES["extrapolated"][0])),
    ):
        folder = tmp_path / name
        folder.mkdir()
        _write(folder / "job.sta", [*lines, "-> NUMGEO *END*"])
        (folder / "job.log").write_text(log)
        reports.append(assess(folder, exit_code=0))
    assert reports[0].status == reports[1].status == "SUCCESS"
    assert reports[0].steps == reports[1].steps


# --------------------------------------------------------------------------------------- print files
STRAIN = ("STRAIN11", "STRAIN22", "STRAIN33", "STRAIN12", "STRAIN13", "STRAIN23")
STRAIN_OLD = (*STRAIN[:4], "STRAIN23", "STRAIN13")
HENCKY = tuple(f"STRAIN_HENCKY{c}" for c in ("11", "22", "33", "12", "13", "23"))


@pytest.mark.parametrize(
    ("names", "length", "old"),
    [
        (HENCKY, None, False),
        ((*STRAIN, *HENCKY), None, False),
        # 22. and 23.12.2026: corrected mean and new order of the strains, header still filled up to 500 characters
        ((*STRAIN, *HENCKY), 500, False),
        (HENCKY, 500, True),
        ((*STRAIN_OLD, *HENCKY), 500, True),
        ((*STRAIN_OLD, *HENCKY), None, True),  # blanks at the end removed by an editor
    ],
)
def test_warning_about_the_mean_hencky_strain(tmp_path: Path, names: tuple[str, ...], length: int | None, old: bool):
    header = "    Time" + "".join(n.rjust(max(15, len(n) + 2)) for n in names)
    path = tmp_path / "SOIL_element_1.dat"
    path.write_text(
        header.ljust(length or 0) + "\n" + "".join(f"  {float(i):.6E}" for i in range(len(names) + 1)) + "\n",
        encoding="latin-1",
    )
    series = read_print_file(path)
    found = [i for i in series.issues if i.id == "NG-RESULT-006"]
    assert len(found) == int(old)
    assert set(HENCKY) <= set(series.columns)
    if old:
        assert "before 22.12.2026" in found[0].message


# --------------------------------------------------------------------------- results of wells of an earlier run
OTHER_FILES = (
    "job-well-b-well-W1.res",  # well W1 of the job "job-well-b"
    "job2-well-W1.res",
    "my-job-well-W1.res",
    "job-well-W1.res.bak",
    "job-well-.res",
    "job-well-W1.dat",
    "job-embedded-plate-resultants.res",
)


def _folder(tmp_path: Path) -> Path:
    for name in ("job-well-W1.res", "job-well-P-2.B.res", "job.sta", *OTHER_FILES):
        (tmp_path / name).write_text("x")
    return tmp_path


def test_results_of_wells_of_an_earlier_run_are_deleted(tmp_path: Path):
    notes = runner._clean_reports(_folder(tmp_path), "job")
    assert sorted(p.name for p in tmp_path.iterdir()) == sorted(OTHER_FILES)
    assert notes == ["removed report files of an earlier run: job.sta, job-well-P-2.B.res, job-well-W1.res"]
    assert runner._clean_reports(tmp_path, "job") == []


def test_run_deletes_the_results_of_wells(tmp_path: Path):
    """The Python interpreter in place of numgeo: it stops at the unknown arguments and writes no files."""
    res = ng.run(small_deck(), _folder(tmp_path), job="job", executable=sys.executable, timeout=60)
    assert res.status != "SUCCESS"
    assert not (tmp_path / "job-well-W1.res").exists()
    assert (tmp_path / "job-well-b-well-W1.res").exists()


def test_wells_of_exactly_this_job(tmp_path: Path):
    assert open_results(_folder(tmp_path), "job").well_names() == ["P-2.B", "W1"]


# ------------------------------------------------------------------------------------- end of a step
def _run(tmp_path: Path, *, inc: int = 100, criteria: list[list[object]] | None = None, terminated: bool = True):
    deck = small_deck()
    step = deck.steps[0]
    step.inc = inc
    if criteria:
        step.items.append(Keyword.make("*Termination", data=criteria))
    lines = ["-> Step = LOAD", "   Type = STATIC"]
    lines += [f"  {i:8d}        1        {i / 10:.4f}         {i / 10:.4f}         0.1000  " for i in (1, 2, 3)]
    if terminated:
        lines.append("   Step sucessfully terminated, Date: 28.12.2026, Time: 12:00: 00")
    _write(tmp_path / "job.sta", [*lines, "-> NUMGEO *END*"])
    (tmp_path / "job.log").write_text("-> NUMGEO *START*\n-> PREPROCESSING *END*\n-> NUMGEO *END*\n")
    return assess(tmp_path, "job", deck, exit_code=0)


def test_step_ended_by_a_stress_component(tmp_path: Path):
    """numgeo writes no record of the stop: the step stays incomplete, the note names the criteria."""
    res = _run(tmp_path, criteria=[["Soil", "s22", -50.0], ["Soil", "e11", 0.01]])
    assert res.status == "INCOMPLETE"
    assert not res.steps[0].completed and res.steps[0].t_reached == 0.3
    note = "ended at step time 0.3 of t_end 1 after 3 increments, by *Termination (S22 of Soil, limit -50 or E11 of "
    assert res.steps[0].note == note + "Soil, limit 0.01)"
    assert note in res.reason


@pytest.mark.parametrize(
    "options",
    [
        {},  # no criterion
        {"criteria": [["Soil", "s22", -50.0]], "inc": 3},  # the increments were used up as well: older builds go on
        {"criteria": [["Soil", "s22", -50.0]], "terminated": False},
        {"criteria": [["Soil", "pex", 1.0]]},  # needs its record in the .log
    ],
    ids=["no criterion", "increments used up", "not terminated", "pressure without record"],
)
def test_step_not_ended_by_a_component(tmp_path: Path, options: dict[str, object]):
    res = _run(tmp_path, **options)  # type: ignore[arg-type]
    assert res.status == "INCOMPLETE"
    assert not res.steps[0].completed
    assert "*Termination" not in (res.steps[0].note or "")


def test_explicit_step_reports_by_wall_time(tmp_path: Path):
    deck = small_deck()
    deck.steps[0].procedure = Keyword.make("*Explicit dynamic", data=[[0.1, 1.0, 1e-5, 0.5]])
    row = "         1     0.1000E-01  0.1000E-04  0.1000E-04   0.1000E-04"
    end = "   Step sucessfully terminated, Date: 28.12.2026, Time: 12:00: 00"
    _write(tmp_path / "job.sta", ["-> Step = LOAD", "   Type = EXPLICIT DYNAMIC", row, end])
    (tmp_path / "job.log").write_text("-> NUMGEO *START*\n-> PREPROCESSING *END*\n-> NUMGEO *END*\n")
    step = assess(tmp_path, "job", deck, exit_code=0).steps[0]
    assert step.completed and step.note is not None and "60 s of wall time" in step.note


def _attempts(step: logs.StaStep) -> list[logs.StaAttempt]:
    return [dataclasses.replace(a, line=0) for a in step.attempts]


def test_table_of_the_meshes_is_no_attempt():
    info = logs.parse_sta(_with_limit_analysis(TABLES["coarse mesh without mechanism"][0]), "job.sta")
    plain = logs.parse_sta(REDUCTION.read_text(encoding="utf-8").splitlines(), "job.sta")
    assert [_attempts(s) for s in info.steps] == [_attempts(s) for s in plain.steps]


# ------------------------------------------------------------------------------------- documentation
def test_counts_in_the_documentation():
    """The numbers of the catalogue in docs/llms.txt, as ``pynumgeo catalogue --json`` prints them."""
    cat = catalogue.load()
    text = (DOCS / "llms.txt").read_text(encoding="utf-8")
    counts = (
        f"{len(cat.keywords)} keywords, {len(cat.element_types)} element types, "
        f"{len(cat.material_models)} constitutive models, {len(cat.messages())} solver message sites"
    )
    assert counts in text
