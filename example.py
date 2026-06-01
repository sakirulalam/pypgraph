from pgraph import Material, Operation, StructuralModel
import os
from datetime import datetime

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

# Set of all operations
O = {u1, u2, u3, u4, u5, u6, u7, u8, u9, u10, u11}

# Define product and raw materials set
P = {B}
R = {F, H, M, T}


S = StructuralModel(P, R, O)

# Create a folder with current datetime in readable format
# This is not mandatory, but it helps to keep the output organized and prevents
# overwriting previous results
output_folder = os.path.join("graphs", datetime.now().strftime('%Y-%m-%d_%H-%M-%S'))
os.makedirs(output_folder, exist_ok=True)

S.write_png_pydot(os.path.join(output_folder, 'structure.png')) # write the structure to a png file

ms = S.generate_maximal_structure() # generate the maximal structure
ms.write_png_pydot(os.path.join(output_folder, 'ms.png')) # write the maximal structure to a png file

ss_all = S.generate_solution_structures() # generate all structural solutions
for i, ss in enumerate(ss_all):
    ss.write_png_pydot(os.path.join(output_folder, f'ss_{i}.png')) # write each structural solution to a png file
    # for all solutions, print the number of operations and materials
    # and also their names
    print(f'Solution {i}: {len(ss.o)} operations, {len(ss.m)} materials')
    print(f'  Operations: {[o.name for o in ss.o]}')
    print(f'  Materials: {[m.name for m in ss.m]}')
