from pgraph import Material, Operation, StructuralModel
import os

A = Material("A")
B = Material("B")
C = Material("C")
D = Material("D")
E = Material("E")
op1 = Operation("op1", {A, B}, {C})
op2 = Operation("op2", {C, D}, {E})
O = {op1, op2}

# how to find the augmented set of materials R_aug?
mat_out_O = set().union(*(y.m_out for y in O))
mat_in_O = set().union(*(y.m_in for y in O))
mat_O = mat_out_O | mat_in_O
R_init = {A, B} # the already provided set of raw materials
R_cand = mat_O - mat_out_O
R_aug = R_init | R_cand
print(R_aug) # gets {A, B, D}

S = StructuralModel({E}, R_aug, O)
ms = S.generate_maximal_structure()

os.makedirs("graphs", exist_ok=True)
ms.write_png_pydot("graphs/r_aug.png")