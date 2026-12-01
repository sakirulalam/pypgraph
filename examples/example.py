"""Run MSG and SSG over a small abstract network and draw every structure.

The network has multi-output operations and a recycle, so the maximal structure
discards operations that cannot be reached from the raw materials, and several
solution structures exist. Images are written under ``graphs/`` at the
repository root; rendering needs the ``viz`` extra (``pip install -e .[viz]``).
"""

import os
from datetime import datetime
from pathlib import Path

from pypgraph import Material, Operation, StructuralModel

GRAPHS_DIR = Path(__file__).resolve().parents[1] / "graphs"

A = Material("A")
B = Material("B")
C = Material("C")
D = Material("D")
E = Material("E")
F = Material("F")
G = Material("G")
H = Material("H")
I = Material("I")
J = Material("J")
K = Material("K")
L = Material("L")
M = Material("M")
N = Material("N")
Q = Material("Q")
T = Material("T")
U = Material("U")
V = Material("V")

u1 = Operation("u1", m_in={F, C, D}, m_out={A})
u2 = Operation("u2", m_in={D}, m_out={B, G})
u3 = Operation("u3", m_in={E}, m_out={B, U})
u4 = Operation("u4", m_in={F, G}, m_out={C, D})
u5 = Operation("u5", m_in={G, H}, m_out={D})
u6 = Operation("u6", m_in={H, I}, m_out={E})
u7 = Operation("u7", m_in={J, K}, m_out={E})
u8 = Operation("u8", m_in={M}, m_out={G})
u9 = Operation("u9", m_in={N, Q}, m_out={H})
u10 = Operation("u10", m_in={T, U}, m_out={I})
u11 = Operation("u11", m_in={V}, m_out={J})

# Set of all candidate operations
O = {u1, u2, u3, u4, u5, u6, u7, u8, u9, u10, u11}

# Target products and available raw materials
P = {B}
R = {F, H, M, T}

S = StructuralModel(P, R, O)

# Create a folder named with the current datetime so repeated runs do not
# overwrite previous results. Not mandatory -- it just keeps output organised.
output_folder = os.path.join(GRAPHS_DIR, datetime.now().strftime("%Y-%m-%d_%H-%M-%S"))
os.makedirs(output_folder, exist_ok=True)

# Draw the problem itself.
S.write_png_pydot(os.path.join(output_folder, "structure.png"))

# MSG: the maximal structure.
ms = S.generate_maximal_structure()
ms.write_png_pydot(os.path.join(output_folder, "ms.png"))

# SSG: every solution structure.
ss_all = S.generate_solution_structures()
for i, ss in enumerate(ss_all):
    ss.write_png_pydot(os.path.join(output_folder, f"ss_{i}.png"))
    print(f"Solution {i}: {len(ss.o)} operations, {len(ss.m)} materials")
    print(f"  Operations: {list(ss.signature())}")
    print(f"  Materials: {[m.name for m in ss.materials]}")

print(f"\n{len(ss_all)} solution structures written to {output_folder}")
