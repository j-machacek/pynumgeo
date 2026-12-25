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
# 26.10.2026, J. Machacek - Initial version
# 13.11.2026, J. Machacek - ArcLengthSummary, read_arc_length_summaries (strength reduction with arc-length control)
# 14.11.2026, J. Machacek - FosBasis
# 12.12.2026, J. Machacek - Expose the timing report and compact matrix sizes
# 25.12.2026, J. Machacek - Results of *Well: WellStep, read_well_file (with help of Claude Opus 5.6)
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Readers for numgeo's result files (numpy and the standard library only).

* :func:`open_results` -> :class:`Results` of one job: VTK frames (:meth:`Results.frames`), print output
  (:meth:`Results.print_files`, :meth:`Results.print_series`), the status file (:meth:`Results.sta`,
  :meth:`Results.arc_length_summaries`, :meth:`Results.time_statistics`), the wells (:meth:`Results.well`).
* Single files: :func:`read_vtu`, :func:`read_vtm`, :func:`read_pvd` (:mod:`~pynumgeo.results.vtk`),
  :func:`read_print_file`, :func:`read_print_blocks` (:mod:`~pynumgeo.results.printfiles`),
  :func:`read_sta`, :func:`read_arc_length_summaries`, :func:`read_msg_steps` (:mod:`~pynumgeo.results.sta`),
  :func:`read_well_file` (:mod:`~pynumgeo.results.wells`).
* :func:`voigt_to_tensor`: stresses/strains as tensors with explicit component order and shear.

Values are returned as numgeo writes them: total time, Voigt components in the file's order, strains with
engineering shear, reaction forces with numgeo's sign. The format details and the source
lines they come from are in the module docstrings.

Examples:
    >>> import pathlib, tempfile
    >>> d = pathlib.Path(tempfile.mkdtemp())
    >>> (d / "sim-print-out").mkdir()
    >>> _ = (d / "sim-print-out" / "SOIL.TOP_node_3.dat").write_text(
    ...     "    Time             U1             U2             U3\\n"
    ...     ".500000000E+00   0.100000E-02   0.211464-100   0.000000E+00\\n")
    >>> s = open_results(d, "sim").print_series("soil.top", kind="node", index=3)
    >>> s.columns, s.values.tolist()
    (['U1', 'U2', 'U3'], [[0.001, 2.11464e-101, 0.0]])
"""

from pynumgeo.results.printfiles import (
    PrintFileInfo,
    PrintFormatError,
    PrintKind,
    PrintSeries,
    list_print_files,
    read_print_blocks,
    read_print_file,
    read_print_rows,
)
from pynumgeo.results.results import Frame, Results, open_results
from pynumgeo.results.sta import (
    ArcLengthSummary,
    CompactMatrix,
    FosBasis,
    StaRow,
    TimeStatistics,
    Timing,
    parse_time_statistics,
    read_arc_length_summaries,
    read_msg_steps,
    read_sta,
    read_time_statistics,
)
from pynumgeo.results.tensors import voigt_to_tensor
from pynumgeo.results.vtk import DataArray, PvdEntry, VtmEntry, VtuData, read_pvd, read_vtm, read_vtu
from pynumgeo.results.wells import WellStep, read_well_file

__all__ = [
    "ArcLengthSummary",
    "CompactMatrix",
    "DataArray",
    "FosBasis",
    "Frame",
    "PrintFileInfo",
    "PrintFormatError",
    "PrintKind",
    "PrintSeries",
    "PvdEntry",
    "Results",
    "StaRow",
    "TimeStatistics",
    "Timing",
    "VtmEntry",
    "VtuData",
    "WellStep",
    "list_print_files",
    "open_results",
    "parse_time_statistics",
    "read_arc_length_summaries",
    "read_msg_steps",
    "read_print_blocks",
    "read_print_file",
    "read_print_rows",
    "read_pvd",
    "read_sta",
    "read_time_statistics",
    "read_vtm",
    "read_vtu",
    "read_well_file",
    "voigt_to_tensor",
]
