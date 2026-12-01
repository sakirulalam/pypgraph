"""Shared networks for the test suite."""

from __future__ import annotations

import pytest

from pypgraph import Material, Operation, StructuralModel


@pytest.fixture
def example_model() -> StructuralModel:
    """A worked abstract network: multi-output operations and a recycle.

    Node ids are set equal to the node names, so the network is reproducible:
    building it twice yields nodes that compare equal, and every enumeration
    over it returns results in a stable order.
    """
    m = {name: Material(name, id=name) for name in "ABCDEFGHIJKLMNQTUV"}
    O = {
        Operation("u1", {m["F"], m["C"], m["D"]}, {m["A"]}, id="u1"),
        Operation("u2", {m["D"]}, {m["B"], m["G"]}, id="u2"),
        Operation("u3", {m["E"]}, {m["B"], m["U"]}, id="u3"),
        Operation("u4", {m["F"], m["G"]}, {m["C"], m["D"]}, id="u4"),
        Operation("u5", {m["G"], m["H"]}, {m["D"]}, id="u5"),
        Operation("u6", {m["H"], m["I"]}, {m["E"]}, id="u6"),
        Operation("u7", {m["J"], m["K"]}, {m["E"]}, id="u7"),
        Operation("u8", {m["M"]}, {m["G"]}, id="u8"),
        Operation("u9", {m["N"], m["Q"]}, {m["H"]}, id="u9"),
        Operation("u10", {m["T"], m["U"]}, {m["I"]}, id="u10"),
        Operation("u11", {m["V"]}, {m["J"]}, id="u11"),
    }
    return StructuralModel({m["B"]}, {m["F"], m["H"], m["M"], m["T"]}, O)
