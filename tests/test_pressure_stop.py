# Author: J. Machacek
# 20.12.2026, J. Machacek - Check pressure-controlled transient completion and incomplete jobs.
"""Completion of a transient step at the prescribed excess pressure."""

from copy import deepcopy

import pytest

from conftest import small_deck
from pynumgeo.deck import Keyword
from pynumgeo.solver import assess

EVENT = "Termination PEX: SOIL max abs excess PW = 8.48868474E-01 limit = 1.00000000E+00 step time = 1.61381162E+05"


def _assess(tmp_path, event=EVENT, *, stopped=True, criterion=True, duplicate=False, procedure="Transient"):
    deck = small_deck()
    step = deck.steps[0]
    step.procedure = Keyword.make("*" + procedure, data=[[4320, 172800000, 0.01, 21600]])
    if criterion:
        step.items.append(Keyword.make("*Termination", data=[["Soil", "pex", 1.0]]))
    if duplicate:
        other = deepcopy(step)
        other.name = "Other"
        deck.steps.append(other)
    sta = ""
    for s in deck.steps:
        sta += f"-> Step = {s.name.upper()}\n   Type = {procedure.upper()}\n"
        sta += "         1        1        0.1614E+06     0.1614E+06     0.1614E+06\n"
        if stopped:
            sta += "   Step sucessfully terminated, Date: 20.12.2026, Time: 12:42:57\n"
    (tmp_path / "job.sta").write_text(sta + "-> NUMGEO *END*\n")
    (tmp_path / "job.log").write_text(f"-> NUMGEO *START*\n-> PREPROCESSING *END*\n{event}\n-> NUMGEO *END*\n")
    return assess(tmp_path, "job", deck, exit_code=0)


@pytest.mark.parametrize("procedure", ["Transient", "Transient-critical"])
def test_pressure_stop(tmp_path, procedure):
    report = _assess(tmp_path, procedure=procedure)
    assert report.status.value == "SUCCESS"
    assert report.steps[0].completed
    assert "PEX SOIL" in report.steps[0].note


@pytest.mark.parametrize("event", [
    "", EVENT.replace("SOIL", "OTHER"), EVENT.replace("8.48868474E-01", "1.1"),
    EVENT.replace("1.00000000E+00", "2"), EVENT.replace("1.61381162E+05", "4320"),
    EVENT.replace("8.48868474E-01", "NaN"), EVENT.replace("8.48868474E-01", "*****"),
    EVENT.replace("PEX:", "PEX not reached:"),
])
def test_unconfirmed_pressure_stop(tmp_path, event):
    assert not _assess(tmp_path, event).steps[0].completed


def test_pressure_stop_requires_matching_step(tmp_path):
    for options in ({"stopped": False}, {"criterion": False}, {"duplicate": True}, {"procedure": "Static"}):
        assert not any(step.completed for step in _assess(tmp_path, **options).steps)
