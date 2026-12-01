# pypgraph

A small, dependency-free Python implementation of the **P-graph** (Process
Graph) framework for Process Network Synthesis, covering the two classical
combinatorial algorithms of the framework:

- **MSG** — Maximal Structure Generation
- **SSG** — Solution Structure Generation

The algorithms have no required dependencies; visualisation is an optional
extra.

<p align="center">
  <img src="assets/superstructure.png" alt="Maximal structure (superstructure) of the example network" width="320">
</p>
<p align="center"><sub>A generated superstructure (maximal structure) of the example network.</sub></p>

## Background: P-graph

P-graph (Process Graph) is a directed bipartite graph methodology developed by
**Ferenc Friedler** and **L. T. Fan** for modelling and synthesising process
networks, introduced in their work on process network synthesis (PNS) in 1992.

A process network is represented as a bipartite graph with two kinds of node:

- **Material (M) nodes** — raw materials, products and intermediate materials.
- **Operation (O) nodes** — transformations that convert input materials into
  output materials.

Directed arcs capture the relationships:

- an arc from an operation **O** to a material **M** means **M** is produced by **O**;
- an arc from a material **M** to an operation **O** means **M** is consumed by **O**.

### Applications

P-graph methodology is used in, among others:

- Chemical process design — finding feasible process configurations
- Process network synthesis — determining production routes
- Energy systems — energy conversion networks
- Supply chain and workflow modelling — material and process flows

## Installation

### Requirements

- Python 3.10+
- No required dependencies for the algorithms
- NetworkX, Pydot and a system Graphviz install for visualisation only

### Setup

```bash
pip install -e .          # algorithms only
pip install -e .[viz]     # adds PNG and DOT output
pip install -e .[dev]     # adds pytest and ruff
```

The package installs as `pypgraph`. Visualisation is an optional extra so the
algorithms can be used, and deployed, without a rendering stack.

### Repository layout

```
src/pypgraph/     the package: core, model, viz, exceptions
tests/            pytest suite, including a characterisation baseline
examples/         a runnable driver script (see examples/README.md)
graphs/           generated images (gitignored)
```

## Usage

### Basic concepts

The package provides three main classes.

#### 1. Material

Represents a material in the process network:

```python
from pypgraph import Material

raw_material_A = Material("Raw Material A")
product_B = Material("Product B")

# Pass an explicit id when the same node may be built more than once, e.g. when
# loading from a file or a database, so the copies compare and hash as one node.
starch = Material("Starch", id="starch")
```

#### 2. Operation

Represents a transformation that converts input materials into output materials:

```python
from pypgraph import Operation

operation = Operation(
    name="u1",
    m_in={raw_material_A, raw_material_C},
    m_out={product_B},
)
```

Several operations may perform the same conversion while representing different
technologies; they stay distinct nodes because each carries its own identifier.

#### 3. StructuralModel

Defines the overall network with products, raw materials and operations:

```python
from pypgraph import StructuralModel

products = {product_B}                             # target products
raw_materials = {raw_material_A, raw_material_C}    # available raw materials
operations = {operation_u1, operation_u2}          # all candidate operations

model = StructuralModel(P=products, R=raw_materials, O=operations)
```

### Key methods

#### Generate the maximal structure (MSG)

Returns the maximal structure: all materials and operations that can take part
in producing the products from the raw materials.

```python
maximal_structure = model.generate_maximal_structure()
maximal_structure.write_png_pydot("maximal_structure.png")
```

Returns a null graph (test with `.isnull`) when the products cannot all be
reached. The maximal structure *is* the superstructure: it contains every
solution structure (see the figure at the top of this README).

#### Generate solution structures (SSG)

Enumerates every feasible solution structure that produces the target products
from the raw materials.

```python
solution_structures = model.generate_solution_structures()
for i, solution in enumerate(solution_structures):
    solution.write_png_pydot(f"solution_{i}.png")
```

The structures are distinct — no operation set appears twice — and come back in
a stable order, so two runs of the same model give the same list.

SSG is exponential in the number of operations producing a shared material. When
running it on input you did not choose, bound it:

```python
from pypgraph import EnumerationLimitExceeded

try:
    structures = model.generate_solution_structures(max_structures=5000, timeout_s=20)
except EnumerationLimitExceeded as exc:
    print(exc)   # partial results are deliberately not returned
```

### Complete example

```python
from pypgraph import Material, Operation, StructuralModel

# Define materials
A = Material("A")
B = Material("B")
C = Material("C")
D = Material("D")
E = Material("E")

# Define operations (transformations)
u1 = Operation("u1", m_in={A, C}, m_out={B})
u2 = Operation("u2", m_in={B}, m_out={D, E})
u3 = Operation("u3", m_in={D}, m_out={C})

operations = {u1, u2, u3}
products = {E}           # want to produce material E
raw_materials = {A}      # only have access to material A

model = StructuralModel(P=products, R=raw_materials, O=operations)

maximal_structure = model.generate_maximal_structure()
print("Maximal structure:", maximal_structure.signature())

solutions = model.generate_solution_structures()
for i, solution in enumerate(solutions):
    print(f"Solution {i}: {len(solution.o)} operations, {len(solution.m)} materials")
```

A runnable version over a larger abstract network is in `examples/example.py`.

## Testing

```bash
pip install -e .[dev]
pytest
```

The suite includes a characterisation test that pins the maximal structure and
the full solution-structure enumeration for the example network by digest rather
than by count, so a change that preserved the number of structures while
altering which ones are returned still fails.

## Visualisation

Visualisation uses Graphviz (via pydot and NetworkX) to render PNG and DOT
output. Install the `viz` extra and a system Graphviz. Nodes are drawn as:

- **Operation nodes** — rectangular boxes (O-type)
- **Material nodes** — plain/elliptical shapes (M-type)

```python
model.write_png_pydot("structure.png")   # PNG
dot_source = model.to_dot()               # Graphviz DOT string
```

## Roadmap

Planned, not yet implemented:

- [ ] **Accelerated Branch-and-Bound (ABB)** — the combinatorially accelerated
  branch-and-bound algorithm of Friedler et al. (1996) for solving the MIP model
  of process network synthesis, to select the cost-optimal solution structure(s)
  from the superstructure. This adds the optimisation layer on top of the
  structural generation (MSG/SSG) implemented here.

## References

1. Friedler, F.; Tarjan, K.; Huang, Y. W.; Fan, L. T. (1992). "Graph-theoretic
   approach to process synthesis: axioms and theorems." *Chemical Engineering
   Science*, 47(8), 1973–1988.

2. Friedler, F.; Varga, J. B.; Fan, L. T. (1995). "Decision-mapping: a tool for
   consistent and complete decisions in process synthesis." *Chemical
   Engineering Science*, 50(11), 1755–1768.

3. Friedler, F.; Huang, Y. W.; Fan, L. T. (1992). "Combinatorial algorithms for
   process synthesis." *Computers & Chemical Engineering*, 16(Suppl. 1), 313–320.

4. Friedler, F.; Varga, J. B.; Feher, E.; Fan, L. T. (1996). "Combinatorially
   accelerated branch-and-bound method for solving the MIP model of process
   network synthesis." In *State of the Art in Global Optimization*, 609–626.
   Kluwer Academic Publishers.

## Acknowledgements

**Developed at**: Department of Chemical Engineering, Bangladesh University of
Engineering and Technology (BUET) for a thesis titled "FRAMEWORK DEVELOPMENT FOR
BIOREFINERY PROCESS REPOSITORY AND SUPERSTRUCTURE GENERATION FOR LCA-BASED
DECISION MAKING" by Mohammed Sakirul Alam and Ranat Das Prangon. The thesis has
been supervised by Dr. Kawnish Kirtania.

## License

pypgraph is released under the MIT License — see the [LICENSE](LICENSE) file.
