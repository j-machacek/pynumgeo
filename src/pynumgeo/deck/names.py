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
# 27.10.2026, J. Machacek - Names of interactions; words standing with blanks in a name
# 07.11.2026, J. Machacek - Line numbers of read_interaction_.f90 (numgeo-src of 06.11.2026)
# 15.11.2026, J. Machacek - The word INCLUDE in a name is no longer read as an include (numgeo-src aa15af6)
# 19.11.2026, J. Machacek - Line numbers of read_contact_pairing_.f90 (numgeo-src 1f48283)
# 10.12.2026, J. Machacek - NLGEOM is no longer an option of *Contact pair (numgeo-src 03d9a10); line numbers of
#                           read_contact_pairing_.f90 of numgeo-src d4f4389
# 23.12.2026, J. Machacek - numgeo-src 38dbaf8 compares the names of the options: only ELSET and PHASES in material
#                           names are still misread
# 25.12.2026, J. Machacek - Line numbers of the numgeo source with the groundwater package
# 26.12.2026, J. Machacek - Line numbers of the numgeo source with *Hydraulic evaluation = profile
# 27.12.2026, J. Machacek - Line numbers of numgeo-src 91ee2e9
# 28.12.2026, J. Machacek - Line numbers of numgeo-src c2541c2
# 30.12.2026, J. Machacek - Names compared with ASCII letters in upper case, as in numgeo
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Names that numgeo reads as options, and renaming them throughout a deck.

Since numgeo-src 38dbaf8, numgeo compares the names of the options of a keyword line, so a set may be called
``FindFix``. Two words are still searched in the whole text of a line and must not stand in a material name:

* ``ELSET``: ``*Solid section, material=<name>, elset=<set>`` (``src/input/read_solid_section_.f90:166``);
* ``PHASES``: ``*Material, name=<name>, phases=<n>`` (``src/input/read_material_.f90:193-195``).

:data:`RISKY_WORDS` lists the words per kind of name; :func:`safe_names` renames all such names (and every
reference to them) and returns the mapping. Executables older than numgeo-src 38dbaf8 misread more names (option
words in names of sets, surfaces, amplitudes and interactions).

Examples:
    >>> risky_words("material", "PhasesSand"), risky_words("node set", "FindFix")
    (['PHASES'], [])
    >>> safe_name("material", "PhasesSand")
    'PhsSand'
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterator
from typing import TYPE_CHECKING

from pynumgeo.io.lexer import upper_ascii

if TYPE_CHECKING:  # pragma: no cover
    from pynumgeo.deck.deck import Deck
    from pynumgeo.deck.keyword import Keyword

__all__ = ["RISKY_WORDS", "named_objects", "rename", "risky_words", "safe_name", "safe_names"]

#: Words that numgeo reads as options when they occur in a name, per kind of name.
RISKY_WORDS: dict[str, tuple[str, ...]] = {
    "node set": (),
    "element set": (),
    "surface": (),
    "material": ("ELSET", "PHASES"),
    "amplitude": (),
    "interaction": (),
    "step": (),
}

_SHORT = {"ELSET": "Elst", "PHASES": "Phs"}


def _key(name: str) -> str:
    return upper_ascii(name).replace(" ", "")


def risky_words(kind: str, name: str) -> list[str]:
    """The words of ``RISKY_WORDS[kind]`` that occur in ``name`` (case-insensitive, blanks removed)."""
    k = _key(name)
    return [w for w in RISKY_WORDS[kind] if w in k]


def safe_name(kind: str, name: str) -> str:
    """``name`` with every risky word replaced by a short form (``Phases`` -> ``Phs``), case kept."""
    out = name
    for _ in range(10):  # a replacement never creates a new risky word; the loop is a safeguard
        words = risky_words(kind, out)
        if not words:
            return out
        for w in sorted(words, key=len, reverse=True):
            short = _SHORT[w]

            def repl(m: re.Match[str], short: str = short) -> str:
                return _cased(short, m.group(0))

            # numgeo deletes blanks before it searches, so the word may stand with blanks in the name
            out = re.sub(r"\s*".join(map(re.escape, w)), repl, out, flags=re.I)
    raise ValueError(f"cannot make {name!r} safe")  # pragma: no cover


def _cased(short: str, original: str) -> str:
    if original.isupper():
        return short.upper()
    if original.islower():
        return short.lower()
    if original[:1].islower():  # the word starts with a small letter ("pHASES" -> "phs")
        return short[:1].lower() + short[1:]
    return short


def named_objects(deck: Deck) -> Iterator[tuple[str, str]]:
    """``(kind, name)`` of everything the deck names (sets, surfaces, materials, amplitudes, interactions,
    steps)."""
    for ns in deck.mesh.nsets:
        yield "node set", ns.name
    for es in deck.mesh.elsets:
        yield "element set", es.name
    for sf in deck.mesh.surfaces:
        yield "surface", sf.name
    for a in deck.amplitudes:
        yield "amplitude", a.name
    for m in deck.materials:
        yield "material", m.name
    for kw in deck.keywords:
        if kw.keyword == "*INTERACTION":
            name = kw.option("NAME")
            if name:
                yield "interaction", name
    for st in deck.steps:
        yield "step", st.name


def rename(deck: Deck, old: str, new: str) -> int:
    """Rename every set, surface, material, amplitude and interaction called ``old`` (case-insensitive) to
    ``new``, and every reference to it: section assignments, surface rows, option values and data-line words
    of all keywords (model, materials, steps). Returns the number of places changed.

    Step names are not renamed. A word that equals ``old`` is replaced wherever it stands, so ``old``
    should be a name, not a word with another meaning in the deck (``All`` is fine, ``u1`` is not).
    """
    k_old = _key(old)
    n = 0

    def hit(s: str | None) -> bool:
        return s is not None and _key(s) == k_old

    for s in (*deck.mesh.nsets, *deck.mesh.elsets):
        if hit(s.name):
            s.name, n = new, n + 1
    for sf in deck.mesh.surfaces:
        if hit(sf.name):
            sf.name, n = new, n + 1
        rows = [tuple(new if hit(x) else x for x in r) for r in sf.rows]
        n += sum(a != b for ra, rb in zip(rows, sf.rows, strict=True) for a, b in zip(ra, rb, strict=True))
        sf.rows = rows
    for a in deck.amplitudes:
        if hit(a.name):
            a.name, n = new, n + 1
    for m in deck.materials:
        if hit(m.name):
            m.name, n = new, n + 1
        for p in m.properties:
            n += _rename_keyword(p, hit, new)
    for sec in deck.sections:
        if hit(sec.elset):
            sec.elset, n = new, n + 1
        if hit(sec.material):
            sec.material, n = new, n + 1
    for kw in deck.keywords:
        n += _rename_keyword(kw, hit, new)
    for st in deck.steps:
        n += _rename_keyword(st.procedure, hit, new)
        for kw in st.items:
            n += _rename_keyword(kw, hit, new)
    return n


def _rename_keyword(kw: Keyword, hit: Callable[[str | None], bool], new: str) -> int:
    n = 0
    opts = [(k, new if hit(v) else v) for k, v in kw.options]
    n += sum(a != b for a, b in zip(opts, kw.options, strict=True))
    data = [[new if isinstance(t, str) and hit(t) else t for t in row] for row in kw.data]
    n += sum(a is not b for ra, rb in zip(data, kw.data, strict=True) for a, b in zip(ra, rb, strict=True))
    if n:
        kw.options = opts
        kw.data = data
    for c in kw.children:
        n += _rename_keyword(c, hit, new)
    return n


def safe_names(deck: Deck) -> dict[str, str]:
    """Rename every name that numgeo would read as an option (see :data:`RISKY_WORDS`), with all its
    references, and return ``{old: new}``. New names are unique among the deck's names.
    """
    taken = {_key(name) for _, name in named_objects(deck)}
    mapping: dict[str, str] = {}
    for kind, name in list(named_objects(deck)):
        if kind == "step" or not risky_words(kind, name) or name in mapping:
            continue
        new = safe_name(kind, name)
        base, i = new, 2
        while _key(new) in taken:
            new, i = f"{base}{i}", i + 1
        taken.add(_key(new))
        mapping[name] = new
    for old, new in mapping.items():
        rename(deck, old, new)
    return mapping
