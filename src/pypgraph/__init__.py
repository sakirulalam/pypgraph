"""pypgraph -- a P-graph implementation for process network synthesis.

A P-graph is a directed bipartite graph of material (M-type) and operation
(O-type) nodes, introduced by Friedler and Fan for process network synthesis.
This package implements the two classical combinatorial algorithms of the
framework: maximal-structure generation (MSG) and solution-structure
generation (SSG).

    >>> from pypgraph import Material, Operation, StructuralModel
    >>> A, B, C = Material("A"), Material("B"), Material("C")
    >>> u1 = Operation("u1", m_in={A}, m_out={B})
    >>> u2 = Operation("u2", m_in={B}, m_out={C})
    >>> model = StructuralModel(P={C}, R={A}, O={u1, u2})
    >>> model.generate_maximal_structure().signature()
    ('u1', 'u2')
    >>> [s.signature() for s in model.generate_solution_structures()]
    [('u1', 'u2')]

Visualisation lives in :mod:`pypgraph.viz` and needs the ``viz`` extra.
"""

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
from .exceptions import EnumerationLimitExceeded, PyPGraphError
from .model import StructuralModel

__version__ = "0.2.0"

__all__ = [
    "Material",
    "Operation",
    "PGraph",
    "StructuralModel",
    "mat",
    "mat_in",
    "mat_out",
    "producers",
    "powerset",
    "sort_key",
    "EnumerationLimitExceeded",
    "PyPGraphError",
    "__version__",
]
