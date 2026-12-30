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
# 07.11.2026, J. Machacek - Version 2026.2.0.dev6
# 15.11.2026, J. Machacek - Version 2026.2.0.dev7
# 20.11.2026, J. Machacek - Version 2026.2.0.dev8; reference pages of the numgeo documentation d6e7aa8a;
#                           version 2026.2.0.dev9
# 07.12.2026, J. Machacek - Version 2026.2.0.dev10; reference pages of the numgeo documentation 59daf8e1
# 12.12.2026, J. Machacek - Version 2026.2.0.dev11 for numgeo-src db7d9c7
# 20.12.2026, J. Machacek - Version 2026.2.0.dev12 for numgeo-src 783321b
# 21.12.2026, J. Machacek - Version 2026.2.0.dev13 for numgeo-src 463db620 with U10P10-SAT-STAB and structural strains
# 22.12.2026, J. Machacek - Version 2026.2.0.dev14 for numgeo-src 463db620 with the Soft Soil Creep model
#                         - Version 2026.2.0.dev15: numgeo-src eefd3b41 with Maxwell damping, axisymmetric u-T elements,
#                           volumetric contraction, ageing of concrete and bulk_rate
# 23.12.2026, J. Machacek - numgeo-src 38dbaf8: options read by their exact names, exit status after errors; reference
#                           pages updated to numgeo documentation b2f90ddd
# 25.12.2026, J. Machacek - Groundwater (*Well, *Hydraulic evaluation, three-dimensional flow elements)
# 26.12.2026, J. Machacek - *Hydraulic evaluation = profile and the reference pages of this state
# 27.12.2026, J. Machacek - numgeo-src 2169cec6 (saturation profile of all element shapes)
# 27.12.2026, J. Machacek - numgeo-src 91ee2e9 (CAM-S, host elements of *Embedded region, *Contact penalty)
# 28.12.2026, J. Machacek - numgeo-src c2541c2 (Maxwell damping of truss, beam and shell elements)
#                         - numgeo-src ff1b151 (lower bound of the factor of safety with psi = phi)
# 30.12.2026, J. Machacek - Version 2026.2.0.dev16: strength reduction with bounds, Mohr-Coulomb-2-nonlocal, HCA2,
#                           Hardening-Soil, BAW-eBSM, embedded regions with an interaction surface; reference pages of
#                           the numgeo documentation f3f43d74
#                         - Correct the contents of the versions dev14 and dev15 in this history
# =~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~~=~=~
"""Version of pynumgeo and of the numgeo source it was derived from.

pynumgeo follows the numgeo version: numgeo ``numgeo2026-v2`` corresponds to pynumgeo ``2026.2.x``
(``.devN`` until it is released together with numgeo).
"""

__version__ = "2026.2.0.dev16"

#: numgeo version string this pynumgeo was derived from (console banner of the solver).
NUMGEO_VERSION = "numgeo2026-v2"
#: numgeo-src commit the catalogue was generated from.
NUMGEO_SOURCE_COMMIT = "ff1b15105ebccc278362713244c72c06fb5148e5"
#: Base documentation commit. Many pages are newer, the latest are those of f3f43d74 (28.12.2026); NOTICE lists them.
NUMGEO_DOCS_COMMIT = "a689073e407760d24be18aa3f4e2eee07c9eb6f3"
