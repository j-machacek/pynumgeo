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
# 25.12.2026, J. Machacek - Initial version
# 30.12.2026, J. Machacek - Name the numgeo version that writes the file; files of a well of exactly one job
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Reader for the results of wells (``*Well``), ``<job>-well-<NAME>.res`` in the working directory of the job.

Writer: ``src/fem/fem_global_wells_.f90`` (``save_converged_wells``), numgeo since 26.12.2026.
Each step with the well starts with three ``**`` lines (name of the well and of the step, meaning of the status, columns
with the node labels), followed by one row per converged increment: step, increment, total time, step time, status, water
level, discharge, volume pumped in the step, flow from the soil to the well at each node. The nodes of the screen can
change with the step (removed elements).

Examples:
    >>> import pathlib, tempfile
    >>> f = pathlib.Path(tempfile.mkdtemp()) / "sim-well-W1.res"
    >>> _ = f.write_text('''** well W1, step PUMP
    ... ** status R: prescribed discharge, L: level at the limit, O: pump off
    ... ** step, increment, ..., flow from the soil to the well at the nodes 12 7
    ... 2 1  1.10000000E+001  1.00000000E+000 R  4.50000000E+000  2.00000000E-003  2.00000000E-003  1.50000000E-003  5.00000000E-004
    ... 2 2  1.20000000E+001  2.00000000E+000 L  4.00000000E+000  1.00000000E-003  3.00000000E-003  7.50000000E-004  2.50000000E-004
    ... ''')
    >>> s = read_well_file(f)[0]
    >>> s.well, s.step_name, s.step, s.nodes, s.status
    ('W1', 'PUMP', 2, [12, 7], ['R', 'L'])
    >>> s.level.tolist(), s.node_flow.sum(axis=1).tolist()
    ([4.5, 4.0], [0.002, 0.001])
"""  # noqa: E501

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt

from pynumgeo.io.lexer import upper_ascii
from pynumgeo.results._fortran import parse_result_reals

__all__ = ["WellStep", "read_well_file"]

FloatArray = npt.NDArray[np.float64]

_TITLE = re.compile(r"\*\* well (.*), step (.*)")
_NODES = re.compile(r"\*\* step, increment, .* at the nodes((?: \d+)*)\s*")


@dataclass(frozen=True)
class WellStep:
    """Results of one well in one step; the arrays have one entry per converged increment.

    Attributes:
        well: name of the well (upper case).
        step_name: name of the step (upper case).
        step: number of the step.
        nodes: labels of the nodes of the screen, the columns of :attr:`node_flow`.
        increment: increment.
        total_time: total time.
        step_time: step time.
        status: ``R`` prescribed discharge, ``L`` water level at the limit, ``O`` pump off.
        level: water level in the well (elevation).
        discharge: discharge of the well, positive for extraction, negative for infiltration.
        volume: volume pumped since the beginning of the step.
        node_flow: flow from the soil to the well, one column per node.
    """

    well: str
    step_name: str
    step: int
    nodes: list[int]
    increment: npt.NDArray[np.int64]
    total_time: FloatArray
    step_time: FloatArray
    status: list[str]
    level: FloatArray
    discharge: FloatArray
    volume: FloatArray
    node_flow: FloatArray


def _well_of_file(name: str, job: str) -> str | None:
    """Name of the well if ``name`` is ``<job>-well-<NAME>.res`` of this job (fem_global_wells_.f90:2189).

    numgeo writes the name of the well in upper case (ASCII) and ``-well-`` in lower case, so the files of a job whose
    name starts with this one (``<job>-well-b-well-<NAME>.res`` of the job ``<job>-well-b``) are told apart. The job
    name is compared as the file system does (Windows: without regard to upper and lower case).
    """
    head, rest = name[: len(job)], name[len(job) :]
    if os.path.normcase(head) != os.path.normcase(job) or not (rest.startswith("-well-") and rest.endswith(".res")):
        return None
    well = rest[len("-well-") : -len(".res")]
    return well if well and well == upper_ascii(well) else None


def read_well_file(path: str | Path) -> list[WellStep]:
    """Read ``<job>-well-<NAME>.res``: one :class:`WellStep` per step with converged increments.

    Raises:
        ValueError: a row that does not match the header above it, or no header.
    """
    p = Path(path)
    out: list[WellStep] = []
    well = step_name = ""
    nodes: list[int] | None = None
    rows: list[list[str]] = []

    def finish() -> None:
        if not rows or nodes is None:
            return
        values = parse_result_reals([t for r in rows for t in (*r[2:4], *r[5:])]).reshape(len(rows), -1)
        out.append(
            WellStep(
                well=well,
                step_name=step_name,
                step=int(rows[0][0]),
                nodes=nodes,
                increment=np.array([int(r[1]) for r in rows], dtype=np.int64),
                total_time=values[:, 0],
                step_time=values[:, 1],
                status=[r[4] for r in rows],
                level=values[:, 2],
                discharge=values[:, 3],
                volume=values[:, 4],
                node_flow=values[:, 5:],
            )
        )

    for number, line in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
        if title := _TITLE.fullmatch(line.rstrip()):
            finish()
            well, step_name, nodes, rows = title[1], title[2], None, []
        elif columns := _NODES.fullmatch(line):
            nodes = [int(t) for t in columns[1].split()]
        elif line.strip() and not line.startswith("**"):
            row = line.split()
            if nodes is None or len(row) != 8 + len(nodes):
                raise ValueError(f"{p}:{number}: the row does not match the header of the file")
            rows.append(row)
    finish()
    return out
