# Author: Jan Machacek
# History
# 19.12.2026, J. Machacek - Spatial state variables, keyword combinations and data lines

import pytest

import pynumgeo as ng
from conftest import small_deck
from pynumgeo.deck import Keyword


def findings(*options, three_d=False, row=("Soil", "void_ratio", "values.txt")):
    d = small_deck()
    if three_d:
        d = ng.Deck()
        d.mesh.add_nodes([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]])
        d.mesh.add_elements("u4-solid-3d", [[1, 2, 3, 4]])
        d.mesh.add_elset("Soil", [1])
    d.keywords.append(Keyword.make("*Initial conditions", options=[("type", "state variables"), *options],
                                   data=[list(row)] if row else []))
    return [i.id for i in ng.validate(d) if i.id.startswith("NG-IC-")]


@pytest.mark.parametrize("axis", ["x", "y", "z", "xy", "xz", "yz", "xyz"])
def test_profile_axes(axis):
    data = axis + "-data"
    assert not findings(data, three_d=True)
    assert not findings(data, ("interpolation", "nearest"), three_d=True)
    assert findings(data) == (["NG-IC-102"] if "z" in axis else [])
    for opts in ((data, ("interpolation", "linear")), (("interpolation", "linear"), data)):
        assert findings(*opts, three_d=True) == ([] if len(axis) == 1 else ["NG-IC-102"])


def test_profile_options_and_width():
    linear = ("interpolation", "linear")
    assert findings("y-data", linear, row=()) == ["NG-IC-120"]
    assert findings("y-data", linear, row=("Soil", 0.7)) == ["NG-IC-120"]
    for opts in (("y-data", linear, linear), (linear,), ("default", linear), ("y-data", ("interpolation", "cubic"))):
        assert "NG-IC-102" in findings(*opts)
