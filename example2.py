from pgraph import Material, Operation, StructuralModel

A = Material("A")
B = Material("B")
C = Material("C")
D = Material("D")
E = Material("E")
op1 = Operation("op1", {A, B}, {C})
op2 = Operation("op2", {C, D}, {E})

S = StructuralModel({E}, {A,B,D}, {op1, op2})
ms = S.generate_maximal_structure()
ms.write_png_pydot("example2.png")