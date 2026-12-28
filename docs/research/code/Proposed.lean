module
public import QuantumLib.Core.Gates.Decompositions

@[expose] public section

open QuantumLib.Gates Matrix
open scoped Matrix

theorem swap_entries (a b c d : Fin 2) :
    (toProd (evalCircuit (qasm% { qreg q[2]; swap q[0], q[1]; }))).val (a,b) (c,d)
      = if (b,a) = (c,d) then 1 else 0 := by
  have h := congrFun (qasm_swap_mulVec (Pi.single (c, d) 1)) (a, b)
  simpa [Matrix.mulVec_single, Function.comp_apply, Pi.single_apply] using h

theorem swap_01 :
    (toProd (evalCircuit (qasm% { qreg q[2]; swap q[0], q[1]; }))).val (1, 0) (0, 1) = 1 := by
  simp [swap_entries]

#print axioms QuantumLib.Gates.qasm_swap_mulVec
#print axioms swap_entries
#print axioms swap_01
