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
# 25.12.2026, J. Machacek - Initial version
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Mesh around the screen of a ``*Well`` as numgeo evaluates it in ``update_well_conductance``
(``src/fem/fem_global_assemble_wells_.f90``).

The pressure in the vicinity of a well varies with ln(r). A mesh which does not resolve the well returns at a node of
the screen the pressure of a well with the *equivalent radius* r_e, which follows from the conductances
T_ij = -int(grad N_i . K . grad N_j) dV between the node i and its neighbours j outside of the well::

    sum_j T_ij (ln r_j - ln r_e) = sum_e theta_e K_e l_i

(r_j: distance from the axis of the well, theta_e: angle of the element around the axis, l_i: length of the screen which
belongs to the node). numgeo stops if r_e is not larger than the radius of the well: the mesh is too fine for a well
represented by a line of nodes.
"""

from __future__ import annotations

from itertools import pairwise
from typing import Any, NamedTuple

import numpy as np
from numpy.typing import NDArray

_Array = NDArray[np.float64]

# corners of the reference elements
_SQUARE = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], dtype=float)
_CUBE = np.array([[*c, z] for z in (-1, 1) for c in _SQUARE.tolist()], dtype=float)
_SIMPLEX = {
    3: np.array([[-1, 1, 0], [-1, 0, 1]], dtype=float),
    4: np.array([[-1, 1, 0, 0], [-1, 0, 1, 0], [-1, 0, 0, 1]], dtype=float),
}


class WellElements(NamedTuple):
    """Elements of one type around a well."""

    labels: NDArray[np.int64]  # (elements,)
    nodes: NDArray[np.int64]  # (elements, nodes which interpolate the pore water pressure)
    ngp: int  # integration points of the flow terms
    axisymmetric: bool
    mobility: _Array  # (elements, dimensions): permeability in the directions of the axes divided by the viscosity


class WellMesh(NamedTuple):
    """Result of :func:`well_mesh` for the nodes of a well, ordered along the screen."""

    nodes: list[int]
    conductance: _Array  # sum of the conductances to the neighbours outside of the well
    r_e: _Array | None  # equivalent radius; None for a well without radius and for a row of wells
    anisotropic: list[int]  # elements whose permeability differs in the plane normal to the well


def edge_neighbours(npw: int, dim: int) -> list[set[int]]:
    """Corner nodes connected to each corner node by an edge of the element.

    >>> edge_neighbours(8, 3)[0], edge_neighbours(4, 2)[0], edge_neighbours(4, 3)[0]
    ({1, 3, 4}, {1, 3}, {1, 2, 3})
    """
    if npw == dim + 1:
        return [set(range(npw)) - {i} for i in range(npw)]
    ring = [{(i - 1) % 4, (i + 1) % 4} for i in range(4)]
    if dim == 2:
        return ring
    return [ring[i] | {i + 4} for i in range(4)] + [{j + 4 for j in ring[i]} | {i} for i in range(4)]


def _gradients(npw: int, dim: int, ngp: int) -> tuple[_Array, _Array, _Array]:
    """Shape functions (points, nodes), their derivatives (points, dimensions, nodes) and the weights of the points."""
    if npw == dim + 1:  # triangle, tetrahedron: constant gradient
        return np.full((1, npw), 1.0 / npw), _SIMPLEX[npw][None], np.array([0.5 if dim == 2 else 1.0 / 6.0])
    corners = _SQUARE if dim == 2 else _CUBE
    if ngp == 15:  # hexahedra with 15 points (fem_gaussian_interpolation.f90, integration_hexahedra)
        points = np.concatenate([_CUBE * np.sqrt(5.0 / 11.0), -np.eye(3), np.eye(3), np.zeros((1, 3))])
        weights = np.repeat([121.0 / 225.0, 16.0 / 45.0, 352.0 / 225.0], [8, 6, 1])
    else:
        x, w = np.polynomial.legendre.leggauss(round(ngp ** (1.0 / dim)))
        points = np.stack([a.ravel() for a in np.meshgrid(*[x] * dim, indexing="ij")], axis=1)
        weights = np.prod(np.stack([a.ravel() for a in np.meshgrid(*[w] * dim, indexing="ij")]), axis=0)
    factors = 0.5 * (1.0 + points[:, None, :] * corners[None])  # (points, nodes, dimensions)
    shape = factors.prod(axis=2)
    slopes = [0.5 * corners[:, d] * np.delete(factors, d, axis=2).prod(axis=2) for d in range(dim)]
    return shape, np.stack(slopes, axis=1), weights


def _conductances(group: WellElements, coords: _Array) -> _Array:
    """T_ij of the elements (elements, nodes, nodes)."""
    dim = coords.shape[2]
    shape, slopes, weights = _gradients(coords.shape[1], dim, group.ngp)
    jacobian = np.einsum("pdn,enc->epdc", slopes, coords)
    volume = np.linalg.det(jacobian) * weights
    if group.axisymmetric:
        volume = volume * 2.0 * np.pi * np.einsum("pn,en->ep", shape, coords[:, :, 0])
    gradient = np.einsum("epcd,pdn->epcn", np.linalg.inv(jacobian), slopes)
    result: _Array = -np.einsum("epcn,ec,epcm,ep->enm", gradient, group.mobility, gradient, volume)
    return result


def _angle(a: _Array, b: _Array) -> float:
    return float(np.arccos(np.clip(a @ b / (np.linalg.norm(a) * np.linalg.norm(b)), -1.0, 1.0)))


def _isotropic(mobility: _Array, axis: _Array | None) -> bool:
    """Permeability isotropic in the plane normal to the well (check_radial_permeability)."""
    if axis is None:
        return bool(abs(mobility[0] - mobility[1]) <= 1.0e-6 * mobility[0])
    e1 = np.zeros(3)
    e1[int(np.argmin(np.abs(axis)))] = 1.0
    e1 -= (e1 @ axis) * axis
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)
    mean = 0.5 * float(mobility.sum() - axis @ (mobility * axis))
    flow = mobility * e1
    return bool(abs(e1 @ flow - mean) <= 1.0e-6 * mean and abs(e2 @ flow) <= 1.0e-6 * mean)


def well_mesh(
    nodes: list[int],
    groups: list[WellElements],
    xyz: dict[int, Any],
    radius: float | None,
    row: bool,
) -> WellMesh:
    """Conductances and equivalent radius of the mesh at the nodes of a well.

    Args:
        nodes: nodes of the well.
        groups: active elements around these nodes; triangles, quadrilaterals, tetrahedra or hexahedra with a linear
            interpolation of the pore water pressure.
        xyz: coordinates of the nodes.
        radius: radius of the well, ``None`` if it is not given.
        row: row of wells (``spacing``) or axisymmetric model: no equivalent radius.

    Raises:
        ValueError: an element without volume.
    """
    dim = len(xyz[nodes[0]])
    corrected = radius is not None and not row
    origin, place = np.asarray(xyz[nodes[0]], dtype=float), np.zeros(len(nodes))
    axis: _Array | None = None
    if corrected and len(nodes) > 1:  # axis through the two nodes with the largest distance (screen_axis)
        points = np.array([xyz[n] for n in nodes], dtype=float)
        origin = points[int(np.argmax(np.linalg.norm(points - points[0], axis=1)))]
        distance = np.linalg.norm(points - origin, axis=1)
        axis = (points[int(np.argmax(distance))] - origin) / distance.max()
        place = (points - origin) @ axis
    order = np.argsort(place, kind="stable")
    nodes, place = [nodes[i] for i in order], place[order]
    position = {n: i for i, n in enumerate(nodes)}

    total, total_ln, radial = np.zeros(len(nodes)), np.zeros(len(nodes)), np.zeros(len(nodes))
    anisotropic: list[int] = []
    for group in groups:
        coords = np.array([[xyz[n] for n in e] for e in group.nodes.tolist()], dtype=float)
        try:
            conductance = _conductances(group, coords)
        except np.linalg.LinAlgError as err:
            raise ValueError("element without volume") from err
        local = np.array([[position.get(n, -1) for n in e] for e in group.nodes.tolist()])
        neighbours = edge_neighbours(local.shape[1], dim)
        offset = coords - origin
        along = np.zeros(local.shape) if axis is None else offset @ axis
        r = np.linalg.norm(offset if axis is None else offset - along[..., None] * axis, axis=2)
        for e, label in enumerate(group.labels.tolist()):
            inside = local[e] >= 0
            if not inside.any():
                continue
            if corrected and axis is not None:  # elements beyond the ends of the screen
                beyond = (along[e] < 0.0) | (along[e] > place[-1])
                if (~inside & beyond & (r[e] <= 1.0e-6 * r[e].max())).any():
                    continue
                if inside.sum() < 2 and not 0.0 <= along[e].mean() <= place[-1]:
                    continue
            outer = conductance[e][np.ix_(inside, ~inside)]
            np.add.at(total, local[e][inside], outer.sum(axis=1))
            if not corrected:
                continue
            np.add.at(total_ln, local[e][inside], outer @ np.log(r[e][~inside]))
            mobility = group.mobility[e]
            if not _isotropic(mobility, axis):
                anisotropic.append(label)
            if axis is None:  # well normal to the section
                a = int(np.argmax(inside))
                b, c = (coords[e][i] - coords[e][a] for i in neighbours[a])
                radial[0] += _angle(b, c) * mobility[0]
                continue
            k_radial = 0.5 * float(mobility.sum() - axis @ (mobility * axis))
            at = {int(p): i for i, p in enumerate(local[e]) if p >= 0}
            for i, j in pairwise(range(len(nodes))):
                if i not in at or j not in at or at[j] not in neighbours[at[i]]:
                    continue
                sides = [coords[e][k] - coords[e][at[i]] for k in neighbours[at[i]] - {at[j]}]
                b, c = (s - (s @ axis) * axis for s in sides)
                part = 0.5 * _angle(b, c) * k_radial * float(place[j] - place[i])
                radial[i] += part
                radial[j] += part
    r_e = None
    if corrected and (total > 0.0).all():
        r_e = np.exp((total_ln - radial) / total)
    return WellMesh(nodes, total, r_e, anisotropic)
