import Mathlib.LinearAlgebra.Matrix.Permutation

open Matrix
open scoped Matrix

variable {ι R : Type*} [Fintype ι] [DecidableEq ι]
    [CommRing R] (σ : Equiv.Perm ι)

example : reindex σ σ (1 : Matrix ι ι R) = 1 :=
  submatrix_one_equiv σ.symm

example (v : ι → R) : σ.permMatrix R *ᵥ v = v ∘ σ :=
  permMatrix_mulVec σ

theorem action_iff_entries (M : Matrix ι ι R) :
    (∀ v, M *ᵥ v = v ∘ σ) ↔
    ∀ i j, M i j = if σ i = j then 1 else 0 := by
  constructor
  · intro h i j
    have hij := congrFun (h (Pi.single j 1)) i
    simpa [mulVec_single, Function.comp_apply, Pi.single_apply] using hij
  · intro h v
    have p : M = σ.permMatrix R := by
      ext i j
      rw [h]
      simp
    rw [p, permMatrix_mulVec]

example (i : ι) :
    σ.permMatrix R *ᵥ Pi.single (σ i) 1 = Pi.single i 1 := by
  rw [permMatrix_mulVec]
  ext j
  simp [Pi.single_apply]
