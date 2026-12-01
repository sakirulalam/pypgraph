"""Stability of node identity, iteration order and enumeration bounds.

Set iteration in CPython depends on hash values, and the default node hash is
derived from a fresh UUID, so results used to come back in an order that varied
between processes. Everything here would have been untestable before that was
fixed, which is why it is tested now.
"""

from __future__ import annotations

import subprocess
import sys
import textwrap

import pytest

from pypgraph import (
    EnumerationLimitExceeded,
    Material,
    Operation,
    PGraph,
    StructuralModel,
)


class TestIdentity:
    def test_nodes_with_explicit_ids_are_the_same_node(self):
        assert Material("Starch", id="starch") == Material("Starch", id="starch")
        assert len({Material("Starch", id="starch"), Material("Starch", id="starch")}) == 1

    def test_nodes_without_ids_are_distinct_despite_equal_names(self):
        # The historical behaviour, kept as the default: two constructed objects
        # are two nodes unless the caller says otherwise.
        assert Material("Starch") != Material("Starch")
        assert len({Material("Starch"), Material("Starch")}) == 2

    def test_materials_and_operations_never_collide(self):
        m = Material("x", id="x")
        o = Operation("x", set(), set(), id="x")
        assert m != o
        assert len({m, o}) == 2

    def test_properties_are_copied_not_shared(self):
        shared = {"type": "raw_material"}
        a = Material("a", properties=shared)
        b = Material("b", properties=shared)
        a.properties["type"] = "product"
        assert b.properties["type"] == "raw_material"
        assert shared["type"] == "raw_material"

    def test_operation_defaults_are_not_shared(self):
        a = Operation("a", set(), set())
        b = Operation("b", set(), set())
        a.properties["k"] = 1
        assert b.properties == {}


class TestOrdering:
    def test_solution_structures_are_sorted(self, example_model):
        ss = example_model.generate_solution_structures()
        assert [s.signature() for s in ss] == sorted(s.signature() for s in ss)

    def test_repeated_calls_agree(self, example_model):
        first = [s.signature() for s in example_model.generate_solution_structures()]
        second = [s.signature() for s in example_model.generate_solution_structures()]
        assert first == second

    def test_arcs_are_ordered(self, example_model):
        ms = example_model.generate_maximal_structure()
        assert list(ms.arcs) == list(ms.arcs)
        assert len(ms.arcs) == sum(len(o.m_in) + len(o.m_out) for o in ms.o)

    def test_order_is_stable_across_processes(self):
        """The real test: hash randomisation varies between interpreters."""
        script = textwrap.dedent(
            """
            import json
            from pypgraph import Material, Operation, StructuralModel
            a, b, c, d = (Material(n, id=n) for n in "abcd")
            O = {Operation("u1", {a}, {b}, id="u1"),
                 Operation("u2", {a}, {b}, id="u2"),
                 Operation("u3", {b}, {c}, id="u3"),
                 Operation("u4", {b}, {c}, id="u4"),
                 Operation("u5", {c}, {d}, id="u5")}
            model = StructuralModel({d}, {a}, O)
            ss = model.generate_solution_structures()
            print(json.dumps([list(s.signature()) for s in ss]))
            """
        )
        runs = {
            subprocess.run(
                [sys.executable, "-c", script],
                capture_output=True,
                text=True,
                check=True,
            ).stdout.strip()
            for _ in range(3)
        }
        assert len(runs) == 1, "solution structure order varied between processes"


class TestBounds:
    def test_unbounded_by_default(self, example_model):
        assert len(example_model.generate_solution_structures()) == 13

    def test_max_structures_raises(self, example_model):
        with pytest.raises(EnumerationLimitExceeded) as excinfo:
            example_model.generate_solution_structures(max_structures=5)
        assert excinfo.value.found > 5
        assert "max_structures=5" in str(excinfo.value)

    def test_timeout_raises(self, example_model):
        with pytest.raises(EnumerationLimitExceeded):
            example_model.generate_solution_structures(timeout_s=0.0)

    def test_generous_bound_does_not_interfere(self, example_model):
        assert len(example_model.generate_solution_structures(max_structures=10_000)) == 13


class TestStructureAlgebra:
    def test_union_of_solution_structures_is_a_solution_structure(self, example_model):
        ss = example_model.generate_solution_structures()
        keys = {s.key for s in ss}
        for i in range(len(ss)):
            for j in range(i + 1, len(ss)):
                assert (ss[i] | ss[j]).key in keys

    def test_ssg_output_contains_no_duplicates(self, example_model):
        ss = example_model.generate_solution_structures()
        assert len({s.key for s in ss}) == len(ss)

    def test_null_graph_unions_cleanly(self):
        null = PGraph(set(), set())
        assert null.isnull
        assert (null | null).isnull
        a, b = Material("a", id="a"), Material("b", id="b")
        g = PGraph({a, b}, {Operation("u", {a}, {b}, id="u")})
        assert (null | g) == g

    def test_model_without_products_has_no_solution_structures(self):
        a = Material("a", id="a")
        model = StructuralModel(set(), {a}, {Operation("u", {a}, set(), id="u")})
        assert model.generate_solution_structures() == []
