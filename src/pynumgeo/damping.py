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
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Material damping of dynamic analyses: Rayleigh coefficients and Maxwell components for ``*Damping``.

``*Damping, type=Maxwell`` places viscoelastic Maxwell components in parallel with the constitutive model.
Component ``k`` is given by its largest damping ratio ``xi_k`` and the frequency ``f_k`` of this maximum. A few
components give a nearly constant damping ratio over a band of frequencies, or follow the curve of an existing
Rayleigh damping. Damping ratios are fractions (0.03 = 3 %), frequencies are in cycles per unit of time.

The components also stiffen the soil: its stiffness at the frequency ``f`` is ``stiffness(f)`` times the
stiffness of the constitutive model. Check this factor at the frequencies that matter for the model.

Examples:
    >>> from pynumgeo.damping import MaxwellDamping, rayleigh_coefficients, rayleigh_ratio
    >>> d = MaxwellDamping.constant(0.03, 0.5, 25.0)          # 3 % between 0.5 and 25 Hz
    >>> [(round(xi, 4), round(f, 2)) for xi, f in d.components]
    [(0.0235, 0.5), (0.0188, 3.52), (0.0282, 24.75)]
    >>> round(d.deviation, 3), round(d.stiffness(1.0), 2)     # largest relative deviation, stiffness at 1 Hz
    (0.015, 1.08)
    >>> alpha, beta = rayleigh_coefficients(0.03, 1.0, 9.0)   # Rayleigh damping, 3 % at 1 and 9 Hz
    >>> round(rayleigh_ratio(alpha, beta, 3.0), 4)
    0.018
    >>> len(MaxwellDamping.from_rayleigh(alpha, beta, 1.0, 9.0).components)
    2
    >>> k = d.keyword()                                      # *Damping, type=Maxwell with one line per component
    >>> k.option("type"), len(k.data)
    ('Maxwell', 3)
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

from pynumgeo.deck.keyword import Keyword

__all__ = ["MaxwellDamping", "rayleigh_coefficients", "rayleigh_ratio"]

Array = NDArray[np.float64]

#: Frequencies of the fit: number of points of the band (equal distances of log f).
_POINTS = 61
#: The frequencies f_k of the components lie between f1 / _SPAN and f2 * _SPAN. Components further outside the band
#: follow a Rayleigh curve more closely, but they mainly add stiffness.
_SPAN = 2.0
#: Largest damping ratio of a single component.
_XI_MAX = 0.9


def rayleigh_coefficients(ratio: float, f1: float, f2: float) -> tuple[float, float]:
    """Coefficients ``(alpha_R, beta_R)`` of the Rayleigh damping with the damping ratio ``ratio`` at ``f1``, ``f2``."""
    _check_band(f1, f2)
    if not (math.isfinite(ratio) and ratio >= 0):
        raise ValueError("the damping ratio must not be negative")
    w1, w2 = 2 * math.pi * f1, 2 * math.pi * f2
    return 2 * ratio * w1 * w2 / (w1 + w2), 2 * ratio / (w1 + w2)


def rayleigh_ratio(alpha: float, beta: float, f: Any) -> Any:
    """Damping ratio of the Rayleigh damping at the frequency ``f`` (number or array)."""
    w = 2 * np.pi * np.asarray(f, dtype=float)
    return _like(0.5 * (alpha / w + beta * w), f)


@dataclass(frozen=True)
class MaxwellDamping:
    """Maxwell components of ``*Damping, type=Maxwell``.

    Attributes:
        components: ``(xi_k, f_k)`` of every component: damping ratio (fraction) and frequency.
        deviation: largest relative deviation from the target within the band of a fit; ``None`` for given
            components.
    """

    components: tuple[tuple[float, float], ...]
    deviation: float | None = None

    def __post_init__(self) -> None:
        if not self.components:
            raise ValueError("Maxwell damping needs at least one component")
        for xi, f in self.components:
            if not (0 < xi < 1 and 0 < f < math.inf):
                raise ValueError("the damping ratio (fraction, 0 < ratio < 1) and the frequency must be positive")

    @classmethod
    def constant(cls, ratio: float, f1: float, f2: float, components: int = 3) -> MaxwellDamping:
        """Components with a nearly constant damping ratio between the frequencies ``f1`` and ``f2``.

        Three components deviate by at most 1.5 % of the ratio from a constant damping between 0.5 and 25 Hz. A
        wider band needs more components.
        """
        if not 0 < ratio <= 0.3:
            raise ValueError("the damping ratio must be a fraction between 0 and 0.3 (0.03 = 3 %)")
        return cls._fit(lambda f: np.full_like(f, ratio), f1, f2, components)

    @classmethod
    def from_rayleigh(cls, alpha: float, beta: float, f1: float, f2: float, components: int = 3) -> MaxwellDamping:
        """Components that follow the damping ratio of the Rayleigh damping between the frequencies ``f1`` and ``f2``.

        Rayleigh damping is largest at the ends of the band and beyond. Maxwell components have their maximum at a
        finite frequency: the fit deviates by about 10 % of the ratio. ``components`` is the largest number of
        components; the fit uses fewer if more do not improve it.
        """
        if not (alpha >= 0 and beta >= 0 and alpha + beta > 0 and math.isfinite(alpha + beta)):
            raise ValueError("the Rayleigh coefficients must not be negative and not both zero")
        _check_band(f1, f2)
        if max(rayleigh_ratio(alpha, beta, f1), rayleigh_ratio(alpha, beta, f2)) > 0.5:
            raise ValueError("the Rayleigh damping exceeds 50 % within the band: choose a narrower band")
        return cls._fit(lambda f: 0.5 * (alpha / (2 * np.pi * f) + beta * 2 * np.pi * f), f1, f2, components)

    @classmethod
    def _fit(cls, target: Callable[[Array], Array], f1: float, f2: float, components: int) -> MaxwellDamping:
        _check_band(f1, f2)
        if not 1 <= components <= 6:
            raise ValueError("the number of Maxwell components must be between 1 and 6")
        fits = [_minimax(target, f1, f2, n) for n in range(1, components + 1)]
        best = min(e for _, e in fits)
        # the smallest number of components that is as good as the best fit
        found, error = next((c, e) for c, e in fits if e <= 1.1 * best + 1e-3)
        return cls(tuple((float(xi), float(f)) for xi, f in found), float(error))

    def ratio(self, f: Any) -> Any:
        """Damping ratio at the frequency ``f`` (number or array)."""
        m = self._modulus(f)
        return _like(m.imag / (2 * m.real), f)

    def stiffness(self, f: Any) -> Any:
        """Stiffness at the frequency ``f`` related to the stiffness of the constitutive model."""
        return _like(self._modulus(f).real, f)

    @property
    def high_frequency_stiffness(self) -> float:
        """Stiffness of a very fast loading related to the stiffness of the constitutive model (critical time step)."""
        return 1.0 + float(sum(_alpha_tau(np.array([xi]), np.array([f]))[0][0] for xi, f in self.components))

    def keyword(self) -> Keyword:
        """The material keyword ``*Damping, type=Maxwell`` with one data line per component."""
        rows = [[float(f"{xi:.6g}"), float(f"{f:.6g}")] for xi, f in self.components]
        return Keyword.make("*Damping", options=[("type", "Maxwell")], data=rows)

    def _modulus(self, f: Any) -> NDArray[np.complex128]:
        c = np.array(self.components, dtype=float)
        return _modulus(c[:, 0], c[:, 1], np.asarray(f, dtype=float))


def _like(value: Any, f: Any) -> Any:
    return float(value) if np.ndim(f) == 0 else value


def _check_band(f1: float, f2: float) -> None:
    if not (0 < f1 < f2 < math.inf):
        raise ValueError("the frequencies must satisfy 0 < f1 < f2")


def _alpha_tau(xi: Array, f: Array) -> tuple[Array, Array]:
    """Stiffness ratio and relaxation time of the components (as maxwell_coefficients of numgeo)."""
    alpha = 8 * xi**2 + 4 * xi * np.sqrt(4 * xi**2 + 1)
    return alpha, 1 / (2 * np.pi * f * np.sqrt(1 + alpha))


def _modulus(xi: Array, fk: Array, f: Array) -> NDArray[np.complex128]:
    """Complex stiffness at the frequencies ``f`` related to the constitutive stiffness."""
    alpha, tau = _alpha_tau(xi, fk)
    z = 2j * np.pi * np.multiply.outer(f, tau)
    result: NDArray[np.complex128] = 1 + (alpha * z / (1 + z)).sum(axis=-1)
    return result


def _minimax(target: Callable[[Array], Array], f1: float, f2: float, n: int) -> tuple[Array, float]:
    """Fit of ``n`` components with the smallest possible largest relative deviation from ``target``.

    Levenberg-Marquardt steps for the logarithms of ``xi_k`` and ``f_k``; the weights of the frequencies grow with
    their deviation (Lawson), which turns the least-squares fit into the minimax fit.
    """
    f = np.geomspace(f1, f2, _POINTS)
    goal = target(f)
    lower = np.log(np.r_[np.full(n, 1e-6), np.full(n, f1 / _SPAN)])
    upper = np.log(np.r_[np.full(n, _XI_MAX), np.full(n, f2 * _SPAN)])
    start = np.geomspace(f1, f2, n) if n > 1 else np.array([math.sqrt(f1 * f2)])
    p = np.r_[np.log(np.clip(0.7 * target(start), 1e-5, 0.5)), np.log(start)]
    w = np.ones(_POINTS)

    def deviation(q: Array) -> Array:
        m = _modulus(np.exp(q[:n]), np.exp(q[n:]), f)
        d: Array = m.imag / (2 * m.real) / goal - 1
        return d

    best, error = p, float(np.abs(deviation(p)).max())
    for cycle in range(25):
        mu = 1e-3
        r = np.sqrt(w) * deviation(p)
        for _ in range(60 if cycle == 0 else 6):
            jac = np.array([(np.sqrt(w) * deviation(p + 1e-6 * e) - r) / 1e-6 for e in np.eye(2 * n)]).T
            a, g = jac.T @ jac, jac.T @ r
            for _ in range(12):
                q = np.clip(p - np.linalg.solve(a + np.diag(mu * np.diag(a) + 1e-12), g), lower, upper)
                rq = np.sqrt(w) * deviation(q)
                if rq @ rq < r @ r:
                    break
                mu *= 4
            else:
                break
            gain = float(r @ r - rq @ rq)
            p, r, mu = q, rq, max(mu / 5, 1e-9)
            if gain < 1e-10 * float(r @ r):
                break
        d = np.abs(deviation(p))
        if d.max() < error:
            best, error = p, float(d.max())
        w = w * (d + 1e-3 * d.max() + 1e-15)
        w = w / w.mean()
    order = np.argsort(best[n:])
    return np.column_stack([np.exp(best[:n])[order], np.exp(best[n:])[order]]), error
