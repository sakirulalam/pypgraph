"""Characterisation of MSG and SSG against a fixed baseline.

The digest below was recorded from the implementation as it stood on
2026-08-10. It pins the *content* of the enumeration -- not merely its size --
so a refactor that preserved the count while changing which structures are
returned would still fail here.

The signature of a structure is the sorted tuple of its operation names, and the
digest is taken over the sorted list of signatures. Both are order-independent
by construction, so the order in which structures are returned is free to change
without registering as a regression.
"""

from __future__ import annotations

import hashlib
import json

EXAMPLE_SSG_DIGEST = "f195a82d5af5497e"
EXAMPLE_MAXIMAL_STRUCTURE = ("u10", "u2", "u3", "u4", "u5", "u6", "u8")


def digest(structures) -> str:
    signatures = sorted(list(s.signature()) for s in structures)
    return hashlib.sha256(json.dumps(signatures).encode()).hexdigest()[:16]


class TestExampleNetwork:
    def test_maximal_structure(self, example_model):
        ms = example_model.generate_maximal_structure()
        assert not ms.isnull
        assert ms.signature() == EXAMPLE_MAXIMAL_STRUCTURE

    def test_solution_structures(self, example_model):
        ss = example_model.generate_solution_structures()
        assert len(ss) == 13
        assert digest(ss) == EXAMPLE_SSG_DIGEST

    def test_products(self, example_model):
        assert sorted(m.name for m in example_model.P) == ["B"]
