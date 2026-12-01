"""Exceptions raised by pypgraph."""


class PyPGraphError(Exception):
    """Base class for every error raised by this package."""


class EnumerationLimitExceeded(PyPGraphError):
    """Solution-structure generation hit an explicit bound before finishing.

    SSG is exponential in the number of operations producing a shared material,
    so an unbounded run can consume arbitrary time and memory. The bounds are
    opt-in: without ``max_structures`` or ``timeout_s`` the enumeration runs to
    completion as before.

    The partial results are deliberately *not* returned. A truncated enumeration
    is indistinguishable from a complete one once it leaves this module, and a
    caller that silently reports it would be reporting a subset of the solution
    structures as if it were all of them.
    """

    def __init__(self, found: int, limit: str):
        self.found = found
        self.limit = limit
        super().__init__(
            f"enumeration stopped after {found} solution structures ({limit}). "
            f"Narrow the operation set, or raise the bound."
        )
