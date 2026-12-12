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
# 27.10.2026, J. Machacek - Version 2026.2.0.dev2
# 30.10.2026, J. Machacek - Version 2026.2.0.dev3
# 31.10.2026, J. Machacek - Version 2026.2.0.dev4
# 03.11.2026, J. Machacek - Version 2026.2.0.dev5; reference pages of the numgeo documentation f903d1a1
#                           (with help of Claude Opus 5.5)
# 07.11.2026, J. Machacek - Version 2026.2.0.dev6
# 15.11.2026, J. Machacek - Version 2026.2.0.dev7
# 20.11.2026, J. Machacek - Version 2026.2.0.dev8; reference pages of the numgeo documentation d6e7aa8a;
#                           version 2026.2.0.dev9
# 07.12.2026, J. Machacek - Version 2026.2.0.dev10; reference pages of the numgeo documentation 59daf8e1
#                           (with help of Claude Opus 5.5)
# 12.12.2026, J. Machacek - Version 2026.2.0.dev11 for numgeo-src db7d9c7
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Version of pynumgeo and of the numgeo source it was derived from.

pynumgeo follows the numgeo version: numgeo ``numgeo2026-v2`` corresponds to pynumgeo ``2026.2.x``
(``.devN`` until it is released together with numgeo).
"""

__version__ = "2026.2.0.dev11"

#: numgeo version string this pynumgeo was derived from (console banner of the solver).
NUMGEO_VERSION = "numgeo2026-v2"
#: numgeo-src commit the catalogue was generated from.
NUMGEO_SOURCE_COMMIT = "db7d9c77e0e80c2fbbd8782431f63952d3a7eae7"
#: Base documentation commit, with the local solver and controls updates of 12.12.2026.
NUMGEO_DOCS_COMMIT = "a689073e407760d24be18aa3f4e2eee07c9eb6f3"
