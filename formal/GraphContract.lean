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

-- A finite elimination witness is independent of the chain values.
-- A row states that e is the sole not-yet-eliminated edge in its parity equation.
def parity {E : Type u} (x : E → Bool) : List E → Bool
  | [] => false
  | e :: es => Bool.xor (x e) (parity x es)

theorem parityZero {E : Type u} (x : E → Bool) (es : List E)
    (h : ∀ e, e ∈ es → x e = false) : parity x es = false := by
  induction es with
  | nil => rfl
  | cons e rest ih =>
    have he : x e = false := h e (List.Mem.head rest)
    have hr : parity x rest = false :=
      ih (fun f hf => h f (List.Mem.tail e hf))
    calc
      parity x (e :: rest) = Bool.xor (x e) (parity x rest) := rfl
      _ = Bool.xor false false := by rw [he, hr]
      _ = false := rfl

inductive Schedule {E : Type u} (row : E → List E → Prop) (seeds : List E) :
    List E → Prop where
  | start : Schedule row seeds seeds
  | step {known : List E} {e : E} {others : List E} :
      Schedule row seeds known →
      (∀ f, f ∈ others → f ∈ known) →
      row e others →
      Schedule row seeds (e :: known)

theorem scheduleZero {E : Type u} (row : E → List E → Prop)
    (seeds done : List E) (schedule : Schedule row seeds done)
    (x : E → Bool) (seedZero : ∀ e, e ∈ seeds → x e = false)
    (equations : ∀ e others, row e others →
      Bool.xor (x e) (parity x others) = false) :
    ∀ e, e ∈ done → x e = false := by
  induction schedule with
  | start => exact seedZero
  | @step known e others _prior inputs valid ih =>
    have hp : parity x others = false :=
      parityZero x others (fun f hf => ih f (inputs f hf))
    have hx := equations e others valid
    rw [hp] at hx
    have he : x e = false := eqOfXorZero (x e) false hx
    intro f hf
    cases hf with
    | head => exact he
    | tail _ mem => exact ih f mem

theorem forestZeroFromSchedule {E : Type u} {C : Type v}
    (cycle : (E → Bool) → Prop) (chord : C → E)
    (row : E → List E → Prop) (seeds done : List E)
    (schedule : Schedule row seeds done)
    (seedChords : ∀ e, e ∈ seeds → ∃ c, chord c = e)
    (covers : ∀ e, e ∈ done)
    (equations : ∀ x, cycle x → ∀ e others, row e others →
      Bool.xor (x e) (parity x others) = false)
    (x : E → Bool) (hx : cycle x)
    (zeroChords : ∀ c, x (chord c) = false) (e : E) :
    x e = false := by
  have seedZero : ∀ f, f ∈ seeds → x f = false := by
    intro f hf
    obtain ⟨c, hc⟩ := seedChords f hf
    exact (congrArg x hc).symm.trans (zeroChords c)
  exact scheduleZero row seeds done schedule x seedZero
    (equations x hx) e (covers e)

theorem reconstructFromSchedule {E : Type u} {C : Type v}
    (cycle : (E → Bool) → Prop) (chord : C → E)
    (expand : (C → Bool) → E → Bool)
    (closed : ∀ x y, cycle x → cycle y →
      cycle (fun e => Bool.xor (x e) (y e)))
    (expansionCycle : ∀ a, cycle (expand a))
    (coordinates : ∀ a c, expand a (chord c) = a c)
    (row : E → List E → Prop) (seeds done : List E)
    (schedule : Schedule row seeds done)
    (seedChords : ∀ e, e ∈ seeds → ∃ c, chord c = e)
    (covers : ∀ e, e ∈ done)
    (equations : ∀ x, cycle x → ∀ e others, row e others →
      Bool.xor (x e) (parity x others) = false)
    (x : E → Bool) (hx : cycle x) (e : E) :
    expand (fun c => x (chord c)) e = x e :=
  reconstruct cycle chord expand closed expansionCycle coordinates
    (forestZeroFromSchedule cycle chord row seeds done schedule seedChords covers equations)
    x hx e

-- Explicit list inclusion witness, with no imported equivalence lemmas.
inductive KnownList {E : Type u} (known : List E) : List E → Prop where
  | nil : KnownList known []
  | cons {e : E} {es : List E} :
      e ∈ known → KnownList known es → KnownList known (e :: es)

theorem knownListMember {E : Type u} {known xs : List E}
    (h : KnownList known xs) : ∀ e, e ∈ xs → e ∈ known := by
  induction h with
  | nil =>
    intro e hm
    cases hm
  | @cons e es he _rest ih =>
    intro f hm
    cases hm with
    | head => exact he
    | tail _ mem => exact ih f mem

theorem scheduleStepFromList {E : Type u} {row : E → List E → Prop}
    {seeds known : List E} {e : E} {others : List E}
    (prior : Schedule row seeds known)
    (inputs : KnownList known others) (valid : row e others) :
    Schedule row seeds (e :: known) :=
  Schedule.step prior (knownListMember inputs) valid

def incidenceRow {E : Type u} (rows : List (List E)) (e : E)
    (others : List E) : Prop := (e :: others) ∈ rows

def cycleOnRows {E : Type u} (rows : List (List E)) (x : E → Bool) : Prop :=
  ∀ r, r ∈ rows → parity x r = false

theorem coveredZeroOnRows {E : Type u} (rows : List (List E))
    (seeds done all : List E) (schedule : Schedule (incidenceRow rows) seeds done)
    (coverage : KnownList done all) (x : E → Bool)
    (seedZero : ∀ e, e ∈ seeds → x e = false)
    (cycle : cycleOnRows rows x) :
    ∀ e, e ∈ all → x e = false := by
  have equations : ∀ e others, incidenceRow rows e others →
      Bool.xor (x e) (parity x others) = false := by
    intro e others h
    exact cycle (e :: others) h
  intro e he
  exact scheduleZero (incidenceRow rows) seeds done schedule x seedZero equations
    e (knownListMember coverage e he)

end Palace.GraphContract

#print axioms Palace.GraphContract.reconstruct
#print axioms Palace.GraphContract.uniqueCoefficients

#print axioms Palace.GraphContract.parityZero
#print axioms Palace.GraphContract.scheduleZero
#print axioms Palace.GraphContract.forestZeroFromSchedule
#print axioms Palace.GraphContract.reconstructFromSchedule

#print axioms Palace.GraphContract.knownListMember
#print axioms Palace.GraphContract.scheduleStepFromList
#print axioms Palace.GraphContract.coveredZeroOnRows
