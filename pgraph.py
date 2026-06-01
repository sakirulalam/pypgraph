import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.image as mpimg
from itertools import chain, combinations
from typing import Union
import uuid

def isempty(s: set) -> bool:
    """
    Checks if the a given set is empty. Works for any iterable.
    
    :param s: A set (or any iterable).
    :return: True if the set is empty, False otherwise.
    :rtype: bool
    """
    return len(s) == 0

def powerset(iterable: set) -> set[frozenset]:
    """
    Generates the powerset of the given iterable excluding the empty set. Each
    element of the powerset is represented as a frozenset.

    :param iterable: Any iterable, e.g., set, list, tuple.
    :returns: A set of frozensets representing the powerset.
    :rtype: set[frozenset]
    """
    s = list(iterable)
    iterator = chain.from_iterable(combinations(s, r) for r in range(1, len(s)+1))
    return set(map(lambda x: frozenset(x), iterator))

class Material:
    """
    Material object representing a material in the P-graph.
    """
    def __init__(self, name: str, properties: dict=None):
        """
        Initializes a Material object.
        
        :param name: Name of the material
        :type name: str
        :param properties: Dictionary of additional properties
        :type properties: dict
        """
        self.uuid = f"m_{uuid.uuid4()}"
        self.name = name
        self.properties = properties if properties else {}
    
    def __add__(self, other):
        if not isinstance(other, Material):
            return NotImplemented
        return Stream(self, other)

    def __repr__(self):
        return f"Material(name={self.name}, properties={self.properties})"
    
    def __str__(self):
        return f"{self.name}"

class Stream:
    def __init__(self, *args: Material):
        self.materials = list(args)
    
    def __add__(self, other: Material):
        self.materials.append(other)
        return self

    def __str__(self):
        return ", ".join({material.name for material in self.materials})

class Basis:
    def __init__(self, quantity: float, unit: str):
        self.unit = unit
        self.quantity = quantity

class Impacts:
    def __init__(self,
                 basis: Basis = None,
                 gwp: float = None,
                 ap: float = None,
                 ep: float = None,
                 htp: float = None,
                 properties: dict = {
                     'impact_assessment_method': 'CML v4.8 2016'
                     }):
        self.gwp = gwp # kg CO2 eq
        self.ap = ap # kg SO2 eq
        self.ep = ep # kg PO4 eq
        self.htp = htp # kg 1,4-DB eq
        self.basis = basis
        self.properties = properties

class Operation:
    """
    An operation converts a set of Material objects (`m_in`) into another set
    of Material objects (`m_out`). In P-graph terminology, an operation is
    represented as `(m_in, m_out)`.
    """
    def __init__(self,
                 name,
                 m_in: set[Union[Material, Stream]],
                 m_out: set[Union[Material, Stream]],
                 impacts: Impacts = Impacts(),
                 properties: dict=None):
        """
        Initializes an Operation object.
        
        :param m_in: Set of materials consumed by the operation
        :type m_in: set[Material]
        :param m_out: Set of materials produced by the operation
        :type m_out: set[Material]
        :param properties: Dictionary of additional properties
        :type properties: dict
        """
        self.uuid = f"o_{uuid.uuid4()}"
        self.name = name
        self.m_in = m_in
        self.m_out = m_out
        self.impacts = impacts
        self.properties = properties if properties else {}

    def __repr__(self):
        return f"Operation(name={self.name}, m_in={self.m_in}, \
            m_out={self.m_out}, properties={self.properties})"
    
    def __str__(self):
        return f"{self.name}"
    
class PGraph:
    """
    General P-graph structure consisting of material (M-type) and
    operation (O-type) nodes, i.e., P(m,o).
    """
    def __init__(self, m: set[Material], o: set[Operation]):
        """
        Initializes the PGraph
        
        :param m: Set of `Material` objects
        :type m: set[Material]
        :param o: Set of `Operation` objects
        :type o: set[Operation]
        """
        self.m=m
        self.o=o

    @property
    def arcs(self) -> set[tuple]:
        """
        Generates the arcs from materials and operations nodes.
        
        :return: Set of tuple(s) as `(Material, Operation)` or
        `(Operation, Material)`.
        :rtype: set[tuple]
        """
        arcs = set()
        for operation in self.o:
            for material in operation.m_in:
                arcs = arcs | {(material, operation)}
            for material in operation.m_out:
                arcs = arcs | {(operation, material)}
        return arcs

    @property
    def graph(self) -> nx.DiGraph:
        """
        Returns the P-graph as a NetworkX directed graph (nx.DiGraph).
        
        :return: A graph consisting M-type and O-type nodes and directed edges
                 representing the arcs.
        :rtype: nx.DiGraph
        """
        graph = nx.DiGraph()
        graph.add_nodes_from(self.m, nodetype="m")
        graph.add_nodes_from(self.o, nodetype="o")
        graph.add_edges_from(self.arcs)
        return graph
    
    @property
    def labels(self) -> dict:
        """
        Generates labels for all nodes in the P-graph. The keys are the nodes
        (Material or Operation objects) and the values are their corresponding
        names.
        
        :return: Returns a dictionary mapping nodes (M/O-type) to their names.
        :rtype: dict
        """
        return {node: node.name for node in self.graph.nodes}
    
    @property
    def isnull(self) -> bool:
        if isempty(self.m) and isempty(self.o):
            return True
        else:
            return False
    
    def write_png_pydot(self, pathname):
        pydot_graph = nx.nx_pydot.to_pydot(self.graph)
        for node in pydot_graph.get_node_list():
            node.set_fontname("arial")
            if node.get_attributes()["nodetype"] == "o":
                node.set_shape("box")
            else:
                node.set_shape("plain")
        pydot_graph.set_dpi(300)
        pydot_graph.write_png(pathname)
    
def mat_out(o: set[Operation]) -> set[Material]:
    """
    Returns all materials produced by a set of operations.
    
    :param o: A set of Operation objects
    :type o: set[Operation]
    :return: A set of Material objects produced by the operations
    :rtype: set[Material]
    """
    mat_out = set()
    for operation in iter(o):
        mat_out.update(operation.m_out)
    return mat_out

def mat_in(o: set[Operation]) -> set[Material]:
    """
    Returns all materials consumed by a set of operations.
    
    :param o: A set of Operation objects
    :type o: set[Operation]
    :return: A set of Material objects consumed by the operations
    :rtype: set[Material]
    """
    mat_in = set()
    for operation in iter(o):
        mat_in.update(operation.m_in)
    return mat_in

def mat(o: set[Operation]) -> set[Material]:
    """
    Returns all materials involved in a set of operations, both consumed and
    produced.
    
    :param o: Description
    :type o: set[Operation]
    :return: A set of Material objects involved in the operations
    :rtype: set[Material]
    """
    return mat_in(o) | mat_out(o)

def Del(X: Material, O: set[Operation]) -> set[Operation]:
        """
        Returns the set of Operations that produce the material `X`
        
        :param X: Material that is produced
        :type X: Material
        :param O: Provided set of operations
        :type O: set[Operation]
        :return: Set of operations in `O` that produces `X`
        :rtype: set[Operation]
        """
        return {operation for operation in iter(O) if X in operation.m_out}

class StructuralModel(PGraph):
    def __init__(self, P: set[Material], R: set[Material], O: set[Operation]):
        self.P = P
        self.R = R
        self.O = O
        self.m = P|R|mat(O)
        self.o = O
    
    def generate_maximal_structure(self) -> PGraph:
        P = self.P.copy() # because pop() function is run on copies of P (e.g., W)
        R = self.R
        # O = self.O.copy()
        # reduction step
        # remove operations producing raw materials
        O = {operation for operation in iter(self.O)\
              if len(operation.m_out & R) == 0}
        M = mat(O)
        if not P <= M:
            return PGraph({}, {}) # No maximal structure exists
        
        # all the materials produced by operations in O
        O_m_out = mat_out(O)
        
        # materials only consumed, i.e., neither raw material not produced by any
        # operation in `O` which should be removed along with the operations that
        # consume them
        T = {material for material in iter(M)\
            if material not in R and material not in O_m_out}
        

        if not len(T): pass # proceed to composition
        else:
            while len(T) != 0:
                # even if we select X without removing from T, it's ok
                # since we remove all operations consuming X (note that
                # X is only consumed), X will not appear in `M = mat(O)`
                X = T.pop()
                # operations that consume material X
                O_X = {operation for operation in iter(O) if X in operation.m_in}
                O = O - O_X
                M = mat(O)
                if not P <= M:
                    return PGraph({}, {}) # No maximal structure exists
                T_ = {material for material in iter(mat_in(O))\
                    if material in mat_out(O_X) and material not in mat_out(O)}
                T = (T & M) | T_
        # Composition step
        W = P # set of required materials
        # print(W)
        print(len(O))
        m = set() # set of included materials
        o = set() # set of included operations
        while len(W) != 0:
            # even though a required material is removed, it will be added to
            # the materials set through the operations that produce it
            X = W.pop()
            m = m | {X}
            # operations that produce material X
            O_X = {operation for operation in iter(O) if X in operation.m_out}
            o = o | O_X
            W = (W | mat_in(O_X)) - (R | m)
        return PGraph(mat(o), o)

    def __ssg(self, p: set, m: set, dm_m: set, ss_list_dm: list):
        # global current_ss
        # dm_m = {(X, frozenset({o1, o2, ...})), ...} where X is a material
        # produced by operations o1, o2, ...
        if isempty(p):
            ss_list_dm.append(dm_m)
            return

        x = next(iter(p))

        Delx = Del(x, self.O) # operations producing x
        C = powerset(Delx) # all possible combinations of operations producing x
        for c in C: # c = the frozenset of operations selected to produce x
            c = set(c) # should be converted to frozenset before adding to dm_m
            consistent = True
            for y in m:
                dely = set() # set of operations in dm_m producing y

                for element in dm_m:
                    if element[0] == y: dely.update(set(element[1]))
                
                dely_comp = Del(y, self.O) - dely # operations not in dm_m but produces y
                if isempty(c & dely_comp) and isempty((Delx-c) & dely): pass
                else:
                    consistent = False
                    break
            if consistent:
                self.__ssg((p|mat_in(c))-(self.R|m|{x}), m|{x}, dm_m|{(x, frozenset(c))}, ss_list_dm)
        return

    def generate_solution_structures(self) -> list[PGraph]:
        ss_list_dm = []
        ss_list = []
        if isempty(self.P):
            print("No solution structure exists")
        else:
            self.__ssg(self.P, set(), set(), ss_list_dm)
            # print(ss_list_dm)
            # return
            for index, e in enumerate(ss_list_dm):
                o_ = {el[1] for el in e}
                o_ = list(map(lambda x: set(x), o_))
                o = set()
                for i in o_: o.update(i)
                p = PGraph(m=mat(o), o=o)
                ss_list.append(p)
        return ss_list

