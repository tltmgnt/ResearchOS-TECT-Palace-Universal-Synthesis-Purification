import Init
set_option warningAsError true

namespace Palace.GraphContract

theorem xorSelfZero (a : Bool) : Bool.xor a a = false := by
  cases a <;> rfl

theorem eqOfXorZero (a b : Bool) (h : Bool.xor a b = false) : a = b := by
  cases a <;> cases b
  · rfl
  · have bad : true = false := h
    cases bad
  · have bad : true = false := h
    cases bad
  · rfl

-- Abstract conditional reconstruction, with pointwise statements to avoid
-- functional extensionality or any classical/quotient axioms.
theorem reconstruct {E : Type u} {C : Type v}
    (cycle : (E → Bool) → Prop)
    (chord : C → E)
    (expand : (C → Bool) → E → Bool)
    (closed : ∀ x y, cycle x → cycle y →
      cycle (fun e => Bool.xor (x e) (y e)))
    (expansionCycle : ∀ a, cycle (expand a))
    (coordinates : ∀ a c, expand a (chord c) = a c)
    (forestZero : ∀ x, cycle x → (∀ c, x (chord c) = false) →
      ∀ e, x e = false)
    (x : E → Bool) (hx : cycle x) (e : E) :
    expand (fun c => x (chord c)) e = x e := by
  let a : C → Bool := fun c => x (chord c)
  let y : E → Bool := fun k => Bool.xor (x k) (expand a k)
  have hy : cycle y := closed x (expand a) hx (expansionCycle a)
  have hz : ∀ c, y (chord c) = false := by
    intro c
    change Bool.xor (x (chord c)) (expand a (chord c)) = false
    rw [coordinates a c]
    exact xorSelfZero (x (chord c))
  have hp : Bool.xor (x e) (expand a e) = false := forestZero y hy hz e
  exact (eqOfXorZero (x e) (expand a e) hp).symm

theorem uniqueCoefficients {E : Type u} {C : Type v}
    (chord : C → E) (expand : (C → Bool) → E → Bool)
    (coordinates : ∀ a c, expand a (chord c) = a c)
    (a b : C → Bool) (same : ∀ e, expand a e = expand b e) (c : C) :
    a c = b c := by
  calc
    a c = expand a (chord c) := (coordinates a c).symm
    _ = expand b (chord c) := same (chord c)
    _ = b c := coordinates b c

end Palace.GraphContract

#print axioms Palace.GraphContract.reconstruct
#print axioms Palace.GraphContract.uniqueCoefficients
