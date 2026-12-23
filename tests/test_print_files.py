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
# 22.12.2026, J. Machacek - Initial version
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Reader of the print files: headers of numgeo since 22.12.2026 (same columns as the rows) and of earlier versions."""

from __future__ import annotations

from pathlib import Path

import pytest

from pynumgeo.results.printfiles import read_print_file

CONTACT_2D = "     Normal stress   Tang stress x  Tang stress y   Contact force x   Contact force y"
FDYN = "          FDYN1          FDYN2          FDYN3"
U = "             U1             U2             U3"
CON_F = "      Connector force"


def _write(path: Path, header: str, nvalues: int) -> Path:
    row = f"{1.0:.9E}" + "".join(f"  {float(i + 1):.6E}" for i in range(nvalues))
    path.write_text(header + "\n" + row + "\n", encoding="latin-1")
    return path


def test_node_header_lists_fdyn_last(tmp_path: Path):
    s = read_print_file(_write(tmp_path / "N_node_1.dat", "    Time" + U + CONTACT_2D + CON_F + FDYN, 12))
    assert s.columns[-4:] == ["Connector force", "FDYN1", "FDYN2", "FDYN3"]
    assert [float(s.column(f"FDYN{k}")[0]) for k in (1, 2, 3)] == [10.0, 11.0, 12.0]
    assert s.issues == ()


def test_earlier_node_header_lists_fdyn_before_contact(tmp_path: Path):
    header = ("    Time" + U + FDYN + CONTACT_2D + CON_F).ljust(500)
    s = read_print_file(_write(tmp_path / "N_node_1.dat", header, 12))
    assert [float(s.column(f"FDYN{k}")[0]) for k in (1, 2, 3)] == [10.0, 11.0, 12.0]
    assert float(s.column("Connector force")[0]) == 9.0
    assert [i.id for i in s.issues] == ["NG-RESULT-001"]


@pytest.mark.parametrize(
    ("shear", "ids"), [(("13", "23"), []), (("23", "13"), ["NG-RESULT-003"])], ids=["current", "earlier"]
)
def test_element_shear_strains_follow_the_rows(tmp_path: Path, shear: tuple[str, str], ids: list[str]):
    names = ["STRAIN11", "STRAIN22", "STRAIN33", "STRAIN12", *(f"STRAIN{c}" for c in shear), "VOID"]
    s = read_print_file(_write(tmp_path / "E_element_1.dat", "    Time       " + "       ".join(names), 7))
    assert [float(s.column(n)[0]) for n in ("STRAIN12", "STRAIN13", "STRAIN23", "VOID")] == [4.0, 5.0, 6.0, 7.0]
    assert [i.id for i in s.issues] == ids


def test_element_integration_point_columns(tmp_path: Path):
    names = [f"X{k}_IP{j}" for j in (1, 2) for k in (1, 2, 3)] + ["STRESS11", "STRESS22", "STRESS33"]
    names += ["STRESS12", "STRESS13", "STRESS23"]
    s = read_print_file(_write(tmp_path / "E_element_1.dat", "    Time        " + "         ".join(names), 12))
    assert s.columns == names and float(s.column("X2_IP2")[0]) == 5.0 and s.issues == ()


@pytest.mark.parametrize("length", [500, 720])
def test_only_headers_of_earlier_versions_are_cut(tmp_path: Path, length: int):
    names = [f"SVAR{k:03d}" for k in range(1, 121)]
    header = ("    Time" + "".join(f"        {n}" for n in names))[:length].rstrip()
    n = len(header.split()) - 1
    s = read_print_file(_write(tmp_path / "E_element_1.dat", header.ljust(length, "X"), n))
    assert [i.id for i in s.issues] == (["NG-RESULT-005"] if length == 500 else [])
