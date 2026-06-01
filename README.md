# pypgraph

Python implementation of the P-graph (Process Graph) framework for Process Network Synthesis.

**Developed at**: Department of Chemical Engineering, Bangladesh University of Engineering and Technology (BUET) for a thesis titled "FRAMEWORK DEVELOPMENT FOR BIOREFINERY PROCESS REPOSITORY AND SUPERSTRUCTURE GENERATION FOR LCA METRIC BASED DECISION MAKING" by Mohammed Sakirul Alam and Ranat Das Prangon. The thesis has been supervised by [Dr. Kawnish Kirtania](https://scholar.google.com/citations?user=NLHH67QAAAAJ&hl=en).


## Background: P-graph

P-graph (Process Graph) is a directed bipartite graph-based methodology developed by **Ferenc Friedler** and **L.T. Fan** for modeling and optimizing process networks. It was first introduced in their groundbreaking work on process network synthesis (PNS) in 1992.

### What is P-graph?

P-graph is used to represent process networks as a bipartite graph with two types of nodes:

- **Material (M) nodes**: Represent input and output materials (raw materials, products, and intermediate materials)
- **Operation (O) nodes**: Represent transformation operations that convert input materials into output materials

The graph captures the relationships between materials and operations through directed edges:
- An edge from an operation (O) to a material (M) indicates that M is produced by O
- An edge from a material (M) to an operation (O) indicates that M is consumed by O

### Applications

P-graph methodology is widely used in:
- **Chemical process design**: Finding optimal process configurations
- **Process network synthesis**: Determining economically optimal production routes
- **Energy systems**: Optimizing energy conversion networks
- **Supply chain optimization**: Planning material flow networks
- **Workflow modeling**: Representing business process flows

## Installation

### Requirements

- Python 3.7+
- NetworkX
- Matplotlib
- Pydot (for graph visualization)
- Graphviz (system dependency, required for PNG output)

### Setup

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Usage

### Basic Concepts

The pypgraph module provides three main classes:

#### 1. Material
Represents a material in the process network:

```python
from pgraph import Material

# Create materials
raw_material_A = Material("Raw Material A")
product_B = Material("Product B")
```

#### 2. Operation
Represents a transformation operation that converts input materials to output materials:

```python
from pgraph import Operation, Material

input_materials = {raw_material_A, raw_material_C}
output_materials = {product_B}

operation = Operation(
    name="u1",
    m_in=input_materials,
    m_out=output_materials
)
```

#### 3. StructuralModel
Defines the overall process network structure with products, raw materials, and operations:

```python
from pgraph import StructuralModel

products = {product_B}  # Target products to produce
raw_materials = {raw_material_A, raw_material_C}  # Available raw materials
operations = {operation_u1, operation_u2, ...}    # All possible operations

# Create structural model
model = StructuralModel(P=products, R=raw_materials, O=operations)
```

### Key Methods

#### Generate Maximal Structure
Returns the maximal structure containing all possible materials and operations that can be used:

```python
maximal_structure = model.generate_maximal_structure()
maximal_structure.write_png_pydot('maximal_structure.png')
```

#### Generate Solution Structures
Finds all feasible solution structures that can produce the target products from raw materials:

```python
solution_structures = model.generate_solution_structures()
for i, solution in enumerate(solution_structures):
    solution.write_png_pydot(f'solution_{i}.png')
```

### Complete Example

```python
from pgraph import Material, Operation, StructuralModel
from datetime import datetime
import os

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

# Set of all operations
operations = {u1, u2, u3}

# Define target products and raw materials
products = {E}           # Want to produce material E
raw_materials = {A}      # Only have access to material A

# Create structural model
model = StructuralModel(P=products, R=raw_materials, O=operations)

# Create output folder with timestamp
output_folder = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
os.makedirs(output_folder, exist_ok=True)

# Generate and visualize structures
model.write_png_pydot(os.path.join(output_folder, 'structure.png'))

maximal_structure = model.generate_maximal_structure()
maximal_structure.write_png_pydot(os.path.join(output_folder, 'maximal.png'))

solutions = model.generate_solution_structures()
for i, solution in enumerate(solutions):
    solution.write_png_pydot(os.path.join(output_folder, f'solution_{i}.png'))
    print(f'Solution {i}: {len(solution.o)} operations, {len(solution.m)} materials')
```

## Visualization

The module uses Graphviz (via pydot and NetworkX) to generate PNG visualizations of the process networks. Each node is colored and shaped as follows:

- **Operation nodes**: Rectangular boxes (O-type nodes)
- **Material nodes**: Elliptical shapes (M-type nodes)

## Limitations and Future Development

### Current Features

The current version (v1.0) provides:
- Basic P-graph representation with materials and operations
- Structural model creation and analysis
- Maximal structure generation
- Solution structure enumeration
- Graph visualization via PNG output

### Planned Features

The accelerated branch-and-bound method for process network optimization (as described in Friedler et al., 1996) is **not yet implemented** but is scheduled for future development. This feature will enable:
- Optimal selection of cost-minimal solution structures
- Mixed-integer programming (MIP) model solving
- Economic evaluation of alternative process routes
- Rigorous optimization of process networks

Future versions will include this optimization capability to provide comprehensive process network synthesis functionality.

## References

1. Friedler, F.; Huang, Y.W.; Fan, L.T. (1992). "Combinatorial Algorithms for Process Synthesis". *Computers & Chemical Engineering*, 16(Suppl 1), 313-320.

2. Friedler, F.; Varga, J. B.; Feher, E.; Fan, L. T. (1996). "Combinatorially Accelerated Branch-and-Bound Method for Solving the MIP Model of Process Network Synthesis". In *State of the Art in Global Optimization* (pp. 609-626). Kluwer Academic Publishers.

## License

See LICENSE file for details.
