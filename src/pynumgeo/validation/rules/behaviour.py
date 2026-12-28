# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#                                                pynumgeo
#                              Python API for the finite element code numgeo
#                                     Copyright (C) 2026 Jan Machacek
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
#
# pynumgeo writes, checks and runs numgeo input files and reads numgeo results. It follows the
# development of numgeo: new developments in the numgeo source code are taken over into the API, and a
# CI pipeline tests every change.
#
# License: BSD-3-Clause, see LICENSE.
#
# History
# 26.10.2026, J. Machacek - Initial version
# 27.10.2026, J. Machacek - Fluctuation blocks of *Initial conditions checked per element set
# 30.10.2026, J. Machacek - *Model change, friction (NG-CONT-125, numgeo-src 60fca8b5)
# 03.11.2026, J. Machacek - Point files of *Assign material, from-file (NG-MAT-130 to NG-MAT-132)
# 07.11.2026, J. Machacek - Mohr-Coulomb friction with softening: NG-CONT-110, NG-CONT-125, NG-CONT-126 and
#                           NG-CONT-127 (uncommitted numgeo-src of 06.11.2026)
# 13.11.2026, J. Machacek - *Reduction, arc-length (NG-STEP-132, NG-STEP-133); embedded reduction (NG-CONT-117 to 120)
# 14.11.2026, J. Machacek - Line numbers of arc_length_.f90 in NG-STEP-133 (uncommitted numgeo-src of 14.11.2026)
# 15.11.2026, J. Machacek - Pressure HPi / HP (NG-LOAD-115), water-filled gap also with IPS (NG-CONT-128,
#                           NG-CONT-129), *PFEM remeshing (NG-STEP-134)
# 19.11.2026, J. Machacek - Small sliding of IPS contact pairs: sliding=small of *Contact pair and *Model change,
#                           contact pair (NG-CONT-130 to NG-CONT-134); line numbers of numgeo-src 1f48283 in the
#                           rules on *Contact pair and *Model change
# 20.11.2026, J. Machacek - *Reduction, arc-length of numgeo-src e15b379: finite positive option values, data line
#                           and numbers of *Reduction (NG-STEP-135), iteration limits of the step (NG-STEP-133);
#                           line numbers of read_step_.f90 of numgeo-src 1f48283 in all rules
# 07.12.2026, J. Machacek - numgeo-src 415c09f: *PPP-stabilisation with stiffness= and c [, f_max] (NG-MAT-116,
#                           NG-MAT-133), *Relative permeability=tabular (NG-MAT-134), SANISAND-MS (NG-MAT-135),
#                           *Dsload, type= (NG-LOAD-116), tabular ground springs (NG-LOAD-117), u10pp4/u20pp8
#                           (NG-LOAD-118), *Contact integration and integration=, nigp, sliding distance of
#                           *Contact pair (NG-CONT-135 to NG-CONT-138), IPS contact output (NG-OUT-105), *PFEM
#                           write (NG-STEP-136, NG-STEP-137), *Dynamic, initial (NG-STEP-138), initial velocity
#                           and acceleration (NG-IC-111 to NG-IC-113)
# 10.12.2026, J. Machacek - numgeo chooses the integration of the IPS contact faces: *Contact integration and
#                           integration= removed (NG-CONT-135, NG-CONT-136), nigp in 2D and 3D with the numbers
#                           allowed for the face types (NG-CONT-136), merged pairs with the same nigp (NG-CONT-138),
#                           NG-MESH-102 not for IPS pairs; numgeo-src d4f4389: allocation= of *Contact pair
#                           (NG-CONT-137, merged pairs NG-CONT-139) instead of sliding distance, line numbers of
#                           read_contact_pairing_.f90 and contact_.f90
# 12.12.2026, J. Machacek - Validate compact direct solves, nodal force control and thermal inputs
# 19.12.2026, J. Machacek - Check interpolation and the axes of spatial initial state variables
# 20.12.2026, J. Machacek - Check directional conductivity tables and excess pressure termination
# 21.12.2026, J. Machacek - Check structural strain and tendon input
# 22.12.2026, J. Machacek - Maxwell damping (NG-MAT-105, NG-MAT-137), volumetric contraction (NG-LOAD-120),
#                            bulk viscosity (NG-MAT-138), u4p4-ax-sw is axisymmetric (NG-MESH-107 removed)
# 23.12.2026, J. Machacek - numgeo-src 38dbaf8: options are compared by their names
#                           (NG-BC-103, NG-CONT-104, NG-CONT-112, NG-CONT-114, NG-STEP-101; NG-BC-104, NG-CONT-107 to
#                           NG-CONT-109 removed), strategies of *Extrapolation (NG-STEP-141 instead of NG-STEP-105),
#                           saved reaction forces of any earlier step (NG-LOAD-108; NG-LOAD-107 removed), compliant
#                           base and ground springs (NG-LOAD-110, NG-LOAD-111, NG-LOAD-122), direction Z in plane
#                           models (NG-LOAD-121), *Boundary-flexible (NG-BC-111), geostatic stress beyond the given
#                           elevations (NG-IC-104, NG-IC-105), *Output, user (NG-OUT-106); NG-LOAD-112, NG-MAT-107
#                           and NG-MAT-119 removed (numgeo was corrected); shell sections (NG-MAT-139),
#                           nigp of edges up to 12 and 20 points (NG-CONT-136)
#                         - Beam and shell surfaces in contact pairs (NG-CONT-140 to NG-CONT-145) and the residual
#                           saturation of *Hydraulic (NG-MAT-140)
# 25.12.2026, J. Machacek - numgeo-src working tree of 25.12.2026, groundwater: *Well (NG-LOAD-123 to NG-LOAD-127),
#                           *Hydraulic evaluation (NG-MAT-141), elements without explicit time integration
#                           (NG-STEP-142), line numbers of the sources
#                         - Mesh around wells: neighbouring nodes and permeability (NG-LOAD-128), equivalent radius of
#                           the mesh (NG-LOAD-129), screen on a diagonal of an element (NG-LOAD-127), length of the
#                           name (NG-LOAD-123); values of *Permeability (NG-MAT-142), options of *Solver
#                           (NG-STEP-143)
#                         - *Solver, Schwarz (NG-STEP-122, NG-STEP-123, NG-STEP-143), line numbers of read_step_.f90
# 26.12.2026, J. Machacek - *Hydraulic evaluation = profile (NG-MAT-141), line numbers of the sources
#                         - *Frequency = <n>, first increment (NG-OUT-102)
#                         - *Solver, Schwarz, local= (NG-STEP-123, NG-STEP-143)
#                         - *Controls, pw, balance (NG-STEP-107, NG-STEP-144)
# 27.12.2026, J. Machacek - *Hydraulic evaluation: profile of all element shapes, contact pairs, embedded regions and
#                           explicit dynamics (NG-MAT-141), line numbers of the sources
#                         - numgeo-src 91ee2e9: CAM-S (NG-MAT-143, NG-MAT-144), host elements of *Embedded region
#                           (NG-CONT-146), *Contact penalty (NG-LOAD-130 instead of NG-LOAD-101 and NG-LOAD-102:
#                           numgeo was corrected)
# 28.12.2026, J. Machacek - Maxwell damping of truss, beam and shell elements (NG-MAT-137), line numbers of the sources
#                         - CAM-S: bulk_water of a material without phases= (NG-MAT-143)
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Rules on numgeo's behaviour in particular cases: input that numgeo rejects, ignores, clamps or reads
differently than the text suggests. Every rule names the solver source it mirrors (``source``).

Names of models that the public catalogue does not describe are compared by their hash
(:meth:`~pynumgeo.catalogue.Catalogue.is_private_name`) and never spelled out here.

Examples:
    >>> from pynumgeo.io.reader import parse_text
    >>> from pynumgeo.validation import validate
    >>> deck = parse_text("*Amplitude, name=A, type=tabular\\n0., 1.\\n").deck
    >>> [i.id for i in validate(deck, select=["NG-AMPL-101"])]
    ['NG-AMPL-101']
"""

from __future__ import annotations

import hashlib
import math
import re
from collections.abc import Callable, Iterable, Iterator
from itertools import pairwise
from pathlib import Path
from typing import Any, NamedTuple

import numpy as np

from pynumgeo import catalogue as _cat
from pynumgeo.deck.deck import Deck, Material, Section, Step
from pynumgeo.deck.keyword import Keyword, Token
from pynumgeo.io.lexer import _delete_blanks, _drop_trailing_comma, upper_ascii
from pynumgeo.io.material_points import (
    MaterialAssignment,
    MaterialPoints,
    MaterialPointsError,
    assign_materials,
    read_material_points,
)
from pynumgeo.io.numbers import parse_real
from pynumgeo.validation.engine import Context, Finding, rule
from pynumgeo.validation.rules.keywords import (
    arc_length_reduction,
    display,
    is_int_token,
    is_real_token,
    line_text,
    model_change_branch,
    output_type,
)
from pynumgeo.validation.rules.well_mesh import WellElements, WellMesh, edge_neighbours, well_mesh

__all__ = ["bc_type"]


# ----------------------------------------------------------------------------- helpers
_C3D20 = ("C3D20", "C3D20R")


def _key(name: str | None) -> str:
    return "" if name is None else name.upper().replace(" ", "").replace("\t", "")


def _hash(name: str) -> str:
    return hashlib.sha256(_cat.normalise_name(name).encode()).hexdigest()[:20]


# Hashes of names the public catalogue omits (catalogue ``private_name_hashes``).
_H_WITHHELD = "a797b3b5132443f92e07"  # a material model the public catalogue omits
_H_FRIC_HYPO = "973b59146abc43a961ea"  # a hypoplastic friction model without implementation
_H_FRIC_HYPO_IC = frozenset(
    {  # hypoplastic friction models that take the initial contact state
        "a9b686e099cf711a2226",
        "c2895bdb60eaeaa33581",
        "0159db5c2c0bd2eb232c",
        "ffb68991e14d625f9a53",
        "f9c5f63030358e1dc8ab",
    }
)
_H_FRIC_SANISAND = "e2da4af484ecb08eb127"  # friction model whose initial state has no effect
_H_FRIC_17 = frozenset({"c2895bdb60eaeaa33581", "0159db5c2c0bd2eb232c", "a9b686e099cf711a2226"})  # 17 values
_H_FRIC_HCA = frozenset({"ffb68991e14d625f9a53", "f9c5f63030358e1dc8ab"})  # 37 values


def _num(t: Token | None) -> float | None:
    if t is None or isinstance(t, bool):
        return None
    if isinstance(t, (int, float)):
        return float(t)
    if is_real_token(t):
        try:
            return float(t.replace("d", "e").replace("D", "E"))
        except ValueError:
            return None
    return None


def _flat(rows: Iterable[list[Token]]) -> list[Token]:
    return [t for r in rows for t in r]


def _loc(kw: Keyword, fallback: str) -> str:
    return kw.source or fallback


def _mloc(m: Material) -> str:
    return m.source or f"material {m.name}"


def _sloc(st: Step, kw: Keyword | None = None) -> str:
    if kw is not None and kw.source:
        return kw.source
    return st.source or f"step {st.name}"


def _mech(m: Material) -> str:
    p = m.property("*Mechanical")
    return _key(p.value) if p is not None else ""


def _ndim(ctx: Context) -> int:
    """numgeo's model dimension: 3 if any element type is 3D (src/input/scanning_for_numbers_.f90:247)."""
    for b in ctx.deck.mesh.blocks:
        try:
            if ctx.catalogue.element_type(b.type).ndim == 3:
                return 3
        except KeyError:
            continue
    return 2


def _etype(ctx: Context, name: str) -> _cat.ElementTypeSpec | None:
    try:
        return ctx.catalogue.element_type(name)
    except KeyError:
        return None


def _elset_members(deck: Deck, name: str) -> set[int] | None:
    """Element labels of a set, ``None`` if unknown or a query numgeo evaluates."""
    try:
        s = deck.mesh.elset(name)
    except KeyError:
        return None
    if s.kind not in ("list", "generate") and not s.members.size:
        return None
    return set(s.members.tolist())


def _nset_members(deck: Deck, name: str) -> set[int] | None:
    try:
        s = deck.mesh.nset(name)
    except KeyError:
        return None
    if s.kind not in ("list", "generate") and not s.members.size:
        return None
    return set(s.members.tolist())


def _element_types(deck: Deck) -> dict[int, str]:
    out: dict[int, str] = {}
    for b in deck.mesh.blocks:
        t = _key(b.type)
        for lab in b.labels.tolist():
            out[int(lab)] = t
    return out


def _material_types(ctx: Context) -> dict[str, set[str]]:
    """Element types per material (upper-case names), from the material assignments."""
    deck = ctx.deck
    types = _element_types(deck)
    out: dict[str, set[str]] = {}
    for s in deck.sections:
        mem = _elset_members(deck, s.elset)
        if mem is None:
            continue
        out.setdefault(_key(s.material), set()).update(types[e] for e in mem if e in types)
    return out


def _canon(ctx: Context, name: str) -> str:
    e = _etype(ctx, name)
    return _key(e.name) if e is not None else _key(name)


def _node_dofs(ctx: Context) -> dict[int, set[str]]:
    """Degrees of freedom per node label: union over the elements connected to it."""
    out: dict[int, set[str]] = {}
    for b in ctx.deck.mesh.blocks:
        e = _etype(ctx, b.type)
        if e is None:
            continue
        dofs = set(e.dofs)
        for n in np.unique(b.connectivity).tolist():
            out.setdefault(int(n), set()).update(dofs)
    return out


def _step_items(deck: Deck) -> Iterator[tuple[int, Step, int, Keyword]]:
    for si, st in enumerate(deck.steps):
        for ki, kw in enumerate(st.items):
            yield si, st, ki, kw


def _model_kws(deck: Deck, keyword: str) -> list[Keyword]:
    return [k for k in deck.keywords if k.keyword == keyword]


def _removed_elements(deck: Deck) -> Iterator[tuple[Step, bool, set[int]]]:
    """Every step, whether it removes or adds elements (*Model change), and the elements that are removed in it. Ends
    before a step whose element sets cannot be resolved from the deck."""
    removed: set[int] = set()
    for st in deck.steps:
        changes = [kw for kw in st.items if model_change_branch(kw) == "ELEMENTS"]
        for kw in changes:
            for name in _flat(kw.data):
                members = _elset_members(deck, str(name))
                if members is None:
                    return
                removed = removed | members if "REMOVE" in _opt_text(kw) else removed - members
        yield st, bool(changes), removed


def _opt_text(kw: Keyword) -> str:
    """Option text as numgeo searches it (after the first comma, upper case, no blanks)."""
    t = line_text(kw)
    c = t.find(",")
    return t[c + 1 :] if c >= 0 else ""


def _has_option(kw: Keyword, name: str) -> bool:
    return any(k == name for k, _ in kw.options)


# ============================================================================= model, mesh, amplitudes
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MESH-101 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MESH-101",
    "error",
    "bi-quadratic is not available for u4p4-sat-3d-mini",
    source="src/database/database.f90:2634-2635 (add_nodes); src/input/scanning_for_numbers_.f90:250-258",
)
def biquadratic_mini(ctx: Context) -> Iterator[Finding]:
    blocks = ctx.deck.mesh.blocks
    flagged = any(_key(k) in ("BI-QUADRATIC", "P-REFINEMENT") for b in blocks for k, _ in b.options)
    if flagged and any(_canon(ctx, b.type) == "U4P4-SAT-3D-MINI" for b in blocks):
        yield (
            "bi-quadratic (p-refinement) is requested in a model with u4p4-sat-3d-mini elements; numgeo "
            "cannot convert them (the conversion in add_nodes is unreachable)"
        )


@rule(
    "NG-MESH-102",
    "warning",
    "20-node elements with contact (not IPS) should be converted with bi-quadratic",
    source="src/input/scanning_for_numbers_.f90:424-436; IPS: Gauss 3 x 3 on the faces of 20-node hexahedra "
    "(src/contacts/contact_ips_library_.f90, numgeo-src d4f4389)",
)
def serendipity_contact(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    # IPS pairs integrate the faces of 20-node hexahedra with 3 x 3 Gauss points, which transmit a uniform contact
    # pressure exactly (numgeo-src d4f4389): the advice concerns the other discretisations only
    if not any(_pair_discretisation(kw) != "IPS" for kw in _model_kws(deck, "*CONTACTPAIR")):
        return
    if any(
        _key(k) in ("BI-QUADRATIC", "P-REFINEMENT") or _key(b.type) in _C3D20
        for b in deck.mesh.blocks
        for k, _ in b.options
    ):
        return
    t20 = sorted(
        {b.type.lower() for b in deck.mesh.blocks if (e := _etype(ctx, b.type)) and e.nnodes == 20 and e.ndim == 3}
    )
    if t20:
        yield (
            f"3D elements with 20 nodes ({', '.join(t20)}) are combined with contact pairs that are not IPS; convert "
            "them to 27-node elements with the bi-quadratic option of *Element (numgeo's own warning is never shown)"
        )


@rule(
    "NG-MESH-103",
    "error",
    "user elements are not supported",
    source="src/input/scanning_for_numbers_.f90:237-242 (the type must be in the element library)",
)
def user_elements(ctx: Context) -> Iterator[Finding]:
    for i, kw in enumerate(ctx.deck.keywords):
        if kw.keyword in ("*USERELEMENT", "*UELPROPERTY"):
            yield (
                f"{display(ctx.catalogue, kw.keyword)} is not supported (user element types are never added "
                "to the element library)",
                _loc(kw, f"keywords[{i}]"),
            )


def _surface_nodes(deck: Deck, surf_rows: list[tuple[str, ...]]) -> set[int] | None:
    nodes: set[int] = set()
    for r in surf_rows:
        if not r:
            continue
        mem = _nset_members(deck, r[0])
        if mem is None:
            return None
        nodes |= mem
    return nodes


def _contact_surfaces(deck: Deck) -> set[str]:
    return {_key(str(t)) for kw in _model_kws(deck, "*CONTACTPAIR") for r in kw.data for t in r[:2]}


@rule(
    "NG-MESH-104",
    "error",
    "node-based surfaces must not take in truss or beam elements unintentionally",
    source="src/input/read_surface_.f90:242-296 (read_surface)",
)
def surface_beams(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    line_types = {
        _key(b.type)
        for b in deck.mesh.blocks
        if (e := _etype(ctx, b.type)) is not None and e.family.startswith(("truss", "Timoshenko beam"))
    }
    if not line_types:
        return
    contact = _contact_surfaces(deck)
    for s in deck.mesh.surfaces:
        if s.type != "node":
            continue
        nodes = _surface_nodes(deck, s.rows)
        if not nodes:
            continue
        node_list = list(nodes)
        covered = [
            (b, np.all(np.isin(b.connectivity, node_list), axis=1))
            for b in deck.mesh.blocks
            if _key(b.type) in line_types
        ]
        hit = [(b, c) for b, c in covered if c.any()]
        if not hit:
            continue
        # A surface on beams only (ground springs along a beam) is intended; mixed/contact ones are not.
        mixed = any(
            _key(b.type) not in line_types and np.isin(b.connectivity, node_list).any() for b in deck.mesh.blocks
        )
        if s.key in contact or mixed:
            b, c = hit[0]
            lab = int(b.labels[int(np.argmax(c))])
            yield (
                f"node-based surface {s.name} contains all nodes of {b.type.lower()} element {lab}; numgeo "
                "adds the truss/beam element to the surface"
                + (" used in *Contact pair" if s.key in contact else " together with the solid faces")
            )


@rule(
    "NG-MESH-105",
    "error",
    "node-based surfaces are not possible with u3p2-sat elements",
    source="src/input/read_surface_.f90:265-266; src/fem/fem_element_faces.f90:86-91",
)
def surface_u3p2(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    if not any(_canon(ctx, b.type) == "U3P2-SAT" for b in deck.mesh.blocks):
        return
    for s in deck.mesh.surfaces:
        if s.type == "node":
            yield (f"node-based surface {s.name} in a model with u3p2-sat elements: numgeo stops in element_face_nodes")


@rule(
    "NG-MESH-106",
    "error",
    "bi-quadratic conversion needs every element to be convertible",
    source="src/input/scanning_for_numbers_.f90:192-226,250-258,277,424-448 (scanning_for_numbers)",
)
def biquadratic_mix(ctx: Context) -> Iterator[Finding]:
    blocks = ctx.deck.mesh.blocks
    serendipity, three_d, flag = False, False, False
    n_all = n_conv = 0
    for b in blocks:
        e = _etype(ctx, b.type)
        if e is None:
            return
        # C3D20/C3D20R switch the conversion on themselves (scanning_for_numbers_.f90:190-193)
        # the option of one *Element statement holds for all elements of the model
        flag = flag or any(_key(k) in ("BI-QUADRATIC", "P-REFINEMENT") for k, _ in b.options) or _key(b.type) in _C3D20
        three_d = three_d or e.ndim == 3
        if three_d and (e.nnodes == 20 or (e.nnodes == 8 and flag)):
            serendipity = True
        n = int(b.labels.shape[0])
        n_all += n
        if serendipity:
            n_conv += n
    if serendipity and flag and n_conv != n_all:
        yield (
            f"bi-quadratic conversion of {n_conv} of {n_all} elements: numgeo converts only when all elements "
            "are 20-node (or flagged 8-node) 3D elements and stops otherwise; the option of one *Element "
            "statement holds for the whole model"
        )


@rule(
    "NG-AMPL-101",
    "error",
    "a tabular amplitude needs at least two points",
    source="src/database/amplitude_.f90:441-445 (amplitude_get_value_at_time)",
)
def tabular_points(ctx: Context) -> Iterator[Finding]:
    for a in ctx.deck.amplitudes:
        if _key(a.type) != "TABULAR":
            continue
        vals = _flat(a.data)
        if len(a.data) == 1 and len(a.data[0]) == 1 and not is_real_token(a.data[0][0]):
            continue  # values in a file
        if len(vals) < 4:
            yield (
                f"amplitude {a.name}: type=tabular needs at least two points (t, value); numgeo evaluates "
                "x(0) for a one-point table",
                a.source or f"amplitude {a.name}",
            )


_LAB_COMPONENTS = ("S11", "S12", "S22", "S33", "S11-S22")


@rule(
    "NG-AMPL-102",
    "error",
    "lab-cyclic amplitudes accept only the components s11, s12, s22, s33, s11-s22",
    source="src/input/read_amplitude_.f90:351; src/database/amplitude_.f90:526-547",
)
def lab_component(ctx: Context) -> Iterator[Finding]:
    for a in ctx.deck.amplitudes:
        if _key(a.type) != "LAB-CYCLIC-STRESS-STRAIN-CONTROL":
            continue
        for r in a.data:
            if len(r) >= 2 and _key(str(r[1])) not in _LAB_COMPONENTS:
                yield (
                    f"amplitude {a.name}: component {r[1]!r} is not one of s11, s12, s22, s33, s11-s22 "
                    "(numgeo accepts any text containing one of them)",
                    a.source or f"amplitude {a.name}",
                )


@rule(
    "NG-AMPL-103",
    "warning",
    "equally spaced amplitudes start at t = dx",
    source="src/input/read_amplitude_.f90:493-496; src/database/amplitude_.f90:380-392",
)
def equally_spaced(ctx: Context) -> Iterator[Finding]:
    for a in ctx.deck.amplitudes:
        if _key(a.type) == "EQUALLY_SPACED":
            yield (
                f"amplitude {a.name}: type=equally_spaced places value i at t = i*dx (not (i-1)*dx); the first "
                "value holds from t = 0 to dx; use type=tabular for other times",
                a.source or f"amplitude {a.name}",
            )


_FILE_OK = re.compile(r"^[a-z0-9_.\-]+$")


@rule(
    "NG-AMPL-104",
    "error",
    "amplitude data files must be lower-case names without path",
    source="src/input/read_amplitude_.f90:452-460,535-540",
)
def amplitude_files(ctx: Context) -> Iterator[Finding]:
    for a in ctx.deck.amplitudes:
        t = _key(a.type)
        name: Token | None = None
        if t == "EQUALLY_SPACED" and len(a.data) >= 2 and a.data[1]:
            name = a.data[1][0]
        elif t == "TABULAR" and len(a.data) == 1 and len(a.data[0]) == 1 and not is_real_token(a.data[0][0]):
            name = a.data[0][0]
        if isinstance(name, str) and not _FILE_OK.match(name.strip()):
            yield (
                f"amplitude {a.name}: data file {name!r} must be a lower-case name without path in the job "
                "folder (numgeo lower-cases it and prefixes the working directory)",
                a.source or f"amplitude {a.name}",
            )


# ============================================================================= materials
def _user_props(m: Material) -> tuple[Keyword | None, Keyword | None]:
    mech = m.property("*Mechanical")
    if mech is None or _key(mech.value) not in ("USER", "USER_UNSAT"):
        return None, None
    return mech, m.property("*User properties")


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-101 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-101",
    "error",
    "user materials need exactly props= parameters",
    source="src/input/read_material_.f90:585 (read_material)",
)
def user_props_count(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        mech, up = _user_props(m)
        if mech is None or up is None:
            continue
        n = up.option("PROPS")
        given = len(_flat(mech.data)) + len(_flat(up.data))
        if n is not None and is_int_token(n) and int(n) != given:
            yield (
                f"material {m.name}: *User properties, props={n} but {given} values are given (numgeo does "
                "not compare them)",
                _mloc(m),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-102 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-102",
    "error",
    "user materials need statev >= 1 and props >= 1",
    source="src/input/read_material_.f90:418-434,525 (read_material)",
)
def user_statev(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        _, up = _user_props(m)
        if up is None:
            continue
        for key in ("STATEV", "PROPS"):
            v = up.option(key)
            if v is not None and is_int_token(v) and int(v) < 1:
                yield (f"material {m.name}: *User properties, {key.lower()}={v} must be at least 1", _mloc(m))


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-103 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-103",
    "error",
    "*User properties takes exactly props= and statev=",
    source="src/input/read_material_.f90:401-452 (read_material)",
)
def user_props_options(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        _, up = _user_props(m)
        if up is None:
            continue
        keys = [k for k, _ in up.options]
        if sorted(keys) != ["PROPS", "STATEV"] or any(v is None for _, v in up.options):
            yield (
                f"material {m.name}: *User properties needs exactly props=<n>, statev=<m> (given: "
                f"{', '.join(k.lower() for k in keys) or 'nothing'}; numgeo reads only statev=, not matvar=)",
                _mloc(m),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-104 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-104",
    "error",
    "user materials take no *Optional mechanical parameter",
    source="src/input/read_material_.f90:685 (read_material)",
)
def user_optional(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        mech, _ = _user_props(m)
        if mech is not None and m.property("*Optional mechanical parameter") is not None:
            yield (
                f"material {m.name}: *Optional mechanical parameter is rejected for *Mechanical="
                f"{_key(mech.value).lower()}",
                _mloc(m),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-105 to db7d9c7
# 22.12.2026, J. Machacek - Components of the Maxwell damping
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-105",
    "error",
    "*Damping: two values (Rayleigh), damping ratio and frequency per line (Maxwell); *Viscous damping: one value",
    source="src/input/read_material_.f90:1792-1819,1824-1846,2368-2420",
)
def damping_count(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        for p in m.properties:
            if p.keyword == "*DAMPING" and _key(p.option("TYPE") or "") == "MAXWELL":
                rows = [[_num(t) for t in r] for r in p.data]
                if not rows or not all(
                    len(r) == 2 and r[0] is not None and 0 < r[0] < 1 and r[1] is not None and 0 < r[1] < math.inf
                    for r in rows
                ):
                    yield (
                        f"material {m.name}: *Damping, type=maxwell needs at least one line 'damping ratio, "
                        "frequency' (ratio as a fraction, 0 < ratio < 1; frequency > 0); numgeo stops otherwise",
                        _loc(p, _mloc(m)),
                    )
                continue
            n = {"*DAMPING": 2, "*VISCOUSDAMPING": 1}.get(p.keyword)
            if n is None or (len(p.data) == 1 and len(p.data[0]) == n and all(is_real_token(t) for t in p.data[0])):
                continue
            yield (
                f"material {m.name}: {'*Damping' if n == 2 else '*Viscous damping'} needs exactly one line with "
                f"{n} value(s); numgeo stops otherwise",
                _loc(p, _mloc(m)),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 22.12.2026
#
# History
# 22.12.2026, J. Machacek - Initial version
# 28.12.2026, J. Machacek - Truss, beam and shell elements are supported
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-137",
    "error",
    "Maxwell damping: one *Damping per material, no stiffness option, not for hyperelastic mixed elements",
    source="src/input/read_material_.f90:1753-1781,2373-2377; "
    "src/database/database.f90:1251-1279 (check_maxwell_damping)",
)
def maxwell_damping(ctx: Context) -> Iterator[Finding]:
    types = _material_types(ctx)
    for m in ctx.deck.materials:
        cards = [p for p in m.properties if p.keyword == "*DAMPING"]
        maxwell = [p for p in cards if _key(p.option("TYPE") or "") == "MAXWELL"]
        if not maxwell:
            continue
        loc = _loc(maxwell[0], _mloc(m))
        if len(cards) > 1:
            yield (
                f"material {m.name}: only one *Damping per material together with type=maxwell; Rayleigh and Maxwell "
                "damping cannot be combined",
                loc,
            )
        if any(p.has_option("STIFFNESS") for p in maxwell):
            yield f"material {m.name}: the option stiffness of *Damping belongs to Rayleigh damping", loc
        used = {_canon(ctx, t) for t in types.get(_key(m.name), set())}
        wrong = sorted(t for t in used if "-HYPER-" in t)
        if wrong:
            yield (
                f"material {m.name}: *Damping, type=maxwell is not available for "
                f"{', '.join(t.lower() for t in wrong)} elements",
                loc,
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-106 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-106",
    "error",
    "*HCA recording time needs start/end pairs",
    source="src/input/read_material_.f90:1710-1722 (read_material)",
)
def hca_recording(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*HCA recording time")
        if p is None:
            continue
        for r in p.data:
            if len(r) < 2 or len(r) % 2:
                yield (
                    f"material {m.name}: *HCA recording time needs start/end pairs, {len(r)} values given",
                    _loc(p, _mloc(m)),
                )


# Sub-keywords that may legitimately appear more than once in a material.
_REPEATABLE = frozenset({"*JACOBIAN", "*MECHANICAL"})  # *Mechanical: NG-MAT-001


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Reject repeated conductivity, specific heat and thermal stabilisation
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-108",
    "error",
    "a material sub-keyword may appear only once",
    source="src/input/read_material_.f90:245-249,269-273,309-313,1314,1372,1468 (read_material)",
)
def repeated_property(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        seen: set[str] = set()
        for p in m.properties:
            if p.keyword in seen and p.keyword not in _REPEATABLE:
                if p.keyword in ("*THERMALCONDUCTIVITY", "*SPECIFICHEAT", "*THERMALSTABILISATION"):
                    yield (
                        f"material {m.name}: {display(ctx.catalogue, p.keyword)} is given more than once",
                        _loc(p, _mloc(m)),
                    )
                    continue
                fails = p.keyword in ("*BULKMODULUS", "*DYNAMICVISCOSITY", "*PHANTOMELASTICITY")
                yield (
                    f"material {m.name}: {display(ctx.catalogue, p.keyword)} is given more than once ("
                    + ("numgeo stops: allocated twice)" if fails else "numgeo uses the last one)"),
                    _loc(p, _mloc(m)),
                )
            seen.add(p.keyword)


_SUBMODELS = {
    "*BISHOPEFFECTIVESTRESS": ("bishop_models", "src/input/read_material_.f90:1128"),
    "*MECHANICALVISCOSITY": ("mechanical_viscosity_models", "src/input/read_material_.f90:1424"),
    "*HYDRAULIC": ("hydraulic_models", "src/input/read_material_.f90:827"),
    "*RELATIVEPERMEABILITY": ("relative_permeability_models", "src/input/read_material_.f90:1001"),
}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-109 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-109",
    "error",
    "sub-models need their full parameter list",
    source="src/input/read_material_.f90:588,827,1001,1128,1424 (read_material)",
)
def submodel_params(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        for p in m.properties:
            spec = _SUBMODELS.get(p.keyword)
            if spec is None or p.value is None:
                continue
            table = {_key(x["name"]): x for x in ctx.catalogue.section("materials", spec[0])}
            entry = table.get(_key(p.value))
            if entry is None or not isinstance(entry.get("nprops"), int):
                continue
            n, given = int(entry["nprops"]), len(_flat(p.data))
            if given != n:
                yield (
                    f"material {m.name}: {display(ctx.catalogue, p.keyword)}={p.value.lower()} needs {n} "
                    f"parameter(s), {given} given ({spec[1]})",
                    _loc(p, _mloc(m)),
                )


# Admissible CAM-S parameters (check_cam_s_props): position, test on the 17 values, requirement.
_CAM_S: tuple[tuple[int, Callable[[list[float]], bool], str], ...] = (
    (1, lambda p: 0.0 <= p[0] < 1.0, "alpha must satisfy 0 <= alpha < 1"),
    (2, lambda p: 0.0 < p[1] < 1.0, "the exponent n must satisfy 0 < n < 1"),
    (3, lambda p: p[2] > 0.0, "the compliance coefficient c must be positive"),
    (4, lambda p: 1.5 < p[3] <= 60.0, "the critical friction angle must be given in degrees, 1.5 < phi_c <= 60"),
    (5, lambda p: p[4] > 0.0, "the critical void ratio e_c0 must be positive"),
    (6, lambda p: 0.0 < p[5] < 1.0, "the exponent n_Bc must satisfy 0 < n_Bc < 1"),
    (7, lambda p: p[6] > 0.0, "the granular hardness h_sc must be positive"),
    (8, lambda p: p[7] >= p[4], "the void ratio e_i0 must not be smaller than e_c0 (p5)"),
    (9, lambda p: 0.0 < p[8] < 1.0, "the exponent n_Bi must satisfy 0 < n_Bi < 1"),
    (10, lambda p: p[9] > 0.0, "the granular hardness h_si must be positive"),
    (11, lambda p: p[10] >= 0.0, "the exponent n_peak must not be negative"),
    (12, lambda p: p[11] >= 0.0, "the exponent n_PTL must not be negative"),
    (13, lambda p: p[12] >= 0.0, "the exponent n_O must not be negative"),
    (14, lambda p: 0.0 < p[13] <= 1.0, "the shape parameter c_b must satisfy 0 < c_b <= 1"),
    (15, lambda p: p[14] >= 0.0, "the rate C_2 must not be negative"),
    (16, lambda p: p[15] > 0.0, "the exponent n_YD must be positive"),
    (17, lambda p: p[16] > 0.0, "the reference pressure P_0, 1 kPa in the unit of the stress, must be positive"),
)

# Admissible optional parameters of CAM-S (check_cam_s_options).
_CAM_S_OPTIONS: dict[str, tuple[Callable[[float], bool], str]] = {
    "TOL_STRESS": (lambda x: 0.0 < x < 1.0, "must satisfy 0 < tol_stress < 1"),
    "MIN_PRESSURE": (lambda x: x >= 0.0, "must not be negative (0 = 0.001 P_0)"),
    "MINIMUM_DH": (lambda x: 0.0 < x <= 1.0, "must satisfy 0 < minimum_dh <= 1"),
    "JACOBI": (lambda x: x in (1.0, 2.0), "must be 1 (hyperelastic stiffness) or 2 (derivative of the stress rate)"),
    "FROZEN_FABRIC": (lambda x: x in (0.0, 1.0), "must be 0 or 1"),
    "BULK_WATER": (lambda x: x >= 0.0, "must not be negative"),
}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 27.12.2026
#
# History
# 27.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-143",
    "error",
    "CAM-S parameters and optional parameters outside their admissible ranges",
    source="src/materials/models/material_cam_s_.f90:1395-1416 (check_cam_s_props); "
    "src/materials/models/material_cam_s_.f90:1449-1460 (check_cam_s_options)",
)
def cam_s_parameters(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*Mechanical")
        if p is None or _mech(m) != "CAM-S":
            continue
        props = [x for t in _flat(p.data) if (x := _num(t)) is not None]
        if len(props) == len(_flat(p.data)) == len(_CAM_S):  # number and type are checked by the core rules
            for pos, ok, text in _CAM_S:
                if not ok(props):
                    yield f"material {m.name}: CAM-S p{pos} = {props[pos - 1]:g}: {text}", _loc(p, _mloc(m))
        o = m.property("*Optional mechanical parameter")
        if o is None:
            continue
        # a repeated parameter keeps the last value
        given = {_key(str(r[0])): _num(r[1]) for r in o.data if len(r) > 1}
        for name, value in given.items():
            if value is None or name not in _CAM_S_OPTIONS:
                continue
            valid, text = _CAM_S_OPTIONS[name]
            if not valid(value):
                yield f"material {m.name}: CAM-S {name.lower()} = {value:g} {text}", _loc(o, _mloc(m))
            elif name == "BULK_WATER" and value > 0.0 and (m.phases or 1) > 1:
                yield (
                    f"material {m.name}: CAM-S bulk_water requires phases=1 (phases={m.phases}); in coupled elements "
                    "the pore water pressure is a nodal variable",
                    _loc(o, _mloc(m)),
                )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 27.12.2026
#
# History
# 27.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-144",
    "error",
    "CAM-S needs the initial void ratio as a state variable",
    source="src/materials/models/material_cam_s_.f90:196-202 (cam_s)",
)
def cam_s_void_ratio(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    models = {_key(m.name) for m in deck.materials if _mech(m) == "CAM-S"}
    if not models:
        return
    void: dict[int, float] = {}
    for _, kw, t, sub in _ics(deck):
        if t != "STATEVARIABLES":
            continue
        if sub not in ("", "DEFAULT"):
            return  # values from a subroutine or a file
        for r in kw.data:
            if len(r) < 3 or _key(str(r[1])) != "VOID_RATIO":
                continue
            members, value = _elset_members(deck, str(r[0])), _num(r[2])
            if members is None or value is None:
                return
            void.update(dict.fromkeys(members, value))
    types = _element_types(deck)
    for s in deck.sections:
        if s.material is None or _key(s.material) not in models:
            continue
        elements = [
            e
            for e in _elset_members(deck, s.elset) or ()
            if e in types and (spec := _etype(ctx, types[e])) is not None and "U1" in spec.dofs
        ]
        missing = sum(void.get(e, 0.0) <= 0.0 for e in elements)
        if missing:
            yield (
                f"material {s.material}: CAM-S needs the initial void ratio as a state variable: *Initial conditions, "
                f"type=state variables with '{s.elset}, void_ratio, <e0>' and e0 > 0 (missing for {missing} of "
                f"{len(elements)} elements; type=void ratio is not sufficient)",
                "model *Initial conditions",
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 22.12.2026
#
# History
# 22.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-138",
    "error",
    "*Mechanical viscosity=bulk_rate: the two coefficients must not be negative",
    source="src/input/read_material_.f90:1432-1441 (read_material)",
)
def bulk_rate_coefficients(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        for p in m.properties:
            if p.keyword != "*MECHANICALVISCOSITY" or _key(p.value or "") != "BULK_RATE":
                continue
            values = [_num(t) for r in p.data for t in r]
            if any(v is not None and not 0 <= v < math.inf for v in values):
                yield (
                    f"material {m.name}: the coefficients of *Mechanical viscosity=bulk_rate must not be negative; "
                    "numgeo stops otherwise",
                    _loc(p, _mloc(m)),
                )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-110 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-110",
    "warning",
    "multi-phase materials should give *Dynamic viscosity explicitly",
    source="src/database/database.f90:2985-2989 (check_mat_definition)",
)
def dynamic_viscosity(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        if (m.phases or 1) > 1 and m.property("*Dynamic viscosity") is None:
            yield (
                f"material {m.name} ({m.phases} phases) has no *Dynamic viscosity; numgeo uses 1.0e-6 "
                "(water) and 1.6e-9 (air) kPa s, the air value is about 11 times too low",
                _mloc(m),
            )


_PERMEABILITY = {"ISOTROPIC", "ANISOTROPIC", "KOZENY-CARMAN", "CARRIER", "SOMOGYI", "TABULAR"}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-111 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-111",
    "error",
    "*Permeability accepts only the six documented models",
    source="src/input/read_material_.f90:1160-1298 (read_material)",
)
def permeability_model(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        for p in m.properties:
            if p.keyword == "*PERMEABILITY" and p.value is not None and _key(p.value) not in _PERMEABILITY:
                yield (
                    f"material {m.name}: *Permeability={p.value} is not a permeability model; numgeo "
                    "silently uses anisotropic",
                    _loc(p, _mloc(m)),
                )


_PERM_COUNT = {"ISOTROPIC": 1, "ANISOTROPIC": 3, "KOZENY-CARMAN": 2, "CARRIER": 2, "SOMOGYI": 2}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-112 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-112",
    "error",
    "*Permeability data must match the model",
    source="src/input/read_material_.f90:1160-1298 (read_material)",
)
def permeability_data(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        for p in m.properties:
            if p.keyword != "*PERMEABILITY":
                continue
            model = _key(p.value) or "ANISOTROPIC"
            if model == "TABULAR":
                if len(p.data) < 2 or {len(r) for r in p.data} not in ({2}, {4}):
                    yield (
                        f"material {m.name}: *Permeability=tabular needs at least two lines 'e, k' "
                        "or 'e, kx, ky, kz' of consistent width",
                        _loc(p, _mloc(m)),
                    )
                continue
            n = _PERM_COUNT.get(model)
            if n is None:
                continue
            if model == "ISOTROPIC" and (len(p.data) != 1 or len(p.data[0]) != 1):
                yield (
                    f"material {m.name}: *Permeability=isotropic needs exactly one value on one line (numgeo "
                    "reads it list-directed and takes the first number it finds)",
                    _loc(p, _mloc(m)),
                )
            elif len(_flat(p.data)) != n:
                yield (
                    f"material {m.name}: *Permeability={model.lower()} needs {n} value(s), {len(_flat(p.data))} given",
                    _loc(p, _mloc(m)),
                )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 25.12.2026
#
# History
# 25.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-142",
    "error",
    "*Permeability = Carrier, Somogyi, tabular: specific weight=, *Dynamic viscosity and admissible values",
    source="src/input/read_material_.f90:1194-1208,1247-1258,1274-1281,2279-2291 (read_material)",
)
def permeability_values(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        for p in m.properties:
            model = _key(p.value)
            if p.keyword != "*PERMEABILITY" or model not in ("CARRIER", "SOMOGYI", "TABULAR"):
                continue
            where, loc = f"material {m.name}: *Permeability={model.lower()}", _loc(p, _mloc(m))
            rows = [[_num(t) for t in r] for r in p.data]
            values = [x for r in rows for x in r if x is not None]
            weight = _num(p.option("SPECIFICWEIGHT"))
            if weight is None or not 0.0 < weight < math.inf:
                yield (
                    f"{where} needs the option specific weight=<positive unit weight of the pore water>: the data are "
                    "hydraulic conductivities (length/time)",
                    loc,
                )
            viscosity = m.property("*Dynamic viscosity")
            if viscosity is None:
                yield f"{where} needs *Dynamic viscosity in the material", loc
            else:
                eta = _num(viscosity.data[0][0]) if viscosity.data and viscosity.data[0] else None
                if eta is not None and eta <= 0.0:
                    yield f"{where} needs a positive dynamic viscosity of the pore water", loc
            if len(values) != len(_flat(p.data)):
                continue  # not a number
            if model != "TABULAR":
                if len(values) == 2 and not all(0.0 < x < math.inf for x in values):
                    yield f"{where}: coefficient and exponent have to be positive", loc
                continue
            void = [r[0] for r in rows if r and r[0] is not None]
            if void and (void[0] < 0.0 or any(b <= a for a, b in pairwise(void))):
                yield f"{where}: the void ratios of the table have to be >= 0 and strictly increasing", loc
            if any(x is not None and x <= 0.0 for r in rows for x in r[1:]):
                yield f"{where}: the hydraulic conductivities of the table have to be positive", loc


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-134 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-134",
    "error",
    "*Relative permeability=tabular: lines 'Se, k^w, k^a', Se from 0 to 1, 0 < k <= 1, k^w rising, k^a falling",
    source="src/input/read_material_.f90:907-969 (read_material, numgeo-src bf1f20c)",
)
def relative_permeability_table(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*Relative permeability")
        if p is None or _key(p.value) != "TABULAR":
            continue
        where, loc = f"material {m.name}: *Relative permeability=tabular", _loc(p, _mloc(m))
        if any(len(r) != 3 for r in p.data):
            yield f"{where}: every data line holds three values: effective degree of saturation Se, k^w, k^a", loc
            continue
        if len(p.data) < 2:
            yield f"{where} needs at least two data lines (Se, k^w, k^a)", loc
            continue
        rows = [[_num(t) for t in r] for r in p.data]
        if any(v is None or not math.isfinite(v) for r in rows for v in r):
            yield f"{where}: the table contains values which are not finite numbers", loc
            continue
        se, krw, kra = ([float(r[i] or 0.0) for r in rows] for i in range(3))
        if se[0] != 0.0 or se[-1] != 1.0 or any(b <= a for a, b in pairwise(se)):
            yield (
                f"{where} needs effective degrees of saturation Se in strictly increasing order from Se = 0 (first "
                "data line) to Se = 1 (last data line)",
                loc,
            )
        if any(not 0.0 < k <= 1.0 for k in (*krw, *kra)):
            yield (
                f"{where}: the relative permeabilities k^w and k^a must be greater than zero and at most one (give "
                "the minimum relative permeability instead of zero)",
                loc,
            )
        if any(b < a for a, b in pairwise(krw)) or any(b > a for a, b in pairwise(kra)):
            yield f"{where}: k^w must not decrease and k^a must not increase with Se (columns: Se, k^w, k^a)", loc


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek
# date: 23.12.2026
#
# History
# 23.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-140",
    "error",
    "the residual saturation Swr of *Hydraulic must satisfy 0 <= Swr < 1",
    source="src/input/read_material_.f90:834-838 (read_material, numgeo-src 38dbaf8)",
)
def residual_saturation(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        for p in m.properties:
            swr = p.option("SWR") if p.keyword == "*HYDRAULIC" else None
            if swr is None:
                continue
            value = _num(swr)
            # list-directed input also accepts inf and nan
            infinite = re.fullmatch(r"[+-]?(inf|infinity|nan(\(\w*\))?)", str(swr).strip(), re.IGNORECASE) is not None
            if infinite or (value is not None and not 0.0 <= value < 1.0):
                yield (
                    f"material {m.name}: the residual saturation Swr = {swr} of *Hydraulic must satisfy 0 <= Swr < 1",
                    _loc(p, _mloc(m)),
                )


# 25.12.2026, J. Machacek - Initial version
# 26.12.2026, J. Machacek - *Hydraulic evaluation = profile; materials assigned by *Model change, removed elements
# 27.12.2026, J. Machacek - Profile of all element shapes, in models with contact pairs or embedded regions of 4-node
#                           quadrilaterals and 8-node hexahedra only; error in models with explicit dynamics
@rule(
    "NG-MAT-141",
    "error",
    "*Hydraulic evaluation = profile and nodes need suitable element types, retention laws and steps",
    source="src/database/database.f90:1144-1149,1297-1330,1404-1491 (check_hydraulic_evaluation, "
    "set_hydraulic_defaults); src/fem/fem_global_model_change_material_.f90:87-99 (model_change_material); "
    "src/materials/saturation_profile_.f90:162-180,195-201 (nodal_evaluation_element, saturation_profile_element); "
    "src/materials/soil_water_retention_curve_.f90:749-759 (nodal_evaluation_law)",
)
def evaluation_at_nodes(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    at_nodes = ctx.catalogue.data["sections"]["materials"]["evaluation_at_nodes"]
    laws = set(at_nodes["retention_laws"])
    # with contact pairs or embedded regions, numgeo has the profile for 4-node quadrilaterals and 8-node hexahedra only
    restricted = bool(_model_kws(deck, "*CONTACTPAIR") or _model_kws(deck, "*EMBEDDEDREGION"))
    in_model = " in a model with contact pairs or embedded regions" if restricted else ""
    corners_only = "element_types_with_contact_or_embedded_regions"
    with_profile = set(at_nodes["profile"][corners_only if restricted else "element_types"])
    law: dict[str, str] = {}
    given: dict[str, tuple[Material, str]] = {}
    for m in deck.materials:
        for p in m.properties:
            if p.keyword == "*HYDRAULIC":
                law[_key(m.name)] = _key(p.value)
            elif p.keyword == "*HYDRAULICEVALUATION":
                given.pop(_key(m.name), None)
                if _key(p.value) in ("PROFILE", "NODES"):
                    given[_key(m.name)] = (m, _key(p.value).lower())
    if not given:
        return
    canon = {_key(b.type): _canon(ctx, b.type) for b in deck.mesh.blocks}
    types = {e: canon[t] for e, t in _element_types(deck).items()}
    assigned: dict[int, str] = {}
    known = True  # all element sets can be resolved from the deck
    for s in deck.sections:
        members = _elset_members(deck, s.elset)
        known = known and members is not None
        assigned.update(dict.fromkeys(members or (), _key(s.material)))

    used: dict[str, set[str]] = {}  # element types of the materials, all steps
    current: set[str] = set()  # materials of the elements in the current step

    def use() -> None:
        current.clear()
        for e, name in assigned.items():
            if name in given and e in types:
                current.add(name)
                used.setdefault(name, set()).add(types[e])

    use()
    critical: dict[str, str] = {}  # first step with *Transient-critical in which the material is used
    replacing: set[str] = set()  # materials which replace one whose saturation is a state variable
    removed = [labels for _, _, labels in _removed_elements(deck)]
    for i, st in enumerate(deck.steps):
        in_step = set(current) if i == 0 else set()  # numgeo checks the first step before the materials change
        changes = _material_changes(st)
        for kw, elset, new in changes:
            members = _elset_members(deck, elset)
            if members is None:
                known = False
                break
            if i and new in given:
                old = {o: [e for e in members if assigned.get(e) == o] for o in {assigned.get(e, "") for e in members}}
                for o in sorted(set(old) - {"", new}):
                    if law.get(o) in laws:
                        continue
                    replacing.add(new)
                    if len(removed) >= i and any(e not in removed[i - 1] for e in old[o]):
                        yield (
                            f"step {st.name}: *Model change from the material {o} to {new} with *Hydraulic evaluation "
                            f"= {given[new][1]} needs retention laws which depend on the suction alone for both "
                            f"({_LAWS_AT_NODES})",
                            _sloc(st, kw),
                        )
            assigned.update(dict.fromkeys(members, new))
        if not known and changes:
            break
        if changes:
            use()
        if st.procedure.keyword == "*TRANSIENT-CRITICAL":
            for name in in_step | current:
                critical.setdefault(name, st.name)

    explicit = next((st.name for st in deck.steps if st.procedure.keyword in _EXPLICIT), None)
    # with *Transient-critical, numgeo evaluates profile at the nodes in materials without a suitable element
    other = explicit is not None or any(st.procedure.keyword == "*TRANSIENT-CRITICAL" for st in deck.steps)
    for name, (m, value) in given.items():
        if name not in used:
            continue
        where = f"material {m.name}: *Hydraulic evaluation = {value}"
        available = set(at_nodes["element_types"]) | (with_profile if value == "profile" else set())
        wrong = sorted(t.lower() for t in used[name] - available)
        if wrong:
            linear = " with linear interpolation of the pore water pressure" if value == "nodes" or restricted else ""
            yield (
                f"{where} is not available for the element types {', '.join(wrong)}; it needs elements for partially "
                f"saturated soils{linear}{in_model if value == 'profile' else ''}",
                _mloc(m),
            )
        if explicit is not None and name in law:
            yield f"{where} is not available in a model with explicit dynamics (step {explicit})", _mloc(m)
        if law.get(name) not in laws:
            yield f"{where} needs a retention law which depends on the suction alone ({_LAWS_AT_NODES})", _mloc(m)
        if name in critical:
            yield f"{where} is not available with *Transient-critical (step {critical[name]}); use *Transient", _mloc(m)
        if value == "nodes" or used[name] & with_profile or not known:
            continue
        if not (wrong or other or name in replacing) and law.get(name) in laws:
            yield (
                f"{where} needs 4-node quadrilaterals or 8-node hexahedra{in_model}; the elements of the material are "
                f"{', '.join(sorted(used[name])).lower()} (use nodes)",
                _mloc(m),
            )


_LAWS_AT_NODES = "van Genuchten, Brooks-Corey, Fredlund-Xing or exponential"


def _material_changes(st: Step) -> list[tuple[Keyword, str, str]]:
    """Element set and new material (upper case) of each line of *Model change, material."""
    return [
        (kw, str(r[0]), _key(str(r[1])))
        for kw in st.items
        if model_change_branch(kw) == "MATERIAL"
        for r in kw.data
        if len(r) == 2
    ]


# Admissible SANISAND-MS parameters (check_sanisand_ms_props): position, test on the 18 values, requirement.
_SANISAND_MS: tuple[tuple[int, Callable[[list[float]], bool], str], ...] = (
    (1, lambda p: p[0] > 0.0, "the atmospheric pressure p_atm must be positive"),
    (2, lambda p: p[1] > 0.0, "the critical void ratio e_c0 must be positive"),
    (3, lambda p: p[2] >= 0.0, "lambda_c must not be negative"),
    (4, lambda p: p[3] > 0.0, "xi must be positive"),
    (5, lambda p: p[4] > 0.0, "the critical stress ratio M_c must be positive"),
    (6, lambda p: p[5] > 0.0, "the critical stress ratio M_e must be positive"),
    (
        7,
        lambda p: 0.0 < p[6] < min(p[4], p[5]),
        "the opening of the yield surface m must satisfy 0 < m < min(M_c, M_e)",
    ),
    (8, lambda p: p[7] > 0.0, "the shear modulus constant G_0 must be positive"),
    (9, lambda p: 0.0 <= p[8] < 0.5, "Poisson's ratio nu must satisfy 0 <= nu < 0.5"),
    (10, lambda p: p[9] > 0.0, "the hardening constant h_0 must be positive"),
    (11, lambda p: p[10] >= 0.0, "the hardening constant c_h must not be negative"),
    (12, lambda p: p[11] >= 0.0, "the bounding surface constant n_b must not be negative"),
    (13, lambda p: p[12] >= 0.0, "the dilatancy constant A_0 must not be negative"),
    (14, lambda p: p[13] >= 0.0, "the dilatancy constant n_d must not be negative"),
    (15, lambda p: p[14] >= 0.0, "the ratcheting constant mu_0 must not be negative"),
    (16, lambda p: p[15] > 0.0, "the memory surface shrinkage constant zeta must be positive"),
    (17, lambda p: p[16] >= 0.0, "the dilatancy memory constant beta must not be negative"),
    (18, lambda p: p[17] >= p[4], "the upper bound M_b,max must satisfy M_b,max >= M_c"),
)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-135 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-135",
    "warning",
    "SANISAND-MS parameters outside their admissible ranges",
    source="src/materials/models/material_sanisand_ms_.f90:1843-1861 (check_sanisand_ms_props, not called by "
    "numgeo-src 783321b)",
)
def sanisand_ms_parameters(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*Mechanical")
        if p is None or _mech(m) != "SANISAND-MS":
            continue
        vals = [_num(t) for t in _flat(p.data)]
        if len(vals) != 18 or any(v is None for v in vals):
            continue  # the number and type of the parameters are checked by the core rules
        props = [float(v) for v in vals if v is not None]
        for pos, ok, text in _SANISAND_MS:
            if not ok(props):
                yield (
                    f"material {m.name}: SANISAND-MS p{pos} = {props[pos - 1]:g}: {text} (numgeo does not check it)",
                    _loc(p, _mloc(m)),
                )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-113 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-113",
    "error",
    "Kozeny-Carman needs c > 0 and d > 0",
    source="src/input/read_material_.f90:1169-1188; src/materials/permeability_.f90:82-94",
)
def kozeny_carman(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*Permeability")
        if p is None or _key(p.value) != "KOZENY-CARMAN":
            continue
        vals = [_num(t) for t in _flat(p.data)]
        for i, label in enumerate(("c", "d (effective grain size)")):
            v = vals[i] if i < len(vals) else None
            if v is not None and v <= 0:
                yield (
                    f"material {m.name}: Kozeny-Carman {label} = {v:g} must be positive",
                    _loc(p, _mloc(m)),
                )


def _opt_names(ctx: Context, model: str) -> list[str] | None:
    try:
        spec = ctx.catalogue.material_model(model)
    except KeyError:
        return None
    return [_key(str(o.get("name"))) for o in spec.optional_parameters if o.get("name")]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-114 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-114",
    "error",
    "*Adaptive strain ampl only after an HCA sand model",
    source="src/input/read_material_.f90:1857-1858 (read_material)",
)
def adaptive_strain(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        ks = [p.keyword for p in m.properties]
        if "*ADAPTIVESTRAINAMPL" not in ks:
            continue
        names = _opt_names(ctx, _mech(m)) or []
        before = "*MECHANICAL" in ks and ks.index("*MECHANICAL") < ks.index("*ADAPTIVESTRAINAMPL")
        if "GA_DEFINITION" not in names or not before:
            yield (
                f"material {m.name}: *Adaptive strain ampl needs a preceding *Mechanical of an HCA sand "
                "model (one "
                "with the optional parameter ga_definition); numgeo writes the flag without checking",
                _mloc(m),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-115 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-115",
    "error",
    "optional parameters must exist for the model",
    source="src/input/read_material_.f90:2339-2356 (read_optional_parameter)",
)
def optional_parameters(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*Optional mechanical parameter")
        model = _mech(m)
        if p is None or model in ("USER", "USER_UNSAT", ""):
            continue
        names = _opt_names(ctx, model)
        if names is None:
            continue  # model not in this catalogue
        if not names:
            yield (
                f"material {m.name}: {model.lower()} has no optional mechanical parameters",
                _loc(p, _mloc(m)),
            )
            continue
        for r in p.data:
            if r and _key(str(r[0])) not in names:
                yield (
                    f"material {m.name}: {r[0]!r} is not an optional parameter of {model.lower()} (known: "
                    f"{', '.join(n.lower() for n in names)})",
                    _loc(p, _mloc(m)),
                )


_PPP_REQUIRED = frozenset({"U3PMEAN3-HYPER-SOLID", "U3PMEAN3-HYPER-SOLID-AX"})  # the neo_hooke_up elements
_PPP_STIFFNESS = ("CONSTANT", "VARIABLE", "MIXED")


def _formulation(ctx: Context, name: str) -> str:
    e = _etype(ctx, name)
    return str(e.raw.get("formulation_routine") or "") if e is not None else ""


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-116 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-116",
    "error",
    "*PPP-stabilisation: option stiffness, data line c [, f_max], variable/mixed only for u-J elements",
    source=(
        "src/input/read_material_.f90:1973-2037; src/elements/element_Us_pmean_stab_.f90:297-301; "
        "src/elements/element_Us_pmean_hyper_stab_.f90:251-255"
    ),
)
def ppp_stabilisation(ctx: Context) -> Iterator[Finding]:
    types = _material_types(ctx)
    for m in ctx.deck.materials:
        p = m.property("*PPP-stabilisation")
        if p is None:
            continue
        loc = _loc(p, _mloc(m))
        opt = _opt_text(p)
        stiffness = "CONSTANT"
        if "=" in opt:
            name, _, value = opt.partition("=")
            if name != "STIFFNESS":
                yield (
                    f'material {m.name}: unknown option "{name.lower()}" of *PPP-stabilisation; valid: '
                    "stiffness = constant, variable or mixed",
                    loc,
                )
            if value not in _PPP_STIFFNESS:
                yield (
                    f'material {m.name}: unknown value "{value.lower()}" of the option stiffness of '
                    "*PPP-stabilisation; valid: constant, variable, mixed",
                    loc,
                )
            else:
                stiffness = value
        elif opt:
            yield (
                f'material {m.name}: unknown option "{opt.lower()}" of *PPP-stabilisation; valid: '
                "stiffness = constant, variable or mixed",
                loc,
            )
        row = p.data[0] if p.data else []
        vals = [_num(t) for t in row]
        if not row or vals[0] is None:
            yield (f"material {m.name}: *PPP-stabilisation needs a data line with the coefficient c [, f_max]", loc)
            continue
        if len(row) > 2 or any(v is None for v in vals):
            yield (
                f"material {m.name}: the data line of *PPP-stabilisation holds the coefficient c and, for "
                "stiffness = variable or mixed, optionally f_max",
                loc,
            )
            continue
        if len(row) == 2 and stiffness == "CONSTANT":
            yield (
                f"material {m.name}: f_max (second value of *PPP-stabilisation) is only used with "
                "stiffness = variable or mixed",
                loc,
            )
        c = vals[0]
        if c is not None and c < 0.0:
            yield (f"material {m.name}: the coefficient c of *PPP-stabilisation must not be negative", loc)
        f_max = vals[1] if len(vals) == 2 else 5.0
        if f_max is not None and f_max < 1.0:
            yield (f"material {m.name}: f_max of *PPP-stabilisation must not be smaller than 1", loc)
        if stiffness != "CONSTANT":
            bad = sorted(
                t.lower()
                for t in {_canon(ctx, t) for t in types.get(_key(m.name), set())}
                if _formulation(ctx, t).startswith("element_U_pmean")
            )
            if bad:
                yield (
                    f"material {m.name}: stiffness = {stiffness.lower()} of *PPP-stabilisation is only available "
                    f"for the u-J elements, not for {', '.join(bad)}",
                    loc,
                )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-133 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-133",
    "warning",
    "*PPP-stabilisation: coefficient c larger than 5",
    source="src/input/read_material_.f90:2039-2043",
)
def ppp_large_coefficient(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*PPP-stabilisation")
        if p is None or not p.data or not p.data[0]:
            continue
        c = _num(p.data[0][0])
        if c is not None and c > 5.0:
            yield (
                f"material {m.name}: the coefficient c = {c:g} of *PPP-stabilisation is larger than 5; large "
                "coefficients over-stabilise the u-J elements (too soft response, convergence problems)",
                _loc(p, _mloc(m)),
            )


@rule(
    "NG-MAT-117",
    "error",
    "neo_hooke_up only with u3pmean3-hyper-solid elements and vice versa",
    source="src/materials/material_library.f90:494-501; src/elements/element_Us_pmean_hyper_stab_.f90:432",
)
def neo_hooke_up(ctx: Context) -> Iterator[Finding]:
    types = _material_types(ctx)
    for m in ctx.deck.materials:
        used = {_canon(ctx, t) for t in types.get(_key(m.name), set())}
        is_up = _mech(m) == "NEO_HOOKE_UP"
        if is_up and used - _PPP_REQUIRED:
            yield (
                f"material {m.name}: neo_hooke_up is used by "
                f"{', '.join(sorted(t.lower() for t in used - _PPP_REQUIRED))}"
                "; it works only with u3pmean3-hyper-solid(-ax) elements",
                _mloc(m),
            )
        if not is_up and used & _PPP_REQUIRED and _mech(m):
            yield (
                f"material {m.name} ({_mech(m).lower()}) is used by u3pmean3-hyper-solid elements, which "
                "compute neo_hooke_up whatever the material says",
                _mloc(m),
            )


# 23.12.2026, J. Machacek - Initial version
@rule(
    "NG-MAT-139",
    "error",
    "*Shell properties needs the constants of an isotropic or orthotropic section",
    source="src/input/read_material_.f90:2162-2250 (read_material)",
)
def shell_properties(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        for kw in m.properties:
            if kw.keyword != "*SHELLPROPERTIES":
                continue
            ortho = _has_option(kw, "ORTHOTROPIC")
            name = "*Shell properties" + (", orthotropic" if ortho else "")
            row = kw.data[0] if len(kw.data) == 1 else []
            fields = "t, E1, E2, nu12, G12, G13, G23 [, angle]" if ortho else "t, E, nu"
            v = [_num(t) for t in row]
            x = [a for a in v if a is not None and math.isfinite(a)]
            if len(x) != len(v) or not (7 <= len(x) <= 10 if ortho else 3 <= len(x) <= 5):
                text = f"{name} needs one line with the numbers {fields} [, kappa [, drill]]"
                yield f"material {m.name}: {text}", _mloc(m)
                continue
            nu = 3 if ortho else 2
            signed = {nu, 7} if ortho else {nu}  # Poisson's ratio and the angle may be negative
            if any(a <= 0.0 for i, a in enumerate(x) if i not in signed):
                yield f"material {m.name}: {name}: thickness, stiffnesses, kappa and drill must be positive", _mloc(m)
            elif ortho and abs(x[nu]) >= math.sqrt(x[1] / x[2]):
                yield f"material {m.name}: {name}: nu12**2 * E2/E1 must be smaller than 1", _mloc(m)
            elif not ortho and not -1.0 < x[nu] < 0.5:
                yield f"material {m.name}: {name}: nu must be between -1 and 0.5", _mloc(m)
            if (m.phases or 1) > 1:
                yield f"material {m.name}: {name} is available for single-phase materials only (phases=1)", _mloc(m)


@rule(
    "NG-MAT-118",
    "error",
    "min_pressure has no effect for the Hardening Soil models",
    source="src/materials/material_library.f90:535,549,2272,2306",
)
def hs_min_pressure(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*Optional mechanical parameter")
        if p is None or _mech(m) not in (
            "HARDENING-SOIL-MN",
            "HARDENING-SOIL-MN-BRICKS",
            "HARDENING-SOIL-MC",
            "HARDENING-SOIL-MC-BRICKS",
        ):
            continue
        if any(r and _key(str(r[0])) == "MIN_PRESSURE" for r in p.data):
            yield (
                f"material {m.name}: the optional parameter min_pressure of {_mech(m).lower()} is never "
                "passed to the model (no effect)",
                _loc(p, _mloc(m)),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-120 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-120",
    "error",
    "a non-public constitutive model is not offered",
    source="src/input/read_material_.f90:331-342 (model looked up by name; non-public model recognised by hash)",
)
def withheld_model(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*Mechanical")
        if p is not None and p.value and _hash(p.value) == _H_WITHHELD:
            yield (
                f"material {m.name}: *Mechanical={p.value} is not available through pynumgeo "
                "(its intergranular-strain branches are not reliable)",
                _mloc(m),
            )


@rule(
    "NG-MAT-121",
    "error",
    "barodesy-clay needs 0 < phi_c < 90 degrees",
    source="src/materials/models/material_bardodesy_clay_.f90:2182,2203",
)
def barodesy_clay(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*Mechanical")
        if p is None or _mech(m) != "BARODESY-CLAY":
            continue
        vals = _flat(p.data)
        v = _num(vals[0]) if vals else None
        if v is not None and not 0 < v < 90:
            yield (
                f"material {m.name}: barodesy-clay phi_c = {v:g} must lie between 0 and 90 degrees (numgeo "
                "compares the upper bound after converting to radians)",
                _mloc(m),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-122 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-122",
    "warning",
    "hca-hypo-isa/igs need *Maximum eps ampl",
    source="src/database/database.f90:3018,3182,3232 (check_mat_definition)",
)
def hca_epsampl(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        if _mech(m) in ("HCA-HYPO-ISA", "HCA-HYPO-IGS") and m.property("*Maximum eps ampl") is None:
            yield (
                f"material {m.name}: {_mech(m).lower()} without *Maximum eps ampl: numgeo keeps epsampl_max "
                "= 0 (no default for these models)",
                _mloc(m),
            )


_THERMAL = "solid with temperature"


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Require a finite, positive reference temperature
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-123",
    "error",
    "thermal_elasticity needs T_ref > 0",
    source="src/materials/models/material_thermal_elasticity_.f90:65-68; src/database/database.f90:1758-1764",
)
def thermal_tref(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*Mechanical")
        if p is None or _mech(m) != "THERMAL_ELASTICITY":
            continue
        vals = _flat(p.data)
        v = _num(vals[3]) if len(vals) >= 4 else None
        if v is None or not math.isfinite(v) or v <= 0:
            yield f"material {m.name}: thermal_elasticity T_ref must be finite and positive", _mloc(m)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Check the thermal properties required by each assigned element type
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-136",
    "error",
    "u-T solid elements require valid thermal properties and density",
    source="src/database/database.f90:1726-1757; src/input/read_material_.f90:243-286,307-326",
)
def thermal_properties(ctx: Context) -> Iterator[Finding]:
    """Check heat capacity and conductivity for the actual element types assigned to each material."""
    types = _material_types(ctx)
    for m in ctx.deck.materials:
        thermal = [
            e
            for t in types.get(_key(m.name), set())
            if (e := _etype(ctx, t)) is not None and e.family.startswith(_THERMAL)
        ]
        if thermal and (m.phases or 1) != 1:
            yield f"material {m.name}: u-T solid elements require a single phase", _mloc(m)
        stabilised = any(e.raw.get("thermal_stabilisation") for e in thermal)
        for key, required, positive in (
            ("*Density", bool(thermal), True),
            ("*Thermal conductivity", bool(thermal), False),
            ("*Specific heat", bool(thermal), True),
            ("*Thermal stabilisation", stabilised, False),
        ):
            if key == "*Density" and not thermal:
                continue
            prop = m.property(key)
            if prop is None:
                if required:
                    yield f"material {m.name}: u-T solid elements require {key}", _mloc(m)
                continue
            values = _flat(prop.data)
            value = _num(values[0]) if len(values) == 1 else None
            if value is None or not math.isfinite(value) or (value <= 0 if positive else value < 0):
                limit = "positive" if positive else "non-negative"
                yield f"material {m.name}: {key} needs one finite {limit} value", _loc(prop, _mloc(m))


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-124 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-124",
    "warning",
    "thermal_elasticity acts as linear elasticity on elements without temperature",
    source="src/database/database.f90:1758-1762 (check_thermal_elements)",
)
def thermal_elements(ctx: Context) -> Iterator[Finding]:
    types = _material_types(ctx)
    for m in ctx.deck.materials:
        if _mech(m) != "THERMAL_ELASTICITY":
            continue
        other = sorted(
            t.lower()
            for t in types.get(_key(m.name), set())
            if (e := _etype(ctx, t)) is not None and not e.family.startswith(_THERMAL)
        )
        if other:
            yield (
                f"material {m.name}: thermal_elasticity on {', '.join(other)} elements acts as linear elasticity",
                _mloc(m),
            )


# Models whose *Min pressure numgeo replaces by -1e-8 when it is above -1e-8 (check_mat_definition).
_MINP_RESET = frozenset(
    {
        "HYPOPLASTICITY",
        "HCA_HYPOPLASTICITY",
        "SANISAND",
        "HCA_SANISAND",
        "HCA-SANISAND-2",
        "HCA_LINEAR_ELASTICITY",
        "AVISA",
    }
)


def _min_pressure(m: Material) -> tuple[Keyword, float] | None:
    p = m.property("*Min pressure")
    if p is None or _mech(m) not in _MINP_RESET:
        return None
    v = _num(p.data[0][0]) if p.data and p.data[0] else None
    return (p, v) if v is not None else None


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-125 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-125",
    "error",
    "*Min pressure must be negative",
    source="src/database/database.f90:3088-3096,3204-3212,3245-3253 (check_mat_definition)",
)
def min_pressure_sign(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        mp = _min_pressure(m)
        if mp is not None and mp[1] >= 0:
            yield (
                f"material {m.name}: *Min pressure = {mp[1]:g} must be negative; numgeo replaces it by -1e-8",
                _loc(mp[0], _mloc(m)),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-MAT-126 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-MAT-126",
    "warning",
    "*Min pressure between -1e-8 and 0 is replaced by -1e-8",
    source="src/database/database.f90:3088-3096,3204-3212,3245-3253 (check_mat_definition)",
)
def min_pressure_small(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        mp = _min_pressure(m)
        if mp is not None and -1e-8 < mp[1] < 0:
            yield (
                f"material {m.name}: *Min pressure = {mp[1]:g} is replaced by -1e-8 by numgeo",
                _loc(mp[0], _mloc(m)),
            )


_FIXED_KS = frozenset({"element_UP_saturated", "element_UP_sat_stab", "element_UPC_sat_stab"})


@rule(
    "NG-MAT-127",
    "warning",
    "saturated u-p elements ignore *Solid bulk modulus",
    source="src/elements/element_UP_saturated_.f90:334; src/elements/element_UP_sat_stab_.f90:240; "
    "src/elements/element_UPC_sat_stab_.f90:289",
)
def solid_bulk_ignored(ctx: Context) -> Iterator[Finding]:
    types = _material_types(ctx)
    for m in ctx.deck.materials:
        if m.property("*Solid bulk modulus") is None:
            continue
        hit = sorted(
            t.lower()
            for t in types.get(_key(m.name), set())
            if (e := _etype(ctx, t)) is not None and e.raw.get("formulation_routine") in _FIXED_KS
        )
        if hit:
            yield (
                f"material {m.name}: *Solid bulk modulus is ignored by {', '.join(hit)} elements (they use a "
                "fixed grain bulk modulus of 15e6)",
                _mloc(m),
            )


# ============================================================================= steps
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-101 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-101",
    "error",
    "*Step options must be known",
    source="src/input/read_step_.f90:349-393 (read_step)",
)
def step_options(ctx: Context) -> Iterator[Finding]:
    for st in ctx.deck.steps:
        for k, v in st.extra_options:
            tok = k if v is None else f"{k}={v}"
            yield (
                f"step {st.name}: unknown *Step option {tok.lower()!r}; numgeo stops (known: "
                "inc, nlgeom, nocutback, maxiter, miniter, scalefactor)",
                _sloc(st),
            )


def _value_count(kw: Keyword) -> int:
    """Number of comma-separated values after ``=`` (``*HHT=a, b, c`` -> 3); 0 without ``=``."""
    if kw.value is None:
        return 0
    return 1 + len(kw.options)


def _values_numeric(kw: Keyword) -> bool:
    return (
        kw.value is not None and is_real_token(kw.value) and all(v is None and is_real_token(k) for k, v in kw.options)
    )


@rule(
    "NG-STEP-102",
    "error",
    "*Hilber-Hughes-Taylor needs alpha (or alpha, beta, gamma)",
    source="src/input/read_step_.f90:677-687; src/tools/strings_.f90:471",
)
def hht_values(ctx: Context) -> Iterator[Finding]:
    for st in ctx.deck.steps:
        for c in st.procedure.children:
            if c.keyword in ("*HILBER-HUGHES-TAYLOR", "*HHT"):
                n = _value_count(c)
                if n not in (1, 3) or not _values_numeric(c):
                    yield (
                        f"step {st.name}: {display(ctx.catalogue, c.keyword)} needs =alpha or =alpha, beta, "
                        "gamma (the bare keyword crashes numgeo)",
                        _sloc(st, c),
                    )


@rule(
    "NG-STEP-138",
    "error",
    "*Dynamic, initial is not supported",
    source="src/input/read_step_.f90:651-660 (read_step, numgeo-src bf1f20c)",
)
def dynamic_initial(ctx: Context) -> Iterator[Finding]:
    for st in ctx.deck.steps:
        if st.procedure.keyword == "*DYNAMIC" and _opt_text(st.procedure) == "INITIAL":
            yield (
                f"step {st.name}: the option initial of *Dynamic is not supported; a dynamic step starts with the "
                "velocity and acceleration of the previous step (zero after a static step or at the start of the "
                "analysis); remove initial and give other starting values with *Initial conditions, type=velocity "
                "and type=acceleration",
                _sloc(st, st.procedure),
            )


@rule(
    "NG-STEP-103",
    "error",
    "*Mass scaling needs one factor",
    source="src/input/read_step_.f90:629-642 (read_step)",
)
def mass_scaling(ctx: Context) -> Iterator[Finding]:
    for st in ctx.deck.steps:
        for c in st.procedure.children:
            if c.keyword == "*MASSSCALING" and (_value_count(c) != 1 or not _values_numeric(c)):
                yield (
                    f"step {st.name}: *Mass scaling needs =<factor> (the bare keyword crashes numgeo; omit "
                    "the line for no mass scaling)",
                    _sloc(st, c),
                )


@rule(
    "NG-STEP-104",
    "error",
    "*Termination takes no options",
    source="src/input/read_step_.f90:2584 (read_step)",
)
def termination_options(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword == "*TERMINATION" and (kw.options or kw.value is not None):
            yield (
                f"step {st.name}: *Termination with options is not recognised by numgeo (the case literal is "
                "'TERMINATION,' without '*'); write *Termination alone",
                _sloc(st, kw),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-106 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
_EXTRAPOLATIONS = ("LINEAR", "QUADRATIC", "COUPLED", "CONSTANT", "NONE", "NONE-PW", "FOS-LINEAR", "FOS-HYPERBOLIC")


# 23.12.2026, J. Machacek - Initial version
@rule(
    "NG-STEP-141",
    "error",
    "*Extrapolation needs a strategy numgeo knows",
    source="src/input/read_step_.f90:732-749 (read_step)",
)
def extrapolation_strategy(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*EXTRAPOLATION":
            continue
        text = _opt_text(kw)
        if text.partition("=")[2]:  # "strategy=linear" is accepted
            text = text.partition("=")[2]
        if text not in _EXTRAPOLATIONS:
            yield (
                f"step {st.name}: *Extrapolation: unknown strategy {text.lower()!r} (one of "
                f"{', '.join(e.lower() for e in _EXTRAPOLATIONS)})",
                _sloc(st, kw),
            )


# 25.12.2026, J. Machacek - Initial version
@rule(
    "NG-STEP-142",
    "error",
    "axisymmetric and shell elements have no explicit time integration",
    source="src/fem/fem_global_assemble_elements_.f90:120-141 (assemble_elements)",
)
def explicit_elements(ctx: Context) -> Iterator[Finding]:
    types = [e for b in ctx.deck.mesh.blocks if (e := _etype(ctx, b.type)) is not None]
    wrong = sorted({e.name.lower() for e in types if e.axisymmetric or "-SHELL" in e.name.upper()})
    for st in ctx.deck.steps:
        if any(kw.keyword == "*TIMEINTEGRATION" for kw in st.items):
            return  # an instance with implicit time integration
        if wrong and st.procedure.keyword in _EXPLICIT:
            yield (
                f"step {st.name}: elements of the type {', '.join(wrong)} cannot be integrated explicitly; use *Dynamic"
                " or a 3D model of solid elements",
                _sloc(st),
            )


@rule(
    "NG-STEP-106",
    "info",
    "*Controls, global has no effect",
    source="src/input/read_step_.f90:2666-2704; src/database/controls_ty_.f90:74-80",
)
def controls_global(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword == "*CONTROLS" and kw.options and _key(kw.options[0][0]) == "GLOBAL":
            yield f"step {st.name}: *Controls, global is read but has no effect in numgeo", _sloc(st, kw)


_CONTROL_FIELDS = ("GLOBAL", "U", "PW", "TT", "PA", "MAX-DPW", "W", "R")


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Distinguish local displacement control from global control modes
# 26.12.2026, J. Machacek - Water balance of the pore water pressure
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def _control_mode(kw: Keyword) -> str | None:
    t = _key(kw.options[1][0]) if len(kw.options) > 1 else ""
    if t == "LOCAL" and _key(kw.options[0][0]) == "U":
        return "LOCAL"
    if t == "BALANCE" and _key(kw.options[0][0]) == "PW":
        return "BALANCE"
    for mode in ("MODIFY", "DEACTIVATE", "ACTIVATE"):
        if mode in t:
            return mode
    return None


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Accept the optional replace flag only for nodal force control
# 26.12.2026, J. Machacek - Water balance of the pore water pressure, optional flag deactivate
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-107",
    "error",
    "*Controls needs a known field and mode",
    source="src/input/read_step_.f90:2638-3129 (read_step)",
)
def controls_mode(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*CONTROLS":
            continue
        flags = {"LOCAL": ("u, local", "REPLACE"), "BALANCE": ("pw, balance", "DEACTIVATE")}
        special = flags.get(_control_mode(kw) or "")
        if special is not None:
            form, flag = special
            if (
                len(kw.options) not in (2, 3)
                or any(v is not None for _, v in kw.options)
                or (len(kw.options) == 3 and _key(kw.options[2][0]) != flag)
            ):
                yield f"step {st.name}: expected *Controls, {form} [, {flag.lower()}]", _sloc(st, kw)
            continue
        if len(kw.options) != 2:
            yield (
                f"step {st.name}: expected *Controls, <field>, <mode>, *Controls, u, local, replace or "
                "*Controls, pw, balance, deactivate",
                _sloc(st, kw),
            )
            continue
        field = _key(kw.options[0][0])
        if field not in _CONTROL_FIELDS:
            yield (
                f"step {st.name}: *Controls field {kw.options[0][0]!r} is not one of "
                f"{', '.join(f.lower() for f in _CONTROL_FIELDS)}",
                _sloc(st, kw),
            )
        elif _control_mode(kw) is None:
            yield (
                f"step {st.name}: *Controls, {field.lower()}: mode {kw.options[1][0]!r} is not modify, "
                "deactivate, activate, local (u only) or balance (pw only)"
                + (" (numgeo silently ignores it for global)" if field == "GLOBAL" else ""),
                _sloc(st, kw),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Check the procedure, displacement field and nodal force tolerance
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-139",
    "error",
    "nodal force control requires active displacement control and a tolerance strictly between zero and one",
    source="src/input/read_step_.f90:2652-2662,2710-2748; src/main.f90:619-632",
)
def nodal_force_control(ctx: Context) -> Iterator[Finding]:
    """Check the optional nodal criterion independently of the global displacement tolerances."""
    only_flow = bool(ctx.deck.mesh.blocks) and all(
        (e := _etype(ctx, block.type)) is not None and bool(e.dofs) and "U1" not in e.dofs
        for block in ctx.deck.mesh.blocks
    )
    for st in ctx.deck.steps:
        controls = [kw for kw in st.items if kw.keyword == "*CONTROLS" and kw.options]
        inactive = any(_key(kw.options[0][0]) == "U" and _control_mode(kw) == "DEACTIVATE" for kw in controls)
        seen = False
        for kw in controls:
            if _control_mode(kw) != "LOCAL":
                continue
            where, loc = f"step {st.name}: *Controls, u, local", _sloc(st, kw)
            if seen:
                yield f"{where} is defined more than once", loc
            seen = True
            if st.procedure.keyword in (*_EXPLICIT, "*REDUCTION"):
                yield f"{where} is unavailable for *Reduction and *Explicit dynamic", loc
            if inactive or only_flow:
                yield f"{where} requires active displacement control and displacement degrees of freedom", loc
            tol = _num(kw.data[0][0]) if len(kw.data) == 1 and len(kw.data[0]) == 1 else None
            if tol is None or not 0.0 < tol < 1.0:
                yield f"{where} requires one finite tolerance strictly between 0 and 1", loc


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 26.12.2026
#
# History
# 26.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-144",
    "error",
    "water balance control requires active pore water pressure control and a tolerance strictly between zero and one",
    source="src/input/read_step_.f90:2804-2843; src/main.f90:625-632",
)
def water_balance_control(ctx: Context) -> Iterator[Finding]:
    """Check the tolerance of the water balance and the steps and elements for which it is available."""
    dofs = [e.dofs for block in ctx.deck.mesh.blocks if (e := _etype(ctx, block.type)) is not None and e.dofs]
    known = bool(dofs) and len(dofs) == len(ctx.deck.mesh.blocks)
    unavailable = known and (all("PW" not in d for d in dofs) or any("W1" in d for d in dofs))
    for st in ctx.deck.steps:
        controls = [kw for kw in st.items if kw.keyword == "*CONTROLS" and kw.options]
        inactive = any(_key(kw.options[0][0]) == "PW" and _control_mode(kw) == "DEACTIVATE" for kw in controls)
        seen = False
        for kw in controls:
            if _control_mode(kw) != "BALANCE":
                continue
            where, loc = f"step {st.name}: *Controls, pw, balance", _sloc(st, kw)
            if seen:
                yield f"{where} is defined more than once", loc
            seen = True
            if len(kw.options) == 3 and _key(kw.options[2][0]) == "DEACTIVATE":
                if kw.data:
                    yield f"{where}, deactivate takes no data line", loc
                continue
            if st.procedure.keyword in (*_EXPLICIT, "*REDUCTION"):
                yield f"{where} is unavailable for *Reduction and *Explicit dynamic", loc
            if inactive or unavailable:
                yield (
                    f"{where} requires active pore water pressure control and elements with pore water pressure "
                    "(not u-p-U)",
                    loc,
                )
            tol = _num(kw.data[0][0]) if len(kw.data) == 1 and len(kw.data[0]) == 1 else None
            if tol is None or not 0.0 < tol < 1.0:
                yield f"{where} requires one finite tolerance strictly between 0 and 1", loc


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-108 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-108",
    "error",
    "*Controls, max-dpw, deactivate activates the control",
    source="src/input/read_step_.f90:3002 (read_step)",
)
def controls_maxdpw(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if (
            kw.keyword == "*CONTROLS"
            and len(kw.options) == 2
            and _key(kw.options[0][0]) == "MAX-DPW"
            and "DEACTIVATE" in _key(kw.options[1][0])
        ):
            yield (
                f"step {st.name}: *Controls, max-dpw, deactivate switches the control ON in numgeo; omit the "
                "block to keep it off",
                _sloc(st, kw),
            )


_CONTROL_DATA = {"MODIFY": (5, 6), "GLOBAL-MODIFY": (3,), "MAX-DPW-ACTIVATE": (2,)}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Leave the local tolerance to the nodal force check
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-131",
    "error",
    "*Controls data line must match field and mode",
    source="src/input/read_step_.f90:2666-3129 (read_step)",
)
def controls_data(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*CONTROLS" or len(kw.options) != 2:
            continue
        field, mode = _key(kw.options[0][0]), _control_mode(kw)
        if field not in _CONTROL_FIELDS or mode is None or mode in ("LOCAL", "BALANCE"):
            continue
        if field == "MAX-DPW" and mode != "ACTIVATE":
            continue  # NG-STEP-108
        need = (
            _CONTROL_DATA["GLOBAL-MODIFY"]
            if field == "GLOBAL" and mode == "MODIFY"
            else _CONTROL_DATA["MAX-DPW-ACTIVATE"]
            if field == "MAX-DPW"
            else _CONTROL_DATA["MODIFY"]
            if mode == "MODIFY"
            else ()
        )
        if not need:
            if kw.data:
                yield (
                    f"step {st.name}: *Controls, {field.lower()}, {mode.lower()} takes no data line",
                    _sloc(st, kw),
                )
        elif len(kw.data) != 1 or len(kw.data[0]) not in need:
            yield (
                f"step {st.name}: *Controls, {field.lower()}, {mode.lower()} needs one data line with "
                f"{' or '.join(map(str, need))} values",
                _sloc(st, kw),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-109 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-109",
    "error",
    "*Pfem write: at most one per job and not with a complete *Restart write",
    source="src/input/read_step_.f90:3306,3322-3336; src/output/restart_.f90:284",
)
def pfem_write(ctx: Context) -> Iterator[Finding]:
    pfem = [(st, kw) for _, st, _, kw in _step_items(ctx.deck) if kw.keyword == "*PFEMWRITE"]
    if not pfem:
        return
    if len(pfem) > 1:
        yield (
            f"*Pfem write appears in {len(pfem)} steps; numgeo's PFEM write flags are global (the last one "
            "decides for every step)",
            _sloc(pfem[1][0], pfem[1][1]),
        )
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword == "*RESTARTWRITE" and not kw.options:
            yield (
                f"step {st.name}: a complete *Restart write in a job with *Pfem write: numgeo writes both "
                "with the same global flags",
                _sloc(st, kw),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the source of the PFEM history option
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def _pfem_history(kw: Keyword) -> str | None:
    """Value of history= of a *Pfem write (upper case, no blanks), ``None`` without it (read_step_.f90:3340-3351)."""
    text = _opt_text(kw)
    i = text.find("HISTORY=")
    return None if i < 0 else text[i + len("HISTORY=") :].split(",")[0]


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-136 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-136",
    "error",
    "*Pfem write: the same history= in all, remeshing units 'elset' (material= is ignored)",
    source="src/input/read_step_.f90:3356-3361,3371-3373,3412-3424 (read_step)",
)
def pfem_write_units(ctx: Context) -> Iterator[Finding]:
    first: tuple[str, str] | None = None
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*PFEMWRITE":
            continue
        loc = _sloc(st, kw)
        history = _pfem_history(kw)
        if history is not None:
            if first is not None and history != first[0]:
                yield (
                    f"step {st.name}: *Pfem write, history={history.lower()} differs from history={first[0].lower()} "
                    f"of step {first[1]}; the transfer of the deformation history must be the same for all remeshings",
                    loc,
                )
            first = first or (history, st.name)
        if not kw.data:
            yield f"step {st.name}: *Pfem write needs at least one remeshing unit (element set)", loc
        for r in kw.data:
            if len(r) >= 3:
                yield (
                    f"step {st.name}: *Pfem write: wrong number of arguments in the remeshing unit {_row(r)} (element "
                    "set only)",
                    loc,
                )
            elif len(r) == 2 and _key(str(r[1])).partition("=")[0] != "MATERIAL":
                yield (
                    f"step {st.name}: *Pfem write: unknown option {str(r[1]).lower()!r} of the remeshing unit {r[0]}; "
                    "only the name of the element set is expected",
                    loc,
                )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-137 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-137",
    "warning",
    "*Pfem write: material= of a remeshing unit is ignored",
    source="src/input/read_step_.f90:3402-3411 (read_step)",
)
def pfem_write_material(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*PFEMWRITE":
            continue
        for r in kw.data:
            if len(r) == 2 and _key(str(r[1])).partition("=")[0] == "MATERIAL":
                yield (
                    f"step {st.name}: *Pfem write: the option {str(r[1]).lower()} of the remeshing unit {r[0]} is no "
                    "longer necessary and is ignored (numgeo takes the material model from the elements of the unit)",
                    _sloc(st, kw),
                )


_EXPLICIT = ("*EXPLICITDYNAMIC", "*EXPLICITDYNAMICS")


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-110 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-110",
    "error",
    "*Time integration only in explicit steps and with instance=",
    source="src/input/read_step_.f90:3447-3487 (read_step)",
)
def time_integration(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*TIMEINTEGRATION":
            continue
        if st.procedure.keyword not in _EXPLICIT:
            yield (
                f"step {st.name}: *Time integration is only meaningful in *Explicit dynamic steps",
                _sloc(st, kw),
            )
        if "INSTANCE=" not in _opt_text(kw):
            yield (
                f"step {st.name}: *Time integration without instance= is silently ignored by numgeo",
                _sloc(st, kw),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-111 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-111",
    "warning",
    "*Read stress without *Read state",
    source="src/database/step_ty_.f90:174; src/input/read_step_.f90:3494",
)
def read_stress_alone(ctx: Context) -> Iterator[Finding]:
    # TODO: drop when numgeo is fixed.
    for st in ctx.deck.steps:
        ks = [k.keyword for k in st.items]
        if "*READSTRESS" in ks and "*READSTATE" not in ks:
            yield (
                f"step {st.name}: *Read stress without *Read state leaves the state-file frequency "
                "uninitialised (may misbehave after the first increment)",
                _sloc(st),
            )


def _restart_opts(kw: Keyword) -> list[tuple[str, str | None]]:
    return [(_key(k), None if v is None else _key(v)) for k, v in kw.options]


@rule(
    "NG-STEP-112",
    "error",
    "*Restart read / *Pfem read take step= (and igp= for *Pfem read) only",
    source="src/input/scanning_for_numbers_.f90:333-353 (scanning_for_numbers)",
)
def restart_read(ctx: Context) -> Iterator[Finding]:
    for i, kw in enumerate(ctx.deck.keywords):
        if kw.keyword not in ("*RESTARTREAD", "*PFEMREAD"):
            continue
        o = _restart_opts(kw)
        ok = bool(o) and o[0][0] == "STEP" and o[0][1] is not None and is_int_token(o[0][1])
        if ok and len(o) == 2:
            if kw.keyword == "*PFEMREAD":
                ok = o[1][0] == "IGP" and o[1][1] in ("MIXED", "TOTAL")
            else:
                ok = o[1] == ("SUBMODEL", None)  # NG-STEP-113
        ok = ok and len(o) <= 2
        if not ok:
            form = "step=<n>[, igp=mixed|total]" if kw.keyword == "*PFEMREAD" else "step=<n>"
            yield (
                f"{display(ctx.catalogue, kw.keyword)} takes {form} in this order (numgeo reads the options "
                "by position; otherwise the restart step stays 0)",
                _loc(kw, f"keywords[{i}]"),
            )


@rule(
    "NG-STEP-113",
    "warning",
    "the submodel option of *Restart read is ignored",
    source="src/input/scanning_for_numbers_.f90:327,336-352",
)
def restart_submodel(ctx: Context) -> Iterator[Finding]:
    # TODO: drop when numgeo is fixed.
    for i, kw in enumerate(ctx.deck.keywords):
        if kw.keyword == "*RESTARTREAD" and any(k == "SUBMODEL" for k, _ in _restart_opts(kw)):
            yield (
                "*Restart read, ..., submodel: numgeo ignores the submodel option (restart%submodel stays false)",
                _loc(kw, f"keywords[{i}]"),
            )


@rule(
    "NG-STEP-114",
    "error",
    "*Restart read lines must fit into 80 characters",
    source="src/input/scanning_for_numbers_.f90:80,115 (scanning_for_numbers)",
)
def restart_line(ctx: Context) -> Iterator[Finding]:
    for i, kw in enumerate(ctx.deck.keywords):
        if kw.keyword in ("*RESTARTREAD", "*PFEMREAD") and len(line_text(kw)) > 80:
            yield (
                f"{display(ctx.catalogue, kw.keyword)}: the line has {len(line_text(kw))} characters after "
                "preprocessing; the pre-scan reads only 80",
                _loc(kw, f"keywords[{i}]"),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-115 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-115",
    "error",
    "*Submodel needs a variable option (statev, stress or disp)",
    source="src/input/read_step_.f90:4217-4222 (read_submodel_options)",
)
def submodel_variables(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword == "*SUBMODEL" and not any(w in _opt_text(kw) for w in ("STATEV", "STRESS", "DISP")):
            yield f"step {st.name}: *Submodel needs statev, stress or disp", _sloc(st, kw)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-116 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-116",
    "error",
    "*Submodel takes no numgeo= or inp=",
    source="src/input/read_step_.f90:4137-4169 (read_submodel_options)",
)
def submodel_names(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*SUBMODEL":
            continue
        for k, _v in kw.options:
            if k in ("NUMGEO", "INP"):
                yield f"step {st.name}: *Submodel, {k.lower()}= has no effect in numgeo", _sloc(st, kw)


_NONLOCAL_WORDS = ("STATEV", "FREQUENCY", "LOCAL-LEN", "TIME", "ELSET")


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-117 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-117",
    "error",
    "*Non-local element set names must not contain option words",
    source="src/input/read_step_.f90:4257-4263 (read_nonlocal_options)",
)
def nonlocal_names(ctx: Context) -> Iterator[Finding]:
    # TODO: drop when numgeo is fixed.
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*NON-LOCAL":
            continue
        name = kw.option("ELSET")
        words = [w for w in _NONLOCAL_WORDS if name and w in _key(name)]
        if words:
            yield (
                f"step {st.name}: *Non-local element set {name!r} contains "
                f"{', '.join(w.lower() for w in words)}, which numgeo reads as an option",
                _sloc(st, kw),
            )


def _solver_key(kw: Keyword) -> str:
    """numgeo's solver key: first option up to '=' (src/input/read_step_.f90:760-764)."""
    return _key(kw.options[0][0]) if kw.options else ""


def _external(kw: Keyword) -> bool:
    return kw.keyword == "*SOLVER" and "EXTERNAL" in _solver_key(kw)


@rule(
    "NG-STEP-118",
    "error",
    "external solver exe= and arg= must not contain 'external'",
    source="src/input/read_step_.f90:845 (read_step)",
)
def external_word(ctx: Context) -> Iterator[Finding]:
    # TODO: drop when numgeo is fixed.
    for _, st, _, kw in _step_items(ctx.deck):
        if _external(kw):
            for k, v in kw.options[1:]:
                if "EXTERNAL" in _key(k) or (v is not None and "EXTERNAL" in _key(v)):
                    yield (
                        f"step {st.name}: *Solver, external: {k.lower()}= contains 'external'; numgeo reads "
                        "the options after the last occurrence of that word",
                        _sloc(st, kw),
                    )


_EXTERNAL_OPTIONS = ("EXE", "ARG", "MPI", "OMP", "ONEAPI")


@rule(
    "NG-STEP-119",
    "warning",
    "unknown external-solver options are ignored",
    source="src/input/read_step_.f90:855-907 (read_step)",
)
def external_options(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if _external(kw):
            for k, v in kw.options[1:]:
                if not any(w in _key(k) for w in _EXTERNAL_OPTIONS):
                    tok = k if v is None else f"{k}={v}"
                    yield (
                        f"step {st.name}: *Solver, external: unknown option {tok.lower()!r} is ignored "
                        "(known: exe=, arg=, mpi=, omp=, oneapi)",
                        _sloc(st, kw),
                    )


@rule(
    "NG-STEP-120",
    "error",
    "external solver mpi= must be at least 2",
    source="src/input/read_step_.f90:877-887 (read_step)",
)
def external_mpi(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if _external(kw):
            v = kw.option("MPI")
            n = _num(v)
            if v is not None and (n is None or n < 2):
                yield (
                    f"step {st.name}: *Solver, external, mpi={v}: numgeo rejects fewer than 2 processes "
                    "(omit mpi= for one process)",
                    _sloc(st, kw),
                )


def _has_upper(text: str) -> bool:
    return any("A" <= c <= "Z" for c in text.replace("$", ""))


@rule(
    "NG-STEP-121",
    "error",
    "solver options and commands passed to the shell must be lower case",
    source="src/input/read_step_.f90:866,875,929; src/tools/execute_command_.f90:46-58",
)
def lower_case_commands(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword == "*SOLVER":
            for k, v in kw.options:
                if v is not None and k in ("EXE", "ARG", "LIS") and _has_upper(v):
                    yield (
                        f"step {st.name}: *Solver {k.lower()}={v}: numgeo lower-cases the value, upper-case "
                        "letters cannot be passed",
                        _sloc(st, kw),
                    )
        elif kw.keyword == "*EXECUTECOMMAND":
            for r in kw.data:
                text = ", ".join(str(t) for t in r)
                if _has_upper(text):
                    yield (
                        f"step {st.name}: *Execute command {text!r}: numgeo lower-cases commands, upper-case "
                        "letters cannot be passed",
                        _sloc(st, kw),
                    )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Check the backend and final direct solver strategy for compact storage
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-140",
    "error",
    "compact storage requires direct Pardiso or MUMPS",
    source="src/input/read_step_.f90:4540-4542,4594-4597 (read_direct_solver_options)",
)
def compact_solver(ctx: Context) -> Iterator[Finding]:
    """Check the compact flag against the selected backend and the final factorization strategy."""
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*SOLVER":
            continue
        for key, value in kw.options:
            if _key(key) != "COMPACT":
                continue
            loc = _sloc(st, kw)
            if value is not None:
                yield f"step {st.name}: compact is a flag without a value", loc
            _, iterative = _arc_length_solver(kw, ctx.deck.mesh.element_count)
            if _solver_key(kw) not in ("PARDISO", "MUMPS") or iterative or st.procedure.keyword in _EXPLICIT:
                yield f"step {st.name}: compact requires direct Pardiso or MUMPS", loc
            break


_SOLVERS = (
    "PARDISO",
    "MUMPS",
    "CUDSS",
    "SIMPLE",
    "NONE",
    "EXTERNAL",
    "LIS",
    "BICGSTAB",
    "BICGSTAB(L)",
    "GMRES",
    "AMGCL",
    "SCHWARZ",
    "FGMRES",
)


@rule(
    "NG-STEP-122",
    "error",
    "solver names must be exact",
    source="src/input/read_step_.f90:760-1489 (read_step)",
)
def solver_names(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*SOLVER":
            continue
        k = _solver_key(kw)
        if k not in _SOLVERS and not re.fullmatch(r"BICGSTAB\([2-8]\)", k):
            yield (
                f"step {st.name}: *Solver, {k.lower() or '(nothing)'} is not a solver name ("
                f"{', '.join(s.lower() for s in _SOLVERS)}); numgeo matches names by substring and keeps "
                "Pardiso for unknown ones",
                _sloc(st, kw),
            )


def _positive_int(v: str) -> bool:
    return is_int_token(v) and int(v) > 0


def _at_least(low: int) -> Callable[[str], bool]:
    return lambda v: is_int_token(v) and int(v) >= low


def _above(low: float, high: float = math.inf, *, closed: bool = False) -> Callable[[str], bool]:
    """Test of a real value: low < x < high (closed: low <= x < high)."""
    return lambda v: (x := _num(v)) is not None and (low < x < high or (closed and x == low))


def _one_of(*names: str) -> Callable[[str], bool]:
    return lambda v: v in names


_FALLBACK = (_one_of("PARDISO", "MUMPS", "NO"), "pardiso, mumps or no")
_TOL, _ITERATIONS = (_above(0.0), "a positive number"), (_positive_int, "an integer >= 1")
_TOL_BELOW_1 = (_above(0.0, 1.0), "0 < tol < 1")
_PC = (_one_of("NONE", "DIAGONAL", "LS-DIAGONAL", "ILU0"), "none, diagonal, ls-diagonal or ilu0")
_DIRECT_OPTIONS = {"MAX_ITER": _ITERATIONS, "TOL": _TOL_BELOW_1}
_NO_DEVICE = {"DEVICE": (_one_of(), "an option of MUMPS only")}
_CHECKS = ("CHECK_SOLUTION", "CHECK_REL_SOLUTION", "CHECK_RESIDUUM", "CHECK_REL_RESIDUUM")
# Options of *Solver with the test of their value and the admissible values. Second entry: options without a value;
# None: numgeo ignores unknown options with a warning (read_direct_solver_options), otherwise it stops.
_SOLVER_OPTIONS: dict[str, tuple[dict[str, tuple[Callable[[str], bool], str]], tuple[str, ...] | None]] = {
    "PARDISO": (_DIRECT_OPTIONS | _NO_DEVICE, None),
    "MUMPS": (_DIRECT_OPTIONS | {"DEVICE": (_one_of("CPU", "GPU"), "cpu or gpu")}, None),
    "CUDSS": (_DIRECT_OPTIONS | _NO_DEVICE | {"FALLBACK": _FALLBACK}, None),
    "BICGSTAB": ({"MAX_ITER": _ITERATIONS, "TOL": _TOL, "PC": _PC}, _CHECKS),
    "BICGSTAB(L)": (
        {
            "MAX_ITER": _ITERATIONS,
            "TOL": _TOL,
            "L": (lambda v: is_int_token(v) and 2 <= int(v) <= 8, "an integer from 2 to 8"),
            "PC": _PC,
        },
        (),
    ),
    "GMRES": (
        {
            "MAX_ITER": _ITERATIONS,
            "RESTART": _ITERATIONS,
            "DROPTOL": (_above(0.0, 1.0, closed=True), "0 <= droptol < 1"),
            "FILL": (_above(1.0, closed=True), "a number >= 1"),
            "TOL": _TOL_BELOW_1,
            "FALLBACK": _FALLBACK,
        },
        (),
    ),
    "AMGCL": (
        {
            "MAX_ITER": _ITERATIONS,
            "RESTART": _ITERATIONS,
            "TOL": _TOL_BELOW_1,
            "DEVICE": (_one_of("CPU", "GPU"), "cpu or gpu"),
            "FALLBACK": _FALLBACK,
        },
        (),
    ),
    "SCHWARZ": (
        {
            "MAX_ITER": _ITERATIONS,
            "RESTART": _ITERATIONS,
            "TOL": _TOL_BELOW_1,
            "SUBDOMAIN": (_at_least(100), "an integer >= 100"),
            "OVERLAP": (_at_least(0), "an integer >= 0"),
            "COARSE": (_at_least(100), "an integer >= 100"),
            "LOCAL": (_one_of("PARDISO", "MUMPS"), "pardiso or mumps"),
            "FALLBACK": _FALLBACK,
        },
        (),
    ),
    "FGMRES": ({"MAX_ITER": _ITERATIONS, "TOL": _TOL, "PC": (_one_of("ILU0", "ILUT"), "ilu0 or ilut")}, ()),
}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 25.12.2026
#
# History
# 25.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-143",
    "error",
    "options of *Solver must be known to the solver and have admissible values",
    source="src/input/read_step_.f90:956-1032,1061-1123,1154-1207,1239-1300,1321-1406,1431-1477,4548-4583 "
    "(read_step, read_direct_solver_options)",
)
def solver_options(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*SOLVER":
            continue
        key, loc = _solver_key(kw), _sloc(st, kw)
        if m := re.fullmatch(r"BICGSTAB\((\d+)\)", key):
            yield (
                f"step {st.name}: *Solver, {key.lower()}: the degree of the polynomial is an option: *Solver, "
                f"bicgstab(l), l={m[1]}",
                loc,
            )
            continue
        if key not in _SOLVER_OPTIONS:
            continue  # NG-STEP-122
        known, flags = _SOLVER_OPTIONS[key]
        for k, v in kw.options[1:]:
            name, value = _key(k), None if v is None else _key(str(v))
            where = f"step {st.name}: *Solver, {key.lower()}"
            if key == "AMGCL" and name in ("DIRECTSET", "DIRECT_SET"):
                yield f"{where}: direct set= was replaced by the option amgcl=direct of *Assign material", loc
            elif name in known and value is not None:
                test, allowed = known[name]
                if not test(value):
                    yield f"{where}: {name.lower()}={v} is not admissible ({allowed})", loc
            elif flags is not None and (name not in flags or value is not None):
                names = [*(f"{n.lower()}=" for n in known), *(n.lower() for n in flags)]
                option = name.lower() if value is None else f"{name.lower()}={v}"
                yield f"{where}: unknown option {option}; available: {', '.join(names)}", loc


_DIRECT = {
    "PARDISO": "PARDISO",
    "MUMPS": "MUMPS",
    "CUDSS": "CUDSS",
    "LIS": "LIS",
    "AMGCL": "AMGCL",
    "FGMRES": "FGMRES",
}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-123 to db7d9c7
# 26.12.2026, J. Machacek - *Solver, Schwarz: library of the subdomains (local=)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-123",
    "error",
    "solvers must be compiled into the target build",
    source="src/database/solver_ty_.f90:102; src/solver/solver.f90:790-923,1005-1029",
)
def solver_profile(ctx: Context) -> Iterator[Finding]:
    avail = ctx.profile.solvers
    if avail is None:
        return
    have = {_key(s) for s in avail}
    for st in ctx.deck.steps:
        if st.procedure.keyword in _EXPLICIT:
            continue
        sv = [k for k in st.items if k.keyword == "*SOLVER"]
        if not sv:
            if "PARDISO" not in have:
                yield (
                    f"step {st.name} has no *Solver: numgeo's default is Pardiso, which the build profile "
                    f"{ctx.profile.name!r} does not have; write *Solver explicitly",
                    _sloc(st),
                )
            continue
        key = _solver_key(sv[-1])
        need, name = _DIRECT.get(key), key.lower()
        if key == "SCHWARZ":  # library of the subdomains: option local, default Pardiso, MUMPS in a build without it
            local = [_key(str(v)) for k, v in sv[-1].options[1:] if _key(k) == "LOCAL" and v is not None]
            need = local[-1] if local else "MUMPS" if "MUMPS" in have else "PARDISO"
            name += f", local={need.lower()}" if local else ""
            if need not in ("PARDISO", "MUMPS") or (not local and "PARDISO" in have):
                continue  # not admissible (NG-STEP-143) or available
        if need is not None and need not in have:
            yield (
                f"step {st.name}: *Solver, {name} is not available in build profile {ctx.profile.name!r}",
                _sloc(st, sv[-1]),
            )


_ACCEL = {"BACK-LOOKING": 2, "LINEAR": 2, "RELAXATION": 1, "ANDERSON": 2}


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-124 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-124",
    "error",
    "*Accelerator needs one of the four methods and its data line",
    source="src/input/read_step_.f90:3133-3249 (read_step)",
)
def accelerator(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword not in ("*ACCELERATOR", "*LINESEARCH"):
            continue
        t = _opt_text(kw)
        method = next((m for m in _ACCEL if m in t), None)  # numgeo's test order
        if method is None:
            yield (
                f"step {st.name}: {display(ctx.catalogue, kw.keyword)} needs a method: back-looking, linear, "
                "relaxation or anderson",
                _sloc(st, kw),
            )
            continue
        if "DEFAULT" in t:
            if kw.data:
                yield (
                    f"step {st.name}: {display(ctx.catalogue, kw.keyword)}, default takes no data line",
                    _sloc(st, kw),
                )
            continue
        n = _ACCEL[method]
        if len(kw.data) != 1 or len(kw.data[0]) != n or not all(is_real_token(x) for x in kw.data[0]):
            yield (
                f"step {st.name}: {display(ctx.catalogue, kw.keyword)} ({method.lower()}) needs one data "
                f"line with {n} value(s) or the option default",
                _sloc(st, kw),
            )


_TERMINATION_QUANTITIES = ("E11", "E22", "E33", "E12", "E13", "E23", "S11", "S22", "S33", "S12", "S13", "S23", "PEX")


@rule(
    "NG-STEP-125",
    "error",
    "*Termination requires e11..e23, s11..s23 or a nonnegative PEX limit in a transient step",
    source="src/input/read_step_.f90:2602-2625; src/fem/fem_global_early_termination_.f90:329-393",
)
def termination_quantity(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*TERMINATION":
            continue
        for r in kw.data:
            if len(r) >= 2 and _key(str(r[1])) == "PEX":
                try:
                    limit = float(str(r[2]).upper().replace("D", "E"))
                except (IndexError, ValueError):
                    limit = math.nan
                if (
                    st.procedure.keyword not in ("*TRANSIENT", "*TRANSIENT-CRITICAL")
                    or not math.isfinite(limit)
                    or limit < 0
                ):
                    yield (
                        f"step {st.name}: *Termination PEX requires a transient step and a nonnegative pressure limit",
                        _sloc(st, kw),
                    )
            elif len(r) >= 2 and _key(str(r[1])) not in _TERMINATION_QUANTITIES:
                yield (
                    f"step {st.name}: *Termination quantity {r[1]!r} is not one of "
                    f"{', '.join(q.lower() for q in _TERMINATION_QUANTITIES)}",
                    _sloc(st, kw),
                )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-126 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-126",
    "error",
    "reduction steps need inc=",
    source="src/input/read_step_.f90:504-507 (read_step)",
)
def reduction_inc(ctx: Context) -> Iterator[Finding]:
    for st in ctx.deck.steps:
        if st.procedure.keyword == "*REDUCTION" and st.inc is None:
            yield (
                f"step {st.name}: *Reduction ties its time scale to inc= (t_end = inc); give inc= explicitly",
                _sloc(st),
            )


# Options of *Reduction, arc-length: (integer, smallest value or None for > 0, requirement as numgeo states it).
_ARC_OPTIONS: dict[str, tuple[bool, int | None, str]] = {
    "MAX-DISPLACEMENT": (False, None, "a finite positive number"),
    "PLATEAU-TOLERANCE": (False, None, "a finite positive number"),
    "PLATEAU-INCREMENTS": (True, 2, "an integer of at least 2"),
    "ARC-INCREMENTS": (True, 1, "a positive integer"),
    "PERTURBATION": (False, None, "a finite positive number"),
}


def _finite_positive(value: Token) -> bool:
    """True for a real number numgeo reads as finite and greater than zero."""
    if isinstance(value, bool) or not is_real_token(value):
        return False
    try:
        number = parse_real(value) if isinstance(value, str) else float(value)
    except ValueError:
        return False
    return math.isfinite(number) and number > 0.0


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-132 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-132",
    "error",
    "*Reduction, arc-length takes max-displacement=, plateau-tolerance=, plateau-increments=, arc-increments= and "
    "perturbation= with valid values",
    source="src/input/read_step_.f90:4346-4475 (read_reduction_options, numgeo-src e15b379; lines of numgeo-src "
    "783321b)",
)
def reduction_arc_length_options(ctx: Context) -> Iterator[Finding]:
    # without the option arc-length numgeo does not read the options of *Reduction (NG-KW-011)
    for st in ctx.deck.steps:
        kw = st.procedure
        if not arc_length_reduction(kw):
            continue
        where = f"step {st.name}: *Reduction, arc-length"
        for k, v in kw.options:
            if k == "ARC-LENGTH" and v is None:
                continue
            name = k.lower()
            value = "" if v is None else _key(v)
            if not value:
                yield f"{where}: the option {name} needs a value ({name}=...); numgeo stops", _sloc(st, kw)
                continue
            spec = _ARC_OPTIONS.get(k)
            if spec is None:
                yield (
                    f"{where}: unknown option {name}={v} (options: "
                    f"{', '.join(o.lower() + '=' for o in _ARC_OPTIONS)}); numgeo stops",
                    _sloc(st, kw),
                )
                continue
            integer, least, text = spec
            if integer:
                # numgeo accepts digits only (no sign, no decimal point or exponent)
                ok = re.fullmatch(r"[0-9]+", value) is not None and int(value) >= (least or 1)
            else:
                # numgeo reads the value only if it consists of digits, sign, point and exponent letter
                ok = re.fullmatch(r"[0-9.+\-DE]+", value) is not None and _finite_positive(value)
            if not ok:
                yield f"{where}: {name}={v} must be {text}; numgeo stops", _sloc(st, kw)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-135 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-135",
    "error",
    "*Reduction needs four numbers; with arc-length finite positive values with dFoS_min <= dFoS_0 <= dFoS_max",
    source="src/input/read_step_.f90:484-497 (read_step, numgeo-src e15b379; lines of numgeo-src 783321b)",
)
def reduction_data(ctx: Context) -> Iterator[Finding]:
    for st in ctx.deck.steps:
        kw = st.procedure
        if kw.keyword != "*REDUCTION" or not kw.data or len(kw.data[0]) != 4:
            continue  # (another number of values: NG-STEP-010)
        row = kw.data[0]
        # list-directed input also reads the IEEE values inf and nan: no read error, but no finite number either
        ieee = [isinstance(t, str) and re.fullmatch(r"[+-]?(INF|INFINITY|NAN)", _key(t)) is not None for t in row]
        if not all(is_real_token(t) or word for t, word in zip(row, ieee, strict=True)):
            yield (
                f"step {st.name}: *Reduction: the data line {_row(row)} (FoS_0, dFoS_0, dFoS_max, dFoS_min) must be "
                "four numbers; numgeo stops",
                _sloc(st, kw),
            )
            continue
        if not arc_length_reduction(kw):
            continue
        _fos0, dfos0, dfos_max, dfos_min = (_num(t) for t in row)
        ok = all(_finite_positive(t) for t in row)
        if ok and dfos0 is not None and dfos_max is not None and dfos_min is not None:
            ok = dfos_min <= dfos0 <= dfos_max
        if not ok:
            yield (
                f"step {st.name}: *Reduction, arc-length: the data line {_row(row)} (FoS_0, dFoS_0, dFoS_max, "
                "dFoS_min) needs finite positive values with dFoS_min <= dFoS_0 <= dFoS_max; numgeo stops",
                _sloc(st, kw),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the references for direct solver selection
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def _arc_length_solver(kw: Keyword | None, nelems: int) -> tuple[str, bool]:
    """Solver name and iterative strategy (reuse of the factorization) of a step as numgeo sets them: Pardiso without
    *Solver, matching by substring in numgeo's order, an unknown name keeps Pardiso, SIMPLE becomes Pardiso for more
    than 10 elements (src/input/read_step_.f90:760-1490, read_direct_solver_options :4489-4491;
    numgeo-src e15b379)."""
    if kw is None:
        return "PARDISO", False
    key = _solver_key(kw)
    tests: tuple[tuple[str, bool], ...] = (
        ("NONE", "NONE" in key),
        ("SIMPLE", "SIMPLE" in key),
        ("PARDISO", "PARDISO" in key),
        ("MUMPS", "MUMPS" in key and "MUMPS-MPI" not in key),
        ("CUDSS", key == "CUDSS"),
        ("EXTERNAL", "EXTERNAL" in key),
        ("LIS", "LIS" in key),
        ("BICGSTAB", "BICGSTAB" in key),
        ("GMRES", key == "GMRES"),
        ("AMGCL", key == "AMGCL"),
        ("SCHWARZ", key == "SCHWARZ"),
        ("FGMRES", "FGMRES" in key),
    )
    name = next((n for n, hit in tests if hit), "PARDISO")
    if name == "SIMPLE" and nelems > 10:
        name = "PARDISO"
    iterative = False
    if name in ("PARDISO", "MUMPS"):
        for k, v in kw.options[1:]:
            if v is None and k in ("DIRECT", "ITERATIVE"):
                iterative = k == "ITERATIVE"
    return name, iterative


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the references for the arc-length solver requirements
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-133",
    "error",
    "*Reduction, arc-length needs Pardiso or MUMPS without iterative, no *Accelerator, type=anderson, no NOCUTBACK "
    "and maxiter >= miniter",
    source="src/fem/arc_length_.f90:174-186,203-220 (arc_length_initialize, numgeo-src e15b379)",
)
def reduction_arc_length_setup(ctx: Context) -> Iterator[Finding]:
    for st in ctx.deck.steps:
        if not arc_length_reduction(st.procedure):
            continue
        where = f"step {st.name}: *Reduction, arc-length"
        solvers = [k for k in st.items if k.keyword == "*SOLVER"]
        solver = solvers[-1] if solvers else None
        name, iterative = _arc_length_solver(solver, ctx.deck.mesh.element_count)
        if name not in ("PARDISO", "MUMPS"):
            yield (
                f"{where} needs the direct solver Pardiso or MUMPS (*Solver, pardiso | mumps), the solver of the "
                f"step is {name.lower()}; numgeo stops at the start of the step",
                _sloc(st, solver),
            )
        elif iterative:
            yield (
                f"{where} needs the factors of the current matrix: *Solver, {name.lower()}, iterative (reuse of the "
                "factorization) is not supported, use the direct strategy; numgeo stops at the start of the step",
                _sloc(st, solver),
            )
        accelerators = [k for k in st.items if k.keyword in ("*ACCELERATOR", "*LINESEARCH")]
        if accelerators and next((m for m in _ACCEL if m in _opt_text(accelerators[-1])), None) == "ANDERSON":
            yield (
                f"{where} cannot be combined with *Accelerator, type=anderson (use linear, relaxation, back-looking "
                "or no accelerator); numgeo stops at the start of the step",
                _sloc(st, accelerators[-1]),
            )
        if st.nocutback:
            yield (
                f"{where} rejects and repeats increments: nocutback in the *Step line is not supported; numgeo stops "
                "at the start of the step",
                _sloc(st),
            )
        # a reduction step without maxiter= iterates up to 100 times (src/input/read_step_.f90:534), miniter is 1
        maxiter = 100 if st.maxiter is None else st.maxiter
        miniter = 1 if st.miniter is None else st.miniter
        if maxiter < max(1, miniter):
            yield (
                f"{where} needs maxiter >= 1 and maxiter >= miniter in the *Step line (maxiter={maxiter}, "
                f"miniter={miniter}); numgeo stops at the start of the step",
                _sloc(st),
            )


_PFEM_YES_NO = ("YES", "TRUE", "1", "NO", "FALSE", "0")
_PFEM_ONCE = ("INTERVAL", "INCREMENTS", "QUALITY", "DROP", "LIMIT", "ELSET")


def _pfem_int(v: str | None) -> int | None:
    return int(v) if v is not None and is_int_token(v) else None


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-134 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-134",
    "error",
    "*PFEM remeshing needs a criterion, valid values, *PFEM write and a static, dynamic or transient step after the "
    "first",
    source="src/input/read_step_.f90:3856-3977,4015-4101 (read_pfem_remeshing_options, "
    "check_pfem_remeshing_definition; numgeo-src ab1f76b, lines of numgeo-src 783321b)",
)
def pfem_remeshing(ctx: Context) -> Iterator[Finding]:
    for i, st in enumerate(ctx.deck.steps):
        cmds = [k for k in st.items if k.keyword == "*PFEMREMESHING"]
        if not cmds:
            continue
        where = f"step {st.name}: *PFEM remeshing"
        loc = _sloc(st, cmds[0])
        opts: dict[str, str | None] = {}
        for k in cmds:
            if not k.options:
                yield f"{where} has no option (interval=, increments=, quality=, ...)", _sloc(st, k)
            for key, v in k.options:
                key = _key(key)
                if key in opts and key in _PFEM_ONCE:
                    yield f"{where}: the option {key.lower()} is defined more than once", _sloc(st, k)
                opts[key] = v
        interval, min_interval, drop = _num(opts.get("INTERVAL")), _num(opts.get("MININTERVAL")), _num(opts.get("DROP"))
        increments, min_increments = _pfem_int(opts.get("INCREMENTS")), _pfem_int(opts.get("MININCREMENTS"))
        bad = [
            name.lower()
            for name, wrong in (
                ("INTERVAL", "INTERVAL" in opts and (interval is None or interval <= 0.0)),
                ("DROP", "DROP" in opts and (drop is None or drop <= 0.0)),
                ("LIMIT", "LIMIT" in opts and _num(opts.get("LIMIT")) is None),
                ("INCREMENTS", "INCREMENTS" in opts and (increments is None or increments <= 0)),
                ("MININCREMENTS", "MININCREMENTS" in opts and (min_increments is None or min_increments < 1)),
                ("MININTERVAL", "MININTERVAL" in opts and (min_interval is None or min_interval < 0.0)),
                ("EXACT", "EXACT" in opts and _key(opts["EXACT"]) not in _PFEM_YES_NO),
                ("ENDOFSTEP", "ENDOFSTEP" in opts and _key(opts["ENDOFSTEP"]) not in _PFEM_YES_NO),
            )
            if wrong
        ]
        if bad:
            yield (
                f"{where}: invalid value of {', '.join(bad)} (interval and drop are positive numbers, increments and "
                "min increments positive integers, min interval is not negative, exact and end of step are yes or no)",
                loc,
            )
        quality = _key(opts.get("QUALITY"))
        if "QUALITY" in opts and quality not in ("SCALEDJACOBIAN", "EDGERATIO", "MINANGLE"):
            yield (
                f"{where}: unknown quality measure {opts['QUALITY']!r} (scaled jacobian, edge ratio or min angle)",
                loc,
            )
        has_interval, has_increments = (interval or 0.0) > 0.0, (increments or 0) > 0
        if not (has_interval or has_increments or quality):
            yield f"{where} needs at least one criterion: interval=, increments= or quality=", loc
        if quality and not ("DROP" in opts or "LIMIT" in opts):
            yield f"{where}: quality={opts['QUALITY']} needs drop= and/or limit=", loc
        if not quality and any(o in opts for o in ("DROP", "LIMIT", "ELSET")):
            yield f"{where} defines drop, limit or elset without the criterion quality=", loc
        if _key(opts.get("EXACT")) in ("YES", "TRUE", "1") and not has_interval:
            yield f"{where} defines exact without the criterion interval=", loc
        if has_interval and min_interval is not None and interval is not None and min_interval > interval:
            yield f"{where} defines a min interval larger than the interval", loc
        if has_increments and min_increments is not None and increments is not None and min_increments > increments:
            yield f"{where} defines min increments larger than increments", loc
        elset = opts.get("ELSET")
        if elset:
            try:
                ctx.deck.mesh.elset(elset)
            except KeyError:
                yield f"{where} refers to the unknown element set {elset}", loc
        if not any(k.keyword == "*PFEMWRITE" for k in st.items):
            yield f"{where} requires *PFEM write in the same step", loc
        if i == 0:
            yield (
                f"{where} is not possible in the first step (the step is continued after the remeshing with "
                "*PFEM read, which requires a completed step before)",
                loc,
            )
        if st.procedure.keyword not in ("*STATIC", "*DYNAMIC", "*TRANSIENT"):
            yield f"{where} is only available for steps of type static, dynamic (implicit) and transient", loc
        if any(model_change_branch(k) == "ELEMENTS" for k in st.items):
            yield f"{where} cannot be combined with *Model change, remove/add in the same step", loc


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Count local and global displacement controls separately
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-127",
    "error",
    "one *Solver, one *Extrapolation and one *Controls block per field in a step",
    source="src/input/read_step_.f90:732,755,2638 (read_step)",
)
def repeated_step_keywords(ctx: Context) -> Iterator[Finding]:
    for st in ctx.deck.steps:
        seen: dict[str, int] = {}
        for kw in st.items:
            if kw.keyword in ("*SOLVER", "*EXTRAPOLATION"):
                k = kw.keyword
            elif kw.keyword == "*CONTROLS" and kw.options:
                if _control_mode(kw) in ("LOCAL", "BALANCE"):
                    continue  # NG-STEP-139 and NG-STEP-144 count them independently of *Controls, <field>, modify.
                k = "*CONTROLS," + _key(kw.options[0][0])
            else:
                continue
            seen[k] = seen.get(k, 0) + 1
            if seen[k] == 2:
                what = display(ctx.catalogue, kw.keyword) + (f", {k.split(',')[1].lower()}" if "," in k else "")
                yield (
                    f"step {st.name}: {what} is given more than once (numgeo uses the last one)",
                    _sloc(st, kw),
                )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-STEP-128 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-STEP-128",
    "warning",
    "a step should have a *Boundary",
    source="src/input/read_step_.f90:3590,3622; src/soe/soe_apply_boundary_conditions_.f90:92",
)
def step_without_bc(ctx: Context) -> Iterator[Finding]:
    # TODO: drop when numgeo is fixed.
    model_bc = any(k.keyword == "*BOUNDARY" for k in ctx.deck.keywords)
    for i, st in enumerate(ctx.deck.steps):
        if any(k.keyword in ("*BOUNDARY", "*UBOUNDARY") for k in st.items) or (i == 0 and model_bc):
            continue
        yield (
            f"step {st.name} has no *Boundary; numgeo then takes size() of its unallocated "
            "boundary-condition array (undefined behaviour); write the boundary conditions of every step",
            _sloc(st),
        )


# ============================================================================= boundary conditions
_BC_TYPES = {
    "VELOCITY": 1,
    "ACCELERATION": 2,
    "HYDROSTATIC": 3,
    "CONTACTPRESSURE": 4,
    "INCREMENT": 5,
    "DISPLACEMENTINCREMENT": 5,
    "MOVING-HYDROSTATIC": 6,
}
_BC_NAMES = {
    0: "none (total value)",
    1: "velocity",
    2: "acceleration",
    3: "hydrostatic",
    4: "contactpressure",
    5: "increment",
    6: "moving-hydrostatic",
}


# 23.12.2026, J. Machacek - Options compared by their names
def bc_type(text: str) -> int:
    """Boundary-condition type numgeo reads from the option text (src/input/read_step_.f90:1573-1617): the options
    are compared by their names, in any order; the last type is used.

    >>> bc_type("TYPE=HYDROSTATIC,AMPLITUDE=A"), bc_type("AMPLITUDE=A,TYPE=HYDROSTATIC")
    (3, 3)
    >>> bc_type("MOVING-HYDROSTATIC"), bc_type("AMPLITUDE=VELOCITY-RAMP")
    (6, 0)
    """
    found = 0
    for token in text.split(","):
        name, _, value = token.partition("=")
        if name == "TYPE":
            found = _BC_TYPES.get(value, 0)
        elif token in _BC_TYPES:
            found = _BC_TYPES[token]
    return found


def _bcs(deck: Deck) -> Iterator[tuple[Step | None, Keyword]]:
    for kw in deck.keywords:
        if kw.keyword == "*BOUNDARY":
            yield None, kw
    for _, st, _, kw in _step_items(deck):
        if kw.keyword in ("*BOUNDARY", "*UBOUNDARY"):
            yield st, kw


def _bloc(st: Step | None, kw: Keyword) -> str:
    return _sloc(st, kw) if st is not None else (kw.source or "model *Boundary")


def _where(st: Step | None) -> str:
    return f"step {st.name}" if st is not None else "model"


@rule(
    "NG-BC-101",
    "error",
    "a model-level *Boundary takes no options",
    source="src/input/read_boundary_condition_.f90:54-81 (read_boundary_condition)",
)
def model_bc_options(ctx: Context) -> Iterator[Finding]:
    for i, kw in enumerate(ctx.deck.keywords):
        if kw.keyword == "*BOUNDARY" and kw.options:
            yield (
                "a *Boundary before the first *Step takes no options (numgeo leaves the type undefined); "
                "give typed or amplitude-driven conditions in a step",
                _loc(kw, f"keywords[{i}]"),
            )


@rule(
    "NG-BC-102",
    "warning",
    "hydrostatic boundary condition with zero level 0",
    source="src/soe/soe_apply_boundary_conditions_.f90:170-174,180-184",
)
def hydrostatic_zero(ctx: Context) -> Iterator[Finding]:
    for st, kw in _bcs(ctx.deck):
        if st is None or kw.keyword != "*BOUNDARY" or bc_type(_opt_text(kw)) != 3:
            continue
        for r in kw.data:
            zl = _num(r[3]) if len(r) > 3 else None
            if zl is not None and abs(zl) <= 1e-7:
                yield (
                    f"step {st.name}: hydrostatic boundary condition on {r[0]} with zero level 0: numgeo "
                    "uses p = slope*x_v instead of slope*(0 - x_v) (sign flips)",
                    _bloc(st, kw),
                )


@rule(
    "NG-BC-103",
    "error",
    "the type of a boundary condition must be one numgeo knows",
    source="src/input/read_step_.f90:1582-1601,1631-1635 (read_step)",
)
def bc_type_read(ctx: Context) -> Iterator[Finding]:
    known = ("DISPLACEMENT", *_BC_TYPES)
    for st, kw in _bcs(ctx.deck):
        if st is None:
            continue
        for k, v in kw.options:
            if k == "TYPE" and _key(v) not in known:
                yield (
                    f"{_where(st)}: {display(ctx.catalogue, kw.keyword)}, type={v or ''} is not a "
                    f"boundary-condition type (one of {', '.join(n.lower() for n in known)})",
                    _bloc(st, kw),
                )


def _dof_names(ctx: Context) -> set[str]:
    return {_key(str(d["name"])) for d in ctx.catalogue.section("loads", "dof_names")}


def _bc_rows(deck: Deck) -> Iterator[tuple[Step | None, Keyword, list[Token]]]:
    for st, kw in _bcs(deck):
        for r in kw.data:
            yield st, kw, r
    for _, st, _, kw in _step_items(deck):
        if kw.keyword in ("*BOUNDARY-FLEXIBLE", "*ROBIN"):
            for r in kw.data:
                yield st, kw, r


@rule(
    "NG-BC-105",
    "error",
    "boundary-condition dofs must be numgeo dof names",
    source="src/input/read_boundary_condition_.f90:118; src/input/read_step_.f90:1711; src/input/read_robin_.f90:98",
)
def bc_dof_names(ctx: Context) -> Iterator[Finding]:
    known = _dof_names(ctx)
    for st, kw, r in _bc_rows(ctx.deck):
        if len(r) >= 2 and _key(str(r[1])) not in known:
            yield (
                f"{_where(st)}: {display(ctx.catalogue, kw.keyword)} dof {r[1]!r} is not one of "
                f"{', '.join(sorted(d.lower() for d in known))}",
                _bloc(st, kw),
            )


def _refnode_sets(deck: Deck) -> set[str]:
    out = set()
    for _, _, _, kw in _step_items(deck):
        if kw.keyword == "*RIGIDBODY":
            for k, v in kw.options:
                if "REFNODE" in k and v is not None:
                    out.add(_key(v))
    return out


def _missing_dof(ctx: Context, dofs: dict[int, set[str]], nset: str, dof: str) -> int | None:
    """Number of nodes of ``nset`` without ``dof`` (``None`` if the set cannot be evaluated)."""
    mem = _nset_members(ctx.deck, nset)
    if mem is None:
        return None
    return sum(1 for n in mem if dof not in dofs.get(n, set()))


def _dof_findings(ctx: Context, user: bool) -> Iterator[Finding]:
    known = _dof_names(ctx)
    dofs = _node_dofs(ctx)
    refs = _refnode_sets(ctx.deck)
    for st, kw, r in _bc_rows(ctx.deck):
        if (kw.keyword != "*BOUNDARY") != user or len(r) < 2:
            continue
        d = _key(str(r[1]))
        if d not in known or (d.startswith("R") and _key(str(r[0])) in refs):
            continue
        miss = _missing_dof(ctx, dofs, str(r[0]), d)
        if miss:
            what = "numgeo skips them with a warning" if not user else "numgeo does not skip them"
            yield (
                f"{_where(st)}: {display(ctx.catalogue, kw.keyword)}, {r[0]}, {d.lower()}: {miss} node(s) of "
                f"the set have no {d.lower()} dof ({what})",
                _bloc(st, kw),
            )


@rule(
    "NG-BC-106",
    "warning",
    "*Boundary dofs should exist at the nodes of the set",
    source="src/soe/soe_apply_boundary_conditions_.f90:123-133",
)
def bc_dof_missing(ctx: Context) -> Iterator[Finding]:
    yield from _dof_findings(ctx, user=False)


@rule(
    "NG-BC-107",
    "error",
    "*UBoundary, *Boundary-flexible and *Robin dofs must exist at every node of the set",
    source="src/input/read_flexible_bc_.f90:133; src/input/read_robin_.f90:98",
)
def bc_dof_missing_user(ctx: Context) -> Iterator[Finding]:
    yield from _dof_findings(ctx, user=True)


@rule(
    "NG-BC-108",
    "error",
    "*UBoundary takes only the types none, velocity and acceleration",
    source="src/soe/soe_apply_boundary_conditions_.f90:315-346 (apply_boundary_conditions)",
)
def ubc_type(ctx: Context) -> Iterator[Finding]:
    for st, kw in _bcs(ctx.deck):
        if kw.keyword == "*UBOUNDARY" and bc_type(_opt_text(kw)) > 2:
            yield (
                f"step {st.name if st else '?'}: *UBoundary with type {_BC_NAMES[bc_type(_opt_text(kw))]} "
                "has no effect (user boundary conditions support none, velocity, acceleration)",
                _bloc(st, kw),
            )


@rule(
    "NG-BC-109",
    "error",
    "*Robin / *Boundary-flexible data lines must match the type",
    source="src/input/read_robin_.f90:81-95; src/input/read_flexible_bc_.f90:116-137",
)
def robin_fields(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword not in ("*ROBIN", "*BOUNDARY-FLEXIBLE"):
            continue
        moving = "MOVING-HYDROSTATIC" in _opt_text(kw)
        robin = kw.keyword == "*ROBIN"
        need = ((8, 9) if robin else (8,)) if moving else ((3, 4) if robin else (3,))
        for r in kw.data:
            if len(r) not in need:
                yield (
                    f"step {st.name}: {display(ctx.catalogue, kw.keyword)}"
                    f"{', type=moving-hydrostatic' if moving else ''} needs {' or '.join(map(str, need))} "
                    f"fields per line, {len(r)} given",
                    _sloc(st, kw),
                )
                break


# 23.12.2026, J. Machacek - Initial version
@rule(
    "NG-BC-111",
    "error",
    "*Boundary-flexible, type=moving-hydrostatic needs a direction of the model",
    source="src/input/read_flexible_bc_.f90:120-127",
)
def flexible_direction(ctx: Context) -> Iterator[Finding]:
    nd = _ndim(ctx)
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*BOUNDARY-FLEXIBLE" or "MOVING-HYDROSTATIC" not in _opt_text(kw):
            continue
        for r in kw.data:
            d = _num(r[2]) if len(r) == 8 else None
            if d is not None and round(d) not in range(1, nd + 1):
                yield (
                    f"step {st.name}: *Boundary-flexible, type=moving-hydrostatic: the direction {r[2]} of "
                    f"{r[0]} must be 1 to {nd}",
                    _sloc(st, kw),
                )


@rule(
    "NG-BC-110",
    "error",
    "*Boundary data lines must match the type numgeo reads",
    source="src/input/read_step_.f90:1643-1666 (read_step); src/input/read_boundary_condition_.f90:92",
)
def bc_fields(ctx: Context) -> Iterator[Finding]:
    for st, kw in _bcs(ctx.deck):
        t = bc_type(_opt_text(kw)) if st is not None else 0
        need = {3: 4, 6: 8}.get(t, 3)
        for r in kw.data:
            if len(r) != need:
                yield (
                    f"{_where(st)}: {display(ctx.catalogue, kw.keyword)} (type {_BC_NAMES[t]}) needs {need} "
                    f"fields per line, {len(r)} given",
                    _bloc(st, kw),
                )
                break
            if not all(is_real_token(x) for x in r[2:]):
                yield (
                    f"{_where(st)}: {display(ctx.catalogue, kw.keyword)}: values after the dof must be "
                    f"numbers ({', '.join(str(x) for x in r)})",
                    _bloc(st, kw),
                )
                break


# ============================================================================= loads, constraints, reactions
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 27.12.2026
#
# History
# 27.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-LOAD-130",
    "error",
    "*Contact penalty needs instant, ramp or amplitude= and one data line, or stiffness without data; shear needs "
    "Coulomb friction",
    source="src/input/read_penalty_factor_.f90:98-141,156-162; src/input/read_step_.f90:1828-1838; "
    "src/contacts/contact_discretisation_IPS_.f90:6505-6517; src/contacts/contact_models.f90:688-699",
)
def contact_penalty(ctx: Context) -> Iterator[Finding]:
    friction = {
        _key(str(kw.option("NAME"))): _friction_model(fr) if (fr := _friction(kw)) is not None else ""
        for kw in _interactions(ctx.deck)
    }
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*CONTACTPENALTY":
            continue
        where, loc = f"step {st.name}: *Contact penalty", _sloc(st, kw)
        # numgeo searches the words in the names of the options, AMPLITUDE together with its '='
        names = [_key(k) for k, _ in kw.options]
        if any("STIFFNESS" in n for n in names):
            if kw.data:
                yield f"{where}, stiffness takes no data line (numgeo stops at the line as an invalid statement)", loc
            continue
        given = any("INSTANT" in n or "RAMP" in n for n in names)
        if not given and not any("AMPLITUDE" in _key(k) and v is not None for k, v in kw.options):
            yield f"{where} needs one of the options instant, ramp, amplitude=<name> or stiffness", loc
        if len(kw.data) != 1:
            yield f"{where} takes exactly one data line (slave surface, penalty factor), {len(kw.data)} given", loc
        elif len(kw.data[0]) < 2 or _num(kw.data[0][1]) is None:
            yield f"{where} needs the slave surface and the penalty factor in its data line", loc
        elif any("SHEAR" in n for n in names):
            surface = _key(str(kw.data[0][0]))
            for pair in _surface_pairs(ctx.deck):
                law = _key(str(pair.kw.option("INTERACTION")))
                if pair.slave == surface and friction.get(law, "MC") not in ("COULOMB", *_MOHR_COULOMB):
                    yield (
                        f"{where}, shear: the interaction {pair.kw.option('INTERACTION')} of the contact pair "
                        f"{pair.text} needs a Coulomb or Mohr-Coulomb friction model",
                        loc,
                    )
                    break


def _rigid_sets(kw: Keyword) -> tuple[str | None, str | None]:
    nset = ref = None
    for k, v in kw.options:  # numgeo: substring NSET first, then REFNODE (read_equation_.f90:352-370)
        if "NSET" in k and nset is None:
            nset = v
        elif "REFNODE" in k:
            ref = v
    return nset, ref


@rule(
    "NG-LOAD-103",
    "error",
    "*Rigid body needs existing nset= and refnode= sets",
    source="src/input/read_equation_.f90:357-360,366-369 (parse_rigid_body_keywords)",
)
def rigid_body_sets(ctx: Context) -> Iterator[Finding]:
    nsets = {s.key for s in ctx.deck.mesh.nsets}
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*RIGIDBODY":
            continue
        for label, v in zip(("nset", "refnode"), _rigid_sets(kw), strict=True):
            if not v:
                yield f"step {st.name}: *Rigid body needs {label}=<node set>", _sloc(st, kw)
            elif _key(v) not in nsets:
                yield f"step {st.name}: *Rigid body, {label}={v}: node set not defined", _sloc(st, kw)


@rule(
    "NG-LOAD-104",
    "error",
    "*Penalty after *Rigid body swallows the next line",
    source="src/input/read_equation_.f90:82-97 (read_equation)",
)
def rigid_body_penalty(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword == "*RIGIDBODY" and any(c.keyword == "*PENALTY" for c in kw.children):
            yield (
                f"step {st.name}: *Penalty after *Rigid body: numgeo reads and discards the line after it "
                "(the next keyword is lost)",
                _sloc(st, kw),
            )


@rule(
    "NG-LOAD-105",
    "error",
    "*Rigid body refnode names must not contain 'nset'",
    source="src/input/read_equation_.f90:352-370 (parse_rigid_body_keywords)",
)
def rigid_body_refnode_name(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*RIGIDBODY":
            continue
        for k, v in kw.options:
            if "REFNODE" in k and v is not None and "NSET" in _key(v):
                yield (
                    f"step {st.name}: *Rigid body, refnode={v}: the name contains 'nset' and numgeo reads it "
                    "as the nset= option",
                    _sloc(st, kw),
                )


@rule(
    "NG-LOAD-106",
    "error",
    "with *Rigid body only r3 on reference sets is converted",
    source="src/input/read_equation_.f90:475-523 (add_boundary_conditions_rigid_body)",
)
def rigid_body_rotations(ctx: Context) -> Iterator[Finding]:
    refs = _refnode_sets(ctx.deck)
    if not any(kw.keyword == "*RIGIDBODY" for _, _, _, kw in _step_items(ctx.deck)):
        return
    for st, kw, r in _bc_rows(ctx.deck):
        if kw.keyword not in ("*BOUNDARY", "*UBOUNDARY") or len(r) < 2:
            continue
        d, s = _key(str(r[1])), _key(str(r[0]))
        if d in ("R1", "R2") and s in refs:
            yield (
                f"{_where(st)}: {d.lower()} on the rigid-body reference set {r[0]} is not converted by "
                "numgeo (only r3)",
                _bloc(st, kw),
            )
        elif d in ("R1", "R2", "R3") and s not in refs:
            yield (
                f"{_where(st)}: rotational boundary condition {d.lower()} on {r[0]} in a model with *Rigid "
                "body: numgeo searches it among the rigid-body equations and reads out of bounds",
                _bloc(st, kw),
            )


def _rf_pairs(st: Step, keyword: str) -> set[tuple[str, str]]:
    out = set()
    for k in st.items:
        if k.keyword == keyword:
            for r in k.data:
                if len(r) >= 2:
                    out.add((_key(str(r[0])), _key(str(r[1]))))
    return out


@rule(
    "NG-LOAD-108",
    "error",
    "*Reaction force needs a matching save in an earlier step",
    source="src/soe/soe_reaction_force_.f90:119-145 (soe_reaction_force)",
)
def reaction_saved(ctx: Context) -> Iterator[Finding]:
    saved: set[tuple[str, str]] = set()
    for st in ctx.deck.steps:
        for set_, d in sorted(_rf_pairs(st, "*REACTIONFORCE") - saved):
            yield (
                f"step {st.name}: *Reaction force {set_.lower()}, {d.lower()} has no matching *Save reaction "
                "force in an earlier step",
                _sloc(st),
            )
        saved |= _rf_pairs(st, "*SAVEREACTIONFORCE")


# 21.12.2026, J. Machacek - Check structural control mode and element membership
# 22.12.2026, J. Machacek - Volumetric contraction of solid elements
@rule(
    "NG-LOAD-120",
    "error",
    "Axial, volumetric and shell contraction and force-controlled tendons",
    source="src/input/read_dload_.f90:1098-1151,1283-1343; src/input/read_step_.f90:3607,3613-3618,3672-3744; "
    "src/load/load_library.f90:443,451,605-632",
)
def structural_strain(ctx: Context) -> Iterator[Finding]:
    """Catch incompatible controls on the same labels, including overlapping named element sets."""
    trusses = {f"U{n}-TRUSS{suffix}" for n in (2, 3) for suffix in ("", "-3D")}
    members = trusses | {t.replace("TRUSS", "BEAM") for t in trusses}
    shells = {f"U{n}-SHELL" for n in (3, 4, 6, 8)}
    # single-phase continuum elements of read_dload
    solids = {f"U{n}{s}" for n in (4, 6, 8) for s in ("", "-AX", "-SOLID", "-SOLID-AX")}
    solids |= {f"U{n}{s}-RED" for n in (4, 8) for s in ("-AX", "-SOLID", "-SOLID-AX")}
    solids |= {"U3-SOLID", "U3-SOLID-AX", "U4-SOLID-3D", "U8-SOLID-3D", "U8-SOLID-3D-RED", "U10-SOLID-3D"}
    solids |= {"U20-SOLID", "U20-SOLID-RED", "U27-SOLID", "U27-SOLID-RED"}
    mesh = ctx.deck.mesh
    for st in ctx.deck.steps:
        jack: set[int] = set()
        axial: set[int] = set()
        for kw in st.items:
            tendon = kw.keyword == "*TENDONPRESTRESS"
            if not tendon and (
                kw.keyword not in ("*DLOAD", "*DSLOAD")
                or not any(len(r) > 1 and _key(str(r[1])) == "CONTRACTION" for r in kw.data)
            ):
                continue
            loc = _sloc(st, kw)
            if tendon:
                if kw.options or kw.value is not None or not kw.data:
                    yield f"step {st.name}: *Tendon prestress needs data and accepts no options", loc
            elif (
                kw.keyword != "*DLOAD"
                or len(kw.data) != 1
                or any(kw.has_option(k) for k in ("USER", "SIDE", "TYPE", "MOVING"))
            ):
                yield f"step {st.name}: use one CONTRACTION row per *Dload without USER, SIDE, TYPE or MOVING", loc
                continue
            for r in kw.data:
                if tendon:
                    if len(r) != 2 or not _finite_positive(r[1]):
                        yield f"step {st.name}: *Tendon prestress requires a truss set and positive force", loc
                        continue
                    allowed = trusses
                else:
                    axis = _key(str(r[2])) if len(r) >= 3 else ""
                    values = [_num(v) for v in r[3:]]
                    if (
                        axis not in ("AXIAL", "VOLUMETRIC", "X", "Y", "Z")
                        or len(r) not in ((4,) if axis in ("AXIAL", "VOLUMETRIC") else (4, 6))
                        or any(v is None or not math.isfinite(v) for v in values)
                        or (axis in ("AXIAL", "VOLUMETRIC") and values[0] is not None and abs(values[0]) >= 1)
                    ):
                        yield (
                            f"step {st.name}: invalid CONTRACTION axis, strain fraction or shell gradient and datum",
                            loc,
                        )
                        continue
                    allowed = {"AXIAL": members, "VOLUMETRIC": solids}.get(axis, shells)
                static = st.procedure.keyword in ("*STATIC", "*TRANSIENT")
                if allowed == solids:
                    if not static:
                        yield f"step {st.name}: CONTRACTION VOLUMETRIC requires *Static or *Transient", loc
                    if any(k.keyword in ("*PFEMREMESHING", "*PFEMWRITE") for k in st.items):
                        yield f"step {st.name}: CONTRACTION VOLUMETRIC is not available with a PFEM remeshing", loc
                elif allowed != shells and (st.nlgeom or not static):
                    yield f"step {st.name}: axial control requires small-displacement *Static or *Transient", loc
                name = str(r[0])
                ids = _elset_members(ctx.deck, name)
                if ids is None:
                    try:
                        mesh.elset(name)  # set queries are resolved by the solver
                    except KeyError:
                        yield f"step {st.name}: unknown structural element set {name!r}", loc
                    continue
                if not ids or any(
                    _canon(ctx, b.type) not in allowed and not ids.isdisjoint(b.labels) for b in mesh.blocks
                ):
                    target = "beams or trusses"
                    if tendon:
                        target = "trusses"
                    elif allowed == shells:
                        target = "shells"
                    elif allowed == solids:
                        target = "single-phase continuum elements (u, u-solid)"
                    yield f"step {st.name}: {name!r} must contain only {target} and must be nonempty", loc
                if tendon:
                    if not jack.isdisjoint(ids):
                        yield f"step {st.name}: duplicate *Tendon prestress on {name!r}", loc
                    jack.update(ids)
                elif allowed == members:
                    axial.update(ids)
        if not jack.isdisjoint(axial):
            yield f"step {st.name}: *Tendon prestress overlaps CONTRACTION AXIAL", _sloc(st)


def _dload_rows(deck: Deck) -> Iterator[tuple[Step, Keyword, list[Token]]]:
    for _, st, _, kw in _step_items(deck):
        if kw.keyword in ("*DLOAD", "*DSLOAD"):
            for r in kw.data:
                yield st, kw, r


@rule(
    "NG-LOAD-109",
    "error",
    "*Dload Di directions are x, y, z or 1, 2, 3",
    source="src/input/read_dload_.f90:548-557 (read_dload)",
)
def dload_direction(ctx: Context) -> Iterator[Finding]:
    for st, kw, r in _dload_rows(ctx.deck):
        is_di = kw.keyword == "*DLOAD" and len(r) >= 3 and re.fullmatch(r"D[1-6]", _key(str(r[1])))
        if is_di and _key(str(r[2])) not in ("X", "Y", "Z", "1", "2", "3"):
            yield (
                f"step {st.name}: *Dload {r[1]} direction {r[2]!r} is not x, y, z, 1, 2 or 3 (numgeo "
                "leaves the direction undefined)",
                _sloc(st, kw),
            )


def _compliant(kw: Keyword, label: str) -> bool:
    if kw.keyword == "*DLOAD":
        return re.fullmatch(r"COMPLIANT0?[1-6]", label) is not None
    return label in ("COMPLIANT", "COMPLIANT0")


@rule(
    "NG-LOAD-110",
    "error",
    "compliant-base directions are 1..ndim or x, y, z",
    source="src/input/read_dload_.f90:1049-1055,1253-1268 (read_dload, read_compliant_load)",
)
def compliant_direction(ctx: Context) -> Iterator[Finding]:
    nd = _ndim(ctx)
    allowed = [*"123"[:nd], *"XYZ"[:nd]]
    for st, kw, r in _dload_rows(ctx.deck):
        if len(r) >= 3 and _compliant(kw, _key(str(r[1]))) and _key(str(r[2])) not in allowed:
            yield (
                f"step {st.name}: {display(ctx.catalogue, kw.keyword)} {r[1]} direction {r[2]!r} must be one of "
                f"{', '.join(a.lower() for a in allowed)}",
                _sloc(st, kw),
            )


# 23.12.2026, J. Machacek - Initial version
@rule(
    "NG-LOAD-121",
    "error",
    "plane and axisymmetric models have no load direction z (3)",
    source="src/input/read_cload_ .f90:196-203; src/input/read_dload_.f90:1049-1055",
)
def load_direction_plane(ctx: Context) -> Iterator[Finding]:
    if _ndim(ctx) == 3 or not ctx.deck.mesh.blocks:
        return
    for _, st, _, kw in _step_items(ctx.deck):
        for r in kw.data:
            label = _key(str(r[1])) if len(r) > 1 else ""
            third = _key(str(r[2])) in ("Z", "3") if len(r) > 2 else False
            if (
                (kw.keyword == "*CLOAD" and label in ("Z", "3"))
                or (kw.keyword == "*DSLOAD" and label == "Z")
                or (kw.keyword == "*DLOAD" and third and re.fullmatch(r"D[1-6]", label))
            ):
                yield (
                    f"step {st.name}: {display(ctx.catalogue, kw.keyword)} {r[0]}: the direction 3 (z) does not "
                    "exist in a plane or axisymmetric model",
                    _sloc(st, kw),
                )


# 23.12.2026, J. Machacek - Initial version
@rule(
    "NG-LOAD-122",
    "error",
    "ground springs do not take the option user",
    source="src/input/read_dload_.f90:1068-1074 (read_dload)",
)
def spring_user(ctx: Context) -> Iterator[Finding]:
    for st, kw, r in _dload_rows(ctx.deck):
        if len(r) > 1 and _key(str(r[1])).startswith("SPRING-GROUND") and any(k == "USER" for k, _ in kw.options):
            yield (
                f"step {st.name}: {display(ctx.catalogue, kw.keyword)}, user is not available for the ground "
                f"springs on {r[0]}",
                _sloc(st, kw),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-LOAD-111 to db7d9c7
# 23.12.2026, J. Machacek - numgeo stops without an amplitude and with the option user (numgeo-src 38dbaf8)
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-LOAD-111",
    "error",
    "compliant-base loads need amplitude=",
    source="src/input/read_dload_.f90:1057-1066 (read_dload)",
)
def compliant_amplitude(ctx: Context) -> Iterator[Finding]:
    for st, kw, r in _dload_rows(ctx.deck):
        if len(r) >= 2 and _compliant(kw, _key(str(r[1]))) and _key(kw.option("AMPLITUDE")) in ("", "DEFAULT"):
            yield (
                f"step {st.name}: {display(ctx.catalogue, kw.keyword)} {r[1]} needs amplitude=<velocity of the "
                "incoming wave> (an amplitude with the value 0 for a boundary that only absorbs waves)",
                _sloc(st, kw),
            )


@rule(
    "NG-LOAD-113",
    "error",
    "swp loads exist only in 2D",
    source="src/load/load.f90:435-471 (get_distributed_load)",
)
def swp_3d(ctx: Context) -> Iterator[Finding]:
    if _ndim(ctx) != 3:
        return
    for st, kw, r in _dload_rows(ctx.deck):
        if len(r) >= 2 and re.fullmatch(r"SWP([1-4]W?)?", _key(str(r[1]))):
            yield (
                f"step {st.name}: {display(ctx.catalogue, kw.keyword)} {r[1]} is a 2D load; in 3D numgeo "
                "applies no load and reports no error",
                _sloc(st, kw),
            )


@rule(
    "NG-LOAD-114",
    "error",
    "*Penalty= takes exactly one value",
    source="src/input/read_equation_.f90:82-90 (read_equation)",
)
def penalty_value(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword not in ("*EQUATION", "*RIGIDBODY"):
            continue
        for c in kw.children:
            if c.keyword == "*PENALTY" and (_value_count(c) != 1 or not _values_numeric(c)):
                yield f"step {st.name}: *Penalty needs exactly one value (*Penalty=<factor>)", _sloc(st, c)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Validate the film coefficient and ambient temperature
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-LOAD-119",
    "error",
    "a film condition needs a non-negative coefficient and a positive absolute ambient temperature",
    source="src/input/read_dload_.f90:380-396; src/load/load_library.f90:427-433",
)
def film_condition(ctx: Context) -> Iterator[Finding]:
    """Check the two film data values before numgeo scales the coefficient by its amplitude."""
    for st, kw, row in _dload_rows(ctx.deck):
        if kw.keyword != "*DLOAD" or len(row) < 2 or not re.fullmatch(r"FILM[1-6]", _key(str(row[1]))):
            continue
        h, ambient = (_num(row[2]), _num(row[3])) if len(row) == 4 else (None, None)
        if h is None or not math.isfinite(h) or h < 0 or ambient is None or not math.isfinite(ambient) or ambient <= 0:
            yield (
                f"step {st.name}: *Dload {row[1]} requires a finite film coefficient >= 0 and ambient temperature > 0",
                _sloc(st, kw),
            )


@rule(
    "NG-LOAD-115",
    "error",
    "the pressures HPi and HP take coordinate, p1, c1, p2, c2",
    source="src/input/read_dload_.f90:1550-1616 (read_hydrostatic_pressure)",
)
def linear_pressure(ctx: Context) -> Iterator[Finding]:
    nd = _ndim(ctx)
    for st, kw, r in _dload_rows(ctx.deck):
        if len(r) < 2:
            continue
        label = _key(str(r[1]))
        if not (re.fullmatch(r"HP[1-6]", label) if kw.keyword == "*DLOAD" else label == "HP"):
            continue
        where = f"step {st.name}: {display(ctx.catalogue, kw.keyword)} {r[1]}"
        loc = _sloc(st, kw)
        if any(_key(k).startswith(("USER", "SIDE")) for k, _ in kw.options):
            yield f"{where} is not available as user load or with the option side", loc
        if len(r) != 7:
            yield f"{where} needs 7 fields (set, {r[1]}, coordinate, p1, c1, p2, c2), {len(r)} given ({_row(r)})", loc
            continue
        axis = {"X": 1, "Y": 2, "Z": 3, "1": 1, "2": 2, "3": 3}.get(_key(str(r[2])))
        if axis is None:
            yield (
                f"{where}: the third field is the coordinate along which the pressure varies (x, y or z), "
                f"read {str(r[2])!r}",
                loc,
            )
        elif axis > nd:
            yield f"{where} varies along the coordinate {r[2]}, which a 2D model does not have", loc
        values = [_num(t) for t in r[3:7]]
        if any(v is None for v in values):
            yield f"{where}: p1, c1, p2 and c2 must be numbers ({_row(r[3:7])})", loc
        elif values[1] == values[3]:
            yield f"{where} needs two different coordinates c1 and c2 ({_row(r[3:7])})", loc


def _load_type(kw: Keyword) -> str | None:
    """Value of the option ``type=`` of *Dload/*Dsload (upper case), ``None`` without it."""
    for k, v in kw.options:
        if _key(k) == "TYPE":
            return _key(v) if v is not None else ""
    return None


@rule(
    "NG-LOAD-116",
    "error",
    "*Dsload, type=: only *Dsload, only the labels P, T, X, Y, Z, no shell faces",
    source=(
        "src/input/read_dload_.f90:184-232,1203-1209 (read_dload); "
        "src/fem/fem_global_assemble_loads_.f90:145-152 (fem_global_assemble_loads)"
    ),
)
def dsload_type(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword not in ("*DLOAD", "*DSLOAD"):
            continue
        if _load_type(kw) is None:  # its value is checked by NG-KW-013
            continue
        loc = _sloc(st, kw)
        if kw.keyword == "*DLOAD":
            yield f"step {st.name}: the option type= is only available for *Dsload, not for *Dload", loc
            continue
        for r in kw.data:
            if len(r) < 2:
                continue
            label = _key(str(r[1]))
            if label not in ("P", "T", "X", "Y", "Z"):
                yield (
                    f"step {st.name}: *Dsload {r[0]}, {r[1]}: the option type= is only available for the load "
                    "types P, T, X, Y and Z",
                    loc,
                )
            shells = sorted(t.lower() for t in _surface_types(ctx, str(r[0])) if "-SHELL" in _canon(ctx, t))
            if shells:
                yield (
                    f"step {st.name}: *Dsload on surface {r[0]}: the option type= is not available for the faces "
                    f"of shell elements ({', '.join(shells)})",
                    loc,
                )


@rule(
    "NG-LOAD-117",
    "warning",
    "tabular ground springs: numgeo opens the file in lower case",
    source="src/input/read_dload_.f90:978 (read_dload, numgeo-src 114fc63)",
)
def spring_table_file(ctx: Context) -> Iterator[Finding]:
    for st, kw, r in _dload_rows(ctx.deck):
        if kw.keyword != "*DSLOAD" or len(r) < 3 or not re.fullmatch(r"SPRING-GROUND-[XYZ]-TABULAR", _key(str(r[1]))):
            continue
        name = str(r[2]).strip()
        if name != name.lower():
            yield (
                f"step {st.name}: *Dsload {r[0]}, {r[1]}: numgeo opens the table file {name!r} as {name.lower()!r}; "
                "name the file in lower case (the file systems of Linux are case sensitive)",
                _sloc(st, kw),
            )


_UPP_3D = frozenset({"U10PP4", "U20PP8"})


@rule(
    "NG-LOAD-118",
    "error",
    "compliant base boundaries and ground springs are not available for u10pp4 and u20pp8",
    source="src/load/load_spring_.f90:751-763; src/load/load_compliant_base_boundary_.f90:335-341 (no rule for the "
    "element type); docs/reference/element/elements-upp.md (3)",
)
def upp_3d_springs(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    types = _element_types(deck)
    for st, kw, r in _dload_rows(deck):
        if len(r) < 2:
            continue
        label = _key(str(r[1]))
        if not label.startswith(("COMPLIANT", "SPRING-GROUND")):
            continue
        if kw.keyword == "*DSLOAD":
            found = {_canon(ctx, t) for t in _surface_types(ctx, str(r[0]))}
        else:
            found = {_canon(ctx, types[e]) for e in _elset_members(deck, str(r[0])) or () if e in types}
        bad = sorted(t.lower() for t in found & _UPP_3D)
        if bad:
            yield (
                f"step {st.name}: {display(ctx.catalogue, kw.keyword)} {r[0]}, {r[1]}: compliant base boundaries "
                f"and ground springs are not available for {', '.join(bad)} elements",
                _sloc(st, kw),
            )


# ----------------------------------------------------------------------------- wells
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek
# date: 25.12.2026
#
# *Well (numgeo-src working tree of 25.12.2026). Not checked: the size of the elements at the screen (the equivalent
# radius of the mesh has to be larger than the radius of the well) and the permeability of the soil.
#
# History
# 25.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
_WELL_AMPLITUDE = ("INSTANT", "RAMP", "AMPLITUDE")
_NO_FILE_NAME = re.compile(r'[/\\:*?"<>|]')


def _well_name(kw: Keyword) -> str:
    return f"*Well {_key(kw.option('NAME'))}".rstrip()


@rule(
    "NG-LOAD-123",
    "error",
    "options and data line of *Well",
    source="src/input/read_well_.f90:71-154 (read_well); src/fem/fem_global_wells_.f90:2189-2200 "
    "(save_converged_wells)",
)
def well_input(ctx: Context) -> Iterator[Finding]:
    for st in ctx.deck.steps:
        names: set[str] = set()
        for kw in st.items:
            if kw.keyword != "*WELL":
                continue
            where, loc = f"step {st.name}: {_well_name(kw)}", _sloc(st, kw)
            name = _key(kw.option("NAME"))
            if _NO_FILE_NAME.search(name):
                yield f'{where}: the name is part of a file name and must not contain / \\ : * ? " < > |', loc
            if len(name) > 244:  # <job>-well-<name>.res, at most 255 characters
                yield f"{where[:60]}...: the name is part of a file name and is too long ({len(name)} characters)", loc
            if name and name in names:
                yield f"{where}: the name is used twice in this step", loc
            names.add(name)
            for k, v in kw.options:
                if k not in ("INSTANT", "RAMP") and v is not None and not str(v).strip():
                    v = None
                if v is None and k in ("NAME", "TYPE", "RADIUS", "SPACING", "CASING-AREA", "ELEVATION", "AMPLITUDE"):
                    yield f"{where}: the option {k.lower()} needs a value", loc
                elif k in ("RADIUS", "SPACING", "CASING-AREA") and (x := _num(v)) is not None and x <= 0.0:
                    yield f"{where}: {k.lower()} = {v} has to be positive", loc
            if sum(k in _WELL_AMPLITUDE for k, _ in kw.options) > 1:
                yield f"{where}: only one of the options instant, ramp and amplitude can be given", loc
            if len(kw.data) != 1 or len(kw.data[0]) != 4:
                continue  # NG-KW-020
            if "/" in str(kw.data[0][0]):
                yield f"{where}: numgeo reads the name of the node set {kw.data[0][0]} up to the character / only", loc
            discharge, gamma_w = _num(kw.data[0][1]), _num(kw.data[0][3])
            if discharge is not None and discharge < 0.0:
                yield (
                    f"{where}: the discharge {kw.data[0][1]} has to be positive or zero (type=infiltration supplies "
                    "water to the soil)",
                    loc,
                )
            if gamma_w is not None and gamma_w <= 0.0:
                yield f"{where}: the unit weight of water {kw.data[0][3]} has to be positive", loc


@rule(
    "NG-LOAD-124",
    "error",
    "*Well is not available in *Explicit dynamic steps and with *PFEM remeshing",
    source="src/fem/fem_global_wells_.f90:77-87 (initialize_wells)",
)
def well_step(ctx: Context) -> Iterator[Finding]:
    for _, st, _, kw in _step_items(ctx.deck):
        if kw.keyword != "*WELL":
            continue
        if st.procedure.keyword in _EXPLICIT:
            yield f"step {st.name}: {_well_name(kw)}: wells are not available in explicit dynamic steps", _sloc(st, kw)
        if any(k.keyword == "*PFEMREMESHING" for k in st.items):
            yield f"step {st.name}: {_well_name(kw)}: wells are not available with *PFEM remeshing", _sloc(st, kw)


class _Well(NamedTuple):
    """A well with the nodes and elements numgeo takes in the step (initialize_wells)."""

    step: Step
    position: int  # of the step
    kw: Keyword
    nodes: list[int]  # nodes with a pore water pressure in active elements
    elements: dict[int, tuple[int, ...]]  # active elements at these nodes: nodes which interpolate the pressure
    axisymmetric: bool
    unavailable: str  # type of an element for which wells are not available
    prescribed: list[int]  # nodes with a pore water pressure given by *Boundary
    types: dict[int, _cat.ElementTypeSpec]  # types of these elements
    materials: dict[int, str]  # materials of these elements, not known from the deck: missing

    @property
    def where(self) -> str:
        return f"step {self.step.name}: {_well_name(self.kw)}"

    @property
    def loc(self) -> str:
        return _sloc(self.step, self.kw)

    @property
    def all_nodes(self) -> set[int]:
        """Nodes of the well and of the elements around it."""
        return {*self.nodes, *(n for nodes in self.elements.values() for n in nodes)}

    @property
    def corrected(self) -> bool:
        """numgeo takes the difference between the mesh and the radius of the well into account by the equivalent radius
        of the mesh: not in axisymmetric models and for a row of wells in a section."""
        plane = next((s.ndim == 2 for s in self.types.values()), True)
        return self.number("RADIUS") is not None and not self.axisymmetric and plane == (len(self.nodes) == 1)

    def number(self, option: str) -> float | None:
        return _num(self.kw.option(option))


def _pressure_nodes(element_type: str) -> int:
    """Nodes which interpolate the pore water pressure: the number behind the first P of the element type, 0 if there is
    none (src/fem/fem_global_wells_.f90, number_of_pressure_nodes).

    >>> [_pressure_nodes(t) for t in ("U8P4-SAT", "P20-3D", "U10PP4")]
    [4, 20, 0]
    """
    m = re.match(r"[^P]*P(\d+)", element_type)
    return int(m[1]) if m else 0


def _wells(ctx: Context) -> list[list[_Well]]:
    """The wells of every step with *Well; ends before a step whose removed elements are not known from the deck."""
    if "wells" not in ctx.memo:
        ctx.memo["wells"] = list(_find_wells(ctx))
    found: list[list[_Well]] = ctx.memo["wells"]
    return found


def _find_wells(ctx: Context) -> Iterator[list[_Well]]:
    deck = ctx.deck
    if not any(kw.keyword == "*WELL" for _, _, _, kw in _step_items(deck)):
        return
    elements: dict[int, tuple[tuple[int, ...], str, bool, bool]] = {}
    types: dict[int, _cat.ElementTypeSpec] = {}
    at_node: dict[int, list[int]] = {}
    for b in deck.mesh.blocks:
        e = _etype(ctx, b.type)
        if e is None or "PW" not in e.dofs:
            continue
        name = _key(e.name)
        npw = _pressure_nodes(name)
        available = npw > 0 and not {"W1", "PA", "CC"} & set(e.dofs)
        for label, nodes in zip(b.labels.tolist(), b.connectivity.tolist(), strict=True):
            elements[label] = (tuple(nodes[: npw or None]), name, e.axisymmetric, available)
            types[label] = e
            for n in elements[label][0]:
                at_node.setdefault(n, []).append(label)
    assigned = [(_elset_members(deck, s.elset), _key(s.material)) for s in deck.sections]
    material = {e: name for members, name in assigned for e in members or ()}
    if any(members is None for members, _ in assigned):  # a set which numgeo evaluates
        material = {}
    for i, (st, _, removed) in enumerate(_removed_elements(deck)):
        for _, elset, new in _material_changes(st):
            members = _elset_members(deck, elset)
            material = {} if members is None else {**material, **dict.fromkeys(members, new)}
        given = [kw for kw in st.items if kw.keyword in ("*BOUNDARY", "*UBOUNDARY")]
        if i == 0:  # a *Boundary of the model acts in the first step
            given += _model_kws(deck, "*BOUNDARY")
        prescribed: set[int] = set()
        for r in (r for kw in given for r in kw.data):
            if len(r) > 1 and _key(str(r[1])) == "PW":
                prescribed |= _nset_members(deck, str(r[0])) or set()
        wells = []
        for kw in st.items:
            if kw.keyword != "*WELL" or len(kw.data) != 1 or not kw.data[0]:
                continue
            members = _nset_members(deck, str(kw.data[0][0]))
            if members is None:
                continue
            nodes = [n for n in sorted(members) if any(e not in removed for e in at_node.get(n, ()))]
            around = {e: elements[e] for n in nodes for e in at_node[n] if e not in removed}
            wells.append(
                _Well(
                    step=st,
                    position=i,
                    kw=kw,
                    nodes=nodes,
                    elements={e: x[0] for e, x in around.items()},
                    axisymmetric=any(x[2] for x in around.values()),
                    unavailable=next((x[1] for x in around.values() if not x[3]), ""),
                    prescribed=[n for n in nodes if n in prescribed],
                    types={e: types[e] for e in around},
                    materials={e: material[e] for e in around if material.get(e)},
                )
            )
        if wells:
            yield wells


@rule(
    "NG-LOAD-125",
    "error",
    "the nodes of a *Well need a pore water pressure which is not prescribed and belongs to one well only",
    source="src/fem/fem_global_wells_.f90:97-163,889-911 (initialize_wells, number_of_pressure_nodes)",
)
def well_nodes(ctx: Context) -> Iterator[Finding]:
    for wells in _wells(ctx):
        owner: dict[int, str] = {}
        for w in wells:
            if not w.nodes:
                yield (
                    f"{w.where}: the node set {w.kw.data[0][0]} contains no node with a pore water pressure in this "
                    "step",
                    w.loc,
                )
            if w.unavailable:
                yield (
                    f"{w.where}: wells are not available for elements of the type {w.unavailable.lower()} (u-p-U "
                    "elements, elements with pore air pressure or concentration)",
                    w.loc,
                )
            if w.prescribed:
                yield (
                    f"{w.where}: the pore water pressure of the nodes {w.prescribed[:5]} is prescribed by *Boundary; a "
                    "node cannot belong to a well and to a prescribed pore water pressure",
                    w.loc,
                )
            common = [n for n in w.nodes if n in owner]
            if common:
                yield f"{w.where}: node {common[0]} belongs to {owner[common[0]]}, too", w.loc
            for n in w.nodes:
                owner.setdefault(n, _well_name(w.kw))


@rule(
    "NG-LOAD-126",
    "error",
    "the options of *Well must fit to the model",
    source="src/fem/fem_global_wells_.f90:182-229 (initialize_wells)",
)
def well_options(ctx: Context) -> Iterator[Finding]:
    nd = _ndim(ctx)
    for w in (w for wells in _wells(ctx) for w in wells if w.nodes):
        xyz = _coords(ctx.deck, w.nodes)
        radius, spacing, elevation = w.number("RADIUS"), w.number("SPACING"), w.number("ELEVATION")
        if w.axisymmetric:
            if radius is not None:
                yield (
                    f"{w.where}: radius is not available in axisymmetric models, the radius of the well is the radial "
                    "coordinate of the nodes",
                    w.loc,
                )
            axis = [n for n in w.nodes if xyz[n][0] <= 0.0]
            if axis:
                yield (
                    f"{w.where}: the nodes {axis[:5]} lie on the axis of symmetry; the nodes of the screen have to be "
                    "placed at the radius of the well",
                    w.loc,
                )
        if radius is not None and nd == 3 and len(w.nodes) == 1:
            yield f"{w.where}: radius needs a screen with at least two nodes in three-dimensional models", w.loc
        if spacing is not None:
            if nd != 2 or w.axisymmetric:
                yield f"{w.where}: spacing (row of wells normal to the section) is for plane strain models only", w.loc
            elif len(w.nodes) == 1:
                yield f"{w.where}: spacing needs a screen with at least two nodes", w.loc
            if radius is None:
                yield f"{w.where}: spacing needs the option radius", w.loc
            elif 0.0 < spacing <= 2.0 * math.pi * radius:
                yield f"{w.where}: spacing has to be larger than the circumference 2*pi*radius of the wells", w.loc
        elif radius is not None and nd == 2 and not w.axisymmetric and len(w.nodes) > 1:
            yield f"{w.where}: radius of a well in the plane of a plane strain section needs the option spacing", w.loc
        if elevation is not None and (nd != 2 or w.axisymmetric or len(w.nodes) > 1):
            yield (
                f"{w.where}: elevation is for a well at a single node of a two-dimensional model in plan view only, in "
                "all other models the elevation is the coordinate of the nodes",
                w.loc,
            )
        limit = _num(w.kw.data[0][2]) if len(w.kw.data[0]) == 4 else None
        if limit is None or _key(w.kw.option("TYPE")) != "INFILTRATION" or w.step.nlgeom:
            continue  # nlgeom: the elevation includes the displacement at the beginning of the step
        lowest = elevation if elevation is not None else min(xyz[n][nd - 1] for n in w.nodes)
        if limit < lowest:
            yield (
                f"{w.where}: the highest water level {limit:g} lies below the lower end of the screen ({lowest:g})",
                w.loc,
            )


def _coords(deck: Deck, labels: Iterable[int]) -> dict[int, _Array]:
    """Coordinates of the nodes."""
    mesh = deck.mesh
    at = np.flatnonzero(np.isin(mesh.node_labels, np.fromiter(labels, dtype=np.int64)))
    return dict(zip(mesh.node_labels[at].tolist(), mesh.coords[at], strict=True))


def _screen_faults(w: _Well, xyz: dict[int, _Array]) -> Iterator[str]:
    """Why the nodes of a well with a radius are no straight screen along edges of the elements."""
    nd = len(xyz[w.nodes[0]])
    first = max(w.nodes, key=lambda n: float(np.linalg.norm(xyz[n] - xyz[w.nodes[0]])))
    last = max(w.nodes, key=lambda n: float(np.linalg.norm(xyz[n] - xyz[first])))
    length = float(np.linalg.norm(xyz[last] - xyz[first]))
    if length == 0.0:
        return
    axis = (xyz[last] - xyz[first]) / length
    # coordinate along the axis and distance from it
    place = {}
    for n in {*w.nodes, *(n for nodes in w.elements.values() for n in nodes)}:
        s = float((xyz[n] - xyz[first]) @ axis)
        place[n] = (s, float(np.linalg.norm(xyz[n] - xyz[first] - s * axis)))
    outside = [n for n in w.nodes if place[n][1] > 1.0e-3 * length]
    if outside:
        yield f"the nodes {outside[:5]} do not lie on a straight line through the screen"
        return
    screen = set(w.nodes)
    between: set[int] = set()
    for nodes in w.elements.values() if nd == 3 else ():
        near = 1.0e-6 * max(place[n][1] for n in nodes)
        on_axis = [n for n in nodes if n not in screen and place[n][1] <= near]
        if all(0.0 <= place[n][0] <= length for n in on_axis):  # otherwise beyond the end of the screen
            centre = sum(place[n][0] for n in nodes) / len(nodes)
            if len(screen & set(nodes)) > 1 or 0.0 <= centre <= length:
                between.update(on_axis)
    if between:
        yield (
            f"the nodes {sorted(between)[:5]} lie on the axis of the screen, but do not belong to the node set "
            f"{w.kw.data[0][0]}"
        )
        return
    for a, b in pairwise(sorted(w.nodes, key=lambda n: place[n][0])):
        common = [e for e, nodes in w.elements.items() if a in nodes and b in nodes]
        if not common:
            yield f"the nodes {a} and {b} of the screen are not connected by an edge of an element"
            return
        for e in common if nd == 3 else ():
            nodes = w.elements[e]
            if len(nodes) in (4, 8) and nodes.index(b) not in edge_neighbours(len(nodes), 3)[nodes.index(a)]:
                yield f"the nodes {a} and {b} of the screen lie on a diagonal of element {e}, not on an edge"
                return


@rule(
    "NG-LOAD-127",
    "error",
    "a *Well with radius needs a straight screen along edges of the elements",
    source="src/fem/fem_global_wells_.f90:514-556,638-644,688-733,750-794 (update_well_conductance)",
)
def well_screen(ctx: Context) -> Iterator[Finding]:
    for w in (w for wells in _wells(ctx) for w in wells):
        if w.number("RADIUS") is None or len(w.nodes) < 2 or w.axisymmetric or w.unavailable:
            continue
        for fault in _screen_faults(w, _coords(ctx.deck, w.all_nodes)):
            yield f"{w.where}: {fault}", w.loc


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek, jan-machacek@outlook.com
# date: 25.12.2026
#
# History
# 25.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def _void_ratios(deck: Deck) -> dict[int, float] | None:
    """Initial void ratio of the elements which have one, ``None`` if it is not known from the deck
    (src/initial/initial_void_ratio_.f90: the first set which contains the element)."""
    out: dict[int, float] = {}
    for _, kw, t, sub in _ics(deck):
        if t != "VOIDRATIO":
            continue
        if sub not in ("", "DEFAULT"):
            return None
        for r in kw.data:
            members = _elset_members(deck, str(r[0])) if len(r) == 2 else None
            void = _num(r[1]) if len(r) == 2 else None
            if members is None or void is None:
                return None
            for e in members:
                out.setdefault(e, void)
    return out


def _mobility(m: Material, void: float | None) -> list[float] | None:
    """Permeability in the directions of the axes divided by the viscosity of the water, ``None`` if it is not known
    from the deck (src/materials/permeability_.f90; void: void ratio, if it is known)."""
    p, viscosity = m.property("*Permeability"), m.property("*Dynamic viscosity")
    if p is None:
        return None
    model = _key(p.value) or "ANISOTROPIC"
    rows = [[x for t in r if (x := _num(t)) is not None] for r in p.data]
    values = [x for r in rows for x in r]
    if len(values) != len(_flat(p.data)):
        return None
    eta: float | None = 1.0e-6
    if viscosity is not None:
        eta = 1.3e-6 if not viscosity.data else _num(viscosity.data[0][0]) if viscosity.data[0] else None
    if model in ("ISOTROPIC", "ANISOTROPIC", "KOZENY-CARMAN"):
        if eta is None or eta <= 0.0 or len(values) != _PERM_COUNT[model]:
            return None
        if model != "KOZENY-CARMAN":
            return [x / eta for x in values] * (3 // len(values))
        if void is None or values[0] == 0.0:
            return None
        return [values[1] ** 2 / values[0] * max(void, 0.0) ** 3 / (1.0 + max(void, 0.0)) / eta] * 3
    # hydraulic conductivity k(e) of the input: mobility k/gamma_w
    gamma_w = _num(p.option("SPECIFICWEIGHT"))
    if gamma_w is None or gamma_w <= 0.0 or void is None or min(values, default=0.0) < 0.0:
        return None
    if model in ("CARRIER", "SOMOGYI") and len(values) == 2:
        e = max(void, 0.0)
        return [values[0] * e ** values[1] / (1.0 + e if model == "CARRIER" else 1.0) / gamma_w] * 3
    if model == "TABULAR" and len(rows) > 1 and {len(r) for r in rows} in ({2}, {4}):
        table = np.array(rows)
        if (np.diff(table[:, 0]) <= 0.0).any() or (table[:, 1:] <= 0.0).any():
            return None
        k = [math.exp(float(np.interp(void, table[:, 0], np.log(c)))) / gamma_w for c in table[:, 1:].T]
        return k * (3 // len(k))
    return None


def _mobilities(ctx: Context, w: _Well, void: dict[int, float] | None) -> dict[int, list[float]] | None:
    """Mobility of the elements at the nodes of a well, ``None`` if it is not known for all of them. The void ratio is
    known in the first step and for elements without displacements."""
    out: dict[int, list[float]] = {}
    known: dict[tuple[str, float | None], list[float] | None] = {}
    for e, spec in w.types.items():
        fixed = void is not None and (w.position == 0 or "U1" not in spec.dofs)
        key = (w.materials.get(e, ""), void.get(e, 0.0) if void is not None and fixed else None)
        if key not in known:
            m = next((m for m in ctx.deck.materials if _key(m.name) == key[0]), None)
            known[key] = None if m is None else _mobility(m, key[1])
        found = known[key]
        if found is None:
            return None
        out[e] = found
    return out


_CORNERS = {"triangular": 3, "rectangular": 4, "tetrahedral": 4, "hexahedral": 8}


def _well_mesh(w: _Well, mobility: dict[int, list[float]], xyz: dict[int, _Array]) -> WellMesh | None:
    """Conductances and equivalent radius of the mesh around a well, ``None`` if an element does not interpolate the
    pore water pressure linearly between its corner nodes."""
    nd = len(xyz[w.nodes[0]])
    by_type: dict[str, list[int]] = {}
    for e, spec in w.types.items():
        if spec.ndim != nd or _CORNERS.get(spec.shape) != len(w.elements[e]):
            return None
        by_type.setdefault(spec.name, []).append(e)
    groups = []
    for labels in by_type.values():
        spec = w.types[labels[0]]
        groups.append(
            WellElements(
                labels=np.array(labels),
                nodes=np.array([w.elements[e] for e in labels]),
                ngp=int(spec.raw.get("ngp_add") or spec.raw["ngp"]),
                axisymmetric=spec.axisymmetric,
                mobility=np.array([mobility[e][:nd] for e in labels]),
            )
        )
    radius = w.number("RADIUS")
    try:
        return well_mesh(w.nodes, groups, xyz, radius, w.axisymmetric or (nd == 2 and len(w.nodes) > 1))
    except ValueError:  # an element without volume
        return None


@rule(
    "NG-LOAD-128",
    "error",
    "the nodes of a *Well need permeable elements with nodes outside of the well",
    source="src/fem/fem_global_wells_.f90:507-512,624-626 (update_well_conductance)",
)
def well_neighbours(ctx: Context) -> Iterator[Finding]:
    void = _void_ratios(ctx.deck)
    for w in (w for wells in _wells(ctx) for w in wells):
        if not w.nodes or w.unavailable:
            continue
        screen = set(w.nodes)
        enclosed = screen - {n for nodes in w.elements.values() if set(nodes) - screen for n in nodes}
        if enclosed:
            yield (
                f"{w.where}: the nodes {sorted(enclosed)[:5]} have no neighbouring node outside of the well (the node "
                "set of a well contains the nodes of the screen only)",
                w.loc,
            )
            continue
        mobility = _mobilities(ctx, w, void)
        if mobility is None:
            continue
        tight = [e for e, k in mobility.items() if max(map(abs, k)) <= 0.0]
        if tight:
            yield (
                f"{w.where}: the permeability of the elements {sorted(tight)[:5]} at the screen is zero (permeability "
                "laws which depend on the void ratio need its initial value)",
                w.loc,
            )
            continue
        xyz = _coords(ctx.deck, w.all_nodes)
        if w.corrected and next(_screen_faults(w, xyz), None):
            continue  # NG-LOAD-127
        mesh = _well_mesh(w, mobility, xyz)
        if mesh is not None and (mesh.conductance <= 0.0).any():
            wrong = [n for n, c in zip(mesh.nodes, mesh.conductance.tolist(), strict=True) if c <= 0.0]
            yield (
                f"{w.where}: no flow from the neighbouring nodes to the nodes {wrong[:5]} of the well: the elements "
                "around them are distorted",
                w.loc,
            )


@rule(
    "NG-LOAD-129",
    "error",
    "a *Well with radius needs a mesh which is not too fine, a linear interpolation of the pore water pressure and a "
    "permeability which is isotropic normal to the well",
    source="src/fem/fem_global_wells_.f90:575-577,650-659,828-873 (update_well_conductance)",
)
def well_radius(ctx: Context) -> Iterator[Finding]:
    void = _void_ratios(ctx.deck)
    for w in (w for wells in _wells(ctx) for w in wells):
        radius = w.number("RADIUS")
        if radius is None or radius <= 0.0 or not w.nodes or w.axisymmetric or w.unavailable:
            continue
        quadratic = [s for e, s in w.types.items() if s.interpolation == "quadratic" and len(w.elements[e]) == s.nnodes]
        if quadratic:
            yield (
                f"{w.where}: radius needs elements with a linear interpolation of the pore water pressure, "
                f"{quadratic[0].name.lower()} interpolates it quadratically",
                w.loc,
            )
            continue
        xyz = _coords(ctx.deck, w.all_nodes)
        mobility = _mobilities(ctx, w, void) if w.corrected else None
        if mobility is None or next(_screen_faults(w, xyz), None):
            continue
        mesh = _well_mesh(w, mobility, xyz)
        if mesh is None:
            continue
        if mesh.anisotropic:
            yield (
                f"{w.where}: radius needs a permeability which is isotropic in the plane normal to the well (elements "
                f"{sorted(mesh.anisotropic)[:5]})",
                w.loc,
            )
        elif mesh.r_e is not None and mesh.r_e.min() <= radius:
            k = int(np.argmin(mesh.r_e))
            yield (
                f"{w.where}: the mesh is too fine for a well represented by nodes: its equivalent radius "
                f"{mesh.r_e[k]:.4g} at node {mesh.nodes[k]} has to be larger than the radius {radius:g} of the well. "
                "Use larger elements around the well, or model the wall of the well with elements and omit radius",
                w.loc,
            )


# ============================================================================= initial conditions
_IC_TYPES = (
    "VOIDRATIO",
    "STRESS",
    "STATEVARIABLES",
    "POREWATERPRESSURE",
    "POREAIRPRESSURE",
    "TEMPERATURE",
    "CONCENTRATION",
    "CONTACT",
    "MEANPRESSURE",
    "VELOCITY",
    "ACCELERATION",
)
# Sub-options per type (catalogue initial_condition_types); '' = omitted.
_IC_AXES = ("X-DATA", "Y-DATA", "Z-DATA", "XY-DATA", "XZ-DATA", "YZ-DATA", "XYZ-DATA")
_IC_SUB = {
    "VOIDRATIO": ("", "DEFAULT", "USER", "CONSTITUTIVEMODEL"),
    "STRESS": ("", "DEFAULT", "NONE", "HOMOGENEOUS", "FULL", "GEOSTATIC", "USER", "FILE"),
    "STATEVARIABLES": (
        "",
        "DEFAULT",
        *_IC_AXES,
        "FLUCTUATION",
        "USER",
    ),
    "POREWATERPRESSURE": ("", "DEFAULT", "USER"),
    "POREAIRPRESSURE": ("", "DEFAULT", "USER"),
    "TEMPERATURE": ("", "DEFAULT"),
    "CONCENTRATION": ("", "DEFAULT", "USER"),
    "CONTACT": ("", "DEFAULT"),
    "MEANPRESSURE": ("HOMOGENEOUS", "FULL", "GEOSTATIC"),
    "VELOCITY": ("", "DEFAULT"),
    "ACCELERATION": ("", "DEFAULT"),
}


def _ic(kw: Keyword) -> tuple[str, str, str]:
    """(key of the first option, type, sub-option) of ``*Initial conditions`` as numgeo reads them."""
    if not kw.options:
        return "", "", ""
    k, v = kw.options[0]
    sub = ",".join(_key(o) if w is None else f"{_key(o)}={_key(w)}" for o, w in kw.options[1:])
    if _key(v) == "STATEVARIABLES" and sub.count(",") == 1:
        axes, method = sub.split(",")
        if axes.startswith("INTERPOLATION="):
            axes, method = method, axes
        if axes in _IC_AXES and (
            method == "INTERPOLATION=NEAREST" or (method == "INTERPOLATION=LINEAR" and axes.index("-") == 1)
        ):
            # Normalise only a valid pair so that set, ordering and data-line checks still run.
            sub = axes
    return _key(k), _key(v), sub


def _ics(deck: Deck) -> Iterator[tuple[int, Keyword, str, str]]:
    for i, kw in enumerate(deck.keywords):
        if kw.keyword == "*INITIALCONDITIONS":
            _, t, sub = _ic(kw)
            yield i, kw, t, sub


def _sub_kind(t: str, sub: str) -> str:
    if t == "STRESS" and sub.startswith("FILE="):
        return "FILE"
    return sub


@rule(
    "NG-IC-101",
    "error",
    "*Initial conditions needs type= as its first option",
    source="src/input/read_input.f90:477; src/input/read_initial_condition_.f90:94-95,445",
)
def ic_type_key(ctx: Context) -> Iterator[Finding]:
    for i, kw in enumerate(ctx.deck.keywords):
        if kw.keyword != "*INITIALCONDITIONS":
            continue
        key, _, _ = _ic(kw)
        if key != "TYPE":
            yield (
                "*Initial conditions: the first option must be type=<type>, got "
                f"{key.lower() or 'nothing'!r} (numgeo "
                "does not check the key; pynumgeo rejects anything else)",
                _loc(kw, f"keywords[{i}]"),
            )


@rule(
    "NG-IC-102",
    "error",
    "*Initial conditions needs a known type and compatible sub-options",
    source="src/input/read_initial_condition_.f90:126-1218 (read_initial_condition)",
)
def ic_suboption(ctx: Context) -> Iterator[Finding]:
    for i, kw, t, sub in _ics(ctx.deck):
        loc = _loc(kw, f"keywords[{i}]")
        if t not in _IC_TYPES:
            yield (
                f"*Initial conditions, type={t.lower() or '?'} is not one of "
                f"{', '.join(x.lower() for x in _IC_TYPES)} (numgeo ignores it silently)",
                loc,
            )
            continue
        kind = _sub_kind(t, sub)
        if kind == "FILE":
            extra = [x for x in sub.split(",")[1:] if x != "MESH=MATCHING"]
            if extra:
                yield (
                    f"*Initial conditions, type=stress, file=...: unknown option(s) {', '.join(extra).lower()}",
                    loc,
                )
        elif t == "STATEVARIABLES" and "INTERPOLATION=" in sub:
            yield (
                "State variables require one spatial data option. Use interpolation=nearest for any axes "
                "or interpolation=linear for x-data, y-data or z-data.",
                loc,
            )
        elif t == "STATEVARIABLES" and kind in _IC_AXES and "Z" in kind and _ndim(ctx) < 3:
            yield f"Initial state variables with {kind.lower()} require a 3D model", loc
        elif kind not in _IC_SUB[t]:
            allowed = ", ".join(x.lower() for x in _IC_SUB[t] if x) or "none"
            yield (
                f"*Initial conditions, type={t.lower()}: sub-option {sub.lower()!r} is not valid (allowed: "
                f"{allowed}{'' if t == 'MEANPRESSURE' else ' or nothing'})",
                loc,
            )


@rule(
    "NG-IC-103",
    "error",
    "the user option has no effect for these initial conditions",
    source="src/initial/initial_pore_air_pressure_.f90:40,59; src/input/read_initial_condition_.f90:931,984",
)
def ic_user(ctx: Context) -> Iterator[Finding]:
    for i, kw, t, sub in _ics(ctx.deck):
        if sub == "USER" and t in ("VOIDRATIO", "POREWATERPRESSURE", "POREAIRPRESSURE", "CONCENTRATION"):
            yield (
                f"*Initial conditions, type={t.lower()}, user has no effect in numgeo (the application is a "
                "no-op or loops over an unallocated set)",
                _loc(kw, f"keywords[{i}]"),
            )


# Field positions of z1 and z2 in the two-point profiles.
_PROFILES = {
    ("POREWATERPRESSURE", ""),
    ("POREWATERPRESSURE", "DEFAULT"),
    ("POREAIRPRESSURE", ""),
    ("POREAIRPRESSURE", "DEFAULT"),
    ("CONCENTRATION", ""),
    ("CONCENTRATION", "DEFAULT"),
    ("STRESS", "GEOSTATIC"),
    ("MEANPRESSURE", "GEOSTATIC"),
}


@rule(
    "NG-IC-104",
    "error",
    "two-point profiles need z1 /= z2",
    source="src/initial/initial_pore_water_pressure_.f90:90; src/input/read_initial_condition_.f90:358-362,1199-1203",
)
def ic_z1_z2(ctx: Context) -> Iterator[Finding]:
    for i, kw, t, sub in _ics(ctx.deck):
        if (t, sub) not in _PROFILES:
            continue
        for r in kw.data:
            z1, z2 = (_num(r[1]), _num(r[3])) if len(r) > 3 else (None, None)
            if z1 is not None and z2 is not None and abs(z2 - z1) < (1e-5 if sub == "GEOSTATIC" else 1e-300):
                yield (
                    f"*Initial conditions, type={t.lower()}: z1 = z2 = {z1:g} for {r[0]}; the two coordinates "
                    "must be different",
                    _loc(kw, f"keywords[{i}]"),
                )


def _set_nodes(deck: Deck, name: str, element_set: bool) -> set[int] | None:
    if not element_set:
        return _nset_members(deck, name)
    mem = _elset_members(deck, name)
    if mem is None:
        return None
    nodes: set[int] = set()
    for b in deck.mesh.blocks:
        sel = np.isin(b.labels, list(mem))
        if sel.any():
            nodes.update(np.unique(b.connectivity[sel]).tolist())
    return nodes


@rule(
    "NG-IC-105",
    "warning",
    "geostatic stress must not become tensile beyond the given elevations",
    source="src/initial/initial_stress_.f90:222-242,258-282 (geostatic_distribution, report_geostatic_tension)",
)
def ic_beyond_elevations(ctx: Context) -> Iterator[Finding]:
    """numgeo continues the stress linearly beyond z1 and z2; several lines of one element are not evaluated here."""
    mesh = ctx.deck.mesh
    vert = 2 if _ndim(ctx) == 3 else 1  # last model coordinate
    if not mesh.node_count or mesh.coords.shape[1] <= vert:
        return
    zpos = dict(zip(mesh.node_labels.tolist(), mesh.coords[:, vert].tolist(), strict=True))
    for i, kw, t, sub in _ics(ctx.deck):
        if sub != "GEOSTATIC" or t != "STRESS":
            continue
        members = [_elset_members(ctx.deck, str(r[0])) or set() for r in kw.data if r]
        for n, r in enumerate(kw.data):
            z1, s1, z2, s2 = (_num(x) for x in r[1:5]) if len(r) > 4 else (None,) * 4
            if z1 is None or s1 is None or z2 is None or s2 is None or abs(z2 - z1) < 1e-5 or max(s1, s2) > 0.0:
                continue
            if any(members[n] & other for m, other in enumerate(members) if m != n):
                continue  # piecewise linear distribution: the line of the nearest interval is used
            tol = 1e-5 * max(1.0, abs(z1), abs(z2))
            nodes = _set_nodes(ctx.deck, str(r[0]), True) or set()
            beyond = [zpos[k] for k in nodes if k in zpos and not min(z1, z2) - tol <= zpos[k] <= max(z1, z2) + tol]
            if any(s1 + (z - z1) * (s2 - s1) / (z2 - z1) > 0.0 for z in beyond):
                yield (
                    f"*Initial conditions, type=stress, geostatic: set {r[0]} extends beyond the elevations {z1:g} "
                    f"and {z2:g}; numgeo continues the stress linearly, which gives tension there",
                    _loc(kw, f"keywords[{i}]"),
                )


@rule(
    "NG-IC-106",
    "error",
    "mean pressure initial conditions only with geostatic",
    source="src/initial/initial_mean_pressure_.f90:101-103 (apply_initial_mean_pressure)",
)
def ic_mean_pressure(ctx: Context) -> Iterator[Finding]:
    for i, kw, t, sub in _ics(ctx.deck):
        if t == "MEANPRESSURE" and sub in ("HOMOGENEOUS", "FULL"):
            yield (
                f"*Initial conditions, type=mean pressure, {sub.lower()} is read but rejected when applied; "
                "use geostatic",
                _loc(kw, f"keywords[{i}]"),
            )


@rule(
    "NG-IC-107",
    "warning",
    "only one initial contact state line is used",
    source="src/input/read_initial_condition_.f90:1025-1060; src/initial/initial_state_contact_.f90:63-77",
)
def ic_contact_lines(ctx: Context) -> Iterator[Finding]:
    for i, kw, t, _ in _ics(ctx.deck):
        if t == "CONTACT" and len(kw.data) > 1:
            yield (
                f"*Initial conditions, type=contact has {len(kw.data)} lines; numgeo applies the first line "
                "to every interaction",
                _loc(kw, f"keywords[{i}]"),
            )


def _ic_sets(kw: Keyword) -> list[str]:
    return [str(r[0]) for r in kw.data if r]


@rule(
    "NG-IC-108",
    "error",
    "default and user state-variable blocks must come before a fluctuation block on the same elements",
    source="src/initial/initial_state_variables_.f90:97-109,185-187 (get_initial_state_variables); "
    "src/fem/fem_global_assemble_elements_.f90:288-323",
)
def ic_fluctuation_last(ctx: Context) -> Iterator[Finding]:
    # numgeo sets default and user state variables per integration point, going through the blocks in input
    # order; a block whose sets do not hold the element is passed over, but the fluctuation branch returns, so
    # for the elements of a fluctuation block every later default or user block is lost. Fluctuation and
    # *-DATA blocks are applied afterwards, outside that loop, and are not affected.
    fluct: list[tuple[str, set[int] | None]] = []  # (set name, members or None if unknown)
    for i, kw, t, sub in _ics(ctx.deck):
        if t != "STATEVARIABLES":
            continue
        if sub == "FLUCTUATION":
            fluct += [(s, _elset_members(ctx.deck, s)) for s in _ic_sets(kw)]
            continue
        if not fluct or sub.endswith("-DATA"):
            continue
        hit: set[str] = set()
        for s in _ic_sets(kw):
            mem = _elset_members(ctx.deck, s)
            for fs, fmem in fluct:
                if _key(fs) == _key(s) or mem is None or fmem is None or mem & fmem:
                    hit.add(fs)
        if hit:
            yield (
                f"*Initial conditions, type=state variables{', ' + sub.lower() if sub else ''} after the "
                f"fluctuation block of {', '.join(sorted(hit))}: numgeo skips it for the elements of that "
                "set (the fluctuation branch returns); write fluctuation blocks last",
                _loc(kw, f"keywords[{i}]"),
            )


@rule(
    "NG-IC-109",
    "error",
    "spatial-data state variables: one data line per block",
    source="src/initial/initial_state_variables_.f90:249-250 (get_initial_matvar_from_file)",
)
def ic_data_one_line(ctx: Context) -> Iterator[Finding]:
    # TODO: drop when numgeo is fixed.
    for i, kw, t, sub in _ics(ctx.deck):
        if t == "STATEVARIABLES" and sub.endswith("-DATA") and len(kw.data) > 1:
            yield (
                f"*Initial conditions, type=state variables, {sub.lower()} with {len(kw.data)} lines: numgeo "
                "reads the file name of the wrong line; use one block per file",
                _loc(kw, f"keywords[{i}]"),
            )


@rule(
    "NG-IC-110",
    "error",
    "initial concentrations need nodes with a concentration dof",
    source="src/initial/initial_concentration_.f90:77-79 (apply_initial_concentration)",
)
def ic_concentration_dof(ctx: Context) -> Iterator[Finding]:
    dofs = _node_dofs(ctx)
    for i, kw, t, _ in _ics(ctx.deck):
        if t != "CONCENTRATION":
            continue
        for r in kw.data:
            miss = _missing_dof(ctx, dofs, str(r[0]), "CC") if r else None
            if miss:
                yield (
                    f"*Initial conditions, type=concentration: {miss} node(s) of {r[0]} have no concentration dof",
                    _loc(kw, f"keywords[{i}]"),
                )


def _ic_count(t: str, kind: str) -> tuple[str, int | None, int | None, bool] | None:
    """(text, min fields, max fields, lines allowed) of a type/sub-option from the catalogue table."""
    for row in _IC_TABLE.get(t, ()):
        if kind in row[0]:
            return row[1]
    return None


# (sub-options, (rule text, min narg, max narg, data lines allowed)); catalogue initial_condition_types.
_IC_TABLE: dict[str, list[tuple[tuple[str, ...], tuple[str, int | None, int | None, bool]]]] = {
    "VOIDRATIO": [
        (("", "DEFAULT"), ("2", 2, 2, True)),
        (("USER", "CONSTITUTIVEMODEL"), ("none", None, None, False)),
    ],
    "STRESS": [
        (("", "DEFAULT", "NONE", "USER", "FILE"), ("none", None, None, False)),
        (("HOMOGENEOUS",), ("4", 4, 4, True)),
        (("FULL", "GEOSTATIC"), ("7", 7, 7, True)),
    ],
    "STATEVARIABLES": [
        (("", "DEFAULT", *_IC_AXES), ("3", 3, 3, True)),
        (("FLUCTUATION",), ("5 to 7", 5, 7, True)),
        (("USER",), ("1", 1, 1, True)),
    ],
    "POREWATERPRESSURE": [(("", "DEFAULT"), ("5", 5, 5, True)), (("USER",), ("none", None, None, False))],
    "POREAIRPRESSURE": [(("", "DEFAULT"), ("5", 5, 5, True)), (("USER",), ("none", None, None, False))],
    "TEMPERATURE": [(("", "DEFAULT"), ("2", 2, 2, True))],
    "CONCENTRATION": [(("", "DEFAULT"), ("5", 5, 5, True)), (("USER",), ("none", None, None, False))],
    "CONTACT": [(("", "DEFAULT"), ("2 or 8", 2, 8, True))],
    "MEANPRESSURE": [(("HOMOGENEOUS",), ("4", 4, 4, True)), (("FULL", "GEOSTATIC"), ("7", 7, 7, True))],
    "VELOCITY": [(("", "DEFAULT"), ("3", 3, 3, True))],
    "ACCELERATION": [(("", "DEFAULT"), ("3", 3, 3, True))],
}
_IC_AT_LEAST_ONE = {("STATEVARIABLES", k) for k in ("", "DEFAULT", *_IC_AXES, "FLUCTUATION", "USER")} | {
    ("VELOCITY", ""),
    ("ACCELERATION", ""),
}


@rule(
    "NG-IC-120",
    "error",
    "initial-condition data lines must match type and sub-option",
    source="src/input/read_initial_condition_.f90:126-1647 (catalogue initial_condition_types)",
)
def ic_data(ctx: Context) -> Iterator[Finding]:
    for i, kw, t, sub in _ics(ctx.deck):
        kind = _sub_kind(t, sub)
        spec = _ic_count(t, kind)
        if spec is None:
            continue  # NG-IC-102
        text, lo, hi, allowed = spec
        loc = _loc(kw, f"keywords[{i}]")
        name = f"*Initial conditions, type={t.lower()}" + (f", {sub.lower()}" if sub else "")
        if not allowed:
            if kw.data:
                yield f"{name} takes no data line (numgeo reads it as a keyword and stops)", loc
            continue
        if not kw.data and (t, kind) in _IC_AT_LEAST_ONE:
            yield f"{name} needs at least one data line", loc
        for r in kw.data:
            n = len(r)
            ok = (n in (2, 8)) if t == "CONTACT" else (lo is not None and hi is not None and lo <= n <= hi)
            if not ok:
                yield f"{name} needs {text} fields per line, {n} given ({_row(r)})", loc
                break


def _hht_alpha(st: Step) -> float | None:
    """HHT alpha of an implicit *Dynamic step (0 with backward Euler), ``None`` if unreadable."""
    for c in st.procedure.children:
        if c.keyword in ("*HILBER-HUGHES-TAYLOR", "*HHT"):
            if _value_count(c) == 0:
                return -0.05  # numgeo's default (src/input/read_step_.f90:679-683)
            return _num(c.value)
        if c.keyword in ("*BACKWARDEULER", "*BWE"):
            return 0.0
    return None


def _initial_kinematics(deck: Deck) -> set[str]:
    """Types of the initial kinematics of the deck: VELOCITY and/or ACCELERATION."""
    return {t for _, _, t, _ in _ics(deck) if t in ("VELOCITY", "ACCELERATION")}


def _first_dynamic(deck: Deck) -> tuple[int, Step] | None:
    """First implicit *Dynamic step: it receives the initial velocity and acceleration (initial_state.f90:116)."""
    return next(((i, st) for i, st in enumerate(deck.steps) if st.procedure.keyword == "*DYNAMIC"), None)


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-IC-111 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-IC-111",
    "error",
    "initial velocity and acceleration need an implicit *Dynamic step, no explicit step before it",
    source="src/main.f90:714-723 (initial kinematics); src/initial/initial_state.f90:128",
)
def ic_kinematics_explicit(ctx: Context) -> Iterator[Finding]:
    kinds = _initial_kinematics(ctx.deck)
    if not kinds:
        return
    first = _first_dynamic(ctx.deck)
    last = first[0] if first is not None else len(ctx.deck.steps)
    for st in ctx.deck.steps[:last]:
        if st.procedure.keyword in _EXPLICIT:
            yield (
                f"step {st.name}: initial {' and '.join(sorted(k.lower() for k in kinds))} require an implicit "
                "*Dynamic step; explicit and mixed time integration are not supported for these initial conditions",
                _sloc(st),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-IC-112 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-IC-112",
    "error",
    "initial acceleration with HHT alpha /= 0: no *Modify, no J elements in step 1, no lab amplitudes",
    source="src/main.f90:725-730,1590-1624 (initial_hht_history)",
)
def ic_acceleration_hht(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    first = _first_dynamic(deck)
    if "ACCELERATION" not in _initial_kinematics(deck) or first is None:
        return
    i, st = first
    alpha = _hht_alpha(st)
    if alpha is None or alpha == 0.0:
        return
    where = f"step {st.name}: *Initial conditions, type=acceleration with HHT alpha /= 0 needs the"
    if any(kw.keyword == "*MODIFY" for kw in st.items):
        yield f"{where} element forces at t = 0, which can not be evaluated with *Modify in the same step", _sloc(st)
    if i == 0 and any("JJ" in e.dofs for b in deck.mesh.blocks if (e := _etype(ctx, b.type)) is not None):
        yield (
            f"{where} element forces at t = 0, which can not be evaluated for elements with the degree of freedom J "
            "in the first step",
            _sloc(st),
        )
    lab = {_key(a.name): a for a in deck.amplitudes if _key(a.type).startswith("LAB-")}
    used = {_key(v) for kw in st.items for k, v in kw.options if _key(k) == "AMPLITUDE" and v is not None}
    for name in sorted(used & set(lab)):
        yield (
            f"{where} loads at t = 0, which can not be evaluated for the amplitude {lab[name].name} "
            f"({lab[name].type.lower()})",
            _sloc(st),
        )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 12.12.2026
#
# History
# 12.12.2026, J. Machacek - Update the numgeo-src reference for NG-IC-113 to db7d9c7
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-IC-113",
    "warning",
    "initial acceleration with HHT alpha /= 0: no forces of contact, embedded regions and Robin conditions at t = 0",
    source="src/main.f90:1626-1637 (initial_hht_history)",
)
def ic_acceleration_interactions(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    first = _first_dynamic(deck)
    if "ACCELERATION" not in _initial_kinematics(deck) or first is None:
        return
    st = first[1]
    alpha = _hht_alpha(st)
    if alpha is None or alpha == 0.0:
        return
    found = []
    if _model_kws(deck, "*CONTACTPAIR"):
        found.append("contact pairs")
    if _model_kws(deck, "*EMBEDDEDREGION"):
        found.append("embedded regions")
    if any(kw.keyword == "*ROBIN" for kw in st.items):
        found.append("Robin conditions")
    if found:
        yield (
            f"step {st.name}: the HHT force history of the initial state (initial acceleration) contains no forces "
            f"of {', '.join(found)}; these forces have to vanish at t = 0 (e.g. open contacts)",
            _sloc(st),
        )


def _row(r: list[Token]) -> str:
    return ", ".join(str(t) for t in r)


# ============================================================================= contact and embedded regions
def _interactions(deck: Deck) -> list[Keyword]:
    return _model_kws(deck, "*INTERACTION")


def _friction(kw: Keyword) -> Keyword | None:
    return next((c for c in kw.children if c.keyword == "*FRICTION"), None)


def _friction_model(fr: Keyword) -> str:
    for k, v in fr.options:
        if "MODEL" in k and v is not None:
            return _key(v)
    return ""


def _ic_contact(deck: Deck) -> bool:
    return any(t == "CONTACT" for _, _, t, _ in _ics(deck))


@rule(
    "NG-CONT-101",
    "error",
    "hypoplastic friction needs *Initial conditions, type=contact",
    source="src/initial/initial_state_contact_.f90:57-77 (get_initial_state_contact)",
)
def hypo_friction_ic(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    if _ic_contact(deck):
        return
    for kw in _interactions(deck):
        fr = _friction(kw)
        if fr is not None and _hash(_friction_model(fr) or "-") in _H_FRIC_HYPO_IC:
            yield (
                f"interaction {kw.option('NAME')}: hypoplastic friction needs the initial void ratio of the "
                "interface (*Initial conditions, type=contact)",
                _loc(fr, "model *Friction"),
            )


@rule(
    "NG-CONT-102",
    "warning",
    "the initial contact state has no effect for this friction model",
    source="src/contacts/contact_library.f90:2023-2040; src/initial/initial_state_contact_.f90:75-77",
)
def sanisand_friction_ic(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    if not _ic_contact(deck):
        return
    for kw in _interactions(deck):
        fr = _friction(kw)
        if fr is not None and _hash(_friction_model(fr) or "-") == _H_FRIC_SANISAND:
            yield (
                f"interaction {kw.option('NAME')}: *Initial conditions, type=contact has no effect for "
                f"friction model {_friction_model(fr).lower()}",
                _loc(fr, "model *Friction"),
            )


@rule(
    "NG-CONT-103",
    "error",
    "this hypoplastic friction model cannot run",
    source="src/contacts/contact_.f90:3008-3012; src/contacts/contact_models.f90:803-818",
)
def hypo_friction_plain(ctx: Context) -> Iterator[Finding]:
    for kw in _interactions(ctx.deck):
        fr = _friction(kw)
        if fr is not None and _hash(_friction_model(fr) or "-") == _H_FRIC_HYPO:
            yield (
                f"interaction {kw.option('NAME')}: friction model {_friction_model(fr).lower()} is in "
                "numgeo's library but has no runnable implementation",
                _loc(fr, "model *Friction"),
            )


def _normal_models(kw: Keyword) -> Iterator[tuple[Keyword, str]]:
    for k in (kw, *[c for c in kw.children if c.keyword == "*NORMAL"]):
        for o, v in k.options:
            if o == "MECHANICAL" and v is not None:
                yield k, _key(v)


@rule(
    "NG-CONT-104",
    "error",
    "the normal model must be penalty or augmented_lagrange",
    source="src/input/read_interaction_.f90:722-727 (read_normal_contact_setting)",
)
def normal_model(ctx: Context) -> Iterator[Finding]:
    for kw in _interactions(ctx.deck):
        for k, model in _normal_models(kw):
            if model not in ("PENALTY", "AUGMENTED_LAGRANGE"):
                yield (
                    f"interaction {kw.option('NAME')}: mechanical={model.lower()} is not available (penalty or "
                    "augmented_lagrange)",
                    _loc(k, "model *Interaction"),
                )


_NORMAL_VALUE_OPTIONS = ("STIFFNESS_FACTOR", "VISCOUS")


@rule(
    "NG-CONT-105",
    "warning",
    "normal options belong on *Normal only",
    source="src/input/read_interaction_.f90:213,258,742-756",
)
def normal_options_twice(ctx: Context) -> Iterator[Finding]:
    # TODO: drop when numgeo is fixed.
    for kw in _interactions(ctx.deck):
        on_int = [w for w in _NORMAL_VALUE_OPTIONS if any(k == w for k, _ in kw.options)]
        normal = next((c for c in kw.children if c.keyword == "*NORMAL"), None)
        if on_int and normal is not None and normal.options:
            yield (
                f"interaction {kw.option('NAME')}: {', '.join(w.lower() for w in on_int)} on *Interaction "
                "together with a *Normal line: numgeo reads the *Normal option at the same position",
                _loc(kw, "model"),
            )


@rule(
    "NG-CONT-106",
    "warning",
    "*Normal without mechanical= resets the normal model to penalty",
    source="src/input/read_interaction_.f90:715-720 (read_normal_contact_setting)",
)
def normal_reset(ctx: Context) -> Iterator[Finding]:
    for kw in _interactions(ctx.deck):
        normal = next((c for c in kw.children if c.keyword == "*NORMAL"), None)
        on_int = [v for o, v in kw.options if o == "MECHANICAL" and v is not None]
        if normal is not None and on_int and not any(o == "MECHANICAL" for o, _ in normal.options):
            yield (
                f"interaction {kw.option('NAME')}: mechanical={on_int[0]} on *Interaction is reset to "
                "penalty by the following *Normal line without mechanical=",
                _loc(normal, "model *Normal"),
            )


_COULOMB = {"COULOMB": (2, 3), "MC": (3, 4, 5, 6), "MOHR-COULOMB": (3, 4, 5, 6)}
_MOHR_COULOMB = ("MC", "MOHR-COULOMB")


@rule(
    "NG-CONT-110",
    "error",
    "friction models need their number of properties",
    source="src/contacts/contact_models.f90:357-370 (contact_selection); "
    "src/input/read_interaction_.f90:234,379-387,452-492 (read_interaction)",
)
def friction_count(ctx: Context) -> Iterator[Finding]:
    models = {_key(str(m["name"])): m for m in ctx.catalogue.section("interactions", "contact_models")}
    for kw in _interactions(ctx.deck):
        fr = _friction(kw)
        if fr is None or _has_option(kw, "USER"):
            continue
        model, n = _friction_model(fr), len(_flat(fr.data))
        pressure = fr.option("ADHESION_PRESSURE")
        if pressure is not None:
            value = _num(pressure)
            if model != "COULOMB" or value is None or not math.isfinite(value) or value <= 0:
                yield (
                    f"interaction {kw.option('NAME')}: adhesion_pressure needs built-in Coulomb friction "
                    "and a positive finite stress",
                    _loc(fr, "model *Friction"),
                )
        allowed: tuple[int, ...] | None = _COULOMB.get(model)
        if allowed is None and model in models and isinstance(models[model].get("nprops"), int):
            allowed = (int(models[model]["nprops"]),)
        if allowed is not None and n not in allowed:
            needs = (
                "3 or 4 values ([eps_T,] tan(delta), tan(theta), c), with softening 5 or 6 values ([eps_T,] "
                "tan(delta), tan(theta), c, tan(delta_r), u_r)"
                if model in _MOHR_COULOMB
                else f"{' or '.join(map(str, allowed))} values"
            )
            yield (
                f"interaction {kw.option('NAME')}: friction model {model.lower()} needs {needs}, {n} given",
                _loc(fr, "model *Friction"),
            )


def _mc_softening(fr: Keyword) -> bool:
    """Mohr-Coulomb friction with softening: 5 or 6 values in the data line (read_interaction_.f90:439-447)."""
    return _friction_model(fr) in _MOHR_COULOMB and len(_flat(fr.data)) in (5, 6)


def _mc_softening_findings(values: list[Token], where: str) -> Iterator[str]:
    """Parameters of Mohr-Coulomb friction with softening ``[eps_T,] tan(delta), tan(theta), c, tan(delta_r), u_r``
    as numgeo checks them (check_mc_softening_parameters, read_interaction_.f90:518-544)."""
    off = len(values) - 5
    mu, psi, mu_r, u_r = (_num(values[off + i]) for i in (0, 1, 3, 4))
    if u_r is not None and u_r <= 0.0:
        yield (
            f"{where}: the plastic slip u_r up to the residual friction (last value, {values[off + 4]}) must be "
            "positive"
        )
    if mu is not None and mu_r is not None and (mu_r < 0.0 or mu_r > mu):
        yield (
            f"{where}: the residual friction tan(delta_r) ({values[off + 3]}) must lie between 0 and the peak "
            f"friction tan(delta) ({values[off]})"
        )
    if psi is not None and psi < 0.0:
        yield f"{where}: the dilatancy tan(theta) ({values[off + 1]}) must not be negative"


@rule(
    "NG-CONT-126",
    "error",
    "Mohr-Coulomb friction with softening needs 0 <= tan(delta_r) <= tan(delta), tan(theta) >= 0 and u_r > 0",
    source="src/input/read_interaction_.f90:477-480,551-577 (read_interaction, check_mc_softening_parameters); "
    "src/input/read_model_change_.f90:353-360 (read_model_change); uncommitted numgeo-src of 06.11.2026, lines of "
    "read_model_change_.f90 of numgeo-src 1f48283",
)
def mc_softening_parameters(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    softening: dict[str, Keyword] = {}
    for kw in _interactions(deck):
        fr = _friction(kw)
        if fr is None or _has_option(kw, "USER") or not _mc_softening(fr):
            continue
        name = str(kw.option("NAME"))
        softening[_key(name)] = fr
        where = f"interaction {name}: Mohr-Coulomb friction with softening"
        for text in _mc_softening_findings(_flat(fr.data), where):
            yield text, _loc(fr, "model *Friction")
    if not softening:
        return
    # *Model change, friction of an interaction with softening: same number of values (else NG-CONT-125)
    for st, kw in _friction_changes(deck):
        for r in kw.data:
            fr = softening.get(_key(str(r[0]))) if r else None
            if fr is None or len(r) - 1 != len(_flat(fr.data)):
                continue
            where = (
                f"step {st.name}: *Model change, friction of interaction {r[0]}, Mohr-Coulomb friction with softening"
            )
            for text in _mc_softening_findings(list(r[1:]), where):
                yield text, _sloc(st, kw)


def _surface_types(ctx: Context, surface: str) -> set[str]:
    """Element types of the elements whose faces form a surface."""
    deck = ctx.deck
    try:
        s = deck.mesh.surface(surface)
    except KeyError:
        return set()
    out: set[str] = set()
    for b in deck.mesh.blocks:
        for r in s.rows:
            if not r:
                continue
            if s.type == "element":
                mem = _elset_members(deck, r[0])
                if mem and np.isin(b.labels, list(mem)).any():
                    out.add(_key(b.type))
            else:
                nodes = _nset_members(deck, r[0])
                if nodes and np.isin(b.connectivity, list(nodes)).any():
                    out.add(_key(b.type))
    return out


@rule(
    "NG-CONT-111",
    "error",
    "one *Fluid interaction per *Interaction, same order and names",
    source="src/contacts/contact_models.f90:391-393; src/input/read_input.f90:182",
)
def fluid_interactions(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    fluids = _model_kws(deck, "*FLUIDINTERACTION")
    water = False
    for kw in _model_kws(deck, "*CONTACTPAIR"):
        for r in kw.data:
            for surf in r[:2]:
                types = _surface_types(ctx, str(surf))
                if any((e := _etype(ctx, t)) is not None and "W1" in e.dofs for t in types):
                    water = True
    if not fluids and not water:
        return
    names = [_key(k.option("NAME")) for k in _interactions(deck)]
    fnames = [_key(next((v for o, v in k.options if "NAME" in o), None)) for k in fluids]
    if names != fnames:
        yield (
            f"*Fluid interaction names {[n.lower() for n in fnames]} must match the *Interaction names "
            f"{[n.lower() for n in names]} one to one and in the same order (numgeo indexes fluid "
            "interactions by the solid interaction)",
            _loc(fluids[0], "model") if fluids else "model",
        )


_FLUID_OPTIONS = ("NAME", "MECHANICAL", "NOSEPARATION")


@rule(
    "NG-CONT-112",
    "warning",
    "unknown options of *Fluid interaction are ignored",
    source="src/input/read_fluid_interaction_.f90:66-70",
)
def fluid_unknown_options(ctx: Context) -> Iterator[Finding]:
    for kw in _model_kws(ctx.deck, "*FLUIDINTERACTION"):
        for k, v in kw.options:
            if not any(w in k for w in _FLUID_OPTIONS):
                tok = k if v is None else f"{k}={v}"
                yield (
                    f"{display(ctx.catalogue, kw.keyword)}: unknown option {tok.lower()!r} is ignored "
                    f"(known: {', '.join(w.lower() for w in _FLUID_OPTIONS)})",
                    _loc(kw, "model"),
                )


@rule(
    "NG-CONT-113",
    "error",
    "the general option needs a single contact pair",
    source="src/input/read_contact_pairing_.f90:98,288-292 (read_contact_pairing)",
)
def contact_general(ctx: Context) -> Iterator[Finding]:
    pairs = _model_kws(ctx.deck, "*CONTACTPAIR")
    rows = sum(max(1, len(k.data)) for k in pairs)
    for kw in pairs:
        if _has_option(kw, "GENERAL") and rows > 1:
            yield (
                "*Contact pair, general is only safe in a model with a single contact pair (numgeo's check "
                "reads pairs that are not parsed yet)",
                _loc(kw, "model *Contact pair"),
            )


@rule(
    "NG-CONT-114",
    "error",
    "clearance, check disp and check dist need a number",
    source="src/input/read_contact_options_.f90:97-107,125-137 (read_contact_options)",
)
def contact_option_values(ctx: Context) -> Iterator[Finding]:
    for kw in _model_kws(ctx.deck, "*CONTACTOPTIONS"):
        for k, v in kw.options:
            if k in ("CLEARANCE", "CHECKDISP", "CHECKDIST") and not is_real_token(v or ""):
                yield (
                    f"*Contact options: {k.lower()} needs a number ({k.lower()}=<value>)",
                    _loc(kw, "model *Contact options"),
                )


@rule(
    "NG-CONT-115",
    "error",
    "hypoplastic friction needs 17 values",
    source="src/contacts/contact_models.f90:2238-2241,2306,2337,2402-2404 (HypoFric_NUMGEO)",
)
def hypo_friction_count(ctx: Context) -> Iterator[Finding]:
    for kw in _interactions(ctx.deck):
        fr = _friction(kw)
        if fr is None or _has_option(kw, "USER") or _hash(_friction_model(fr) or "-") not in _H_FRIC_17:
            continue
        n = len(_flat(fr.data))
        if n != 17:
            yield (
                f"interaction {kw.option('NAME')}: hypoplastic friction needs 17 values (15 continuum "
                f"parameters, chi, K^w), {n} given",
                _loc(fr, "model *Friction"),
            )


@rule(
    "NG-CONT-116",
    "error",
    "HCA hypoplastic friction needs 37 values and an hca_hypoplasticity material",
    source="src/contacts/contact_.f90:3038-3048; src/contacts/contact_models.f90:2279-2280,2306",
)
def hca_friction(ctx: Context) -> Iterator[Finding]:
    has_hca = any(_mech(m) == "HCA_HYPOPLASTICITY" for m in ctx.deck.materials)
    for kw in _interactions(ctx.deck):
        fr = _friction(kw)
        if fr is None or _hash(_friction_model(fr) or "-") not in _H_FRIC_HCA:
            continue
        n = len(_flat(fr.data))
        if n != 37 and not _has_option(kw, "USER"):
            yield (
                f"interaction {kw.option('NAME')}: HCA hypoplastic friction needs 37 values, {n} given",
                _loc(fr, "model *Friction"),
            )
        if not has_hca:
            yield (
                f"interaction {kw.option('NAME')}: HCA hypoplastic friction needs a continuum material with "
                "*Mechanical=hca_hypoplasticity in the model",
                _loc(fr, "model *Friction"),
            )


def _embedded_method(kw: Keyword) -> str:
    keys = [_key(k) for k, _ in kw.options]
    if any("ABSORBED" in k for k in keys):
        return "ABSORBED"
    if any(k.startswith("INTERACTION") and k != "INTERACTION" for k in keys):
        return "OTHER"  # variants the public catalogue does not describe
    if any("INTERACTION" in k for k in keys):
        return "INTERACTION"
    return ""


@rule(
    "NG-CONT-117",
    "error",
    "*Embedded region needs at least one data line",
    source="src/input/read_embedded_region_.f90:108,786 (read_embedded_region)",
)
def embedded_lines(ctx: Context) -> Iterator[Finding]:
    for kw in _model_kws(ctx.deck, "*EMBEDDEDREGION"):
        if _embedded_method(kw) in ("ABSORBED", "INTERACTION") and not kw.data:
            yield (
                f"*Embedded region, {_embedded_method(kw).lower()} needs at least one data line (numgeo's "
                "check uses global counters)",
                _loc(kw, "model *Embedded region"),
            )


_EMB_VALUES = {"TYPE": ("CONSTANT", "MOHR-COULOMB"), "SECTION": ("BAR", "SHEET")}


@rule(
    "NG-CONT-118",
    "error",
    "*Embedded region, interaction: type and section values",
    source="src/input/read_embedded_region_.f90:754-770 (read_embedded_region)",
)
def embedded_values(ctx: Context) -> Iterator[Finding]:
    for kw in _model_kws(ctx.deck, "*EMBEDDEDREGION"):
        if _embedded_method(kw) != "INTERACTION":
            continue
        for k, v in kw.options:
            if k in _EMB_VALUES and (v is None or _key(v) not in _EMB_VALUES[k]):
                yield (
                    f"*Embedded region, interaction: {k.lower()}={v} is not one of "
                    f"{', '.join(x.lower() for x in _EMB_VALUES[k])} (numgeo matches by substring)",
                    _loc(kw, "model *Embedded region"),
                )


@rule(
    "NG-CONT-119",
    "error",
    "*Embedded region, interaction takes only type=, section= and reduction",
    source="src/input/read_embedded_region_.f90:751-779 (read_embedded_region, uncommitted numgeo-src of 13.11.2026)",
)
def embedded_options(ctx: Context) -> Iterator[Finding]:
    for kw in _model_kws(ctx.deck, "*EMBEDDEDREGION"):
        if _embedded_method(kw) != "INTERACTION":
            continue
        for k, v in kw.options:
            if k == "INTERACTION" or k in _EMB_VALUES or (k == "REDUCTION" and v is None):
                continue
            tok = k if v is None else f"{k}={v}"
            if "REDUCTION" in _key(tok):
                # numgeo searches the word anywhere in the line (index(subcommand,'REDUCTION'))
                yield (
                    f"*Embedded region, interaction: option {tok.lower()!r} contains 'reduction', which numgeo reads "
                    "as the option reduction (the capacity of the interface is divided by the factor of safety in "
                    "*Reduction steps); write reduction without a value, or leave it out",
                    _loc(kw, "model *Embedded region"),
                )
                continue
            yield (
                f"*Embedded region, interaction: unknown option {tok.lower()!r} (numgeo ignores it)",
                _loc(kw, "model *Embedded region"),
            )


@rule(
    "NG-CONT-120",
    "error",
    "*Embedded region needs a method numgeo reads",
    source="src/input/read_embedded_region_.f90:891-896; src/database/embedded_region_ty_.f90:341-365",
)
def embedded_method(ctx: Context) -> Iterator[Finding]:
    for kw in _model_kws(ctx.deck, "*EMBEDDEDREGION"):
        if not _embedded_method(kw):
            yield (
                f"*Embedded region, {_opt_text(kw).lower() or '(no method)'}: unknown method (absorbed or "
                "interaction; coupled and contact embedding have no reader)",
                _loc(kw, "model *Embedded region"),
            )


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 27.12.2026
#
# History
# 27.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
@rule(
    "NG-CONT-146",
    "error",
    "host elements of *Embedded region which contain guest nodes need displacements",
    source="src/database/database_build_embedded_regions_.f90:1693-1698 (check_embedded_host)",
)
def embedded_host(ctx: Context) -> Iterator[Finding]:
    """Host sets without any element with displacements, and guest nodes inside of host elements without them."""
    deck = ctx.deck
    types = _element_types(deck)
    for kw in _model_kws(deck, "*EMBEDDEDREGION"):
        method = _embedded_method(kw)
        column = {"ABSORBED": 2, "INTERACTION": 1}.get(method)
        if column is None:
            continue
        for r in kw.data:
            members = _elset_members(deck, str(r[column])) if len(r) > column else None
            hosts = {e for e in members or () if e in types}
            specs = {n: _etype(ctx, n) for n in {types[e] for e in hosts}}
            dry = {n for n, e in specs.items() if e is not None and "U1" not in e.dofs}
            if not dry:
                continue
            where, loc = f"*Embedded region, {method.lower()}", _loc(kw, "model *Embedded region")
            names = ", ".join(sorted(dry)).lower()
            advice = "have no displacements; use coupled or solid elements around the guest elements"
            if dry == set(specs):
                yield f"{where}: the elements of the host set {r[column]} ({names}) {advice}", loc
                continue
            if method == "ABSORBED":
                guests = _nset_members(deck, str(r[1])) or set()
            else:
                guests = _element_nodes(deck, _elset_members(deck, str(r[0])) or set())
            found = _host_with_node(ctx, {e for e in hosts if types[e] in dry}, guests)
            if found is not None:
                yield (
                    f"{where}: node {found[1]} of the guest elements lies in element {found[0]} of the host set "
                    f"{r[column]}; elements of the type {names} {advice}",
                    loc,
                )


def _element_nodes(deck: Deck, elements: set[int]) -> set[int]:
    """Nodes of the elements."""
    labels = np.fromiter(elements, dtype=np.int64)
    return {n for b in deck.mesh.blocks for n in np.unique(b.connectivity[np.isin(b.labels, labels)]).tolist()}


_CORNERS = {"triangular": 3, "rectangular": 4, "tetrahedral": 4, "hexahedral": 8}
_QUAD = np.array([[-1.0, -1.0], [1.0, -1.0], [1.0, 1.0], [-1.0, 1.0]])  # natural coordinates of the corners
_HEXA = np.vstack([np.column_stack([_QUAD, np.full(4, z)]) for z in (-1.0, 1.0)])


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 27.12.2026
#
# History
# 27.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def _in_interior(corners: _Array, point: _Array) -> bool:
    """True for a point in the interior of an element with straight edges, not on its faces and edges."""
    tol, d = 1.0e-6, len(point)
    try:
        if len(corners) == d + 1:  # triangle, tetrahedron
            w = np.linalg.solve((corners[1:] - corners[0]).T, point - corners[0])
            return min(float(w.min()), 1.0 - float(w.sum())) > tol
        signs = _QUAD if d == 2 else _HEXA
        xi, size = np.zeros(d), float(np.ptp(corners, axis=0).max())
        for _ in range(25):
            f = 1.0 + signs * xi
            miss = point - f.prod(axis=1) / 2**d @ corners
            if float(np.abs(miss).max()) <= 1.0e-10 * size:
                return float(np.abs(xi).max()) < 1.0 - tol
            dn = np.column_stack([signs[:, k] * np.delete(f, k, axis=1).prod(axis=1) for k in range(d)]) / 2**d
            xi = xi + np.linalg.solve((dn.T @ corners).T, miss)
    except np.linalg.LinAlgError:
        pass
    return False


# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: J. Machacek
# date: 27.12.2026
#
# History
# 27.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
def _host_with_node(ctx: Context, elements: set[int], nodes: set[int]) -> tuple[int, int] | None:
    """An element with one of the nodes in its interior (element, node), ``None`` without one. Nodes on faces and edges
    do not count, because numgeo may find the adjacent element first."""
    mesh = ctx.deck.mesh
    order = np.argsort(mesh.node_labels)
    labels = mesh.node_labels[order]
    guests = np.fromiter(sorted(nodes), dtype=np.int64)
    guests = guests[np.isin(guests, labels)]
    xyz = mesh.coords[order]
    points = xyz[np.searchsorted(labels, guests)]
    for b in mesh.blocks:
        e = _etype(ctx, b.type)
        rows = np.flatnonzero(np.isin(b.labels, np.fromiter(elements, dtype=np.int64)))
        if e is None or not rows.size or e.shape not in _CORNERS:
            continue
        n, d = _CORNERS[e.shape], e.ndim
        corners = b.connectivity[rows][:, :n]
        if not np.isin(corners, labels).all():
            continue  # undefined nodes are reported by the core rules
        x = xyz[np.searchsorted(labels, corners)][:, :, :d]
        low, high = x.min(axis=1), x.max(axis=1)
        for g, p in zip(guests.tolist(), points[:, :d], strict=True):
            for i in np.flatnonzero(((p > low) & (p < high)).all(axis=1)).tolist():
                if _in_interior(x[i], p):
                    return int(b.labels[rows[i]]), g
    return None


def _friction_publicity(ctx: Context) -> Iterator[tuple[Keyword, str, bool | None]]:
    """(friction keyword, model, public) for every friction model; public None = not described publicly."""
    models = {_key(str(m["name"])): m for m in ctx.catalogue.section("interactions", "contact_models")}
    for kw in _interactions(ctx.deck):
        fr = _friction(kw)
        if fr is None:
            continue
        model = _friction_model(fr)
        if model in models:
            yield fr, model, bool(models[model].get("public", True))
        elif model and ctx.catalogue.is_private_name(model):
            yield fr, model, None


@rule(
    "NG-CONT-121",
    "warning",
    "non-public friction models run only in non-public builds",
    source="src/tools/global_settings_.f90:27; src/input/read_interaction_.f90:402-406",
)
def friction_nonpublic(ctx: Context) -> Iterator[Finding]:
    if ctx.profile.public:
        return
    for fr, model, public in _friction_publicity(ctx):
        if public is not True:
            yield (
                f"friction model {model.lower()} is accepted only by numgeo builds with public_version = "
                ".false.; public builds reject it",
                _loc(fr, "model *Friction"),
            )


@rule(
    "NG-CONT-122",
    "error",
    "non-public friction models are rejected by public builds",
    source="src/input/read_interaction_.f90:402-406 (read_interaction)",
)
def friction_public_build(ctx: Context) -> Iterator[Finding]:
    if not ctx.profile.public:
        return
    for fr, model, public in _friction_publicity(ctx):
        if public is not True:
            yield (
                f"friction model {model.lower()} is not available in public numgeo builds",
                _loc(fr, "model *Friction"),
            )


@rule(
    "NG-CONT-123",
    "error",
    "segment mortar is not available in 3D",
    source="src/output/VTK_write_contact_diagnostic_.f90:86-99,240-251,278-292",
)
def segment_mortar_3d(ctx: Context) -> Iterator[Finding]:
    if _ndim(ctx) != 3:
        return
    for kw in _model_kws(ctx.deck, "*CONTACTPAIR"):
        if _pair_discretisation(kw) == "STS":
            yield (
                "*Contact pair, discretisation=segmentmortar in a 3D model: numgeo writes the contact "
                "diagnostics out of bounds",
                _loc(kw, "model *Contact pair"),
            )


@rule(
    "NG-CONT-124",
    "error",
    "friction models must exist in numgeo's contact library",
    source="src/input/read_interaction_.f90:394-400 (read_interaction)",
)
def friction_unknown(ctx: Context) -> Iterator[Finding]:
    models = {_key(str(m["name"])) for m in ctx.catalogue.section("interactions", "contact_models")}
    for kw in _interactions(ctx.deck):
        fr = _friction(kw)
        if fr is None:
            continue
        model = _friction_model(fr)
        if model and model not in models and not ctx.catalogue.is_private_name(model):
            yield (
                f"interaction {kw.option('NAME')}: friction model {model.lower()} is not in numgeo's contact "
                f"library ({', '.join(sorted(m.lower() for m in models))})",
                _loc(fr, "model *Friction"),
            )


_FRICTION_CHANGE_MODELS = ("COULOMB", "MOHR-COULOMB", "MC")


def _friction_changes(deck: Deck) -> Iterator[tuple[Step, Keyword]]:
    """``*Model change`` keywords numgeo reads as friction changes (CONTACTPAIR and MATERIAL are checked first)."""
    for _, st, _, kw in _step_items(deck):
        if model_change_branch(kw) == "FRICTION":
            yield st, kw


@rule(
    "NG-CONT-125",
    "error",
    "*Model change, friction needs an interaction with Coulomb or Mohr-Coulomb friction and its parameters",
    source="src/input/read_model_change_.f90:288-378 (read_model_change, numgeo-src 60fca8b5; lines of numgeo-src "
    "1f48283)",
)
def friction_change(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    changes = list(_friction_changes(deck))
    if not changes:
        return
    library = {_key(str(m["name"])): m for m in ctx.catalogue.section("interactions", "contact_models")}
    interactions = {_key(str(kw.option("NAME"))): kw for kw in _interactions(deck)}
    for st, kw in changes:
        where = f"step {st.name}: *Model change, friction"
        if not kw.data:
            yield (
                f"{where} needs at least one line 'interaction name, parameters of the friction model'",
                _sloc(st, kw),
            )
        for r in kw.data:
            if len(r) < 2:
                yield f"{where}: {_row(r)!r} needs the interaction name and the parameters", _sloc(st, kw)
                continue
            name = str(r[0])
            inter = interactions.get(_key(name))
            if inter is None:
                yield f"{where}: unknown interaction {name!r}", _sloc(st, kw)
                continue
            fr = _friction(inter)
            if fr is None:
                yield (
                    f"{where}: interaction {name} has no friction model (*Friction); for frictionless contact "
                    "up to the change use *Friction, model=Coulomb with tan(delta) = 0 and c = 0",
                    _sloc(st, kw),
                )
                continue
            if any(_key(k) == "USER" for k, _ in inter.options):
                yield (
                    f"{where}: interaction {name} has user defined contact properties (*Interaction, user)",
                    _sloc(st, kw),
                )
                continue
            model = _friction_model(fr)
            if model not in _FRICTION_CHANGE_MODELS:
                shown = "this model" if ctx.catalogue.is_private_name(model) else model.lower()
                yield (
                    f"{where}: the friction of interaction {name} ({shown}) cannot be changed (Coulomb and "
                    "Mohr-Coulomb)",
                    _sloc(st, kw),
                )
                continue
            values = [t for row in fr.data for t in row]
            new = list(r[1:])
            if len(new) != len(values):
                yield (
                    f"{where}: {len(new)} parameters for interaction {name}, the data line of its *Friction "
                    f"has {len(values)}",
                    _sloc(st, kw),
                )
                continue
            entry = library.get(model)
            # with softening, tan(delta_r) and u_r follow the parameters of the library (read_model_change_.f90:353-364)
            full = int(entry["nprops"]) + (2 if _mc_softening(fr) else 0) if entry is not None else 0
            if entry is not None and len(values) == full:
                a, b = _num(new[0]), _num(values[0])
                if a is None or b is None or abs(a - b) > 1.0e-12 * max(abs(a), abs(b)):
                    yield (
                        f"{where}: the tangential penalty (first value, {new[0]}) of interaction {name} cannot be "
                        f"changed; give the value of its *Friction ({values[0]})",
                        _sloc(st, kw),
                    )


def _surface_node_set(deck: Deck, name: str) -> set[int] | None:
    """Nodes of a surface (faces of element-based surfaces after numgeo's face tables), ``None`` if they cannot be
    resolved from the deck (unknown surface or set, set queries, element types without a face table)."""
    from pynumgeo.mesh.topology import face_connectivity

    try:
        s = deck.mesh.surface(name)
    except KeyError:
        return None
    if s.type == "node":
        return _surface_nodes(deck, s.rows)
    nodes: set[int] = set()
    for r in s.rows:
        if len(r) < 2:
            return None
        members = _elset_members(deck, r[0])
        if members is None:
            return None
        for b in deck.mesh.blocks:
            mask = np.isin(b.labels, list(members))
            if not mask.any():
                continue
            try:
                nodes |= set(face_connectivity(b.type, b.connectivity[mask], r[1]).ravel().tolist())
            except (KeyError, ValueError):
                return None
    return nodes


_IpsPair = tuple[Keyword, str, str, str, set[int]]


def _merged_ips_pairs(deck: Deck) -> list[tuple[_IpsPair, _IpsPair]] | None:
    """IPS surface pairs merged into an earlier one, as (first pair, merged pair); ``None`` if a slave surface cannot
    be resolved. A pair is (keyword, slave, master, interaction, slave nodes); contact pairs whose slave surfaces share
    nodes are merged into the first of them, also via a third pair (src/contacts/contact_.f90:4207, check_overlapping_
    nodes)."""
    pairs: list[_IpsPair] = []
    for kw in _model_kws(deck, "*CONTACTPAIR"):
        if _pair_discretisation(kw) != "IPS":
            continue
        interaction = str(kw.option("INTERACTION"))
        for r in kw.data:
            if len(r) < 2:
                continue
            nodes = _surface_node_set(deck, str(r[0]))
            if nodes is None:
                return None
            pairs.append((kw, str(r[0]), str(r[1]), interaction, nodes))
    group = list(range(len(pairs)))

    def root(i: int) -> int:
        while group[i] != i:
            i = group[i]
        return i

    for i in range(len(pairs)):
        for j in range(i + 1, len(pairs)):
            if pairs[i][4] & pairs[j][4]:
                ri, rj = root(i), root(j)
                group[max(ri, rj)] = min(ri, rj)
    return [(pairs[root(j)], pairs[j]) for j in range(len(pairs)) if root(j) != j]


# 21.12.2026, J. Machacek - Synchronise structural load source references and diagnostics
@rule(
    "NG-CONT-127",
    "error",
    "merged IPS contact pairs need Mohr-Coulomb friction all with or all without softening",
    source="src/contacts/contact_.f90:2383-2393,2457-2477 (merged_master_faces, compatible_interactions, "
    "uncommitted numgeo-src of 06.11.2026; lines of numgeo-src d4f4389)",
)
def merged_pairs_softening(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    active = [kw for kw in _interactions(deck) if not _has_option(kw, "USER")]
    friction = {_key(str(kw.option("NAME"))): _friction(kw) for kw in active}
    if not any(fr is not None and _mc_softening(fr) for fr in friction.values()):
        return
    for first, pair in _merged_ips_pairs(deck) or ():
        a, b = friction.get(_key(first[3])), friction.get(_key(pair[3]))
        if a is None or b is None or _friction_model(a) not in _MOHR_COULOMB or _friction_model(b) not in _MOHR_COULOMB:
            continue
        if _mc_softening(a) != _mc_softening(b):
            kw, slave, master, interaction, _ = pair
            with_, without = (first[3], interaction) if _mc_softening(a) else (interaction, first[3])
            yield (
                f"IPS contact pair {slave}, {master} (interaction {interaction}) shares slave nodes with the pair "
                f"{first[1]}, {first[2]} (interaction {first[3]}). The pairs cannot merge because they use "
                f"Mohr-Coulomb friction with softening in {with_}, without in {without}. Use the same softening "
                "option for both interactions. Their friction parameters can differ.",
                _loc(kw, "model *Contact pair"),
            )


def _pair_ngp_value(kw: Keyword) -> str:
    """nigp of a *Contact pair as numgeo compares it (integer text, ``"0"`` without the option)."""
    text = _pair_ngp(kw)
    if text is None:
        return "0"
    return str(int(text)) if is_int_token(text) else text


@rule(
    "NG-CONT-138",
    "error",
    "merged IPS contact pairs need the same nigp (3D)",
    source="src/contacts/contact_.f90:4214-4222 (initialize_contact_pair; lines of numgeo-src d4f4389, NIGP instead "
    "of *Contact integration since d4f4389)",
)
def merged_pairs_integration(ctx: Context) -> Iterator[Finding]:
    if _ndim(ctx) != 3 or not any(_pair_ngp(kw) is not None for kw in _model_kws(ctx.deck, "*CONTACTPAIR")):
        return
    for first, pair in _merged_ips_pairs(ctx.deck) or ():
        a, b = _pair_ngp_value(first[0]), _pair_ngp_value(pair[0])
        if a != b:
            shown = {"0": "none"}
            yield (
                f"IPS contact pair {pair[1]}, {pair[2]} shares slave nodes with the pair {first[1]}, {first[2]} and is "
                f"merged into it, but has another option nigp ({shown.get(b, b)} instead of {shown.get(a, a)}); give "
                "both pairs the same nigp or leave it out in both",
                _loc(pair[0], "model *Contact pair"),
            )


def _water_gap(kw: Keyword) -> Keyword | None:
    """The line of an interaction (*Interaction or its *Normal) that carries the option water-filled gap."""
    for k in (kw, *[c for c in kw.children if c.keyword == "*NORMAL"]):
        if any(o in ("WATER-FILLEDGAP", "WATERFILLEDGAP") for o, _ in k.options):
            return k
    return None


@rule(
    "NG-CONT-128",
    "error",
    "the option water-filled gap needs mechanical=penalty",
    source="src/input/read_interaction_.f90:734-739 (read_normal_contact_setting)",
)
def water_gap_penalty(ctx: Context) -> Iterator[Finding]:
    for kw in _interactions(ctx.deck):
        line = _water_gap(kw)
        if line is None:
            continue
        models = [m for k, m in _normal_models(kw) if k is line]
        if models and models[-1] != "PENALTY":
            yield (
                f"interaction {kw.option('NAME')}: the option water-filled gap requires mechanical=penalty, not "
                f"{models[-1].lower()}",
                _loc(line, "model *Interaction"),
            )


@rule(
    "NG-CONT-129",
    "error",
    "water-filled gap: IPS (without doublepass), element mortar or NTN; frictionless, Coulomb or Mohr-Coulomb friction",
    source="src/input/read_contact_pairing_.f90:322-347 (read_contact_pairing, uncommitted numgeo-src of 15.11.2026: "
    "IPS, doublepass; lines of numgeo-src d4f4389)",
)
def water_gap_pair(ctx: Context) -> Iterator[Finding]:
    gaps = {_key(kw.option("NAME")): kw for kw in _interactions(ctx.deck) if _water_gap(kw) is not None}
    if not gaps:
        return
    for pair in _model_kws(ctx.deck, "*CONTACTPAIR"):
        text = _opt_text(pair)
        name = next((v for k, v in pair.options if "INTERACTION" in k and v is not None), None)
        kw = gaps.get(_key(name))
        if kw is None:
            continue
        where = f"*Contact pair, interaction={name}"
        loc = _loc(pair, "model *Contact pair")
        ips = "DISCRETISATION=IPS" in text or "DISCRETISATION=INTEGRATION-POINT-SURFACE" in text
        if "DISCRETISATION=SEGMENTMORTAR" in text:
            yield (
                f"{where}: the option water-filled gap of the interaction is available for the discretisations IPS, "
                "element mortar and NTN only",
                loc,
            )
        if ips and "DOUBLEPASS" in text:
            yield (
                f"{where}: the option water-filled gap of the interaction is not available with doublepass (each "
                "pass would apply the pore water pressure)",
                loc,
            )
        fr = _friction(kw)
        if fr is not None and _friction_model(fr) not in ("COULOMB", "MOHR-COULOMB", "MC"):
            yield (
                f"{where}: the option water-filled gap of the interaction is available for frictionless contact and "
                f"the friction models Coulomb and Mohr-Coulomb only, not {_friction_model(fr).lower()}",
                loc,
            )


# ----------------------------------------------------------------------------- small sliding of IPS contact pairs
# Discretisations as read_contact_pairing stores them (src/input/read_contact_pairing_.f90:119-135): the last option
# is used.
_DISCRETISATIONS = {
    "DISCRETISATION=ELEMENTMORTAR": "NTS",
    "DISCRETISATION=NTS": "NTS",
    "DISCRETISATION=IPS": "IPS",
    "DISCRETISATION=INTEGRATION-POINT-SURFACE": "IPS",
    "DISCRETISATION=SEGMENTMORTAR": "STS",
    "DISCRETISATION=NTN": "NTN",
}


def _pair_discretisation(kw: Keyword) -> str:
    """Discretisation of a ``*Contact pair`` as numgeo stores it: ``NTS``, ``IPS``, ``STS``, ``NTN`` or ``""``."""
    found = ""
    for token in _opt_text(kw).split(","):
        found = _DISCRETISATIONS.get(token, found)
    return found


def _pair_small_sliding(kw: Keyword) -> bool:
    """True if a ``*Contact pair`` asks for small sliding (src/input/read_contact_pairing_.f90:167-180)."""
    small = False
    for token in _opt_text(kw).split(","):
        if token == "SLIDING=SMALL":
            small = True
        elif token == "SLIDING=FINITE":
            small = False
    return small


@rule(
    "NG-CONT-130",
    "error",
    "sliding=small of *Contact pair: IPS (without doublepass and general) or element mortar",
    source="src/input/read_contact_pairing_.f90:253-274 (read_contact_pairing, numgeo-src 1f48283: IPS; lines of "
    "numgeo-src d4f4389)",
)
def small_sliding_pair(ctx: Context) -> Iterator[Finding]:
    for pair in _model_kws(ctx.deck, "*CONTACTPAIR"):
        if not _pair_small_sliding(pair):
            continue
        name = next((v for k, v in pair.options if "INTERACTION" in k and v is not None), None)
        where = f"*Contact pair, interaction={name}: the option sliding=small"
        loc = _loc(pair, "model *Contact pair")
        discretisation = _pair_discretisation(pair)
        if discretisation in ("STS", "NTN"):
            yield f"{where} is available for the discretisations IPS and element mortar only", loc
        if discretisation != "IPS":
            continue
        if _has_option(pair, "DOUBLEPASS"):
            yield (
                f"{where} is not available with doublepass (the reference configuration is kept for the integration "
                "points of the slave surface only)",
                loc,
            )
        if _has_option(pair, "GENERAL"):
            yield f"{where} is not available with general (discretisation=IPS)", loc


class _SurfacePair:
    """One surface pair (data line) of a ``*Contact pair``; the names as numgeo compares them."""

    def __init__(self, kw: Keyword, definition: int, slave: str, master: str) -> None:
        self.kw = kw
        self.definition = definition  # number of the *Contact pair in the deck, from 1
        self.slave = _key(slave)
        self.master = _key(master)
        self.text = f"{slave}, {master}"
        self.ips = _pair_discretisation(kw) == "IPS"
        self.doublepass = _has_option(kw, "DOUBLEPASS")
        #: step (index) from which the pair uses small sliding: 0 with sliding=small of an IPS pair, ``None`` never
        self.small_from: int | None = 0 if self.ips and not self.doublepass and _pair_small_sliding(kw) else None


def _surface_pairs(deck: Deck) -> list[_SurfacePair]:
    """Surface pairs of all ``*Contact pair`` definitions in the order of the deck (none for the option general, whose
    data lines numgeo does not read)."""
    out: list[_SurfacePair] = []
    for n, kw in enumerate(_model_kws(deck, "*CONTACTPAIR"), 1):
        if _has_option(kw, "GENERAL"):
            continue
        out += [_SurfacePair(kw, n, str(r[0]), str(r[1])) for r in kw.data if len(r) >= 2]
    return out


def _sliding_changes(deck: Deck) -> Iterator[tuple[int, Step, Keyword]]:
    """``*Model change`` keywords numgeo reads as changes of contact pairs to small sliding."""
    for i, st, _, kw in _step_items(deck):
        if model_change_branch(kw) == "CONTACTPAIR":
            yield i, st, kw


def _selected_pair(pairs: list[_SurfacePair], row: list[Token]) -> _SurfacePair | None:
    """The surface pair a data line ``slave surface, master surface`` selects, if it is the only one and can be changed
    (src/input/read_model_change_.f90:168-215)."""
    if len(row) != 2:
        return None
    slave, master = _key(str(row[0])), _key(str(row[1]))
    hits = [p for p in pairs if p.slave == slave and p.master == master]
    if len(hits) != 1 or not hits[0].ips or hits[0].doublepass:
        return None
    return hits[0]


def _small_sliding(deck: Deck) -> tuple[list[_SurfacePair], list[tuple[int, Step, Keyword, _SurfacePair, int | None]]]:
    """The surface pairs with the step from which each uses small sliding (``small_from``), and the valid selections
    of ``*Model change, contact pair``: ``(step index, step, keyword, pair, step from which the pair used small sliding
    before)``."""
    pairs = _surface_pairs(deck)
    selections: list[tuple[int, Step, Keyword, _SurfacePair, int | None]] = []
    for i, st, kw in _sliding_changes(deck):
        for row in kw.data:
            pair = _selected_pair(pairs, row)
            if pair is None:
                continue
            selections.append((i, st, kw, pair, pair.small_from))
            if pair.small_from is None:
                pair.small_from = i
    return pairs, selections


@rule(
    "NG-CONT-131",
    "error",
    "*Model change, contact pair needs sliding=small and surface pairs of IPS contact pairs in the order of *Contact "
    "pair",
    source="src/input/read_model_change_.f90:100-229 (read_model_change, numgeo-src 1f48283)",
)
def sliding_change(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    changes = list(_sliding_changes(deck))
    if not changes:
        return
    pairs = _surface_pairs(deck)
    surfaces = {s.key for s in deck.mesh.surfaces}
    selected: dict[int, set[int]] = {}
    for i, st, kw in changes:
        where = f"step {st.name}: *Model change, contact pair"
        loc = _sloc(st, kw)
        # the options are compared exactly: contact pair, sliding=small (once)
        small, refused = 0, 0
        for token in _opt_text(kw).split(","):
            if token == "SLIDING=SMALL":
                small += 1
            elif token == "SLIDING=FINITE":
                refused += 1
                yield (
                    f"{where}: sliding=finite is not available (a surface pair with small sliding keeps its reference "
                    "configuration for the rest of the analysis)",
                    loc,
                )
            elif token and token != "CONTACTPAIR":
                refused += 1
                yield (
                    f"{where}: unknown option {token.lower()!r}; numgeo stops (supported is *Model change, contact "
                    "pair, sliding=small)",
                    loc,
                )
        if small != 1 and not refused:
            yield f"{where} requires the option sliding=small (once)", loc
        if not kw.data:
            yield f"{where} needs at least one line 'slave surface, master surface'", loc
        done = selected.setdefault(i, set())
        for r in kw.data:
            if len(r) != 2:
                yield f"{where}: {_row(r)!r} must give one surface pair as 'slave surface, master surface'", loc
                continue
            slave, master = str(r[0]), str(r[1])
            unknown = [n for n in (slave, master) if _key(n) not in surfaces]
            if unknown:
                yield f"{where}: unknown surface {unknown[0]!r}", loc
                continue
            hits = [p for p in pairs if p.slave == _key(slave) and p.master == _key(master)]
            if not hits:
                if any(p.slave == _key(master) and p.master == _key(slave) for p in pairs):
                    yield (
                        f"{where}: no *Contact pair has the slave surface {slave} and the master surface {master}; the "
                        f"pair is defined with {master} as slave and {slave} as master surface (give the surfaces in "
                        "the order of *Contact pair)",
                        loc,
                    )
                else:
                    yield (
                        f"{where}: no *Contact pair has the slave surface {slave} and the master surface {master}",
                        loc,
                    )
                continue
            if len(hits) > 1:
                yield (
                    f"{where}: the surface pair {slave}, {master} is defined in {len(hits)} *Contact pair "
                    "definitions; the selection is ambiguous",
                    loc,
                )
                continue
            pair = hits[0]
            if not pair.ips:
                yield (
                    f"{where}: the surface pair {slave}, {master} does not use discretisation=IPS (the change to small "
                    "sliding is available for IPS contact pairs only)",
                    loc,
                )
                continue
            if pair.doublepass:
                yield (
                    f"{where}: the surface pair {slave}, {master} uses the option doublepass of *Contact pair, which "
                    "is not available with small sliding",
                    loc,
                )
                continue
            if id(pair) in done:
                yield f"{where}: the surface pair {slave}, {master} is selected more than once", loc
            done.add(id(pair))


@rule(
    "NG-CONT-132",
    "error",
    "small sliding of IPS contact pairs cannot be combined with *PFEM remeshing",
    source="src/contacts/contact_.f90:2011-2017 (apply_contact_pair_sliding, numgeo-src 1f48283; lines of d4f4389)",
)
def small_sliding_pfem(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    if not any(k.keyword == "*PFEMREMESHING" for st in deck.steps for k in st.items):
        return
    pairs, _ = _small_sliding(deck)
    for i, st in enumerate(deck.steps):
        remeshing = next((k for k in st.items if k.keyword == "*PFEMREMESHING"), None)
        if remeshing is None:
            continue
        small = [p for p in pairs if p.small_from is not None and p.small_from <= i]
        if small:
            how = (
                "sliding=small of *Contact pair"
                if small[0].small_from == 0 and _pair_small_sliding(small[0].kw)
                else f"*Model change, contact pair in step {deck.steps[small[0].small_from or 0].name}"
            )
            yield (
                f"step {st.name}: *PFEM remeshing cannot be combined with small sliding of IPS contact pairs (surface "
                f"pair {small[0].text}: {how}); the reference configuration of the pairs belongs to the mesh",
                _sloc(st, remeshing),
            )


def _surface_faces(deck: Deck, name: str) -> set[tuple[int, str]] | None:
    """Faces ``(element label, face)`` of an element-based surface, ``None`` if they cannot be resolved from the deck
    (node-based surface, unknown surface or set, set queries)."""
    try:
        s = deck.mesh.surface(name)
    except KeyError:
        return None
    if s.type != "element":
        return None
    faces: set[tuple[int, str]] = set()
    for r in s.rows:
        if len(r) < 2:
            return None
        members = _elset_members(deck, r[0])
        if members is None:
            return None
        faces |= {(e, _key(r[1])) for e in members}
    return faces


@rule(
    "NG-CONT-133",
    "error",
    "a face in the slave surfaces of several IPS surface pairs needs the same sliding formulation in all of them",
    source="src/contacts/contact_.f90:2020-2048,2228-2260 (apply_contact_pair_sliding, ambiguous_face, numgeo-src "
    "1f48283; lines of d4f4389)",
)
def small_sliding_shared_faces(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    pairs, _ = _small_sliding(deck)
    ips = [p for p in pairs if p.ips]
    if not any(p.small_from is not None for p in ips):
        return
    faces: dict[str, set[tuple[int, str]] | None] = {}

    def shared(a: _SurfacePair, b: _SurfacePair) -> bool:
        if a.slave == b.slave:
            return True
        for p in (a, b):
            if p.slave not in faces:
                faces[p.slave] = _surface_faces(deck, p.slave)
        fa, fb = faces[a.slave], faces[b.slave]
        return fa is not None and fb is not None and bool(fa & fb)

    for a in ips:
        if a.small_from is None:
            continue
        for b in ips:
            # b still uses finite sliding in the step in which a starts with small sliding
            if b is a or (b.small_from is not None and b.small_from <= a.small_from) or not shared(a, b):
                continue
            since = (
                "from the first step on"
                if a.small_from == 0 and _pair_small_sliding(a.kw)
                else f"from step {deck.steps[a.small_from].name} on"
            )
            yield (
                f"IPS surface pair {a.text} uses small sliding {since}, the surface pair {b.text} finite sliding, and "
                "their slave surfaces share faces: an integration point has one sliding formulation (change both pairs "
                "in the same step with *Model change, contact pair, sliding=small or define both with sliding=small)",
                _loc(a.kw, "model *Contact pair"),
            )


@rule(
    "NG-CONT-134",
    "warning",
    "*Model change, contact pair of a surface pair that already uses small sliding keeps its reference",
    source="src/contacts/contact_.f90:1979-1992 (apply_contact_pair_sliding, numgeo-src 1f48283; lines of d4f4389)",
)
def sliding_change_repeated(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    _, selections = _small_sliding(deck)
    for i, st, kw, pair, before in selections:
        if before is None or (before == i and not _pair_small_sliding(pair.kw)):
            continue  # (a pair selected twice in one step: NG-CONT-131)
        since = (
            "sliding=small of *Contact pair"
            if before == 0 and _pair_small_sliding(pair.kw)
            else f"since step {deck.steps[before].name}"
        )
        yield (
            f"step {st.name}: *Model change, contact pair: the surface pair {pair.text} already uses small sliding "
            f"({since}); its reference configuration is kept",
            _sloc(st, kw),
        )


# ----------------------------------------------------------------------------- integration points of IPS contact faces
# numgeo-src 38dbaf8 (src/contacts/contact_ips_library_.f90: contact_face_type, contact_face_allowed_ngp,
# contact_face_ngp_message; src/fem/fem_gaussian_interpolation.f90:412: rules of the edges): numgeo
# chooses the integration rule of the faces itself; nigp of *Contact pair selects one of the numbers of points
# allowed for the type of the faces (first number: default without nigp).
_FACE_NGP: dict[str, tuple[int, ...]] = {
    "line2": (*range(2, 13), 20),
    "line3": (*range(3, 13), 20),
    "tri3": (3, 6, 7),
    "tri6": (7, 6),
    "quad4": (4, 9),
    "quad8": (9,),
    "quad9": (9,),
}
_FACE_ELEMENTS = {
    "line2": "linear 2D elements",
    "line3": "quadratic 2D elements",
    "tri3": "4-node tetrahedra",
    "tri6": "10-node tetrahedra",
    "quad4": "8-node hexahedra",
    "quad8": "20-node hexahedra",
    "quad9": "27-node hexahedra",
}


def _face_type(shape: str, interpolation: str) -> str:
    """Type of the contact faces of an element (contact_face_type): ``line2``/``line3`` for triangles and
    quadrilaterals, ``tri3``/``tri6`` for tetrahedra, ``quad4``/``quad8``/``quad9`` for hexahedra, ``""`` else."""
    table = {
        "triangular": {"linear": "line2", "quadratic": "line3"},
        "rectangular": {"linear": "line2", "quadratic": "line3"},
        "tetrahedral": {"linear": "tri3", "quadratic": "tri6"},
        "hexahedral": {"linear": "quad4", "quadratic": "quad8", "bi-quadratic": "quad9"},
    }
    return table.get(shape.lower(), {}).get(interpolation.lower(), "")


def _surface_face_types(ctx: Context, name: str) -> list[str] | None:
    """Face types of the elements of an element-based surface, each once, in the order of the surface rows;
    ``None`` if they cannot be resolved from the deck (node-based or unknown surface, set queries, unknown
    element types). 20-node hexahedra count as 27-node ones if numgeo converts them (bi-quadratic)."""
    deck = ctx.deck
    try:
        s = deck.mesh.surface(name)
    except KeyError:
        return None
    if s.type == "node":
        return None
    converted = any(_key(k) in ("BI-QUADRATIC", "P-REFINEMENT") for b in deck.mesh.blocks for k, _ in b.options) or any(
        _key(b.type) in _C3D20 for b in deck.mesh.blocks
    )
    types: list[str] = []
    for r in s.rows:
        if len(r) < 2:
            return None
        members = _elset_members(deck, r[0])
        if members is None:
            return None
        for b in deck.mesh.blocks:
            if not np.isin(b.labels, list(members)).any():
                continue
            e = _etype(ctx, b.type)
            if e is None:
                return None
            face = _face_type(e.shape, e.interpolation)
            if face == "quad8" and converted:
                face = "quad9"
            if face and face not in types:
                types.append(face)
    return types


def _nigp_message(ngp: int, faces: list[str], pair: str) -> str:
    """Message of numgeo for nigp=``ngp`` of a pair with the face types ``faces``, ``""`` if the number is allowed
    (contact_face_ngp_message)."""
    if not faces:
        return ""
    common = [n for n in sorted(_FACE_NGP[faces[0]]) if all(n in _FACE_NGP[f] for f in faces[1:])]
    if ngp in common:
        return ""
    if not common:
        return (
            f"nigp={ngp} of the contact pair {pair}: the pair has faces of tetrahedra and of hexahedra, for which no "
            "number of integration points is allowed in common; leave nigp out"
        )
    face = next(f for f in faces if ngp not in _FACE_NGP[f])
    return (
        f"nigp={ngp} of the contact pair {pair} is not allowed for the faces of {_FACE_ELEMENTS[face]}; allowed: "
        f"{', '.join(str(n) for n in common)}"
    )


@rule(
    "NG-CONT-135",
    "error",
    "*Contact integration is removed: numgeo chooses the integration of the contact faces itself",
    source="src/input/read_input.f90:428-431 (read_input_file, *CONTACTINTEGRATION; numgeo-src d4f4389)",
)
def contact_integration(ctx: Context) -> Iterator[Finding]:
    for kw in _model_kws(ctx.deck, "*CONTACTINTEGRATION"):
        yield (
            "*Contact integration is not read any more: numgeo chooses the integration of the contact faces itself "
            "(remove the keyword; nigp of *Contact pair selects the number of integration points)",
            _loc(kw, "model *Contact integration"),
        )


def _pair_tokens(kw: Keyword) -> list[str]:
    return [t for t in _opt_text(kw).split(",") if t]


def _pair_ngp(kw: Keyword) -> str | None:
    """Value text of the option nigp (ngp) of a *Contact pair, ``None`` without it (read_contact_pairing_.f90:148)."""
    found = None
    for t in _pair_tokens(kw):
        name, _, value = t.partition("=")
        if name in ("NIGP", "NGP"):
            found = value
    return found


# Numbers of integration points allowed for any face type of a 2D or 3D analysis (surfaces not resolved)
_NGP_OF_DIMENSION = {
    2: tuple(sorted(set(_FACE_NGP["line2"]) | set(_FACE_NGP["line3"]))),
    3: tuple(sorted({n for f in ("tri3", "tri6", "quad4", "quad8", "quad9") for n in _FACE_NGP[f]})),
}


@rule(
    "NG-CONT-136",
    "error",
    "*Contact pair: integration= removed; nigp: IPS, a number allowed for the faces of both surfaces (2D and 3D)",
    source="src/input/read_contact_pairing_.f90:109-115,153-161,276-285 (read_contact_pairing: INTEGRATION=, NIGP); "
    "src/contacts/contact_.f90:4313-4333 (initialize_contact_pair); src/contacts/contact_ips_library_.f90:509-667 "
    "(contact_face_type, contact_face_allowed_ngp, contact_face_ngp_message); numgeo-src d4f4389",
)
def pair_integration(ctx: Context) -> Iterator[Finding]:
    nd = _ndim(ctx)
    for kw in _model_kws(ctx.deck, "*CONTACTPAIR"):
        loc = _loc(kw, "model *Contact pair")
        if any(t.startswith("INTEGRATION=") for t in _pair_tokens(kw)):
            yield (
                "*Contact pair: the option integration= is not read any more: numgeo chooses the integration of the "
                "contact faces itself (nigp selects the number of integration points)",
                loc,
            )
        ngp = _pair_ngp(kw)
        if ngp is None:
            continue
        if not is_real_token(ngp):
            yield f"*Contact pair: the number of integration points nigp={ngp.lower()} is not a number", loc
            continue
        ips = _pair_discretisation(kw) == "IPS"
        if not ips:
            if nd == 3:
                yield "*Contact pair: the option nigp is only available for discretisation=IPS in 3D analyses", loc
            continue
        if not is_int_token(ngp) or int(ngp) < 1:
            yield f"*Contact pair: the number of integration points nigp={ngp} is not a positive integer", loc
            continue
        n = int(ngp)
        for r in kw.data:
            if len(r) < 2:
                continue
            pair = f"{r[0]}, {r[1]}"
            slave, master = _surface_face_types(ctx, str(r[0])), _surface_face_types(ctx, str(r[1]))
            if slave is None or master is None:
                allowed = _NGP_OF_DIMENSION[nd]
                if n not in allowed:
                    yield (
                        f"nigp={n} of the contact pair {pair} is not allowed for the faces of any element type of a "
                        f"{nd}D analysis; allowed: {', '.join(str(k) for k in allowed)}",
                        loc,
                    )
                continue
            faces = slave + [f for f in master if f not in slave]
            message = _nigp_message(n, faces, pair)
            if message:
                yield message, loc


def _pair_allocation(kw: Keyword) -> list[str]:
    """Values of the option allocation= of a *Contact pair as numgeo reads them (upper case, ``""`` without value)."""
    return [t[len("ALLOCATION=") :] for t in _pair_tokens(kw) if t.startswith("ALLOCATION=")]


@rule(
    "NG-CONT-137",
    "error",
    "*Contact pair, allocation=nearest|all|<radius>: IPS only, the radius a number >= 0",
    source="src/input/read_contact_pairing_.f90:195-224,233-237 (read_contact_pairing; numgeo-src 03d9a10, lines of "
    "numgeo-src d4f4389)",
)
def pair_allocation(ctx: Context) -> Iterator[Finding]:
    for kw in _model_kws(ctx.deck, "*CONTACTPAIR"):
        values = _pair_allocation(kw)
        if not values:
            continue
        loc = _loc(kw, "model *Contact pair")
        for value in values:
            if value in ("NEAREST", "ALL"):
                continue
            if value == "":
                yield (
                    "*Contact pair: the option allocation requires a value: nearest, all or a radius (number >= 0)",
                    loc,
                )
                continue
            d = _num(value)
            if d is None:
                yield (
                    f"*Contact pair: the value {value.lower()!r} of the option allocation is not valid; possible "
                    "values: nearest, all or a radius (number >= 0)",
                    loc,
                )
            elif d < 0.0:
                yield f"*Contact pair: the radius {value} of the option allocation must not be negative", loc
        if _pair_discretisation(kw) != "IPS":
            yield "*Contact pair: the option allocation is only available for discretisation=IPS", loc


def _allocation_rank(kw: Keyword) -> tuple[int, float]:
    """Width of the allocation of an IPS pair as merge_allocation orders it: nearest < radius < all."""
    values = _pair_allocation(kw)
    value = values[-1] if values else "NEAREST"
    if value == "ALL":
        return (2, 0.0)
    d = _num(value) if value not in ("", "NEAREST") else None
    return (1, d) if d is not None else (0, 0.0)


@rule(
    "NG-CONT-139",
    "warning",
    "merged IPS contact pairs with different options allocation use the widest",
    source="src/contacts/contact_.f90:2494-2561 (merge_allocation, numgeo-src 03d9a10; lines of numgeo-src d4f4389)",
)
def merged_pairs_allocation(ctx: Context) -> Iterator[Finding]:
    if not any(_pair_allocation(kw) for kw in _model_kws(ctx.deck, "*CONTACTPAIR")):
        return
    for first, pair in _merged_ips_pairs(ctx.deck) or ():
        a, b = _allocation_rank(first[0]), _allocation_rank(pair[0])
        if a != b:
            yield (
                f"IPS contact pair {pair[1]}, {pair[2]} shares slave nodes with the pair {first[1]}, {first[2]} and is "
                "merged into it, but has another option allocation; the merged pair uses the widest (all before the "
                "largest radius before nearest)",
                _loc(pair[0], "model *Contact pair"),
            )


# ----------------------------------------------------------------------------- beams and shells in contact pairs
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
#
# author: Jan Machacek
# date: 23.12.2026
#
# numgeo builds the contact in the first step and again after each removal or activation of elements (*Model change),
# from the faces of the active elements (src/contacts/contact_.f90, numgeo-src 38dbaf8). The rules NG-CONT-140 to
# NG-CONT-145 follow this for every such step.
#
# History
# 23.12.2026, J. Machacek - Initial version
#
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
_PLANE_BEAMS = ("U2-BEAM", "U3-BEAM")
# local nodes of the faces of beams (src/fem/fem_element_faces.f90:77-85): both ends, a mid node last
_BEAM_FACES = {"F1": (0, 1, 2), "S1": (0, 1, 2), "F2": (1, 0, 2), "S2": (1, 0, 2)}
# face 1 of tetrahedra with the normal outwards, as positions in the face table
# (src/contacts/contact_ips_library_.f90:2771-2775, get_local_node_indices_of_contact_element_3D)
_TETRAHEDRON_FACE_1 = {3: [1, 0, 2], 6: [1, 0, 2, 3, 5, 4]}

_Array = np.ndarray[Any, np.dtype[np.float64]]


class _ContactFace(NamedTuple):
    """One face of an element-based surface; ``kind`` is ``beam`` (U2-BEAM, U3-BEAM), ``shell`` or empty."""

    element: int
    face: int
    nodes: tuple[int, ...]
    kind: str


def _contact_faces(ctx: Context, name: str) -> list[_ContactFace] | None:
    """Faces of an element-based surface in the order of its lines, ``None`` if they cannot be resolved from the deck
    (node-based or unknown surface, set queries, faces the element does not have)."""
    from pynumgeo.mesh.topology import face_connectivity, face_number

    deck = ctx.deck
    try:
        s = deck.mesh.surface(name)
    except KeyError:
        return None
    if s.type != "element":
        return None
    out: list[_ContactFace] = []
    for r in s.rows:
        members = _elset_members(deck, r[0]) if len(r) == 2 else None
        if members is None:
            return None
        for b in deck.mesh.blocks:
            mask = np.isin(b.labels, list(members))
            if not mask.any():
                continue
            canonical = _canon(ctx, b.type)
            kind = "beam" if canonical in _PLANE_BEAMS else "shell" if canonical.endswith("-SHELL") else ""
            try:
                if kind == "beam":
                    nodes = b.connectivity[mask][:, list(_BEAM_FACES[_key(r[1])][: b.connectivity.shape[1]])]
                else:
                    nodes = face_connectivity(b.type, b.connectivity[mask], r[1])
                number = face_number(r[1])
                if number == 1 and ctx.catalogue.element_type(b.type).shape == "tetrahedral":
                    nodes = nodes[:, _TETRAHEDRON_FACE_1[nodes.shape[1]]]
            except (KeyError, ValueError):
                return None
            out += [
                _ContactFace(int(e), number, tuple(n), kind)
                for e, n in zip(b.labels[mask].tolist(), nodes.tolist(), strict=True)
            ]
    return out


def _contact_states(deck: Deck) -> list[set[int]]:
    """Elements that are removed when numgeo builds the contact: in the first step and in every step with *Model change,
    remove or add. The list ends before a step whose element sets cannot be resolved from the deck."""
    return [removed for i, (_, changed, removed) in enumerate(_removed_elements(deck)) if changed or i == 0]


class _ContactSurface:
    """Active faces and nodes of a surface; numgeo adds the faces of merged pairs to them."""

    def __init__(self, faces: Iterable[_ContactFace]) -> None:
        self.faces = list(faces)
        self.nodes = {n for f in self.faces for n in f.nodes}

    def has(self, kind: str) -> bool:
        """has_beam_faces, has_shell_faces (src/contacts/contact_.f90:1067-1110)."""
        return any(f.kind == kind for f in self.faces)

    def merge(self, other: _ContactSurface) -> None:
        known = {(f.element, f.face) for f in self.faces}
        self.faces += [f for f in other.faces if (f.element, f.face) not in known]
        self.nodes |= other.nodes

    def repeated(self) -> _ContactFace | None:
        """A face of a beam or shell element that is in the surface more than once."""
        seen: set[int] = set()
        for f in self.faces:
            if f.kind and f.element in seen:
                return f
            seen.add(f.element)
        return None


def _beam_side(slave: list[_ContactFace], master: list[_ContactFace], xyz: dict[int, _Array]) -> str:
    """check_beam_master_side (src/contacts/contact_.f90:1117-1149): a slave edge and a beam face on one line that run
    in the same direction."""
    a = np.array([xyz[f.nodes[0]][:2] for f in slave])
    b = np.array([xyz[f.nodes[1]][:2] for f in slave])
    for f in master:
        x = xyz[f.nodes[0]][:2]
        t = xyz[f.nodes[1]][:2] - x
        length = float(np.linalg.norm(t))
        if length <= np.finfo(np.float64).tiny:
            continue
        t = t / length
        da, db = a - x, b - x
        tol = 1.0e-6 * np.maximum(length, np.linalg.norm(b - a, axis=1))
        away = ((b - a) @ t > tol) & (db @ t > tol) & (da @ t < length - tol)
        away &= np.abs(t[0] * da[:, 1] - t[1] * da[:, 0]) <= tol
        away &= np.abs(t[0] * db[:, 1] - t[1] * db[:, 0]) <= tol
        if away.any():
            return (
                f"the face F{f.face} of beam element {f.element} faces away from the slave surface (element "
                f"{slave[int(np.argmax(away))].element}); use the other face (F1, F2) of this element"
            )
    return ""


class _FacePlane:
    """Corner nodes, centre, unit normal and radius of a face in 3D (face_plane, inside_face)."""

    def __init__(self, face: _ContactFace, xyz: dict[int, _Array]) -> None:
        self.corners = np.array([xyz[n] for n in face.nodes[: 3 if len(face.nodes) in (3, 6) else 4]])
        c = self.corners
        self.centre = c.mean(axis=0)
        normal = np.cross(c[1] - c[0], c[2] - c[0]) if len(c) == 3 else np.cross(c[2] - c[0], c[3] - c[1])
        length = float(np.linalg.norm(normal))
        self.normal = normal / length if length > 0.0 else np.zeros(3)
        self.radius = float(np.linalg.norm(c - self.centre, axis=1).max())

    def contains(self, point: _Array) -> bool:
        """The point projects into the face."""
        edges = np.roll(self.corners, -1, axis=0) - self.corners
        side = np.cross(edges, point - self.corners) @ self.normal
        return bool(np.all(side >= -1.0e-6 * np.linalg.norm(edges, axis=1) * self.radius))


def _shell_side(slave: list[_ContactFace], master: list[_ContactFace], xyz: dict[int, _Array]) -> str:
    """check_shell_master_side (src/contacts/contact_.f90:1259-1437): slave faces behind the chosen shell faces."""
    planes = [_FacePlane(f, xyz) for f in master]
    centres = np.array([p.centre for p in planes])
    normals = np.array([p.normal for p in planes])
    radii = np.array([p.radius for p in planes])
    behind = facing = 0
    lost: list[tuple[_ContactFace, _ContactFace]] = []
    for f in slave:
        s = _FacePlane(f, xyz)
        near = np.flatnonzero(np.linalg.norm(centres - s.centre, axis=1) <= s.radius + radii)
        alignment = normals[near] @ s.normal
        faced, rear = bool((alignment < -0.1).any()), bool((alignment > 0.1).any())
        facing += faced
        behind += rear and not faced
        if not rear:
            continue
        first: _ContactFace | None = None
        for point in (s.centre, *(0.5 * (s.centre + s.corners))):
            hits = [
                (int(im), float(al))
                for im, al in zip(near, alignment, strict=True)
                if abs(al) > 0.1 and planes[im].contains(point)
            ]
            if any(al < 0.0 for _, al in hits):
                continue
            for im, _ in hits:
                depth = float((point - centres[im]) @ normals[im])
                if master[im].kind == "shell" and depth <= 1.0e-3 * (s.radius + radii[im]):
                    first = first or master[im]
        if first is not None:
            lost.append((f, first))
    if not facing:
        if not behind:
            return ""
        return (
            f"the slave surface lies behind the chosen face of the shell elements ({behind} faces at the master, none "
            "facing it) and never comes into contact; use the other face of the shell elements (F2 instead of F1 or "
            "vice versa)"
        )
    if not lost:
        return ""
    return (
        f"{len(lost)} of {len(slave)} slave faces lie behind the chosen face of a shell element and would pass through "
        f"it (first: face of element {lost[0][0].element} behind shell element {lost[0][1].element}); the chosen faces "
        "are not on the same side of the wall or the slave surface lies on both sides (a surface can take F1 of some "
        "and F2 of other elements)"
    )


class _StructuralContact:
    """Contact pairs with beam or shell surfaces as numgeo builds them: findings by rule id, each once."""

    def __init__(self, ctx: Context) -> None:
        self.found: dict[str, dict[tuple[str, str], None]] = {}
        deck = ctx.deck
        pairs = _surface_pairs(deck)
        if not pairs or not any(self.structural(_canon(ctx, b.type)) for b in deck.mesh.blocks):
            return
        surfaces = {name: _contact_faces(ctx, name) for p in pairs for name in (p.slave, p.master)}
        known = {name: faces for name, faces in surfaces.items() if faces is not None}
        if not any(f.kind for faces in known.values() for f in faces):
            return
        wanted = {n for faces in known.values() for f in faces for n in f.nodes}
        mask = np.isin(deck.mesh.node_labels, list(wanted))
        coords = deck.mesh.coords
        self.xyz: dict[int, _Array] = dict(zip(deck.mesh.node_labels[mask].tolist(), coords[mask], strict=True))
        self.located = len(self.xyz) == len(wanted) and coords.shape[1] >= _ndim(ctx)
        self.gaps = {_key(kw.option("NAME")) for kw in _interactions(deck) if _water_gap(kw) is not None}
        for removed in _contact_states(deck):
            active = {k: _ContactSurface(f for f in v if f.element not in removed) for k, v in known.items()}
            # a pair without active faces on one side is deactivated (deactivate_empty_surface_pairs)
            live = [p for p in pairs if all(n not in active or active[n].faces for n in (p.slave, p.master))]
            # numgeo merges pairs that share nodes: without all surfaces the result is not known
            if self.roles(live, active) and len(known) == len(surfaces):
                self.build(live, active)

    @staticmethod
    def structural(canonical: str) -> bool:
        return canonical in _PLANE_BEAMS or canonical.endswith("-SHELL")

    def add(self, rule_id: str, message: str, pair: _SurfacePair) -> None:
        self.found.setdefault(rule_id, {})[(message, _loc(pair.kw, "model *Contact pair"))] = None

    def roles(self, pairs: list[_SurfacePair], surfaces: dict[str, _ContactSurface]) -> bool:
        """check_structural_contact_surfaces (src/contacts/contact_.f90:1162-1236): True without an error."""
        valid = True
        for p in pairs:
            for name, role in ((p.slave, "slave"), (p.master, "master")):
                for kind in ("beam", "shell"):
                    if name not in surfaces or not surfaces[name].has(kind):
                        continue
                    wrong = [
                        text
                        for text, applies in (
                            (f"the {kind} surface is the slave surface", role == "slave"),
                            ("the discretisation is not IPS", not p.ips),
                            ("the pair uses doublepass", p.doublepass),
                        )
                        if applies
                    ]
                    if wrong:
                        valid = False
                        self.add(
                            "NG-CONT-140",
                            f"*Contact pair {p.text}: {' and '.join(wrong)}; a {kind} surface can only be the master "
                            "of an IPS pair without doublepass (give the soil surface first, the face F1 or F2 of the "
                            f"{kind} second)",
                            p,
                        )
                    if kind == "shell" and _key(p.kw.option("INTERACTION")) in self.gaps:
                        valid = False
                        self.add(
                            "NG-CONT-141",
                            f"*Contact pair {p.text}: the interaction {p.kw.option('INTERACTION')} has the option "
                            "water-filled gap, which needs continuum surfaces; shells have no pore water pressure",
                            p,
                        )
        return valid

    def build(self, pairs: list[_SurfacePair], surfaces: dict[str, _ContactSurface]) -> None:
        """initialize_contact_pair (src/contacts/contact_.f90:3931-4490): merge the pairs that share nodes into the
        first of them, then check the elements and the side of its beam and shell faces."""
        rows: dict[int, list[_SurfacePair]] = {}
        for p in pairs:
            rows.setdefault(p.definition, []).append(p)
        for n, own in rows.items():
            for p in own:
                for later in [k for k in rows if k > n]:
                    for q in reversed(list(rows[later])):
                        if self.taken_over(p, q, own, surfaces):
                            rows[later].remove(q)
                if p.ips:
                    self.check(p, surfaces)

    def taken_over(
        self, p: _SurfacePair, q: _SurfacePair, own: list[_SurfacePair], surfaces: dict[str, _ContactSurface]
    ) -> bool:
        """check_overlapping_nodes (src/contacts/contact_.f90:2656-2913): True if the pair ``q`` of a later *Contact
        pair is merged into ``p`` or refused."""
        slave, master, slave_q, master_q = (surfaces[k] for k in (p.slave, p.master, q.slave, q.master))
        common = len(slave.nodes & slave_q.nodes)
        if master.has("beam") and master_q.has("beam"):
            if p.master == q.master or p.slave == q.slave:
                same = "beam master" if p.master == q.master else "slave"
                self.add(
                    "NG-CONT-143",
                    f"the contact pairs {p.text} and {q.text} use the same {same} surface; define separate slave and "
                    "beam master surfaces for each IPS pair (F1 for one side of the beam, F2 for the other)",
                    q,
                )
                return True
            if common <= 1:  # a common soil node, e.g. at the toe of the wall
                return False
        if p.ips and common and not master.nodes & master_q.nodes:
            others = [o for o in own if o.master != p.master]
            if any(
                surfaces[o.master].nodes & master_q.nodes and surfaces[o.slave].nodes & slave_q.nodes for o in others
            ):
                return False  # another line of the pair continues both surfaces
        if common:
            slave.merge(slave_q)
            master.merge(master_q)
            return True
        shells = all(f.kind == "shell" for s in (master, master_q) for f in s.faces)
        if shells and p.master == q.master:
            self.add(
                "NG-CONT-143",
                f"the contact pairs {p.text} and {q.text} use the same shell master surface with different slave "
                "surfaces; define one master surface per contact pair (the surfaces may contain the same shell faces)",
                q,
            )
            return True
        return False

    def check(self, p: _SurfacePair, surfaces: dict[str, _ContactSurface]) -> None:
        slave, master = surfaces[p.slave], surfaces[p.master]
        twice = slave.repeated() or master.repeated()
        if twice is not None:
            self.add(
                "NG-CONT-144",
                f"*Contact pair {p.text}: {twice.kind} element {twice.element} is more than once in one contact "
                "surface (also through pairs that are merged because their slave surfaces share nodes); define "
                "separate master surfaces for F1 and F2 and slave surfaces without common nodes on the two sides",
                p,
            )
            return
        if not self.located:
            return
        for kind, side in (("beam", _beam_side), ("shell", _shell_side)):
            message = side(slave.faces, master.faces, self.xyz) if master.has(kind) else ""
            if message:
                self.add("NG-CONT-145", f"*Contact pair {p.text}: {message}", p)


def _structural_contact(ctx: Context, rule_id: str) -> Iterator[Finding]:
    if "structural_contact" not in ctx.memo:
        ctx.memo["structural_contact"] = _StructuralContact(ctx)
    yield from ctx.memo["structural_contact"].found.get(rule_id, ())


@rule(
    "NG-CONT-140",
    "error",
    "a beam or shell surface can only be the master of an IPS contact pair without doublepass",
    source="src/contacts/contact_.f90:1186-1212 (check_structural_contact_surfaces, numgeo-src 38dbaf8)",
)
def structural_master(ctx: Context) -> Iterator[Finding]:
    yield from _structural_contact(ctx, "NG-CONT-140")


@rule(
    "NG-CONT-141",
    "error",
    "the option water-filled gap is not available with shell surfaces",
    source="src/contacts/contact_.f90:1218-1222 (check_structural_contact_surfaces, numgeo-src 38dbaf8)",
)
def structural_water_gap(ctx: Context) -> Iterator[Finding]:
    yield from _structural_contact(ctx, "NG-CONT-141")


@rule(
    "NG-CONT-142",
    "error",
    "surfaces of a model with contact take only the faces F1 and F2 of plane beams from line elements",
    source="src/contacts/contact_.f90:770-780 (construct_connected_surface_nodes, numgeo-src 38dbaf8)",
)
def line_element_faces(ctx: Context) -> Iterator[Finding]:
    deck = ctx.deck
    lines = [b for b in deck.mesh.blocks if (e := _etype(ctx, b.type)) is not None and e.shape == "beam"]
    if not lines or not _model_kws(deck, "*CONTACTPAIR"):
        return
    states = _contact_states(deck)
    plane = _ndim(ctx) == 2
    for s in deck.mesh.surfaces:  # numgeo collects the faces of all surfaces, also of those that carry loads only
        if s.type != "element":
            continue
        for r in s.rows:
            members = _elset_members(deck, r[0]) if len(r) == 2 else None
            for b in lines if members else ():
                if plane and _canon(ctx, b.type) in _PLANE_BEAMS and _key(r[1]) in _BEAM_FACES:
                    continue
                hit = [e for e in b.labels.tolist() if e in (members or ()) and any(e not in x for x in states)]
                if hit:
                    yield (
                        f"surface {s.name}: face {r[1]} of {b.type.lower()} element {hit[0]}; in a model with contact "
                        "pairs numgeo accepts only the faces F1 and F2 of the plane beams u2-beam and u3-beam",
                        f"surface {s.name}",
                    )


@rule(
    "NG-CONT-143",
    "error",
    "each contact pair needs its own beam or shell master surface",
    source="src/contacts/contact_.f90:2684-2693,2786-2796 (check_overlapping_nodes, numgeo-src 38dbaf8)",
)
def structural_master_shared(ctx: Context) -> Iterator[Finding]:
    yield from _structural_contact(ctx, "NG-CONT-143")


@rule(
    "NG-CONT-144",
    "error",
    "a beam or shell element can be in a contact surface only once",
    source="src/contacts/contact_.f90:4364-4377 (initialize_contact_pair, numgeo-src 38dbaf8)",
)
def structural_element_repeated(ctx: Context) -> Iterator[Finding]:
    yield from _structural_contact(ctx, "NG-CONT-144")


@rule(
    "NG-CONT-145",
    "error",
    "the slave surface must lie in front of the chosen face of the beam or shell master",
    source="src/contacts/contact_.f90:1125-1148,1295-1370 (check_beam_master_side, check_shell_master_side, "
    "numgeo-src 38dbaf8)",
)
def structural_master_side(ctx: Context) -> Iterator[Finding]:
    yield from _structural_contact(ctx, "NG-CONT-145")


# ============================================================================= output
def _outputs(deck: Deck) -> Iterator[tuple[Step, Keyword]]:
    for _, st, _, kw in _step_items(deck):
        if kw.keyword == "*OUTPUT":
            yield st, kw


@rule(
    "NG-OUT-101",
    "error",
    "pa print output needs nodes with a pore-air dof",
    source="src/output/print_type.f90:748-756 (print_get_output_array_node)",
)
def print_pa(ctx: Context) -> Iterator[Finding]:
    dofs: dict[int, set[str]] | None = None
    for st, kw in _outputs(ctx.deck):
        if output_type(kw) != "print":
            continue
        for c in kw.children:
            if c.keyword != "*NODEOUTPUT" or not c.data or "PA" not in {_key(str(t)) for t in c.data[0]}:
                continue
            nset = c.option("NSET")
            if nset is None:
                continue
            dofs = dofs if dofs is not None else _node_dofs(ctx)
            miss = _missing_dof(ctx, dofs, nset, "PA")
            if miss:
                yield (
                    f"step {st.name}: print output pa for {nset}: {miss} node(s) have no pore-air dof "
                    "(numgeo does not check it)",
                    _sloc(st, c),
                )


@rule(
    "NG-OUT-102",
    "error",
    "*Frequency: a positive integer and the option first increment",
    source="src/input/read_step_.f90:2013-2024,2169-2178,2434-2443,4848-4892 (read_step, read_output_frequency)",
)
def output_frequency(ctx: Context) -> Iterator[Finding]:
    for st, kw in _outputs(ctx.deck):
        for c in kw.children:
            if c.keyword != "*FREQUENCY":
                continue
            if c.value is None or not is_int_token(c.value) or int(c.value) < 1:
                yield (
                    f"step {st.name}: *Frequency needs =<positive integer>, got {line_text(c).lower()!r}",
                    _sloc(st, c),
                )
            for name, value in c.options:
                if _key(name) != "FIRSTINCREMENT" or value is not None:
                    yield (
                        f"step {st.name}: unknown option of *Frequency in {line_text(c).lower()!r}; "
                        "the only option is first increment, numgeo stops at others",
                        _sloc(st, c),
                    )


@rule(
    "NG-OUT-103",
    "error",
    "*Output, field, vtk, hdf5 is not supported",
    source="src/input/read_step_.f90:1973-1977 (read_step)",
)
def vtk_hdf5(ctx: Context) -> Iterator[Finding]:
    for st, kw in _outputs(ctx.deck):
        t = _opt_text(kw)
        if output_type(kw) == "field" and "GID" not in t and "HDF5" in t and "ASCII" not in t and "BINARY" not in t:
            yield (
                f"step {st.name}: *Output, field with vtk (or no format) and hdf5 is not supported (numgeo "
                "accepts it without a message)",
                _sloc(st, kw),
            )


@rule(
    "NG-OUT-104",
    "warning",
    "*Output, user element output replaces the user subroutines of the initial state",
    source="src/output/user_type.f90:229,258,365-398",
)
def user_output_files(ctx: Context) -> Iterator[Finding]:
    for st, kw in _outputs(ctx.deck):
        if output_type(kw) == "user" and any(c.keyword == "*ELEMENTOUTPUT" for c in kw.children):
            yield (
                f"step {st.name}: *Output, user element output replaces user_initial_stress.f90 "
                "(variables s, s_igp) and user_initial_state_variables.f90 (statev<n>) in the job folder",
                _sloc(st, kw),
            )


_USER_VARIABLES = {
    "*NODEOUTPUT": frozenset({"U", "V", "A", "PW", "PA", "TEMP", "DTEMP", "TEMP_RATE", "RFL"}),
    "*ELEMENTOUTPUT": frozenset({"S", "S_IGP"}),
}


# 23.12.2026, J. Machacek - Initial version
@rule(
    "NG-OUT-106",
    "error",
    "*Output, user writes only a few variables",
    source="src/output/user_type.f90:345-361,436-450",
)
def user_output_variables(ctx: Context) -> Iterator[Finding]:
    for st, kw in _outputs(ctx.deck):
        if output_type(kw) != "user":
            continue
        for c in kw.children:
            known = _USER_VARIABLES.get(c.keyword)
            if known is None:
                continue
            element = c.keyword == "*ELEMENTOUTPUT"
            for v in (_key(str(t)) for r in c.data for t in r):
                if v in known or (element and re.fullmatch(r"STATEV\d+", v)):
                    continue
                names = ", ".join(sorted(n.lower() for n in known)) + (", statev<number>" if element else "")
                yield (
                    f"step {st.name}: the output variable {v.lower()} is not available in "
                    f"{display(ctx.catalogue, c.keyword)} of *Output, user (one of {names})",
                    _sloc(st, c),
                )


@rule(
    "NG-OUT-105",
    "error",
    "contact_sdv and contact_diagnostic are not available with IPS contact pairs",
    source="src/input/read_input.f90:610,820-888 (check_ips_contact_output)",
)
def ips_contact_output(ctx: Context) -> Iterator[Finding]:
    pair = next((kw for kw in _model_kws(ctx.deck, "*CONTACTPAIR") if _pair_discretisation(kw) == "IPS"), None)
    if pair is None:
        return
    rows = pair.data[0] if pair.data else []
    surfaces = f" (surfaces {', '.join(str(t) for t in rows[:2])})" if len(rows) >= 2 else ""
    for st, kw in _outputs(ctx.deck):
        kind = output_type(kw)
        cards = ("*NODEOUTPUT", "*ELEMENTOUTPUT") if kind == "field" else ("*NODEOUTPUT",) if kind == "print" else ()
        for c in kw.children:
            if c.keyword not in cards:
                continue
            for v in sorted({_key(str(t)) for r in c.data for t in r} & {"CONTACT_SDV", "CONTACT_DIAGNOSTIC"}):
                yield (
                    f"step {st.name}: the output variable {v.lower()} is not available for contact pairs with "
                    f"discretisation=IPS{surfaces}; remove it from the {display(ctx.catalogue, c.keyword)} of "
                    f"*Output, {kind}",
                    _sloc(st, c),
                )


# (model, parameter position, test, message) of the values numgeo clamps silently.
_CLAMPS = (
    ("BAROTROPIC_ELASTICITY", 4, lambda v: v < 1.0, "p0 < 1 is replaced by 1"),
    ("UNSATURATED_ELASTICITY", 4, lambda v: v < 1.0, "s0 < 1 is replaced by 1"),
    ("MOHR-COULOMB", 6, lambda v: not 25.0 <= v <= 29.5, "theta is clamped to 25..29.5 degrees"),
)


@rule(
    "NG-MAT-128",
    "warning",
    "parameters that numgeo clamps silently",
    source="src/materials/models/material_barotropic_elasticity.f90:68; "
    "src/materials/models/material_unsaturated_elasticity.f90:67; "
    "src/materials/models/material_mohr_coulomb_.f90:1002-1003",
)
def clamped_parameters(ctx: Context) -> Iterator[Finding]:
    for m in ctx.deck.materials:
        p = m.property("*Mechanical")
        if p is None:
            continue
        vals = _flat(p.data)
        for model, pos, test, what in _CLAMPS:
            v = _num(vals[pos - 1]) if _mech(m) == model and len(vals) >= pos else None
            if v is not None and test(v):
                yield (
                    f"material {m.name}: {model.lower()} parameter {pos} = {v:g}: {what} by numgeo",
                    _mloc(m),
                )


def _statev_rows(deck: Deck) -> Iterator[tuple[Keyword, list[Token], str]]:
    """(keyword, row, location) of every row that names a state variable: ``elset, sv_name, ...``."""
    for i, kw, t, sub in _ics(deck):
        if t == "STATEVARIABLES" and sub != "USER":
            for r in kw.data:
                yield kw, r, _loc(kw, f"keywords[{i}]")
    for _, st, _, kw in _step_items(deck):
        if kw.keyword == "*MODIFY":
            for r in kw.data:
                yield kw, r, _sloc(st, kw)


@rule(
    "NG-MAT-129",
    "error",
    "state-variable names without a state-variable index cannot be used",
    source="src/materials/material_library.f90:309,475-479,1084-1087,1106-1109; src/output/output_variables_.f90:66-69",
)
def statev_without_index(ctx: Context) -> Iterator[Finding]:
    # TODO: also bathytropic-elasticity E0 and neo_hooke STRESS_INITIAL*.
    deck = ctx.deck
    section = {_key(s.elset): _key(s.material) for s in deck.sections}
    mats = {_key(m.name): m for m in deck.materials}
    for kw, r, loc in _statev_rows(deck):
        if len(r) < 2:
            continue
        m = mats.get(section.get(_key(str(r[0])), ""))
        if m is None:
            continue
        try:
            spec = ctx.catalogue.material_model(_mech(m))
        except KeyError:
            continue
        index = {_key(str(x.get("name"))): x.get("statev_index") for x in spec.raw.get("statev_names") or ()}
        sv = _key(str(r[1]))
        if sv in index and index[sv] is None:
            yield (
                f"{display(ctx.catalogue, kw.keyword)}: state variable {r[1]} of {spec.name.lower()} has no "
                "state-variable index in numgeo (the name cannot be resolved)",
                loc,
            )


# ----------------------------------------------------------------------------- material assignment from file
_LOWER = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")


def _point_file_name(name: str) -> str:
    """Name of the point file numgeo opens: the line without blanks, lower case (read_solid_section_.f90:150)."""
    return _drop_trailing_comma(_delete_blanks(name)).translate(_LOWER)


class _FromFile:
    """Point file and assignment of one ``*Assign material, from-file`` (shared by NG-MAT-130 to 132)."""

    def __init__(self, ctx: Context, s: Section) -> None:
        self.name = _point_file_name(s.from_file or "")
        p = Path(self.name)
        self.path = p if p.is_absolute() else (ctx.workdir if ctx.workdir is not None else Path.cwd()) / p
        self.points: MaterialPoints | None = None
        self.error: str | None = None
        self.assignment: MaterialAssignment | None = None
        self.unknown: str | None = None  # why the assignment is not known
        if not self.path.is_file():
            hint = "" if self.name == s.from_file else f" (given as {s.from_file!r})"
            self.error = (
                f"the file {self.name!r}{hint} does not exist: {self.path}. numgeo reads the name in lower case and "
                "without blanks, relative to the folder it is started in (validate(..., workdir=...))"
            )
            return
        try:
            self.points = read_material_points(self.path)
        except MaterialPointsError as e:
            self.error = str(e)
            return
        except OSError as e:
            self.error = f"the file {self.path} cannot be read: {e}"
            return
        mesh = ctx.deck.mesh
        try:
            mesh.elset(s.elset)
        except KeyError:
            self.unknown = f"element set {s.elset} is not defined"
            return
        if _elset_members(ctx.deck, s.elset) is None:
            self.unknown = f"the members of element set {s.elset} are evaluated by numgeo"
            return
        order = mesh.elset(s.elset).members.tolist()
        rows: dict[int, tuple[int, int]] = {}
        for ib, b in enumerate(mesh.blocks):
            for ir, lab in enumerate(b.labels.tolist()):
                rows.setdefault(int(lab), (ib, ir))
        elements = []
        for lab in order:
            if int(lab) not in rows:
                self.unknown = f"element {lab} of set {s.elset} is not defined"
                return
            ib, ir = rows[int(lab)]
            elements.append((int(lab), mesh.blocks[ib].connectivity[ir]))
        # mdb%ndim: 3 if one element type is three-dimensional (read_input.f90:157-158, scanning_for_numbers_.f90:217)
        ndim = 2
        for b in mesh.blocks:
            try:
                ndim = max(ndim, ctx.catalogue.element_type(b.type).ndim)
            except KeyError:
                continue
        try:
            self.assignment = assign_materials(self.points, mesh.node_labels, mesh.coords, elements, ndim)
        except KeyError as e:
            self.unknown = str(e).strip("\"'")


def _from_file(ctx: Context) -> Iterator[tuple[int, Section, _FromFile]]:
    for i, s in enumerate(ctx.deck.sections):
        if s.from_file is None:
            continue
        key = f"from-file:{i}"
        if key not in ctx.memo:
            ctx.memo[key] = _FromFile(ctx, s)
        yield i, s, ctx.memo[key]


def _undefined(ctx: Context, f: _FromFile) -> list[str]:
    """Material names of the point file without a *Material (file order)."""
    defined = {upper_ascii(m.name.replace(" ", "")) for m in ctx.deck.materials}
    return [n for n in (f.points.names if f.points is not None else ()) if n not in defined]


@rule(
    "NG-MAT-130",
    "error",
    "*Assign material, from-file needs a point file numgeo can read",
    source="src/input/read_solid_section_.f90:143-157,338-483,767-770 (numgeo-src 60135dc)",
)
def from_file_points(ctx: Context) -> Iterator[Finding]:
    for i, s, f in _from_file(ctx):
        if f.error is not None:
            yield (f"material assignment of {s.elset} from file: {f.error}", s.source or f"sections[{i}]")


@rule(
    "NG-MAT-131",
    "error",
    "materials of a point file assigned to elements must be defined",
    source="src/input/read_solid_section_.f90:618-640 (numgeo-src 60135dc)",
)
def from_file_undefined_used(ctx: Context) -> Iterator[Finding]:
    for i, s, f in _from_file(ctx):
        if f.assignment is None:
            continue
        counts: dict[str, int] = {}
        for n in f.assignment.materials:
            counts[n] = counts.get(n, 0) + 1
        used = [n for n in _undefined(ctx, f) if n in counts]
        if used:
            yield (
                f"material assignment of {s.elset} from {f.name!r}: "
                f"{', '.join(f'{n} ({counts[n]} element(s))' for n in used)} assigned to elements of the set but "
                "not defined (*Material, name=...); numgeo stops",
                s.source or f"sections[{i}]",
            )


@rule(
    "NG-MAT-132",
    "warning",
    "undefined materials of a point file are not assigned to any element",
    source="src/input/read_solid_section_.f90:618-647 (numgeo-src 60135dc)",
)
def from_file_undefined_unused(ctx: Context) -> Iterator[Finding]:
    for i, s, f in _from_file(ctx):
        undefined = _undefined(ctx, f)
        if not undefined:
            continue
        loc = s.source or f"sections[{i}]"
        if f.assignment is None:
            yield (
                f"material assignment of {s.elset} from {f.name!r}: {', '.join(undefined)} not defined "
                f"(*Material, name=...); numgeo stops if one of them is assigned to an element (not checked: "
                f"{f.unknown})",
                loc,
            )
            continue
        unused = [n for n in undefined if n not in f.assignment.used_names()]
        if unused:
            yield (
                f"material assignment of {s.elset} from {f.name!r}: {', '.join(unused)} of the file not defined "
                "(*Material, name=...); not assigned to any element of the set (numgeo warns)",
                loc,
            )
