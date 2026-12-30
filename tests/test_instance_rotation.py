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
# 22.12.2026, J. Machacek - Initial version
# 30.12.2026, J. Machacek - Own ids for the axis of a rotation (NG-READ-PART-012, NG-READ-PART-013)
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Rotation and translation of instances (``*Instance``) in the reader."""

from __future__ import annotations

import math

import numpy as np
import pytest

from pynumgeo.io.reader import parse_text

TRUSS = {2: "u2-truss", 3: "u2-truss-3D"}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 22.12.2026
#
# History
# 22.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def read(points, *rows):
    """Coordinates and issues of one instance with two nodes and the given data lines."""
    lines = ["*Part, name=P", "*Node"]
    lines += [f"{i}, " + ", ".join(str(x) for x in p) for i, p in enumerate(points, 1)]
    lines += [f"*Element, type={TRUSS[len(points[0])]}", "1, 1, 2", "*End part"]
    lines += ["*Assembly, name=A", "*Instance, name=I, part=P", *rows, "*End instance", "*End assembly"]
    res = parse_text("\n".join(lines) + "\n")
    return res.deck.mesh.coords, {i.id for i in res.issues if i.id.startswith("NG-READ-PART")}


@pytest.mark.parametrize(
    ("rows", "expected"),
    [
        # a quarter turn about the origin and about (1, 0): counterclockwise for an axis in the direction of z
        (["0., 0., 0., 0., 0., 1., 90."], [[0.0, 2.0], [-1.0, 0.0]]),
        (["1., 0., 0., 1., 0., 1., 90."], [[1.0, 1.0], [0.0, -1.0]]),
        # the axis runs from the first to the second point: exchanged points turn the other way
        (["0., 0., 1., 0., 0., 0., 90."], [[0.0, -2.0], [1.0, 0.0]]),
        # rotation first, then the translation, independent of the order of the lines
        (["10., 20.", "1., 0., 0., 1., 0., 1., 90."], [[11.0, 21.0], [10.0, 19.0]]),
        (["1., 0., 0., 1., 0., 1., 90.", "10., 20."], [[11.0, 21.0], [10.0, 19.0]]),
    ],
)
def test_rotation_in_the_plane(rows, expected):
    coords, ids = read([(2.0, 0.0), (0.0, 1.0)], *rows)
    np.testing.assert_allclose(coords, expected, atol=1e-12)
    assert ids == {"NG-READ-PART-009"}


def test_rotation_in_space():
    # a third of a turn about the space diagonal maps x to y, y to z and z to x
    coords, _ = read([(1.0, 0.0, 0.0), (0.0, 1.0, 0.0)], "0., 0., 0., 1., 1., 1., 120.")
    np.testing.assert_allclose(coords, [[0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], atol=1e-12)
    # axis with components of both signs: points on the axis stay, distances and the sense of rotation are kept
    p1, p2 = np.array([0.0, 1.0, 0.0]), np.array([2.0, 0.0, -1.0])
    x = np.array([1.5, 2.0, 0.5])
    coords, _ = read([tuple(p1 + 0.5 * (p2 - p1)), tuple(x)], "0., 1., 0., 2., 0., -1., 40.")
    np.testing.assert_allclose(coords[0], p1 + 0.5 * (p2 - p1), atol=1e-12)
    n = (p2 - p1) / np.linalg.norm(p2 - p1)
    a, b = [v - p1 - ((v - p1) @ n) * n for v in (x, coords[1])]
    assert math.degrees(math.atan2(np.cross(a, b) @ n, a @ b)) == pytest.approx(40.0)
    assert np.linalg.norm(b) == pytest.approx(np.linalg.norm(a))
    assert (coords[1] - p1) @ n == pytest.approx((x - p1) @ n)


@pytest.mark.parametrize(
    ("row", "issue"),
    [
        ("1., 0., 0., 1., 0., 0., 90.", "NG-READ-PART-012"),
        ("0., 0., 0., 1., 0., 0., 90.", "NG-READ-PART-013"),
    ],
)
def test_axis_refused_by_numgeo(row, issue):
    coords, ids = read([(2.0, 0.0), (0.0, 1.0)], row)
    assert ids == {issue}
    np.testing.assert_allclose(coords, [[2.0, 0.0], [0.0, 1.0]])
