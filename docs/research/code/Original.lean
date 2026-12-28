module
public import QuantumLib.Core.Gates.Decompositions

@[expose] public section

open QuantumLib.Gates Matrix
open scoped Matrix
noncomputable section

def actual : 𝐔[Fin 2 × Fin 2] := toProd (evalCircuit (qasm% { qreg q[2]; swap q[0], q[1]; }))

theorem old_is_identity : actual = 1 := by
  simp only [actual, evalCircuit_cons, evalCircuit_nil, one_mul, gSWAP, toProd_embed01,
    swapUnitary, reindexUnitary_one]

theorem old_wrong : actual.val (1, 0) (0, 1) ≠ 1 := by
  rw [old_is_identity, Matrix.UnitaryGroup.one_val]
  simp

#print axioms old_is_identity
#print axioms old_wrong
