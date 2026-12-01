"""Visualisation helpers.

Everything here needs networkx and pydot, and pydot needs a Graphviz install on
the system. They are an optional extra so that the algorithms can be used, and
deployed, without dragging a rendering stack along::

    pip install pypgraph[viz]
"""

from __future__ import annotations

from .core import PGraph, sort_key

__all__ = ["to_networkx", "to_dot", "write_png"]

_MISSING = (
    "pypgraph visualisation needs networkx and pydot: pip install pypgraph[viz] "
    "(pydot also needs a Graphviz installation on the system)."
)


def _require(name: str):
    try:
        return __import__(name)
    except ImportError as exc:  # pragma: no cover - exercised only without extras
        raise ImportError(_MISSING) from exc


def to_networkx(graph: PGraph):
    """Return the P-graph as a ``networkx.DiGraph``.

    Nodes are added in a stable order and carry a ``nodetype`` attribute, ``"m"``
    for materials and ``"o"`` for operations.
    """
    nx = _require("networkx")
    out = nx.DiGraph()
    out.add_nodes_from(graph.materials, nodetype="m")
    out.add_nodes_from(graph.operations, nodetype="o")
    out.add_edges_from(graph.arcs)
    return out


def _pydot(graph: PGraph):
    nx = _require("networkx")
    _require("pydot")
    pydot_graph = nx.nx_pydot.to_pydot(to_networkx(graph))
    for node in pydot_graph.get_node_list():
        node.set_fontname("arial")
        if node.get_attributes().get("nodetype") == "o":
            node.set_shape("box")
        else:
            node.set_shape("plain")
    pydot_graph.set_dpi(300)
    return pydot_graph


def to_dot(graph: PGraph) -> str:
    """Return Graphviz DOT source for the P-graph."""
    return _pydot(graph).to_string()


def write_png(graph: PGraph, pathname) -> None:
    """Render the P-graph to a PNG file."""
    _pydot(graph).write_png(str(pathname))


def labels(graph: PGraph) -> dict:
    """Map every node to its name, in a stable order."""
    return {node: node.name for node in sorted(graph.m | graph.o, key=sort_key)}
