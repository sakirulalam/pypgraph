"""The structural model, and the MSG and SSG algorithms over it."""

from __future__ import annotations

import time
from collections.abc import Iterable

from .core import (
    Material,
    Operation,
    PGraph,
    mat,
    mat_in,
    mat_out,
    powerset,
    producers,
    sort_key,
)
from .exceptions import EnumerationLimitExceeded

__all__ = ["StructuralModel"]


class _Budget:
    """Optional bounds on solution-structure enumeration.

    Both bounds are off by default, so an unbounded call behaves exactly as it
    always has. They exist for callers that run SSG on input they did not choose
    -- a request handler, say -- where an exponential blow-up is a denial of
    service rather than a long wait.
    """

    __slots__ = ("max_structures", "deadline")

    def __init__(self, max_structures: int | None, timeout_s: float | None):
        self.max_structures = max_structures
        self.deadline = None if timeout_s is None else time.monotonic() + timeout_s

    def check(self, found: int) -> None:
        if self.max_structures is not None and found > self.max_structures:
            raise EnumerationLimitExceeded(found, f"max_structures={self.max_structures}")
        if self.deadline is not None and time.monotonic() > self.deadline:
            raise EnumerationLimitExceeded(found, "timeout")


class StructuralModel(PGraph):
    """A process network synthesis problem ``S = (P, R, O)``.

    :param P: target products
    :param R: declared raw materials
    :param O: candidate operations
    """

    __slots__ = ("P", "R", "O")

    def __init__(
        self,
        P: Iterable[Material],
        R: Iterable[Material],
        O: Iterable[Operation],
    ):
        self.P = frozenset(P)
        self.R = frozenset(R)
        self.O = frozenset(O)
        super().__init__(self.P | self.R | mat(self.O), self.O)

    def __repr__(self) -> str:
        return (
            f"StructuralModel({len(self.P)} products, {len(self.R)} raw materials, "
            f"{len(self.O)} operations)"
        )

    # -- maximal structure --------------------------------------------------

    def generate_maximal_structure(self) -> PGraph:
        """Generate the maximal structure with the MSG algorithm.

        Returns a null :class:`PGraph` when no maximal structure exists, i.e.
        when the products cannot all be reached; test with ``.isnull``.
        """
        P = self.P
        R = self.R

        # Reduction. An operation producing a declared raw material is dropped:
        # by axiom (S2) a raw material has no ancestor.
        O = {operation for operation in self.O if not (operation.m_out & R)}
        M = mat(O)
        if not P <= M:
            return PGraph(set(), set())

        produced = mat_out(O)

        # Materials that are only ever consumed: neither declared raw nor
        # produced by any surviving operation. They cannot be supplied, so every
        # operation consuming them goes too, which may strand further materials.
        T = {material for material in M if material not in R and material not in produced}

        while T:
            x = min(T, key=sort_key)
            T.discard(x)
            consuming = {operation for operation in O if x in operation.m_in}
            O = O - consuming
            M = mat(O)
            if not P <= M:
                return PGraph(set(), set())
            stranded = {
                material
                for material in mat_in(O)
                if material in mat_out(consuming) and material not in mat_out(O)
            }
            T = (T & M) | stranded

        # Composition. Walk back from the products, pulling in every operation
        # that produces a required material, until only raw materials remain.
        W = set(P)
        m: set[Material] = set()
        o: set[Operation] = set()
        while W:
            x = min(W, key=sort_key)
            W.discard(x)
            m.add(x)
            producing = {operation for operation in O if x in operation.m_out}
            o |= producing
            W = (W | mat_in(producing)) - (R | m)

        return PGraph(mat(o), o)

    # -- solution structures ------------------------------------------------

    def _ssg(self, p: set, m: set, decisions: frozenset, acc: list, budget: _Budget) -> None:
        """Recursive decision-mapping enumeration.

        ``decisions`` is a set of ``(material, frozenset(operations))`` pairs: the
        operations chosen to produce each material settled so far. ``p`` holds the
        materials still to settle and ``m`` those already settled.
        """
        if not p:
            acc.append(decisions)
            budget.check(len(acc))
            return

        x = min(p, key=sort_key)
        producers_of_x = producers(x, self.O)

        for candidate in powerset(producers_of_x):
            c = set(candidate)

            # A choice is consistent when it neither introduces an operation that
            # was excluded for an already-settled material, nor excludes one that
            # was included for it.
            consistent = True
            for y in sorted(m, key=sort_key):
                chosen_for_y: set[Operation] = set()
                for material, operations in decisions:
                    if material == y:
                        chosen_for_y.update(operations)
                rejected_for_y = producers(y, self.O) - chosen_for_y
                if (c & rejected_for_y) or ((producers_of_x - c) & chosen_for_y):
                    consistent = False
                    break

            if consistent:
                self._ssg(
                    (p | mat_in(c)) - (self.R | m | {x}),
                    m | {x},
                    decisions | {(x, frozenset(c))},
                    acc,
                    budget,
                )

    def generate_solution_structures(
        self,
        max_structures: int | None = None,
        timeout_s: float | None = None,
    ) -> list[PGraph]:
        """Enumerate every solution structure with the SSG algorithm.

        The returned structures are **distinct**: no operation set appears twice.
        This is a property of the enumeration rather than a deduplication pass.
        The consistency test forces the operations chosen for each material ``y``
        to equal ``producers(y) & o``, so the decision mapping is a function of
        the final operation set and the mapping from decisions to structures is
        injective; distinct branches differ in at least one choice.

        The order of the returned list is stable across runs, sorted by the
        operation names of each structure.

        :param max_structures: raise :class:`EnumerationLimitExceeded` beyond this
            many structures. Unbounded by default.
        :param timeout_s: raise :class:`EnumerationLimitExceeded` after this many
            seconds. Unbounded by default.
        """
        if not self.P:
            return []

        acc: list[frozenset] = []
        self._ssg(set(self.P), set(), frozenset(), acc, _Budget(max_structures, timeout_s))

        structures = []
        for decisions in acc:
            o: set[Operation] = set()
            for _material, operations in decisions:
                o |= set(operations)
            structures.append(PGraph(mat(o), o))

        structures.sort(key=lambda s: s.signature())
        return structures
