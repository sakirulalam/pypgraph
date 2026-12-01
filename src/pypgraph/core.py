"""Core P-graph objects: material and operation nodes, and the bipartite graph.

A P-graph is fully specified by the pair ``(M, O)`` of material and operation
nodes; the arcs follow from the operations and are never stored.
"""

from __future__ import annotations

import uuid
from collections.abc import Iterable
from itertools import chain, combinations

__all__ = [
    "Material",
    "Operation",
    "PGraph",
    "mat",
    "mat_in",
    "mat_out",
    "producers",
    "powerset",
    "sort_key",
]


def sort_key(node: Material | Operation) -> tuple[str, str]:
    """Total order over nodes, used wherever iteration order must be stable.

    Sets of nodes iterate in an order that depends on object addresses, so every
    enumeration in this package sorts before it iterates. Name first so output
    reads sensibly; id second so the order is total even when names collide.
    """
    return (node.name, node.id)


class Material:
    """A material object: a substance together with its attributes.

    Two material objects describing the same substance with different attributes
    are distinct nodes -- caustic soda and 50 wt% liquid caustic soda are two
    materials, not one. Identity is carried by ``id``, not by ``name``.

    :param name: display name, e.g. ``"Treated corn starch"``
    :param properties: arbitrary attributes used for filtering and classification
    :param id: stable identifier. Defaults to a fresh UUID, which makes every
        constructed object a distinct node. Pass an explicit id -- typically a
        database key or a dataset slug -- when the same node may be built more
        than once, e.g. when loading from a file or an API, so that the copies
        compare and hash as one node.
    """

    __slots__ = ("id", "name", "properties")

    def __init__(self, name: str, properties: dict | None = None, id: str | None = None):
        self.id = id if id is not None else f"m_{uuid.uuid4()}"
        self.name = name
        self.properties = dict(properties) if properties else {}

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Material) and self.id == other.id

    def __hash__(self) -> int:
        return hash(("Material", self.id))

    def __lt__(self, other: Material) -> bool:
        if not isinstance(other, Material):
            return NotImplemented
        return sort_key(self) < sort_key(other)

    def __repr__(self) -> str:
        return f"Material(name={self.name!r}, id={self.id!r})"

    def __str__(self) -> str:
        return self.name


class Operation:
    """An operation node: the conversion of an input set into an output set.

    In P-graph terms an operation is ``y = (alpha, beta, tau)``, where ``tau`` is
    the identifier that lets several operations realise the same conversion
    while remaining distinct nodes -- corn wet milling on grid electricity and on
    bagasse electricity convert the same materials but are different
    technologies. ``tau`` is ``id``.

    :param name: display name
    :param m_in: materials consumed, ``alpha``
    :param m_out: materials produced, ``beta``
    :param properties: arbitrary attributes used for filtering and classification
    :param id: stable identifier; see :class:`Material` for when to pass one
    """

    __slots__ = ("id", "name", "m_in", "m_out", "properties")

    def __init__(
        self,
        name: str,
        m_in: Iterable[Material],
        m_out: Iterable[Material],
        properties: dict | None = None,
        id: str | None = None,
    ):
        self.id = id if id is not None else f"o_{uuid.uuid4()}"
        self.name = name
        self.m_in = frozenset(m_in)
        self.m_out = frozenset(m_out)
        self.properties = dict(properties) if properties else {}

    def __eq__(self, other: object) -> bool:
        return isinstance(other, Operation) and self.id == other.id

    def __hash__(self) -> int:
        return hash(("Operation", self.id))

    def __lt__(self, other: Operation) -> bool:
        if not isinstance(other, Operation):
            return NotImplemented
        return sort_key(self) < sort_key(other)

    def __repr__(self) -> str:
        return f"Operation(name={self.name!r}, id={self.id!r})"

    def __str__(self) -> str:
        return self.name


class PGraph:
    """A P-graph: a set of material nodes and a set of operation nodes."""

    __slots__ = ("m", "o")

    def __init__(self, m: Iterable[Material], o: Iterable[Operation]):
        self.m = frozenset(m)
        self.o = frozenset(o)

    def __or__(self, other: PGraph) -> PGraph:
        if not isinstance(other, PGraph):
            return NotImplemented
        return PGraph(self.m | other.m, self.o | other.o)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, PGraph) and self.m == other.m and self.o == other.o

    def __hash__(self) -> int:
        return hash((self.m, self.o))

    def __repr__(self) -> str:
        return f"PGraph({len(self.m)} materials, {len(self.o)} operations)"

    @property
    def key(self) -> frozenset:
        """Identity of the structure: its operation set.

        The materials follow from the operations, so two structures with the same
        operations are the same structure. Used for comparison and deduplication.
        """
        return self.o

    @property
    def materials(self) -> tuple[Material, ...]:
        """Material nodes in a stable order."""
        return tuple(sorted(self.m, key=sort_key))

    @property
    def operations(self) -> tuple[Operation, ...]:
        """Operation nodes in a stable order."""
        return tuple(sorted(self.o, key=sort_key))

    @property
    def arcs(self) -> tuple[tuple, ...]:
        """Arcs, derived from the operations, in a stable order.

        ``(material, operation)`` for a consumed material and
        ``(operation, material)`` for a produced one.
        """
        out = []
        for operation in self.operations:
            for material in sorted(operation.m_in, key=sort_key):
                out.append((material, operation))
            for material in sorted(operation.m_out, key=sort_key):
                out.append((operation, material))
        return tuple(out)

    @property
    def isnull(self) -> bool:
        """True when the graph has no nodes at all."""
        return not self.m and not self.o

    def signature(self) -> tuple[str, ...]:
        """Sorted operation names. A readable, stable identity for tests."""
        return tuple(sorted(o.name for o in self.o))

    # -- visualisation ------------------------------------------------------
    # Kept as methods for convenience, but the implementation and its
    # dependencies live in pypgraph.viz, imported lazily so that the core has
    # no hard dependency on networkx or pydot.

    def to_networkx(self):
        """Return the graph as a ``networkx.DiGraph``. Requires ``pypgraph[viz]``."""
        from . import viz

        return viz.to_networkx(self)

    def to_dot(self) -> str:
        """Return the graph as Graphviz DOT source. Requires ``pypgraph[viz]``."""
        from . import viz

        return viz.to_dot(self)

    def write_png_pydot(self, pathname) -> None:
        """Render the graph to a PNG file. Requires ``pypgraph[viz]``."""
        from . import viz

        viz.write_png(self, pathname)


def mat_out(o: Iterable[Operation]) -> set[Material]:
    """Every material produced by a set of operations."""
    out: set[Material] = set()
    for operation in o:
        out.update(operation.m_out)
    return out


def mat_in(o: Iterable[Operation]) -> set[Material]:
    """Every material consumed by a set of operations."""
    out: set[Material] = set()
    for operation in o:
        out.update(operation.m_in)
    return out


def mat(o: Iterable[Operation]) -> set[Material]:
    """Every material involved in a set of operations, consumed or produced."""
    o = list(o)
    return mat_in(o) | mat_out(o)


def producers(x: Material, o: Iterable[Operation]) -> set[Operation]:
    """The operations in ``o`` that produce material ``x``.

    Written ``Delta(x)`` in the P-graph literature.
    """
    return {operation for operation in o if x in operation.m_out}


def powerset(iterable: Iterable) -> list[frozenset]:
    """Every non-empty subset of ``iterable``, in a stable order.

    Returned as a list rather than a set: the contents are the same either way,
    but a list preserves the deterministic order that the enumeration in
    :mod:`pypgraph.model` depends on.
    """
    items = sorted(iterable, key=sort_key)
    return [
        frozenset(c)
        for c in chain.from_iterable(
            combinations(items, r) for r in range(1, len(items) + 1)
        )
    ]
