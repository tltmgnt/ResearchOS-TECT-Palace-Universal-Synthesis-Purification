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

-- Endpoint-derived incidence, independent of the Python row builder.
def incidenceAt (v : Nat) : Nat → List (Nat × Nat) → List Nat
  | _, [] => []
  | i, e :: es =>
    match (v == e.1) || (v == e.2) with
    | true => i :: incidenceAt v (i+1) es
    | false => incidenceAt v (i+1) es

def endpointBoundary (v : Nat) (x : Nat → Bool) :
    Nat → List (Nat × Nat) → Bool
  | _, [] => false
  | i, e :: es =>
    match (v == e.1) || (v == e.2) with
    | true => Bool.xor (x i) (endpointBoundary v x (i+1) es)
    | false => endpointBoundary v x (i+1) es

theorem incidenceParity (v : Nat) (x : Nat → Bool)
    (i : Nat) (edges : List (Nat × Nat)) :
    parity x (incidenceAt v i edges) = endpointBoundary v x i edges := by
  induction edges generalizing i with
  | nil => rfl
  | cons e es ih =>
    change parity x (match (v == e.1) || (v == e.2) with
      | true => i :: incidenceAt v (i+1) es
      | false => incidenceAt v (i+1) es) =
      (match (v == e.1) || (v == e.2) with
      | true => Bool.xor (x i) (endpointBoundary v x (i+1) es)
      | false => endpointBoundary v x (i+1) es)
    cases (v == e.1) || (v == e.2)
    · exact ih (i+1)
    · exact congrArg (Bool.xor (x i)) (ih (i+1))

theorem xorSwap (a b c : Bool) :
    Bool.xor b (Bool.xor a c) = Bool.xor a (Bool.xor b c) := by
  cases a <;> cases b <;> cases c <;> rfl

def swapHead {E : Type u} : List E → List E
  | a :: b :: rest => b :: a :: rest
  | xs => xs

theorem paritySwapHead {E : Type u} (x : E → Bool) (xs : List E) :
    parity x (swapHead xs) = parity x xs := by
  cases xs with
  | nil => rfl
  | cons a rest =>
    cases rest with
    | nil => rfl
    | cons b tail =>
      exact xorSwap (x a) (x b) (parity x tail)

def promoteAt {E : Type u} : Nat → List E → List E
  | 0, xs => xs
  | _+1, [] => []
  | k+1, e :: es => swapHead (e :: promoteAt k es)

theorem parityPromoteAt {E : Type u} (x : E → Bool) (k : Nat) (xs : List E) :
    parity x (promoteAt k xs) = parity x xs := by
  induction k generalizing xs with
  | zero => rfl
  | succ k ih =>
    cases xs with
    | nil => rfl
    | cons e es =>
      calc
        parity x (promoteAt (k+1) (e :: es)) =
            parity x (e :: promoteAt k es) := paritySwapHead x _
        _ = Bool.xor (x e) (parity x (promoteAt k es)) := rfl
        _ = Bool.xor (x e) (parity x es) := by rw [ih es]
        _ = parity x (e :: es) := rfl

-- Each pair is (vertex index, position of pivot in canonical incidence row).
def rowsFor (edges : List (Nat × Nat)) : List (Nat × Nat) → List (List Nat)
  | [] => []
  | p :: ps => promoteAt p.2 (incidenceAt p.1 0 edges) :: rowsFor edges ps

def endpointCycle (edges order : List (Nat × Nat)) (x : Nat → Bool) : Prop :=
  ∀ p, p ∈ order → endpointBoundary p.1 x 0 edges = false

theorem cycleFromEndpoints (edges order : List (Nat × Nat)) (x : Nat → Bool)
    (h : endpointCycle edges order x) : cycleOnRows (rowsFor edges order) x := by
  induction order with
  | nil =>
    intro r hr
    cases hr
  | cons p ps ih =>
    have ht : endpointCycle edges ps x :=
      fun q hq => h q (List.Mem.tail p hq)
    intro r hr
    change r ∈ (promoteAt p.2 (incidenceAt p.1 0 edges) :: rowsFor edges ps) at hr
    cases hr with
    | head =>
      calc
        parity x (promoteAt p.2 (incidenceAt p.1 0 edges)) =
            parity x (incidenceAt p.1 0 edges) := parityPromoteAt x p.2 _
        _ = endpointBoundary p.1 x 0 edges := incidenceParity p.1 x 0 edges
        _ = false := h p (List.Mem.head ps)
    | tail _ hm => exact ih ht r hm

theorem endpointsFromCycle (edges order : List (Nat × Nat)) (x : Nat → Bool)
    (h : cycleOnRows (rowsFor edges order) x) : endpointCycle edges order x := by
  induction order with
  | nil =>
    intro p hp
    cases hp
  | cons p ps ih =>
    intro q hq
    cases hq with
    | head =>
      calc
        endpointBoundary p.1 x 0 edges =
            parity x (incidenceAt p.1 0 edges) := (incidenceParity p.1 x 0 edges).symm
        _ = parity x (promoteAt p.2 (incidenceAt p.1 0 edges)) :=
            (parityPromoteAt x p.2 _).symm
        _ = false := h _ (List.Mem.head (rowsFor edges ps))
    | tail _ hm =>
      exact ih (fun r hr => h r (List.Mem.tail (promoteAt p.2 (incidenceAt p.1 0 edges)) hr)) q hm

-- Undirected reachability is the reflexive, symmetric, transitive closure
-- of membership in the supplied numeric endpoint list.
inductive Reach (edges : List (Nat × Nat)) : Nat → Nat → Prop where
  | refl (a : Nat) : Reach edges a a
  | edge {a b : Nat} : (a,b) ∈ edges → Reach edges a b
  | symm {a b : Nat} : Reach edges a b → Reach edges b a
  | trans {a b c : Nat} : Reach edges a b → Reach edges b c → Reach edges a c

inductive LabelEdges (label : Nat → Nat) : List (Nat × Nat) → Prop where
  | nil : LabelEdges label []
  | cons {p : Nat × Nat} {ps : List (Nat × Nat)} :
      label p.1 = label p.2 → LabelEdges label ps → LabelEdges label (p :: ps)

theorem edgeLabel {label : Nat → Nat} {edges : List (Nat × Nat)}
    (h : LabelEdges label edges) :
    ∀ p, p ∈ edges → label p.1 = label p.2 := by
  induction h with
  | nil =>
    intro p hp
    cases hp
  | @cons p ps hp _prior ih =>
    intro q hq
    cases hq with
    | head => exact hp
    | tail _ hm => exact ih q hm

theorem reachPreservesLabel {edges : List (Nat × Nat)} {label : Nat → Nat}
    (consistent : LabelEdges label edges) {a b : Nat} (h : Reach edges a b) :
    label a = label b := by
  induction h with
  | refl a => rfl
  | @edge a b mem => exact edgeLabel consistent (a,b) mem
  | symm _ ih => exact ih.symm
  | trans _ _ ih1 ih2 => exact ih1.trans ih2

inductive RootPaths (edges : List (Nat × Nat)) (label : Nat → Nat) :
    List Nat → Prop where
  | nil : RootPaths edges label []
  | cons {v : Nat} {vs : List Nat} :
      Reach edges v (label v) → RootPaths edges label vs →
      RootPaths edges label (v :: vs)

theorem rootPath {edges : List (Nat × Nat)} {label : Nat → Nat} {vertices : List Nat}
    (h : RootPaths edges label vertices) :
    ∀ v, v ∈ vertices → Reach edges v (label v) := by
  induction h with
  | nil =>
    intro v hv
    cases hv
  | @cons v vs hv _prior ih =>
    intro w hw
    cases hw with
    | head => exact hv
    | tail _ hm => exact ih w hm

theorem componentPartition {edges : List (Nat × Nat)} {label : Nat → Nat}
    {vertices : List Nat} (consistent : LabelEdges label edges)
    (paths : RootPaths edges label vertices) (a b : Nat)
    (ha : a ∈ vertices) (hb : b ∈ vertices) :
    Reach edges a b ↔ label a = label b := by
  constructor
  · exact reachPreservesLabel consistent
  · intro equal
    have pa := rootPath paths a ha
    have pb := rootPath paths b hb
    rw [equal] at pa
    exact Reach.trans pa (Reach.symm pb)

def hasLabel (a : Nat) : List Nat → Bool
  | [] => false
  | b :: bs => (a == b) || hasLabel a bs

def distinctLabels : List Nat → List Nat
  | [] => []
  | a :: xs =>
    let rest := distinctLabels xs
    if hasLabel a rest then rest else a :: rest

-- Finite vertex words represent sums of basis vertices over F2.
-- Swap and cancellation present the free F2 module; move imposes
-- the edge-boundary relation [a] + [b] = 0.
inductive WordEq (edges : List (Nat × Nat)) : List Nat → List Nat → Prop where
  | refl (xs : List Nat) : WordEq edges xs xs
  | symm {xs ys : List Nat} : WordEq edges xs ys → WordEq edges ys xs
  | trans {xs ys zs : List Nat} : WordEq edges xs ys → WordEq edges ys zs → WordEq edges xs zs
  | cons (a : Nat) {xs ys : List Nat} : WordEq edges xs ys → WordEq edges (a :: xs) (a :: ys)
  | swap (a b : Nat) (xs : List Nat) : WordEq edges (a :: b :: xs) (b :: a :: xs)
  | cancel (a : Nat) (xs : List Nat) : WordEq edges (a :: a :: xs) xs
  | move {a b : Nat} (xs : List Nat) : (a,b) ∈ edges → WordEq edges (a :: xs) (b :: xs)

theorem pureLift (edges : List (Nat × Nat)) {xs ys : List Nat}
    (h : WordEq [] xs ys) : WordEq edges xs ys := by
  induction h with
  | refl xs => exact WordEq.refl xs
  | symm _ ih => exact WordEq.symm ih
  | trans _ _ ih1 ih2 => exact WordEq.trans ih1 ih2
  | cons a _ ih => exact WordEq.cons a ih
  | swap a b xs => exact WordEq.swap a b xs
  | cancel a xs => exact WordEq.cancel a xs
  | move _ mem => cases mem

theorem reachTransport {edges : List (Nat × Nat)} {a b : Nat}
    (h : Reach edges a b) (xs : List Nat) : WordEq edges (a :: xs) (b :: xs) := by
  induction h with
  | refl a => exact WordEq.refl (a :: xs)
  | edge mem => exact WordEq.move xs mem
  | symm _ ih => exact WordEq.symm ih
  | trans _ _ ih1 ih2 => exact WordEq.trans ih1 ih2

theorem wordMapSound {edges : List (Nat × Nat)} {label : Nat → Nat}
    (consistent : LabelEdges label edges) {xs ys : List Nat}
    (h : WordEq edges xs ys) : WordEq [] (xs.map label) (ys.map label) := by
  induction h with
  | refl xs => exact WordEq.refl (xs.map label)
  | symm _ ih => exact WordEq.symm ih
  | trans _ _ ih1 ih2 => exact WordEq.trans ih1 ih2
  | cons a _ ih => exact WordEq.cons (label a) ih
  | swap a b xs => exact WordEq.swap (label a) (label b) (xs.map label)
  | cancel a xs => exact WordEq.cancel (label a) (xs.map label)
  | @move a b xs mem =>
    have equal := edgeLabel consistent (a,b) mem
    change WordEq [] (label a :: xs.map label) (label b :: xs.map label)
    rw [equal]
    exact WordEq.refl _

theorem wordToRoots {edges : List (Nat × Nat)} {label : Nat → Nat}
    {vertices : List Nat} (paths : RootPaths edges label vertices)
    (xs : List Nat) (inside : ∀ v, v ∈ xs → v ∈ vertices) :
    WordEq edges xs (xs.map label) := by
  induction xs with
  | nil => exact WordEq.refl []
  | cons a rest ih =>
    have pa := rootPath paths a (inside a (List.Mem.head rest))
    have tail := ih (fun v hv => inside v (List.Mem.tail a hv))
    exact WordEq.trans (reachTransport pa rest) (WordEq.cons (label a) tail)

-- Relation-level identification: no quotient extensionality or dimension
-- axiom is used. Both directions hold for every finite supported word.
theorem h0WordIdentification {edges : List (Nat × Nat)} {label : Nat → Nat}
    {vertices : List Nat} (consistent : LabelEdges label edges)
    (paths : RootPaths edges label vertices) (xs ys : List Nat)
    (hx : ∀ v, v ∈ xs → v ∈ vertices) (hy : ∀ v, v ∈ ys → v ∈ vertices) :
    WordEq edges xs ys ↔ WordEq [] (xs.map label) (ys.map label) := by
  constructor
  · exact wordMapSound consistent
  · intro h
    exact WordEq.trans (wordToRoots paths xs hx)
      (WordEq.trans (pureLift edges h) (WordEq.symm (wordToRoots paths ys hy)))

theorem xorCancelPair (a b : Bool) :
    Bool.xor a (Bool.xor a b) = b := by
  cases a <;> cases b <;> rfl

-- Every edge-compatible Boolean coordinate is an invariant of the relation.
theorem wordParityInvariant {edges : List (Nat × Nat)} (weight : Nat → Bool)
    (compatible : ∀ a b, (a,b) ∈ edges → weight a = weight b)
    {xs ys : List Nat} (h : WordEq edges xs ys) :
    parity weight xs = parity weight ys := by
  induction h with
  | refl _ => rfl
  | symm _ ih => exact ih.symm
  | trans _ _ ih1 ih2 => exact ih1.trans ih2
  | cons a _ ih => exact congrArg (Bool.xor (weight a)) ih
  | swap a b xs => exact (xorSwap (weight a) (weight b) (parity weight xs)).symm
  | cancel a xs => exact xorCancelPair (weight a) (parity weight xs)
  | @move a b xs mem =>
    exact congrArg (fun t => Bool.xor t (parity weight xs)) (compatible a b mem)

-- Explicit finite Boolean matrices, with dimensions supplied by the
-- certificate contract. Out-of-range entries are zero.
def bitAt : Nat → List Bool → Bool
  | _, [] => false
  | 0, a :: _ => a
  | k+1, _ :: rest => bitAt k rest

def dot : List Bool → List Bool → Bool
  | a :: restA, b :: restB => Bool.xor (a && b) (dot restA restB)
  | _, _ => false

def matrixProduct (width : Nat) (a b : List (List Bool)) : List (List Bool) :=
  a.map (fun row => (List.range width).map
    (fun j => dot row (b.map (fun colRow => bitAt j colRow))))

def identityMatrix (n : Nat) : List (List Bool) :=
  (List.range n).map (fun i => (List.range n).map (fun j => i == j))

def boundaryMatrix (vertices : List Nat) (edges : List (Nat × Nat)) : List (List Bool) :=
  vertices.map (fun v => edges.map (fun e => (v == e.1) || (v == e.2)))

-- The abstract split-factorization argument is conditional on map-level
-- identities. The concrete matrix checks below are separate evidence.
theorem splitFactorImage {X R Y : Type}
    (a : X → Y) (b : R → Y) (c : X → R) (s : R → X)
    (factor : ∀ x, a x = b (c x))
    (rightInv : ∀ r, c (s r) = r) (y : Y) :
    (∃ x, a x = y) ↔ (∃ r, b r = y) := by
  constructor
  · intro h
    obtain ⟨x, hx⟩ := h
    exact ⟨c x, (factor x).symm.trans hx⟩
  · intro h
    obtain ⟨r, hr⟩ := h
    refine ⟨s r, ?_⟩
    calc
      a (s r) = b (c (s r)) := factor (s r)
      _ = b r := congrArg b (rightInv r)
      _ = y := hr

theorem splitFactorCoordinates {R Y : Type}
    (b : R → Y) (l : Y → R) (leftInverse : ∀ r, l (b r) = r)
    (r t : R) (h : b r = b t) : r = t :=
  (leftInverse r).symm.trans ((congrArg l h).trans (leftInverse t))

-- Boolean vectors use zero padding for addition and dot products.
-- On equal-length lists this is ordinary coordinatewise F2 addition.
def xorVector : List Bool → List Bool → List Bool
  | [], ys => ys
  | xs, [] => xs
  | a :: xs, b :: ys => Bool.xor a b :: xorVector xs ys

theorem xorLeftZero (a : Bool) : Bool.xor false a = a := by
  cases a <;> rfl

theorem xorRightZero (a : Bool) : Bool.xor a false = a := by
  cases a <;> rfl

theorem andXor (a b c : Bool) :
    (a && Bool.xor b c) = Bool.xor (a && b) (a && c) := by
  cases a <;> cases b <;> cases c <;> rfl

theorem xorFour (a b c d : Bool) :
    Bool.xor (Bool.xor a b) (Bool.xor c d) =
      Bool.xor (Bool.xor a c) (Bool.xor b d) := by
  cases a <;> cases b <;> cases c <;> cases d <;> rfl

theorem dotAdd (row xs ys : List Bool) :
    dot row (xorVector xs ys) = Bool.xor (dot row xs) (dot row ys) := by
  induction row generalizing xs ys with
  | nil => rfl
  | cons a rest ih =>
    cases xs with
    | nil =>
      cases ys with
      | nil => rfl
      | cons c cs => exact (xorLeftZero (dot (a :: rest) (c :: cs))).symm
    | cons b bs =>
      cases ys with
      | nil => exact (xorRightZero (dot (a :: rest) (b :: bs))).symm
      | cons c cs =>
        change Bool.xor (a && Bool.xor b c) (dot rest (xorVector bs cs)) =
          Bool.xor (Bool.xor (a && b) (dot rest bs))
            (Bool.xor (a && c) (dot rest cs))
        rw [andXor, ih bs cs]
        exact xorFour (a && b) (a && c) (dot rest bs) (dot rest cs)

def matrixApply (a : List (List Bool)) (x : List Bool) : List Bool :=
  a.map (fun row => dot row x)

theorem matrixApplyAdd (a : List (List Bool)) (x y : List Bool) :
    matrixApply a (xorVector x y) =
      xorVector (matrixApply a x) (matrixApply a y) := by
  induction a with
  | nil => rfl
  | cons row rows ih =>
    change dot row (xorVector x y) :: matrixApply rows (xorVector x y) =
      Bool.xor (dot row x) (dot row y) ::
        xorVector (matrixApply rows x) (matrixApply rows y)
    rw [dotAdd, ih]

theorem composeApplyAdd (a b : List (List Bool)) (x y : List Bool) :
    matrixApply a (matrixApply b (xorVector x y)) =
      xorVector (matrixApply a (matrixApply b x)) (matrixApply a (matrixApply b y)) := by
  calc
    matrixApply a (matrixApply b (xorVector x y)) =
        matrixApply a (xorVector (matrixApply b x) (matrixApply b y)) :=
      congrArg (matrixApply a) (matrixApplyAdd b x y)
    _ = _ := matrixApplyAdd a (matrixApply b x) (matrixApply b y)

def basisVector : Nat → Nat → List Bool
  | 0, _ => []
  | n+1, 0 => true :: List.replicate n false
  | n+1, i+1 => false :: basisVector n i

-- Finite coordinate words allow arbitrary repetition and cancellation.
def wordVector (n : Nat) : List Nat → List Bool
  | [] => List.replicate n false
  | i :: rest => xorVector (basisVector n i) (wordVector n rest)

inductive BasisAgreement (n : Nat) (f g : List Bool → List Bool) :
    List Nat → Prop where
  | nil : BasisAgreement n f g []
  | cons {i : Nat} {rest : List Nat} :
      f (basisVector n i) = g (basisVector n i) →
      BasisAgreement n f g rest → BasisAgreement n f g (i :: rest)

theorem basisAgreementAt {n : Nat} {f g : List Bool → List Bool} {indices : List Nat}
    (h : BasisAgreement n f g indices) :
    ∀ i, i ∈ indices → f (basisVector n i) = g (basisVector n i) := by
  induction h with
  | nil =>
    intro i hi
    cases hi
  | @cons i rest hi _prior ih =>
    intro j hj
    cases hj with
    | head => exact hi
    | tail _ hm => exact ih j hm

theorem mapsAgreeOnWords (n : Nat) (f g : List Bool → List Bool)
    (fAdd : ∀ x y, f (xorVector x y) = xorVector (f x) (f y))
    (gAdd : ∀ x y, g (xorVector x y) = xorVector (g x) (g y))
    (zeroAgree : f (List.replicate n false) = g (List.replicate n false))
    (indices : List Nat) (agree : BasisAgreement n f g indices)
    (word : List Nat) (inside : ∀ i, i ∈ word → i ∈ indices) :
    f (wordVector n word) = g (wordVector n word) := by
  induction word with
  | nil => exact zeroAgree
  | cons i rest ih =>
    have headEq := basisAgreementAt agree i (inside i (List.Mem.head rest))
    have tailEq := ih (fun j hj => inside j (List.Mem.tail i hj))
    change f (xorVector (basisVector n i) (wordVector n rest)) =
      g (xorVector (basisVector n i) (wordVector n rest))
    calc
      _ = xorVector (f (basisVector n i)) (f (wordVector n rest)) := fAdd _ _
      _ = xorVector (g (basisVector n i)) (g (wordVector n rest)) := by rw [headEq, tailEq]
      _ = _ := (gAdd _ _).symm

-- Abstract kernel/image splitting; these hypotheses are stated explicitly.
theorem splitKernel {X R Y : Type}
    (a : X → Y) (b : R → Y) (c : X → R) (l : Y → R)
    (factor : ∀ x, a x = b (c x)) (leftInv : ∀ r, l (b r) = r)
    (zeroR : R) (zeroY : Y) (zeroB : b zeroR = zeroY) (x : X) :
    a x = zeroY ↔ c x = zeroR := by
  constructor
  · intro h
    apply splitFactorCoordinates b l leftInv
    exact (factor x).symm.trans (h.trans zeroB.symm)
  · intro h
    exact (factor x).trans ((congrArg b h).trans zeroB)

theorem splitDecompose {X R : Type}
    (addX : X → X → X) (addR : R → R → R)
    (c : X → R) (s : R → X) (zeroR : R)
    (linearC : ∀ x y, c (addX x y) = addR (c x) (c y))
    (rightInv : ∀ r, c (s r) = r)
    (cancelR : ∀ r, addR r r = zeroR)
    (cancelX : ∀ x y, addX (addX x y) y = x) (x : X) :
    c (addX x (s (c x))) = zeroR ∧
    addX (addX x (s (c x))) (s (c x)) = x := by
  constructor
  · calc
      _ = addR (c x) (c (s (c x))) := linearC _ _
      _ = addR (c x) (c x) := congrArg (addR (c x)) (rightInv (c x))
      _ = zeroR := cancelR (c x)
  · exact cancelX x (s (c x))

-- A constructive encoder for every finite Boolean coordinate list.
def coordinateIndices : Nat → List Nat
  | 0 => []
  | n+1 => 0 :: (coordinateIndices n).map Nat.succ

def encodeVector : List Bool → List Nat
  | [] => []
  | false :: xs => (encodeVector xs).map Nat.succ
  | true :: xs => 0 :: (encodeVector xs).map Nat.succ

theorem zeroVectorLeft (xs : List Bool) :
    xorVector (List.replicate xs.length false) xs = xs := by
  induction xs with
  | nil => rfl
  | cons b rest ih =>
    change Bool.xor false b :: xorVector (List.replicate rest.length false) rest =
      b :: rest
    rw [xorLeftZero, ih]

theorem shiftWord (n : Nat) (word : List Nat) :
    wordVector (n+1) (word.map Nat.succ) = false :: wordVector n word := by
  induction word with
  | nil => rfl
  | cons i rest ih =>
    change xorVector (false :: basisVector n i) (wordVector (n+1) (rest.map Nat.succ)) =
      false :: xorVector (basisVector n i) (wordVector n rest)
    rw [ih]
    rfl

theorem wordComplete (xs : List Bool) :
    wordVector xs.length (encodeVector xs) = xs := by
  induction xs with
  | nil => rfl
  | cons b rest ih =>
    cases b
    · exact (shiftWord rest.length (encodeVector rest)).trans (congrArg (List.cons false) ih)
    · change xorVector (true :: List.replicate rest.length false)
        (wordVector (rest.length+1) ((encodeVector rest).map Nat.succ)) = true :: rest
      rw [shiftWord, ih]
      change true :: xorVector (List.replicate rest.length false) rest = true :: rest
      rw [zeroVectorLeft]

theorem mappedMember {A B : Type} (f : A → B) {xs : List A} {x : A}
    (h : x ∈ xs) : f x ∈ xs.map f := by
  induction h with
  | head => exact List.Mem.head _
  | tail a _ ih => exact List.Mem.tail (f a) ih

theorem mappedInclusion {A B : Type} (f : A → B) (xs ys : List A)
    (contained : ∀ x, x ∈ xs → x ∈ ys) :
    ∀ b, b ∈ xs.map f → b ∈ ys.map f := by
  induction xs with
  | nil =>
    intro b hb
    cases hb
  | cons a rest ih =>
    intro b hb
    change b ∈ (f a :: rest.map f) at hb
    cases hb with
    | head => exact mappedMember f (contained a (List.Mem.head rest))
    | tail _ hm => exact ih (fun x hx => contained x (List.Mem.tail a hx)) b hm

theorem encodeSupported (xs : List Bool) :
    ∀ i, i ∈ encodeVector xs → i ∈ coordinateIndices xs.length := by
  induction xs with
  | nil =>
    intro i hi
    cases hi
  | cons b rest ih =>
    have hs := mappedInclusion Nat.succ (encodeVector rest) (coordinateIndices rest.length) ih
    cases b
    · intro i hi
      exact List.Mem.tail 0 (hs i hi)
    · intro i hi
      change i ∈ (0 :: (encodeVector rest).map Nat.succ) at hi
      cases hi with
      | head => exact List.Mem.head _
      | tail _ hm => exact List.Mem.tail 0 (hs i hm)

theorem mapsAgreeOnVectors (n : Nat) (f g : List Bool → List Bool)
    (fAdd : ∀ x y, f (xorVector x y) = xorVector (f x) (f y))
    (gAdd : ∀ x y, g (xorVector x y) = xorVector (g x) (g y))
    (zeroAgree : f (List.replicate n false) = g (List.replicate n false))
    (agree : BasisAgreement n f g (coordinateIndices n))
    (x : List Bool) (shape : x.length = n) : f x = g x := by
  have hw := wordComplete x
  have hs := encodeSupported x
  rw [shape] at hw hs
  have he := mapsAgreeOnWords n f g fAdd gAdd zeroAgree (coordinateIndices n)
    agree (encodeVector x) hs
  rw [hw] at he
  exact he

-- A two-block coordinate system, expressed without quotient or choice axioms.
-- These are conditional map-level theorems, not a general matrix rank theorem.
theorem splitPairUnique {X R K : Type}
    (decode : R → K → X) (rankCoord : X → R) (kernelCoord : X → K)
    (rankRead : ∀ r k, rankCoord (decode r k) = r)
    (kernelRead : ∀ r k, kernelCoord (decode r k) = k)
    (r t : R) (k j : K) (h : decode r k = decode t j) :
    r = t ∧ k = j := by
  constructor
  · exact (rankRead r k).symm.trans ((congrArg rankCoord h).trans (rankRead t j))
  · exact (kernelRead r k).symm.trans ((congrArg kernelCoord h).trans (kernelRead t j))

theorem splitPairExistsUnique {X R K : Type}
    (decode : R → K → X) (rankCoord : X → R) (kernelCoord : X → K)
    (rankRead : ∀ r k, rankCoord (decode r k) = r)
    (kernelRead : ∀ r k, kernelCoord (decode r k) = k)
    (roundTrip : ∀ x, decode (rankCoord x) (kernelCoord x) = x) (x : X) :
    ∃ r k, decode r k = x ∧
      ∀ t j, decode t j = x → r = t ∧ k = j := by
  refine ⟨rankCoord x, kernelCoord x, roundTrip x, ?_⟩
  intro t j h
  exact splitPairUnique decode rankCoord kernelCoord rankRead kernelRead
    (rankCoord x) t (kernelCoord x) j ((roundTrip x).trans h.symm)

theorem splitPairKernel {X R K Y : Type}
    (decode : R → K → X) (boundary : X → Y) (image : R → Y)
    (leftInv : Y → R) (zeroR : R) (zeroY : Y)
    (leftLaw : ∀ r, leftInv (image r) = r)
    (zeroLaw : image zeroR = zeroY)
    (blockLaw : ∀ r k, boundary (decode r k) = image r)
    (r : R) (k : K) :
    boundary (decode r k) = zeroY ↔ r = zeroR := by
  constructor
  · intro h
    exact splitFactorCoordinates image leftInv leftLaw r zeroR
      ((blockLaw r k).symm.trans (h.trans zeroLaw.symm))
  · intro h
    exact (blockLaw r k).trans ((congrArg image h).trans zeroLaw)

def cycleColumns (m : Nat) (cycles : List (List Nat)) : List (List Bool) :=
  (List.range m).map (fun i => cycles.map (fun es => hasLabel i es))

def selectRows (m : Nat) (indices : List Nat) : List (List Bool) :=
  indices.map (basisVector m)

-- A row-combination product uses the same zero-padding convention as dot.
-- Unlike the column-indexed product, its action law needs no shape hypothesis.
theorem dotComm (a b : List Bool) : dot a b = dot b a := by
  induction a generalizing b with
  | nil => cases b <;> rfl
  | cons x xs ih =>
    cases b with
    | nil => rfl
    | cons y ys =>
      have h : (x && y) = (y && x) := by cases x <;> cases y <;> rfl
      change Bool.xor (x && y) (dot xs ys) = Bool.xor (y && x) (dot ys xs)
      rw [h, ih ys]

theorem dotAddLeft (a b x : List Bool) :
    dot (xorVector a b) x = Bool.xor (dot a x) (dot b x) := by
  calc
    _ = dot x (xorVector a b) := dotComm _ _
    _ = Bool.xor (dot x a) (dot x b) := dotAdd _ _ _
    _ = _ := (congrArg (fun t => Bool.xor t (dot x b)) (dotComm x a)).trans
      (congrArg (Bool.xor (dot a x)) (dotComm x b))

theorem dotZeroLeft (n : Nat) (x : List Bool) :
    dot (List.replicate n false) x = false := by
  induction n generalizing x with
  | zero => rfl
  | succ n ih =>
    cases x with
    | nil => rfl
    | cons b bs =>
      change Bool.xor false (dot (List.replicate n false) bs) = false
      exact congrArg (Bool.xor false) (ih bs)

def combineRows (width : Nat) : List Bool → List (List Bool) → List Bool
  | c :: cs, row :: rows =>
    if c then xorVector row (combineRows width cs rows) else combineRows width cs rows
  | _, _ => List.replicate width false

theorem combineRowsAction (width : Nat) (coeff : List Bool)
    (rows : List (List Bool)) (x : List Bool) :
    dot (combineRows width coeff rows) x = dot coeff (matrixApply rows x) := by
  induction coeff generalizing rows with
  | nil =>
    cases rows <;> exact dotZeroLeft width x
  | cons c cs ih =>
    cases rows with
    | nil => exact dotZeroLeft width x
    | cons row rest =>
      cases c
      · change dot (combineRows width cs rest) x =
          Bool.xor false (dot cs (matrixApply rest x))
        exact (ih rest).trans (xorLeftZero _).symm
      · change dot (xorVector row (combineRows width cs rest)) x =
          Bool.xor (dot row x) (dot cs (matrixApply rest x))
        rw [dotAddLeft, ih rest]

def composeRows (width : Nat) (a b : List (List Bool)) : List (List Bool) :=
  a.map (fun row => combineRows width row b)

theorem composeRowsAction (width : Nat) (a b : List (List Bool)) (x : List Bool) :
    matrixApply (composeRows width a b) x = matrixApply a (matrixApply b x) := by
  induction a with
  | nil => rfl
  | cons row rest ih =>
    change dot (combineRows width row b) x :: matrixApply (composeRows width rest b) x =
      dot row (matrixApply b x) :: matrixApply rest (matrixApply b x)
    rw [combineRowsAction, ih]

def recursiveIdentity : Nat → List (List Bool)
  | 0 => []
  | n+1 => (true :: List.replicate n false) :: (recursiveIdentity n).map (List.cons false)

theorem paddedRowsAction (a : List (List Bool)) (b : Bool) (xs : List Bool) :
    matrixApply (a.map (List.cons false)) (b :: xs) = matrixApply a xs := by
  induction a with
  | nil => rfl
  | cons row rest ih =>
    change Bool.xor false (dot row xs) ::
        matrixApply (rest.map (List.cons false)) (b :: xs) =
      dot row xs :: matrixApply rest xs
    rw [xorLeftZero, ih]

theorem recursiveIdentityAction (xs : List Bool) :
    matrixApply (recursiveIdentity xs.length) xs = xs := by
  induction xs with
  | nil => rfl
  | cons b rest ih =>
    change Bool.xor b (dot (List.replicate rest.length false) rest) ::
        matrixApply ((recursiveIdentity rest.length).map (List.cons false)) (b :: rest) =
      b :: rest
    rw [dotZeroLeft, xorRightZero, paddedRowsAction, ih]

theorem matrixApplyLength (a : List (List Bool)) (x : List Bool) :
    (matrixApply a x).length = a.length := by
  induction a with
  | nil => rfl
  | cons row rest ih =>
    change (matrixApply rest x).length + 1 = rest.length + 1
    exact congrArg (fun k => k+1) ih

theorem inverseOnLengthInjective (n : Nat) (f g : List Bool → List Bool)
    (inverse : ∀ x, x.length = n → g (f x) = x)
    (x y : List Bool) (hx : x.length = n) (hy : y.length = n)
    (h : f x = f y) : x = y :=
  (inverse x hx).symm.trans ((congrArg g h).trans (inverse y hy))

-- Coordinate concatenation and exact-length splitting.
theorem appendLengthReverse (a b : List Bool) :
    (a ++ b).length = b.length + a.length := by
  induction a with
  | nil => rfl
  | cons x rest ih =>
    exact congrArg Nat.succ ih

theorem splitAtLength (r k : Nat) (x : List Bool) (h : x.length = k+r) :
    ∃ a b : List Bool, a.length = r ∧ b.length = k ∧ a ++ b = x := by
  induction r generalizing x with
  | zero => exact ⟨[], x, rfl, h, rfl⟩
  | succ r ih =>
    cases x with
    | nil => cases h
    | cons v rest =>
      obtain ⟨a,b,ha,hb,he⟩ := ih rest (Nat.succ.inj h)
      exact ⟨v :: a,b,congrArg Nat.succ ha,hb,congrArg (List.cons v) he⟩

theorem appendSplitUnique (a b c d : List Bool)
    (shape : a.length = c.length) (h : a ++ b = c ++ d) :
    a = c ∧ b = d := by
  induction a generalizing c with
  | nil =>
    cases c with
    | nil => exact ⟨rfl,h⟩
    | cons v rest => cases shape
  | cons v rest ih =>
    cases c with
    | nil => cases shape
    | cons w tail =>
      have hc : v :: (rest ++ b) = w :: (tail ++ d) := h
      have hh := List.cons.inj hc
      obtain ⟨ht, hb⟩ := ih tail (Nat.succ.inj shape) hh.2
      exact ⟨(congrArg (fun t => t :: rest) hh.1).trans
        (congrArg (List.cons w) ht), hb⟩

theorem dotPaddedBlock (row x y : List Bool) (k : Nat)
    (shape : row.length = x.length) :
    dot (row ++ List.replicate k false) (x ++ y) = dot row x := by
  induction row generalizing x with
  | nil =>
    cases x with
    | nil => exact dotZeroLeft k y
    | cons v rest => cases shape
  | cons a rest ih =>
    cases x with
    | nil => cases shape
    | cons b tail =>
      exact congrArg (Bool.xor (a && b)) (ih tail (Nat.succ.inj shape))

inductive UniformWidth (n : Nat) : List (List Bool) → Prop where
  | nil : UniformWidth n []
  | cons {row : List Bool} {rows : List (List Bool)} :
    row.length = n → UniformWidth n rows → UniformWidth n (row :: rows)

theorem matrixBlockAction {r : Nat} {a : List (List Bool)}
    (width : UniformWidth r a) (x y : List Bool) (k : Nat)
    (shape : x.length = r) :
    matrixApply (a.map (fun row => row ++ List.replicate k false)) (x ++ y) =
      matrixApply a x := by
  induction width with
  | nil => rfl
  | @cons row rows hr _prior ih =>
    change dot (row ++ List.replicate k false) (x ++ y) ::
        matrixApply (rows.map (fun row => row ++ List.replicate k false)) (x ++ y) =
      dot row x :: matrixApply rows x
    exact (congrArg (fun t => t ::
      matrixApply (rows.map (fun row => row ++ List.replicate k false)) (x ++ y))
      (dotPaddedBlock row x y k (hr.trans shape.symm))).trans
      (congrArg (List.cons (dot row x)) ih)

-- Exact finite enumerations, without quotient or classical choice.
inductive DistinctList {A : Type} : List A → Prop where
  | nil : DistinctList []
  | cons {a : A} {rest : List A} :
    (a ∈ rest → False) → DistinctList rest → DistinctList (a :: rest)

structure ExactListing {A : Type} (xs : List A) (p : A → Prop) : Prop where
  member : ∀ x, x ∈ xs ↔ p x
  distinct : DistinctList xs

theorem mapPreimage {A B : Type} (f : A → B) (xs : List A) (y : B)
    (h : y ∈ xs.map f) : ∃ x, x ∈ xs ∧ f x = y := by
  induction xs with
  | nil => cases h
  | cons a rest ih =>
    change y ∈ (f a :: rest.map f) at h
    cases h with
    | head => exact ⟨a, List.Mem.head rest, rfl⟩
    | tail _ hm =>
      obtain ⟨x,hx,he⟩ := ih hm
      exact ⟨x,List.Mem.tail a hx,he⟩

theorem appendMemberLeft {A : Type} (xs ys : List A) (x : A)
    (h : x ∈ xs) : x ∈ xs ++ ys := by
  induction h with
  | head => exact List.Mem.head _
  | tail a _ ih => exact List.Mem.tail a ih

theorem appendMemberRight {A : Type} (xs ys : List A) (x : A)
    (h : x ∈ ys) : x ∈ xs ++ ys := by
  induction xs with
  | nil => exact h
  | cons a rest ih => exact List.Mem.tail a ih

theorem appendMemberCases {A : Type} (xs ys : List A) (x : A)
    (h : x ∈ xs ++ ys) : x ∈ xs ∨ x ∈ ys := by
  induction xs with
  | nil => exact Or.inr h
  | cons a rest ih =>
    change x ∈ (a :: (rest ++ ys)) at h
    cases h with
    | head => exact Or.inl (List.Mem.head rest)
    | tail _ hm =>
      cases ih hm with
      | inl ht => exact Or.inl (List.Mem.tail a ht)
      | inr ht => exact Or.inr ht

theorem mapDistinct {A B : Type} (f : A → B) {xs : List A}
    (distinct : DistinctList xs)
    (injective : ∀ a b, a ∈ xs → b ∈ xs → f a = f b → a = b) :
    DistinctList (xs.map f) := by
  induction distinct with
  | nil => exact DistinctList.nil
  | @cons a rest fresh _prior ih =>
    apply DistinctList.cons
    · intro h
      obtain ⟨x,hx,he⟩ := mapPreimage f rest (f a) h
      have equal := injective x a (List.Mem.tail a hx) (List.Mem.head rest) he
      rw [equal] at hx
      exact fresh hx
    · exact ih (fun x y hx hy he => injective x y
        (List.Mem.tail a hx) (List.Mem.tail a hy) he)

theorem appendDistinct {A : Type} {xs ys : List A}
    (hx : DistinctList xs) (hy : DistinctList ys)
    (separate : ∀ a, a ∈ xs → a ∈ ys → False) : DistinctList (xs ++ ys) := by
  induction hx with
  | nil => exact hy
  | @cons a rest fresh _prior ih =>
    apply DistinctList.cons
    · intro h
      cases appendMemberCases rest ys a h with
      | inl hm => exact fresh hm
      | inr hm => exact separate a (List.Mem.head rest) hm
    · exact ih (fun x hm hn => separate x (List.Mem.tail a hm) hn)

def bitVectors : Nat → List (List Bool)
  | 0 => [[]]
  | n+1 => ((bitVectors n).map (List.cons false)) ++
      ((bitVectors n).map (List.cons true))

theorem bitVectorMembership (n : Nat) (x : List Bool) :
    x ∈ bitVectors n ↔ x.length = n := by
  induction n generalizing x with
  | zero =>
    constructor
    · intro h
      change x ∈ ([[]] : List (List Bool)) at h
      cases h with
      | head => rfl
      | tail _ hm => cases hm
    · intro h
      cases x with
      | nil => exact List.Mem.head []
      | cons b rest => cases h
  | succ n ih =>
    constructor
    · intro h
      change x ∈ ((bitVectors n).map (List.cons false) ++
        (bitVectors n).map (List.cons true)) at h
      cases appendMemberCases _ _ x h with
      | inl hm =>
        obtain ⟨a,ha,he⟩ := mapPreimage (List.cons false) (bitVectors n) x hm
        exact (congrArg List.length he).symm.trans (congrArg Nat.succ ((ih a).1 ha))
      | inr hm =>
        obtain ⟨a,ha,he⟩ := mapPreimage (List.cons true) (bitVectors n) x hm
        exact (congrArg List.length he).symm.trans (congrArg Nat.succ ((ih a).1 ha))
    · intro h
      cases x with
      | nil => cases h
      | cons b rest =>
        have hm := (ih rest).2 (Nat.succ.inj h)
        cases b
        · exact appendMemberLeft _ _ _ (mappedMember (List.cons false) hm)
        · exact appendMemberRight _ _ _ (mappedMember (List.cons true) hm)

theorem bitVectorsDistinct (n : Nat) : DistinctList (bitVectors n) := by
  induction n with
  | zero =>
    apply DistinctList.cons
    · intro h
      cases h
    · exact DistinctList.nil
  | succ n ih =>
    apply appendDistinct
    · exact mapDistinct (List.cons false) ih (fun _ _ _ _ h => (List.cons.inj h).2)
    · exact mapDistinct (List.cons true) ih (fun _ _ _ _ h => (List.cons.inj h).2)
    · intro a ha hb
      obtain ⟨x,_hx,hx⟩ := mapPreimage (List.cons false) (bitVectors n) a ha
      obtain ⟨y,_hy,hy⟩ := mapPreimage (List.cons true) (bitVectors n) a hb
      have bad : false = true := (List.cons.inj (hx.trans hy.symm)).1
      cases bad

theorem listMapLength {A B : Type} (f : A → B) (xs : List A) :
    (xs.map f).length = xs.length := by
  induction xs with
  | nil => rfl
  | cons a rest ih => exact congrArg Nat.succ ih

theorem listAppendLength {A : Type} (xs ys : List A) :
    (xs ++ ys).length = ys.length + xs.length := by
  induction xs with
  | nil => rfl
  | cons a rest ih => exact congrArg Nat.succ ih

theorem bitVectorsCount (n : Nat) : (bitVectors n).length = 2^n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change (((bitVectors n).map (List.cons false)) ++
      ((bitVectors n).map (List.cons true))).length = 2^(n+1)
    rw [listAppendLength, listMapLength, listMapLength, ih, Nat.pow_succ, Nat.mul_two]

theorem bitVectorsExact (n : Nat) :
    ExactListing (bitVectors n) (fun x => x.length = n) :=
  ⟨bitVectorMembership n, bitVectorsDistinct n⟩

theorem mapExactListing {A B : Type} (f : A → B) (xs : List A)
    (p : A → Prop) (q : B → Prop)
    (listing : ExactListing xs p)
    (injective : ∀ a b, p a → p b → f a = f b → a = b)
    (cover : ∀ y, q y ↔ ∃ x, p x ∧ f x = y) :
    ExactListing (xs.map f) q := by
  constructor
  · intro y
    constructor
    · intro h
      obtain ⟨x,hx,he⟩ := mapPreimage f xs y h
      exact (cover y).2 ⟨x,(listing.member x).1 hx,he⟩
    · intro h
      obtain ⟨x,hx,he⟩ := (cover y).1 h
      have hm := mappedMember f ((listing.member x).2 hx)
      rw [he] at hm
      exact hm
  · exact mapDistinct f listing.distinct
      (fun a b ha hb he => injective a b ((listing.member a).1 ha)
        ((listing.member b).1 hb) he)

-- Cartesian enumeration without choice or decidable equality assumptions.
def gridListing {A B C : Type} (f : A → B → C) (xs : List A) (ys : List B) : List C :=
  match xs with
  | [] => []
  | a :: rest => ys.map (f a) ++ gridListing f rest ys

theorem gridMember {A B C : Type} (f : A → B → C) (xs : List A) (ys : List B) (z : C) :
    z ∈ gridListing f xs ys ↔ ∃ a b, a ∈ xs ∧ b ∈ ys ∧ f a b = z := by
  induction xs with
  | nil =>
    constructor
    · intro h
      cases h
    · intro h
      obtain ⟨a,b,ha,hb,he⟩ := h
      cases ha
  | cons a rest ih =>
    constructor
    · intro h
      change z ∈ (ys.map (f a) ++ gridListing f rest ys) at h
      cases appendMemberCases _ _ z h with
      | inl hm =>
        obtain ⟨b,hb,he⟩ := mapPreimage (f a) ys z hm
        exact ⟨a,b,List.Mem.head rest,hb,he⟩
      | inr hm =>
        obtain ⟨u,v,hu,hv,he⟩ := ih.1 hm
        exact ⟨u,v,List.Mem.tail a hu,hv,he⟩
    · intro h
      obtain ⟨u,v,hu,hv,he⟩ := h
      cases hu with
      | head =>
        have hm := mappedMember (f a) hv
        rw [he] at hm
        exact appendMemberLeft _ _ _ hm
      | tail _ ht =>
        exact appendMemberRight _ _ _ (ih.2 ⟨u,v,ht,hv,he⟩)

theorem gridDistinct {A B C : Type} (f : A → B → C) {xs : List A} {ys : List B}
    (hx : DistinctList xs) (hy : DistinctList ys)
    (injective : ∀ a b c d, a ∈ xs → c ∈ xs → b ∈ ys → d ∈ ys →
      f a b = f c d → a = c ∧ b = d) : DistinctList (gridListing f xs ys) := by
  induction hx with
  | nil => exact DistinctList.nil
  | @cons a rest fresh _prior ih =>
    apply appendDistinct
    · exact mapDistinct (f a) hy (fun b d hb hd he =>
        (injective a b a d (List.Mem.head rest) (List.Mem.head rest) hb hd he).2)
    · exact ih (fun u b v d hu hv hb hd he =>
        injective u b v d (List.Mem.tail a hu) (List.Mem.tail a hv) hb hd he)
    · intro z hz ht
      obtain ⟨b,hb,he⟩ := mapPreimage (f a) ys z hz
      obtain ⟨u,d,hu,hd,hf⟩ := (gridMember f rest ys z).1 ht
      have eq := (injective a b u d (List.Mem.head rest) (List.Mem.tail a hu)
        hb hd (he.trans hf.symm)).1
      rw [← eq] at hu
      exact fresh hu

theorem gridLength {A B C : Type} (f : A → B → C) (xs : List A) (ys : List B) :
    (gridListing f xs ys).length = xs.length * ys.length := by
  induction xs with
  | nil => exact (Nat.zero_mul ys.length).symm
  | cons a rest ih =>
    change (ys.map (f a) ++ gridListing f rest ys).length = (rest.length+1)*ys.length
    rw [listAppendLength, listMapLength, ih, Nat.succ_mul]

theorem gridExact {A B C : Type} (f : A → B → C) (xs : List A) (ys : List B)
    (p : A → Prop) (q : B → Prop) (t : C → Prop)
    (px : ExactListing xs p) (qy : ExactListing ys q)
    (injective : ∀ a b c d, p a → p c → q b → q d →
      f a b = f c d → a = c ∧ b = d)
    (cover : ∀ z, t z ↔ ∃ a b, p a ∧ q b ∧ f a b = z) :
    ExactListing (gridListing f xs ys) t := by
  constructor
  · intro z
    constructor
    · intro h
      obtain ⟨a,b,ha,hb,he⟩ := (gridMember f xs ys z).1 h
      exact (cover z).2 ⟨a,b,(px.member a).1 ha,(qy.member b).1 hb,he⟩
    · intro h
      obtain ⟨a,b,ha,hb,he⟩ := (cover z).1 h
      exact (gridMember f xs ys z).2 ⟨a,b,(px.member a).2 ha,(qy.member b).2 hb,he⟩
  · exact gridDistinct f px.distinct qy.distinct
      (fun a b c d ha hc hb hd he => injective a b c d
        ((px.member a).1 ha) ((px.member c).1 hc)
        ((qy.member b).1 hb) ((qy.member d).1 hd) he)

def finiteImage {X Y : Type} (p : X → Prop) (a : X → Y) (y : Y) : Prop :=
  ∃ x, p x ∧ a x = y

def finiteKernel {X Y : Type} (p : X → Prop) (a : X → Y) (zero : Y) (x : X) : Prop :=
  p x ∧ a x = zero

-- A constructive fiber theorem for exponent-two additive maps.
-- Representatives and exact finite image/kernel listings are hypotheses.
theorem fiberProductExact {X Y : Type}
    (p : X → Prop) (a : X → Y) (addX : X → X → X) (addY : Y → Y → Y)
    (zero : Y) (lift : Y → X) (im : List Y) (ker : List X)
    (closed : ∀ x y, p x → p y → p (addX x y))
    (linear : ∀ x y, p x → p y → a (addX x y) = addY (a x) (a y))
    (cancelX : ∀ x y, addX (addX x y) y = x)
    (zeroLeft : ∀ y, addY zero y = y)
    (selfZero : ∀ y, addY y y = zero)
    (represent : ∀ y, finiteImage p a y → p (lift y) ∧ a (lift y) = y)
    (images : ExactListing im (finiteImage p a))
    (kernels : ExactListing ker (finiteKernel p a zero)) :
    ExactListing (gridListing (fun y k => addX k (lift y)) im ker) p := by
  apply gridExact (fun y k => addX k (lift y)) im ker (finiteImage p a)
    (finiteKernel p a zero) p images kernels
  · intro y k z j hy hz hk hj same
    have ly := represent y hy
    have lz := represent z hz
    have ky : a (addX k (lift y)) = y := by
      rw [linear k (lift y) hk.1 ly.1, hk.2, ly.2, zeroLeft]
    have jz : a (addX j (lift z)) = z := by
      rw [linear j (lift z) hj.1 lz.1, hj.2, lz.2, zeroLeft]
    have eq := ky.symm.trans ((congrArg a same).trans jz)
    refine ⟨eq, ?_⟩
    rw [← eq] at same
    exact (cancelX k (lift y)).symm.trans
      ((congrArg (fun t => addX t (lift y)) same).trans (cancelX j (lift y)))
  · intro x
    constructor
    · intro hx
      have hy : finiteImage p a (a x) := ⟨x,hx,rfl⟩
      have ly := represent (a x) hy
      have hk : finiteKernel p a zero (addX x (lift (a x))) := by
        constructor
        · exact closed x (lift (a x)) hx ly.1
        · rw [linear x (lift (a x)) hx ly.1, ly.2, selfZero]
      exact ⟨a x,addX x (lift (a x)),hy,hk,cancelX x (lift (a x))⟩
    · intro h
      obtain ⟨y,k,hy,hk,he⟩ := h
      exact he ▸ closed k (lift y) hk.1 (represent y hy).1

theorem fiberProductCount {X Y : Type} (addX : X → X → X)
    (lift : Y → X) (im : List Y) (ker : List X) :
    (gridListing (fun y k => addX k (lift y)) im ker).length = im.length * ker.length :=
  gridLength _ im ker

-- The Euler count balance is conditional on the two rank decompositions.
theorem eulerCountBalance (n m r h k : Nat) (hn : n = r+h) (hm : m = r+k) :
    n+k = m+h := by
  calc
    n+k = (r+h)+k := congrArg (fun t => t+k) hn
    _ = r+(h+k) := Nat.add_assoc r h k
    _ = r+(k+h) := congrArg (Nat.add r) (Nat.add_comm h k)
    _ = (r+k)+h := (Nat.add_assoc r k h).symm
    _ = m+h := congrArg (fun t => t+h) hm.symm

-- Removing a witnessed member from a distinct list, without choice.
theorem distinctRemove {A : Type} (a : A) (xs : List A)
    (distinct : DistinctList xs) (member : a ∈ xs) :
    ∃ rest : List A, DistinctList rest ∧ xs.length = rest.length+1 ∧
      ∀ b, b ∈ rest ↔ b ∈ xs ∧ b ≠ a := by
  induction distinct with
  | nil => cases member
  | @cons c tail fresh _prior ih =>
    cases member with
    | head =>
      refine ⟨tail, _prior, rfl, ?_⟩
      intro b
      constructor
      · intro h
        refine ⟨List.Mem.tail a h, ?_⟩
        intro eq
        exact fresh (eq ▸ h)
      · intro h
        obtain ⟨hm,hne⟩ := h
        cases hm with
        | head => exact False.elim (hne rfl)
        | tail _ ht => exact ht
    | tail _ hm =>
      obtain ⟨rest,hd,hl,he⟩ := ih hm
      have hca : c ≠ a := by
        intro eq
        exact fresh (eq.symm ▸ hm)
      refine ⟨c :: rest, DistinctList.cons ?_ hd, ?_, ?_⟩
      · intro hc
        exact fresh ((he c).1 hc).1
      · exact congrArg Nat.succ hl
      · intro b
        constructor
        · intro hb
          cases hb with
          | head => exact ⟨List.Mem.head tail,hca⟩
          | tail _ ht =>
            have h := (he b).1 ht
            exact ⟨List.Mem.tail c h.1,h.2⟩
        · intro h
          obtain ⟨hm,hne⟩ := h
          cases hm with
          | head => exact List.Mem.head rest
          | tail _ ht => exact List.Mem.tail c ((he b).2 ⟨ht,hne⟩)

theorem distinctSameLength {A : Type} (xs ys : List A)
    (dx : DistinctList xs) (dy : DistinctList ys)
    (same : ∀ a, a ∈ xs ↔ a ∈ ys) : xs.length = ys.length := by
  induction dx generalizing ys with
  | nil =>
    cases ys with
    | nil => rfl
    | cons a rest =>
      have impossible := (same a).2 (List.Mem.head rest)
      cases impossible
  | @cons a rest fresh _prior ih =>
    obtain ⟨tail,hd,hl,he⟩ := distinctRemove a ys dy ((same a).1 (List.Mem.head rest))
    have hsame : ∀ b, b ∈ rest ↔ b ∈ tail := by
      intro b
      constructor
      · intro hb
        apply (he b).2
        refine ⟨(same b).1 (List.Mem.tail a hb), ?_⟩
        intro eq
        exact fresh (eq ▸ hb)
      · intro hb
        obtain ⟨hy,hne⟩ := (he b).1 hb
        have hm := (same b).2 hy
        cases hm with
        | head => exact False.elim (hne rfl)
        | tail _ ht => exact ht
    exact (congrArg Nat.succ (ih tail hd hsame)).trans hl.symm

theorem exactListingCountInvariant {A : Type} (xs ys : List A) (p : A → Prop)
    (hx : ExactListing xs p) (hy : ExactListing ys p) :
    xs.length = ys.length :=
  distinctSameLength xs ys hx.distinct hy.distinct
    (fun a => ⟨fun h => (hy.member a).2 ((hx.member a).1 h),
      fun h => (hx.member a).2 ((hy.member a).1 h)⟩)

-- Enumeration-independent form of the conditional fiber theorem.
theorem finiteFiberCardinality {X Y : Type}
    (p : X → Prop) (a : X → Y) (addX : X → X → X) (addY : Y → Y → Y)
    (zero : Y) (lift : Y → X) (domain : List X) (im : List Y) (ker : List X)
    (closed : ∀ x y, p x → p y → p (addX x y))
    (linear : ∀ x y, p x → p y → a (addX x y) = addY (a x) (a y))
    (cancelX : ∀ x y, addX (addX x y) y = x)
    (zeroLeft : ∀ y, addY zero y = y)
    (selfZero : ∀ y, addY y y = zero)
    (represent : ∀ y, finiteImage p a y → p (lift y) ∧ a (lift y) = y)
    (domains : ExactListing domain p)
    (images : ExactListing im (finiteImage p a))
    (kernels : ExactListing ker (finiteKernel p a zero)) :
    domain.length = im.length * ker.length :=
  (exactListingCountInvariant domain (gridListing (fun y k => addX k (lift y)) im ker) p
    domains (fiberProductExact p a addX addY zero lift im ker closed linear cancelX
      zeroLeft selfZero represent images kernels)).trans
    (fiberProductCount addX lift im ker)

-- Any supplied exact Boolean coordinate parametrization fixes the count,
-- independently of the ordering or construction of the other enumeration.
theorem coordinateCountInvariant {A : Type} (n : Nat) (f : List Bool → A)
    (p : A → Prop) (xs : List A) (listing : ExactListing xs p)
    (injective : ∀ a b, a.length = n → b.length = n → f a = f b → a = b)
    (cover : ∀ y, p y ↔ ∃ x : List Bool, x.length = n ∧ f x = y) :
    xs.length = 2^n :=
  (exactListingCountInvariant xs ((bitVectors n).map f) p listing
    (mapExactListing f (bitVectors n) (fun x => x.length = n) p
      (bitVectorsExact n) injective cover)).trans
    ((listMapLength f (bitVectors n)).trans (bitVectorsCount n))

-- A basis is a finite generator list whose subset-sum listing is exact
-- and duplicate-free. The additive laws and finite membership decisions
-- are explicit parameters, not classical choice.
structure BasisAddLaws {A : Type} (add : A → A → A) (zero : A) : Prop where
  leftZero : ∀ a, add zero a = a
  assoc : ∀ a b c, add (add a b) c = add a (add b c)
  comm : ∀ a b, add a b = add b a
  cancelRight : ∀ a b, add (add a b) b = a

def basisValues {A : Type} (add : A → A → A) (zero : A) : List A → List A
  | [] => [zero]
  | v :: bs =>
    let xs := basisValues add zero bs
    xs ++ xs.map (fun x => add x v)

theorem basisValuesZero {A : Type} (add : A → A → A) (zero : A) (bs : List A) :
    zero ∈ basisValues add zero bs := by
  induction bs with
  | nil => exact List.Mem.head []
  | cons v rest ih => exact appendMemberLeft _ _ _ ih

theorem translateRight {A : Type} {add : A → A → A} {zero : A}
    (laws : BasisAddLaws add zero) (x y v : A) :
    add (add x v) y = add (add x y) v := by
  calc
    _ = add x (add v y) := laws.assoc x v y
    _ = add x (add y v) := congrArg (add x) (laws.comm v y)
    _ = _ := (laws.assoc x y v).symm

theorem translateBoth {A : Type} {add : A → A → A} {zero : A}
    (laws : BasisAddLaws add zero) (x y v : A) :
    add (add x v) (add y v) = add x y := by
  calc
    _ = add (add (add x v) y) v := (laws.assoc (add x v) y v).symm
    _ = add (add (add x y) v) v := congrArg (fun t => add t v) (translateRight laws x y v)
    _ = _ := laws.cancelRight (add x y) v

theorem basisValuesClosed {A : Type} (add : A → A → A) (zero : A)
    (laws : BasisAddLaws add zero) (bs : List A) :
    ∀ x y, x ∈ basisValues add zero bs → y ∈ basisValues add zero bs →
      add x y ∈ basisValues add zero bs := by
  induction bs with
  | nil =>
    intro x y hx hy
    cases hx with
    | head =>
      cases hy with
      | head =>
        rw [laws.leftZero]
        exact List.Mem.head []
      | tail _ hm => cases hm
    | tail _ hm => cases hm
  | cons v rest ih =>
    intro x y hx hy
    let xs := basisValues add zero rest
    change x ∈ xs ++ xs.map (fun t => add t v) at hx
    change y ∈ xs ++ xs.map (fun t => add t v) at hy
    change add x y ∈ xs ++ xs.map (fun t => add t v)
    cases appendMemberCases _ _ x hx with
    | inl hx0 =>
      cases appendMemberCases _ _ y hy with
      | inl hy0 => exact appendMemberLeft _ _ _ (ih x y hx0 hy0)
      | inr hy1 =>
        obtain ⟨b,hb,he⟩ := mapPreimage (fun t => add t v) xs y hy1
        rw [← he, ← laws.assoc]
        exact appendMemberRight _ _ _ (mappedMember (fun t => add t v) (ih x b hx0 hb))
    | inr hx1 =>
      obtain ⟨a,ha,he⟩ := mapPreimage (fun t => add t v) xs x hx1
      cases appendMemberCases _ _ y hy with
      | inl hy0 =>
        rw [← he, translateRight laws]
        exact appendMemberRight _ _ _ (mappedMember (fun t => add t v) (ih a y ha hy0))
      | inr hy1 =>
        obtain ⟨b,hb,hf⟩ := mapPreimage (fun t => add t v) xs y hy1
        rw [← he, ← hf, translateBoth laws]
        exact appendMemberLeft _ _ _ (ih a b ha hb)

theorem basisExtendDistinct {A : Type} (add : A → A → A) (zero : A)
    (laws : BasisAddLaws add zero) (bs : List A) (v : A)
    (old : DistinctList (basisValues add zero bs))
    (fresh : v ∈ basisValues add zero bs → False) :
    DistinctList (basisValues add zero (v :: bs)) := by
  let xs := basisValues add zero bs
  change DistinctList (xs ++ xs.map (fun t => add t v))
  apply appendDistinct old
  · exact mapDistinct (fun t => add t v) old (fun a b _ _ h =>
      (laws.cancelRight a v).symm.trans
        ((congrArg (fun t => add t v) h).trans (laws.cancelRight b v)))
  · intro z hz ht
    obtain ⟨x,hx,he⟩ := mapPreimage (fun t => add t v) xs z ht
    have hv : add z x = v := by
      calc
        _ = add (add x v) x := congrArg (fun t => add t x) he.symm
        _ = add (add v x) x := congrArg (fun t => add t x) (laws.comm x v)
        _ = v := laws.cancelRight v x
    have hm := basisValuesClosed add zero laws bs z x hz hx
    exact fresh (hv ▸ hm)

theorem basisValuesCount {A : Type} (add : A → A → A) (zero : A) (bs : List A) :
    (basisValues add zero bs).length = 2^bs.length := by
  induction bs with
  | nil => rfl
  | cons v rest ih =>
    change (basisValues add zero rest ++
      (basisValues add zero rest).map (fun t => add t v)).length = 2^(rest.length+1)
    rw [listAppendLength, listMapLength, ih, Nat.pow_succ, Nat.mul_two]

-- Process a finite list from tail to head; retain the existing basis when
-- the next element is already spanned, otherwise extend by that element.
theorem basisCoverFinite {A : Type} (add : A → A → A) (zero : A)
    (laws : BasisAddLaws add zero)
    (membership : ∀ a (xs : List A), a ∈ xs ∨ (a ∈ xs → False))
    (p : A → Prop) (pzero : p zero)
    (closed : ∀ a b, p a → p b → p (add a b))
    (todo : List A) (inside : ∀ a, a ∈ todo → p a) :
    ∃ bs : List A, DistinctList (basisValues add zero bs) ∧
      (∀ a, a ∈ basisValues add zero bs → p a) ∧
      (∀ a, a ∈ todo → a ∈ basisValues add zero bs) := by
  induction todo with
  | nil =>
    refine ⟨[], DistinctList.cons ?_ DistinctList.nil, ?_, ?_⟩
    · intro h
      cases h
    · intro a ha
      cases ha with
      | head => exact pzero
      | tail _ hm => cases hm
    · intro a ha
      cases ha
  | cons v rest ih =>
    obtain ⟨bs,hd,hp,hcover⟩ := ih (fun a ha => inside a (List.Mem.tail v ha))
    cases membership v (basisValues add zero bs) with
    | inl hv =>
      refine ⟨bs,hd,hp,?_⟩
      intro a ha
      cases ha with
      | head => exact hv
      | tail _ hm => exact hcover a hm
    | inr hv =>
      refine ⟨v :: bs,basisExtendDistinct add zero laws bs v hd hv,?_,?_⟩
      · intro a ha
        change a ∈ basisValues add zero bs ++
          (basisValues add zero bs).map (fun t => add t v) at ha
        cases appendMemberCases _ _ a ha with
        | inl hm => exact hp a hm
        | inr hm =>
          obtain ⟨x,hx,he⟩ := mapPreimage (fun t => add t v) _ a hm
          exact he ▸ closed x v (hp x hx) (inside v (List.Mem.head rest))
      · intro a ha
        cases ha with
        | head =>
          have hm := mappedMember (fun t => add t v) (basisValuesZero add zero bs)
          change add zero v ∈ (basisValues add zero bs).map (fun t => add t v) at hm
          rw [laws.leftZero v] at hm
          exact appendMemberRight _ _ _ hm
        | tail _ hm => exact appendMemberLeft _ _ _ (hcover a hm)

theorem finiteBasisExists {A : Type} (add : A → A → A) (zero : A)
    (laws : BasisAddLaws add zero)
    (membership : ∀ a (xs : List A), a ∈ xs ∨ (a ∈ xs → False))
    (p : A → Prop) (pzero : p zero)
    (closed : ∀ a b, p a → p b → p (add a b))
    (xs : List A) (listing : ExactListing xs p) :
    ∃ bs : List A, ExactListing (basisValues add zero bs) p := by
  obtain ⟨bs,hd,hp,hcover⟩ := basisCoverFinite add zero laws membership p pzero closed xs
    (fun a ha => (listing.member a).1 ha)
  exact ⟨bs,⟨fun a => ⟨hp a,fun ha => hcover a ((listing.member a).2 ha)⟩,hd⟩⟩

theorem doubleSucc (n : Nat) : (n+1)+(n+1) = (n+n)+2 :=
  Nat.succ_add n (n+1)

theorem doubleInjective (a b : Nat) (h : a+a = b+b) : a = b := by
  induction a generalizing b with
  | zero =>
    cases b with
    | zero => rfl
    | succ b => cases (h.trans (doubleSucc b))
  | succ a ih =>
    cases b with
    | zero => cases ((doubleSucc a).symm.trans h)
    | succ b =>
      have he := (doubleSucc a).symm.trans (h.trans (doubleSucc b))
      exact congrArg Nat.succ (ih b (Nat.succ.inj (Nat.succ.inj he)))

theorem powTwoSuccForm (n : Nat) : ∃ k : Nat, 2^n = k+1 := by
  induction n with
  | zero => exact ⟨0,rfl⟩
  | succ n ih =>
    obtain ⟨k,hk⟩ := ih
    refine ⟨k+k+1,?_⟩
    rw [Nat.pow_succ, Nat.mul_two, hk] <;> exact doubleSucc k

theorem powTwoInjective (a b : Nat) (h : 2^a = 2^b) : a = b := by
  induction a generalizing b with
  | zero =>
    cases b with
    | zero => rfl
    | succ b =>
      obtain ⟨k,hk⟩ := powTwoSuccForm b
      rw [Nat.pow_succ, Nat.mul_two, hk] at h
      have bad : 1 = (k+k)+2 := h.trans (doubleSucc k)
      cases (Nat.succ.inj bad)
  | succ a ih =>
    cases b with
    | zero =>
      obtain ⟨k,hk⟩ := powTwoSuccForm a
      rw [Nat.pow_succ, Nat.mul_two, hk] at h
      have bad : (k+k)+2 = 1 := (doubleSucc k).symm.trans h
      cases (Nat.succ.inj bad)
    | succ b =>
      rw [Nat.pow_succ, Nat.pow_succ, Nat.mul_two, Nat.mul_two] at h
      exact congrArg Nat.succ (ih b (doubleInjective _ _ h))

theorem finiteBasisDimensionUnique {A : Type} (add : A → A → A) (zero : A)
    (p : A → Prop) (bs cs : List A)
    (hb : ExactListing (basisValues add zero bs) p)
    (hc : ExactListing (basisValues add zero cs) p) :
    bs.length = cs.length :=
  powTwoInjective bs.length cs.length
    ((basisValuesCount add zero bs).symm.trans
      ((exactListingCountInvariant _ _ p hb hc).trans (basisValuesCount add zero cs)))

-- Executable finite search with explicit constructive equality decisions.
def memberDecision {A : Type} (eqD : (a b : A) → Decidable (a = b))
    (a : A) : (xs : List A) → Decidable (a ∈ xs)
  | [] => isFalse (fun h => by cases h)
  | b :: rest =>
    match eqD a b with
    | isTrue h => isTrue (by cases h; exact List.Mem.head rest)
    | isFalse h =>
      match memberDecision eqD a rest with
      | isTrue hm => isTrue (List.Mem.tail b hm)
      | isFalse hn => isFalse (fun hm => by
          cases hm with
          | head => exact h rfl
          | tail _ ht => exact hn ht)

def insertUnique {A : Type} (eqD : (a b : A) → Decidable (a = b))
    (a : A) (xs : List A) : List A :=
  match memberDecision eqD a xs with
  | isTrue _ => xs
  | isFalse _ => a :: xs

def uniqueValues {A : Type} (eqD : (a b : A) → Decidable (a = b)) : List A → List A
  | [] => []
  | a :: rest => insertUnique eqD a (uniqueValues eqD rest)

theorem insertUniqueMember {A : Type} (eqD : (a b : A) → Decidable (a = b))
    (b : A) (xs : List A) (a : A) : a ∈ insertUnique eqD b xs ↔ a ∈ b :: xs := by
  unfold insertUnique
  cases memberDecision eqD b xs with
  | isTrue hb =>
    constructor
    · intro h
      exact List.Mem.tail b h
    · intro h
      cases h with
      | head => exact hb
      | tail _ hm => exact hm
  | isFalse _ => exact ⟨fun h => h,fun h => h⟩

theorem insertUniqueDistinct {A : Type} (eqD : (a b : A) → Decidable (a = b))
    (b : A) (xs : List A) (hd : DistinctList xs) : DistinctList (insertUnique eqD b xs) := by
  unfold insertUnique
  cases memberDecision eqD b xs with
  | isTrue _ => exact hd
  | isFalse h => exact DistinctList.cons h hd

theorem uniqueValuesMember {A : Type} (eqD : (a b : A) → Decidable (a = b))
    (xs : List A) (a : A) : a ∈ uniqueValues eqD xs ↔ a ∈ xs := by
  induction xs with
  | nil => exact ⟨fun h => h,fun h => h⟩
  | cons b rest ih =>
    change a ∈ insertUnique eqD b (uniqueValues eqD rest) ↔ a ∈ b :: rest
    constructor
    · intro h
      have hm := (insertUniqueMember eqD b (uniqueValues eqD rest) a).1 h
      cases hm with
      | head => exact List.Mem.head rest
      | tail _ ht => exact List.Mem.tail b (ih.1 ht)
    · intro h
      apply (insertUniqueMember eqD b (uniqueValues eqD rest) a).2
      cases h with
      | head => exact List.Mem.head _
      | tail _ ht => exact List.Mem.tail b (ih.2 ht)

theorem uniqueValuesDistinct {A : Type} (eqD : (a b : A) → Decidable (a = b))
    (xs : List A) : DistinctList (uniqueValues eqD xs) := by
  induction xs with
  | nil => exact DistinctList.nil
  | cons a rest ih =>
    exact insertUniqueDistinct eqD a (uniqueValues eqD rest) ih

def selectValues {A : Type} (p : A → Prop) (test : (a : A) → Decidable (p a)) :
    List A → List A
  | [] => []
  | a :: rest =>
    match test a with
    | isTrue _ => a :: selectValues p test rest
    | isFalse _ => selectValues p test rest

theorem selectValuesMember {A : Type} (p : A → Prop) (test : (a : A) → Decidable (p a))
    (xs : List A) (a : A) : a ∈ selectValues p test xs ↔ a ∈ xs ∧ p a := by
  induction xs with
  | nil =>
    constructor
    · intro h
      cases h
    · intro h
      cases h.1
  | cons b rest ih =>
    unfold selectValues
    cases test b with
    | isTrue hb =>
      constructor
      · intro h
        cases h with
        | head => exact ⟨List.Mem.head rest,hb⟩
        | tail _ hm =>
          have ht := ih.1 hm
          exact ⟨List.Mem.tail b ht.1,ht.2⟩
      · intro h
        obtain ⟨hm,hp⟩ := h
        cases hm with
        | head => exact List.Mem.head _
        | tail _ ht => exact List.Mem.tail b (ih.2 ⟨ht,hp⟩)
    | isFalse hb =>
      constructor
      · intro h
        have ht := ih.1 h
        exact ⟨List.Mem.tail b ht.1,ht.2⟩
      · intro h
        obtain ⟨hm,hp⟩ := h
        cases hm with
        | head => exact False.elim (hb hp)
        | tail _ ht => exact ih.2 ⟨ht,hp⟩

theorem selectValuesDistinct {A : Type} (p : A → Prop)
    (test : (a : A) → Decidable (p a)) {xs : List A}
    (h : DistinctList xs) : DistinctList (selectValues p test xs) := by
  induction h with
  | nil => exact DistinctList.nil
  | @cons a rest fresh _prior ih =>
    unfold selectValues
    cases test a with
    | isFalse _ => exact ih
    | isTrue _ =>
      exact DistinctList.cons (fun hm => fresh ((selectValuesMember p test rest a).1 hm).1) ih

def finiteRepresentative {X Y : Type} (eqD : (a b : Y) → Decidable (a = b))
    (f : X → Y) (fallback : X) (y : Y) : List X → X
  | [] => fallback
  | x :: rest =>
    match eqD (f x) y with
    | isTrue _ => x
    | isFalse _ => finiteRepresentative eqD f fallback y rest

theorem finiteRepresentativeSpec {X Y : Type} (eqD : (a b : Y) → Decidable (a = b))
    (f : X → Y) (fallback : X) (y : Y) (xs : List X)
    (existsInput : ∃ x, x ∈ xs ∧ f x = y) :
    finiteRepresentative eqD f fallback y xs ∈ xs ∧
      f (finiteRepresentative eqD f fallback y xs) = y := by
  induction xs with
  | nil =>
    obtain ⟨x,hx,_he⟩ := existsInput
    cases hx
  | cons x rest ih =>
    unfold finiteRepresentative
    cases eqD (f x) y with
    | isTrue h => exact ⟨List.Mem.head rest,h⟩
    | isFalse h =>
      obtain ⟨u,hu,he⟩ := existsInput
      cases hu with
      | head => exact False.elim (h he)
      | tail _ hm =>
        have ht := ih ⟨u,hm,he⟩
        exact ⟨List.Mem.tail x ht.1,ht.2⟩

theorem generatedImageExact {X Y : Type} (eqD : (a b : Y) → Decidable (a = b))
    (f : X → Y) (xs : List X) (p : X → Prop) (listing : ExactListing xs p) :
    ExactListing (uniqueValues eqD (xs.map f)) (finiteImage p f) := by
  constructor
  · intro y
    constructor
    · intro h
      obtain ⟨x,hx,he⟩ := mapPreimage f xs y ((uniqueValuesMember eqD _ y).1 h)
      exact ⟨x,(listing.member x).1 hx,he⟩
    · intro h
      obtain ⟨x,hx,he⟩ := h
      have hm := mappedMember f ((listing.member x).2 hx)
      rw [he] at hm
      exact (uniqueValuesMember eqD _ y).2 hm
  · exact uniqueValuesDistinct eqD _

theorem generatedKernelExact {X Y : Type} (eqD : (a b : Y) → Decidable (a = b))
    (f : X → Y) (zero : Y) (xs : List X) (p : X → Prop) (listing : ExactListing xs p) :
    ExactListing (selectValues (fun x => f x = zero) (fun x => eqD (f x) zero) xs)
      (finiteKernel p f zero) := by
  constructor
  · intro x
    constructor
    · intro h
      have hm := (selectValuesMember _ _ xs x).1 h
      exact ⟨(listing.member x).1 hm.1,hm.2⟩
    · intro h
      exact (selectValuesMember _ _ xs x).2 ⟨(listing.member x).2 h.1,h.2⟩
  · exact selectValuesDistinct _ _ listing.distinct

theorem generatedRepresentative {X Y : Type} (eqD : (a b : Y) → Decidable (a = b))
    (f : X → Y) (fallback : X) (xs : List X) (p : X → Prop)
    (listing : ExactListing xs p) (y : Y) (h : finiteImage p f y) :
    p (finiteRepresentative eqD f fallback y xs) ∧
      f (finiteRepresentative eqD f fallback y xs) = y := by
  obtain ⟨x,hx,he⟩ := h
  have hr := finiteRepresentativeSpec eqD f fallback y xs ⟨x,(listing.member x).2 hx,he⟩
  exact ⟨(listing.member _).1 hr.1,hr.2⟩

def boolEquality (a b : Bool) : Decidable (a = b) := by
  cases a <;> cases b
  · exact isTrue rfl
  · exact isFalse (fun h => by cases h)
  · exact isFalse (fun h => by cases h)
  · exact isTrue rfl

def vectorEquality : (a b : List Bool) → Decidable (a = b)
  | [], [] => isTrue rfl
  | [], _ :: _ => isFalse (fun h => by cases h)
  | _ :: _, [] => isFalse (fun h => by cases h)
  | a :: xs, b :: ys =>
    match boolEquality a b with
    | isFalse h => isFalse (fun he => h (List.cons.inj he).1)
    | isTrue h =>
      match vectorEquality xs ys with
      | isFalse ht => isFalse (fun he => ht (List.cons.inj he).2)
      | isTrue ht => isTrue (by cases h; cases ht; rfl)

def matrixImageListing (m : Nat) (a : List (List Bool)) : List (List Bool) :=
  uniqueValues vectorEquality ((bitVectors m).map (matrixApply a))

def matrixKernelListing (m : Nat) (a : List (List Bool)) : List (List Bool) :=
  selectValues (fun x => matrixApply a x = List.replicate a.length false)
    (fun x => vectorEquality (matrixApply a x) (List.replicate a.length false)) (bitVectors m)

def matrixRepresentative (m : Nat) (a : List (List Bool)) (y : List Bool) : List Bool :=
  finiteRepresentative vectorEquality (matrixApply a) (List.replicate m false) y (bitVectors m)

theorem matrixImageListingExact (m : Nat) (a : List (List Bool)) :
    ExactListing (matrixImageListing m a) (finiteImage (fun x => x.length = m) (matrixApply a)) :=
  generatedImageExact vectorEquality (matrixApply a) (bitVectors m) _ (bitVectorsExact m)

theorem matrixKernelListingExact (m : Nat) (a : List (List Bool)) :
    ExactListing (matrixKernelListing m a)
      (finiteKernel (fun x => x.length = m) (matrixApply a) (List.replicate a.length false)) :=
  generatedKernelExact vectorEquality (matrixApply a) _ (bitVectors m) _ (bitVectorsExact m)

theorem matrixRepresentativeExact (m : Nat) (a : List (List Bool)) (y : List Bool)
    (h : finiteImage (fun x => x.length = m) (matrixApply a) y) :
    (matrixRepresentative m a y).length = m ∧ matrixApply a (matrixRepresentative m a y) = y :=
  generatedRepresentative vectorEquality (matrixApply a) _ (bitVectors m) _ (bitVectorsExact m) y h

theorem restrictedFiberProductExact {X Y : Type}
    (p : X → Prop) (a : X → Y) (addX : X → X → X) (addY : Y → Y → Y)
    (zero : Y) (lift : Y → X) (im : List Y) (ker : List X)
    (closed : ∀ x y, p x → p y → p (addX x y))
    (linear : ∀ x y, p x → p y → a (addX x y) = addY (a x) (a y))
    (cancelX : ∀ x y, p x → p y → addX (addX x y) y = x)
    (zeroLeft : ∀ y, finiteImage p a y → addY zero y = y)
    (selfZero : ∀ y, finiteImage p a y → addY y y = zero)
    (represent : ∀ y, finiteImage p a y → p (lift y) ∧ a (lift y) = y)
    (images : ExactListing im (finiteImage p a))
    (kernels : ExactListing ker (finiteKernel p a zero)) :
    ExactListing (gridListing (fun y k => addX k (lift y)) im ker) p := by
  apply gridExact (fun y k => addX k (lift y)) im ker (finiteImage p a)
    (finiteKernel p a zero) p images kernels
  · intro y k z j hy hz hk hj same
    have ly := represent y hy
    have lz := represent z hz
    have ky : a (addX k (lift y)) = y := by
      rw [linear k (lift y) hk.1 ly.1, hk.2, ly.2, zeroLeft y hy]
    have jz : a (addX j (lift z)) = z := by
      rw [linear j (lift z) hj.1 lz.1, hj.2, lz.2, zeroLeft z hz]
    have eq := ky.symm.trans ((congrArg a same).trans jz)
    refine ⟨eq, ?_⟩
    rw [← eq] at same
    exact (cancelX k (lift y) hk.1 ly.1).symm.trans
      ((congrArg (fun t => addX t (lift y)) same).trans (cancelX j (lift y) hj.1 ly.1))
  · intro x
    constructor
    · intro hx
      have hy : finiteImage p a (a x) := ⟨x,hx,rfl⟩
      have ly := represent (a x) hy
      have hk : finiteKernel p a zero (addX x (lift (a x))) := by
        constructor
        · exact closed x (lift (a x)) hx ly.1
        · rw [linear x (lift (a x)) hx ly.1, ly.2, selfZero (a x) hy]
      exact ⟨a x,addX x (lift (a x)),hy,hk,cancelX x (lift (a x)) hx ly.1⟩
    · intro h
      obtain ⟨y,k,hy,hk,he⟩ := h
      exact he ▸ closed k (lift y) hk.1 (represent y hy).1


-- Fixed-length XOR laws. Cancellation is restricted to equal-length lists;
-- padding does not give an additive group on the entire type of lists.
theorem xorVectorLength (x y : List Bool) (h : x.length = y.length) :
    (xorVector x y).length = x.length := by
  induction x generalizing y with
  | nil =>
    cases y with
    | nil => rfl
    | cons b rest => cases h
  | cons a rest ih =>
    cases y with
    | nil => cases h
    | cons b tail =>
      exact congrArg Nat.succ (ih tail (Nat.succ.inj h))

theorem xorVectorCancel (x y : List Bool) (h : x.length = y.length) :
    xorVector (xorVector x y) y = x := by
  induction x generalizing y with
  | nil =>
    cases y with
    | nil => rfl
    | cons b rest => cases h
  | cons a rest ih =>
    cases y with
    | nil => cases h
    | cons b tail =>
      have headEq : Bool.xor (Bool.xor a b) b = a := by
        cases a <;> cases b <;> rfl
      change Bool.xor (Bool.xor a b) b :: xorVector (xorVector rest tail) tail = a :: rest
      rw [headEq, ih tail (Nat.succ.inj h)]

theorem xorVectorSelf (x : List Bool) :
    xorVector x x = List.replicate x.length false := by
  induction x with
  | nil => rfl
  | cons a rest ih =>
    change Bool.xor a a :: xorVector rest rest = false :: List.replicate rest.length false
    rw [xorSelfZero, ih]

theorem imageOutputLength (m : Nat) (a : List (List Bool)) (y : List Bool)
    (h : finiteImage (fun x => x.length = m) (matrixApply a) y) :
    y.length = a.length := by
  obtain ⟨x,_hx,he⟩ := h
  exact (congrArg List.length he).symm.trans (matrixApplyLength a x)

theorem matrixFiberListing (m : Nat) (a : List (List Bool)) :
    ExactListing (gridListing (fun y k => xorVector k (matrixRepresentative m a y))
      (matrixImageListing m a) (matrixKernelListing m a)) (fun x => x.length = m) := by
  apply restrictedFiberProductExact (fun x : List Bool => x.length = m)
    (matrixApply a) xorVector xorVector (List.replicate a.length false)
    (matrixRepresentative m a) (matrixImageListing m a) (matrixKernelListing m a)
  · intro x y hx hy
    exact (xorVectorLength x y (hx.trans hy.symm)).trans hx
  · intro x y _hx _hy
    exact matrixApplyAdd a x y
  · intro x y hx hy
    exact xorVectorCancel x y (hx.trans hy.symm)
  · intro y hy
    have h := zeroVectorLeft y
    rw [imageOutputLength m a y hy] at h
    exact h
  · intro y hy
    exact (xorVectorSelf y).trans (congrArg (fun n => List.replicate n false)
      (imageOutputLength m a y hy))
  · exact matrixRepresentativeExact m a
  · exact matrixImageListingExact m a
  · exact matrixKernelListingExact m a

theorem matrixCardinalityProduct (m : Nat) (a : List (List Bool)) :
    (bitVectors m).length = (matrixImageListing m a).length * (matrixKernelListing m a).length :=
  (exactListingCountInvariant _ _ (fun x : List Bool => x.length = m)
    (bitVectorsExact m) (matrixFiberListing m a)).trans
    (gridLength (fun y k => xorVector k (matrixRepresentative m a y))
      (matrixImageListing m a) (matrixKernelListing m a))

theorem matrixPowerCardinality (m : Nat) (a : List (List Bool)) :
    2^m = (matrixImageListing m a).length * (matrixKernelListing m a).length :=
  (bitVectorsCount m).symm.trans (matrixCardinalityProduct m a)

-- Elementary multiplication distributivity, with explicit induction.
theorem palaceMulAdd (a b c : Nat) : a * (b+c) = a*b+a*c := by
  induction c with
  | zero => rfl
  | succ c ih =>
    change a*(b+c)+a = a*b+(a*c+a)
    exact (congrArg (fun t => t+a) ih).trans (Nat.add_assoc (a*b) (a*c) a)

theorem powerTwoAdd (r k : Nat) : 2^(r+k) = 2^r * 2^k := by
  induction k with
  | zero =>
    change 2^r = 0 + 2^r
    exact (Nat.zero_add _).symm
  | succ k ih =>
    calc
      2^(r+(k+1)) = 2^(r+k)+2^(r+k) := (Nat.pow_succ 2 (r+k)).trans (Nat.mul_two _)
      _ = 2^r*2^k + 2^r*2^k := congrArg (fun t => t+t) ih
      _ = 2^r*(2^k+2^k) := (palaceMulAdd _ _ _).symm
      _ = 2^r*2^(k+1) := congrArg (Nat.mul (2^r)) ((Nat.pow_succ 2 k).trans (Nat.mul_two _)).symm

-- Basis lengths give rank and nullity if the two exact subset-sum bases
-- are supplied. This theorem does not assume any graph-specific property.
theorem matrixBasisRankNullity (m : Nat) (a : List (List Bool))
    (bs cs : List (List Bool))
    (hb : ExactListing (basisValues xorVector (List.replicate a.length false) bs)
      (finiteImage (fun x => x.length = m) (matrixApply a)))
    (hc : ExactListing (basisValues xorVector (List.replicate m false) cs)
      (finiteKernel (fun x => x.length = m) (matrixApply a) (List.replicate a.length false))) :
    m = bs.length + cs.length := by
  have hi := (exactListingCountInvariant _ _ _ (matrixImageListingExact m a) hb).trans
    (basisValuesCount xorVector (List.replicate a.length false) bs)
  have hk := (exactListingCountInvariant _ _ _ (matrixKernelListingExact m a) hc).trans
    (basisValuesCount xorVector (List.replicate m false) cs)
  apply powTwoInjective
  calc
    2^m = _ := matrixPowerCardinality m a
    _ = 2^bs.length * 2^cs.length :=
      (congrArg (fun t => t * (matrixKernelListing m a).length) hi).trans
        (congrArg (Nat.mul (2^bs.length)) hk)
    _ = 2^(bs.length+cs.length) := (powerTwoAdd _ _).symm


-- All additive laws are restricted to the predicate being enumerated.
structure RestrictedBasisLaws {A : Type} (p : A → Prop) (add : A → A → A) (zero : A) : Prop where
  zeroIn : p zero
  closed : ∀ x y, p x → p y → p (add x y)
  leftZero : ∀ x, p x → add zero x = x
  assoc : ∀ x y z, p x → p y → p z → add (add x y) z = add x (add y z)
  comm : ∀ x y, p x → p y → add x y = add y x
  cancel : ∀ x y, p x → p y → add (add x y) y = x

theorem restrictedTranslate {A : Type} {p : A → Prop} {add : A → A → A} {zero : A}
    (law : RestrictedBasisLaws p add zero) (x y v : A)
    (hx : p x) (hy : p y) (hv : p v) :
    add (add x v) y = add (add x y) v := by
  calc
    _ = add x (add v y) := law.assoc x v y hx hv hy
    _ = add x (add y v) := congrArg (add x) (law.comm v y hv hy)
    _ = _ := (law.assoc x y v hx hy hv).symm

theorem restrictedTranslateBoth {A : Type} {p : A → Prop} {add : A → A → A} {zero : A}
    (law : RestrictedBasisLaws p add zero) (x y v : A)
    (hx : p x) (hy : p y) (hv : p v) :
    add (add x v) (add y v) = add x y := by
  calc
    _ = add (add (add x v) y) v := (law.assoc (add x v) y v (law.closed x v hx hv) hy hv).symm
    _ = add (add (add x y) v) v := congrArg (fun t => add t v) (restrictedTranslate law x y v hx hy hv)
    _ = _ := law.cancel (add x y) v (law.closed x y hx hy) hv

theorem restrictedBasisStep {A : Type} (p : A → Prop) (add : A → A → A) (zero : A)
    (law : RestrictedBasisLaws p add zero) (bs : List A) (v : A) (hv : p v)
    (hd : DistinctList (basisValues add zero bs))
    (inside : ∀ x, x ∈ basisValues add zero bs → p x)
    (closed : ∀ x y, x ∈ basisValues add zero bs → y ∈ basisValues add zero bs →
      add x y ∈ basisValues add zero bs)
    (fresh : v ∈ basisValues add zero bs → False) :
    DistinctList (basisValues add zero (v :: bs)) ∧
    (∀ x, x ∈ basisValues add zero (v :: bs) → p x) ∧
    (∀ x y, x ∈ basisValues add zero (v :: bs) → y ∈ basisValues add zero (v :: bs) →
      add x y ∈ basisValues add zero (v :: bs)) := by
  let xs := basisValues add zero bs
  change DistinctList (xs ++ xs.map (fun t => add t v)) ∧
    (∀ x, x ∈ xs ++ xs.map (fun t => add t v) → p x) ∧
    (∀ x y, x ∈ xs ++ xs.map (fun t => add t v) →
      y ∈ xs ++ xs.map (fun t => add t v) → add x y ∈ xs ++ xs.map (fun t => add t v))
  constructor
  · apply appendDistinct hd
    · exact mapDistinct (fun t => add t v) hd (fun x y hx hy he =>
        (law.cancel x v (inside x hx) hv).symm.trans
          ((congrArg (fun t => add t v) he).trans (law.cancel y v (inside y hy) hv)))
    · intro z hz ht
      obtain ⟨x,hx,he⟩ := mapPreimage (fun t => add t v) xs z ht
      have h : add z x = v := by
        calc
          _ = add (add x v) x := congrArg (fun t => add t x) he.symm
          _ = add (add v x) x := congrArg (fun t => add t x) (law.comm x v (inside x hx) hv)
          _ = v := law.cancel v x hv (inside x hx)
      exact fresh (h ▸ closed z x hz hx)
  constructor
  · intro x hx
    cases appendMemberCases _ _ x hx with
    | inl hm => exact inside x hm
    | inr hm =>
      obtain ⟨a,ha,he⟩ := mapPreimage (fun t => add t v) xs x hm
      exact he ▸ law.closed a v (inside a ha) hv
  · intro x y hx hy
    cases appendMemberCases _ _ x hx with
    | inl hx0 =>
      cases appendMemberCases _ _ y hy with
      | inl hy0 => exact appendMemberLeft _ _ _ (closed x y hx0 hy0)
      | inr hy1 =>
        obtain ⟨b,hb,he⟩ := mapPreimage (fun t => add t v) xs y hy1
        rw [← he, ← law.assoc x b v (inside x hx0) (inside b hb) hv]
        exact appendMemberRight _ _ _ (mappedMember (fun t => add t v) (closed x b hx0 hb))
    | inr hx1 =>
      obtain ⟨a,ha,he⟩ := mapPreimage (fun t => add t v) xs x hx1
      cases appendMemberCases _ _ y hy with
      | inl hy0 =>
        rw [← he, restrictedTranslate law a y v (inside a ha) (inside y hy0) hv]
        exact appendMemberRight _ _ _ (mappedMember (fun t => add t v) (closed a y ha hy0))
      | inr hy1 =>
        obtain ⟨b,hb,hf⟩ := mapPreimage (fun t => add t v) xs y hy1
        rw [← he, ← hf, restrictedTranslateBoth law a b v (inside a ha) (inside b hb) hv]
        exact appendMemberLeft _ _ _ (closed a b ha hb)

theorem restrictedBasisCover {A : Type} (p : A → Prop) (add : A → A → A) (zero : A)
    (law : RestrictedBasisLaws p add zero)
    (eqD : (a b : A) → Decidable (a = b))
    (todo : List A) (inside : ∀ a, a ∈ todo → p a) :
    ∃ bs : List A, DistinctList (basisValues add zero bs) ∧
      (∀ a, a ∈ basisValues add zero bs → p a) ∧
      (∀ x y, x ∈ basisValues add zero bs → y ∈ basisValues add zero bs →
        add x y ∈ basisValues add zero bs) ∧
      (∀ a, a ∈ todo → a ∈ basisValues add zero bs) := by
  induction todo with
  | nil =>
    refine ⟨[], DistinctList.cons ?_ DistinctList.nil, ?_, ?_, ?_⟩
    · intro h
      cases h
    · intro a ha
      cases ha with
      | head => exact law.zeroIn
      | tail _ hm => cases hm
    · intro x y hx hy
      cases hx with
      | head =>
        cases hy with
        | head =>
          rw [law.leftZero zero law.zeroIn]
          exact List.Mem.head []
        | tail _ hm => cases hm
      | tail _ hm => cases hm
    · intro a ha
      cases ha
  | cons v rest ih =>
    obtain ⟨bs,hd,hp,hclosed,hcover⟩ := ih (fun a ha => inside a (List.Mem.tail v ha))
    have hv := inside v (List.Mem.head rest)
    cases memberDecision eqD v (basisValues add zero bs) with
    | isTrue hm =>
      refine ⟨bs,hd,hp,hclosed,?_⟩
      intro a ha
      cases ha with
      | head => exact hm
      | tail _ ht => exact hcover a ht
    | isFalse fresh =>
      obtain ⟨hdNew,hpNew,hclosedNew⟩ :=
        restrictedBasisStep p add zero law bs v hv hd hp hclosed fresh
      refine ⟨v :: bs,hdNew,hpNew,hclosedNew,?_⟩
      intro a ha
      cases ha with
      | head =>
        have hm := mappedMember (fun t => add t v) (basisValuesZero add zero bs)
        change add zero v ∈ (basisValues add zero bs).map (fun t => add t v) at hm
        rw [law.leftZero v hv] at hm
        exact appendMemberRight _ _ _ hm
      | tail _ ht => exact appendMemberLeft _ _ _ (hcover a ht)

theorem restrictedBasisExists {A : Type} (p : A → Prop) (add : A → A → A) (zero : A)
    (law : RestrictedBasisLaws p add zero) (eqD : (a b : A) → Decidable (a = b))
    (xs : List A) (listing : ExactListing xs p) :
    ∃ bs : List A, ExactListing (basisValues add zero bs) p := by
  obtain ⟨bs,hd,hp,_closed,hcover⟩ := restrictedBasisCover p add zero law eqD xs
    (fun a ha => (listing.member a).1 ha)
  exact ⟨bs,⟨fun a => ⟨hp a,fun ha => hcover a ((listing.member a).2 ha)⟩,hd⟩⟩

theorem xorVectorCommFixed (x y : List Bool) (h : x.length = y.length) :
    xorVector x y = xorVector y x := by
  induction x generalizing y with
  | nil =>
    cases y with
    | nil => rfl
    | cons b rest => cases h
  | cons a rest ih =>
    cases y with
    | nil => cases h
    | cons b tail =>
      have he : Bool.xor a b = Bool.xor b a := by cases a <;> cases b <;> rfl
      change Bool.xor a b :: xorVector rest tail = Bool.xor b a :: xorVector tail rest
      rw [he, ih tail (Nat.succ.inj h)]

theorem xorVectorAssocFixed (x y z : List Bool) (hy : x.length = y.length)
    (hz : x.length = z.length) :
    xorVector (xorVector x y) z = xorVector x (xorVector y z) := by
  induction x generalizing y z with
  | nil =>
    cases y with
    | cons b rest => cases hy
    | nil =>
      cases z with
      | nil => rfl
      | cons c rest => cases hz
  | cons a rest ih =>
    cases y with
    | nil => cases hy
    | cons b tail =>
      cases z with
      | nil => cases hz
      | cons c last =>
        have he : Bool.xor (Bool.xor a b) c = Bool.xor a (Bool.xor b c) := by
          cases a <;> cases b <;> cases c <;> rfl
        change Bool.xor (Bool.xor a b) c :: xorVector (xorVector rest tail) last =
          Bool.xor a (Bool.xor b c) :: xorVector rest (xorVector tail last)
        rw [he, ih tail last (Nat.succ.inj hy) (Nat.succ.inj hz)]

theorem zeroVectorLength (n : Nat) : (List.replicate n false).length = n := by
  induction n with
  | zero => rfl
  | succ n ih => exact congrArg Nat.succ ih

theorem matrixApplyZero (a : List (List Bool)) (m : Nat) :
    matrixApply a (List.replicate m false) = List.replicate a.length false := by
  induction a with
  | nil => rfl
  | cons row rest ih =>
    change dot row (List.replicate m false) :: matrixApply rest (List.replicate m false) =
      false :: List.replicate rest.length false
    rw [(dotComm row (List.replicate m false)).trans (dotZeroLeft m row), ih]

theorem matrixImageBasisLaws (m : Nat) (a : List (List Bool)) :
    RestrictedBasisLaws (finiteImage (fun x => x.length = m) (matrixApply a))
      xorVector (List.replicate a.length false) := by
  constructor
  · exact ⟨List.replicate m false,zeroVectorLength m,matrixApplyZero a m⟩
  · intro y z hy hz
    obtain ⟨u,hu,he⟩ := hy
    obtain ⟨v,hv,hf⟩ := hz
    exact ⟨xorVector u v,(xorVectorLength u v (hu.trans hv.symm)).trans hu,
      (matrixApplyAdd a u v).trans ((congrArg (fun t => xorVector t (matrixApply a v)) he).trans
        (congrArg (xorVector y) hf))⟩
  · intro x hx
    have h := zeroVectorLeft x
    rw [imageOutputLength m a x hx] at h
    exact h
  · intro x y z hx hy hz
    exact xorVectorAssocFixed x y z ((imageOutputLength m a x hx).trans
      (imageOutputLength m a y hy).symm) ((imageOutputLength m a x hx).trans
      (imageOutputLength m a z hz).symm)
  · intro x y hx hy
    exact xorVectorCommFixed x y ((imageOutputLength m a x hx).trans (imageOutputLength m a y hy).symm)
  · intro x y hx hy
    exact xorVectorCancel x y ((imageOutputLength m a x hx).trans (imageOutputLength m a y hy).symm)

theorem matrixKernelBasisLaws (m : Nat) (a : List (List Bool)) :
    RestrictedBasisLaws (finiteKernel (fun x => x.length = m) (matrixApply a)
      (List.replicate a.length false)) xorVector (List.replicate m false) := by
  constructor
  · exact ⟨zeroVectorLength m,matrixApplyZero a m⟩
  · intro x y hx hy
    refine ⟨(xorVectorLength x y (hx.1.trans hy.1.symm)).trans hx.1,?_⟩
    rw [matrixApplyAdd a x y, hx.2, hy.2]
    exact (xorVectorSelf (List.replicate a.length false)).trans
      (congrArg (fun n => List.replicate n false) (zeroVectorLength a.length))
  · intro x hx
    have h := zeroVectorLeft x
    rw [hx.1] at h
    exact h
  · intro x y z hx hy hz
    exact xorVectorAssocFixed x y z (hx.1.trans hy.1.symm) (hx.1.trans hz.1.symm)
  · intro x y hx hy
    exact xorVectorCommFixed x y (hx.1.trans hy.1.symm)
  · intro x y hx hy
    exact xorVectorCancel x y (hx.1.trans hy.1.symm)

theorem matrixImageBasisExists (m : Nat) (a : List (List Bool)) :
    ∃ bs : List (List Bool), ExactListing (basisValues xorVector (List.replicate a.length false) bs)
      (finiteImage (fun x => x.length = m) (matrixApply a)) :=
  restrictedBasisExists _ xorVector _ (matrixImageBasisLaws m a) vectorEquality
    (matrixImageListing m a) (matrixImageListingExact m a)

theorem matrixKernelBasisExists (m : Nat) (a : List (List Bool)) :
    ∃ bs : List (List Bool), ExactListing (basisValues xorVector (List.replicate m false) bs)
      (finiteKernel (fun x => x.length = m) (matrixApply a) (List.replicate a.length false)) :=
  restrictedBasisExists _ xorVector _ (matrixKernelBasisLaws m a) vectorEquality
    (matrixKernelListing m a) (matrixKernelListingExact m a)

-- No supplied basis, listing or representative hypotheses remain.
theorem matrixRankNullityExists (m : Nat) (a : List (List Bool)) :
    ∃ bs cs : List (List Bool),
      ExactListing (basisValues xorVector (List.replicate a.length false) bs)
        (finiteImage (fun x => x.length = m) (matrixApply a)) ∧
      ExactListing (basisValues xorVector (List.replicate m false) cs)
        (finiteKernel (fun x => x.length = m) (matrixApply a) (List.replicate a.length false)) ∧
      m = bs.length + cs.length := by
  obtain ⟨bs,hb⟩ := matrixImageBasisExists m a
  obtain ⟨cs,hc⟩ := matrixKernelBasisExists m a
  exact ⟨bs,cs,hb,hc,matrixBasisRankNullity m a bs cs hb hc⟩


-- Generic action consequences of polynomial-size split certificates.
-- These theorems validate a supplied certificate, not the producer algorithm.
theorem certifiedCompositionAction (w : Nat) (a b c : List (List Bool))
    (h : composeRows w a b = c) (x : List Bool) :
    matrixApply a (matrixApply b x) = matrixApply c x :=
  (composeRowsAction w a b x).symm.trans (congrArg (fun mat => matrixApply mat x) h)

theorem certifiedInverseAction (w : Nat) (a b : List (List Bool))
    (h : composeRows w a b = recursiveIdentity w) (x : List Bool)
    (shape : x.length = w) : matrixApply a (matrixApply b x) = x := by
  have he := recursiveIdentityAction x
  rw [shape] at he
  exact (certifiedCompositionAction w a b (recursiveIdentity w) h x).trans he

theorem certifiedSplitCoordinates (m r k : Nat) (a b t u : List (List Bool))
    (shape : m = k+r) (encodeHeight : u.length = m)
    (decodeEncode : composeRows m t u = recursiveIdentity m)
    (encodeDecode : composeRows m u t = recursiveIdentity m)
    (blocks : composeRows m a t = b.map (fun row => row ++ List.replicate k false))
    (basisWidth : UniformWidth r b)
    (x : List Bool) (hx : x.length = m) :
    ∃ v z : List Bool, v.length = r ∧ z.length = k ∧
      matrixApply t (v ++ z) = x ∧ matrixApply a x = matrixApply b v ∧
      (∀ vv zz : List Bool, vv.length = r → zz.length = k →
        matrixApply t (vv ++ zz) = x → vv = v ∧ zz = z) := by
  have hu : (matrixApply u x).length = k+r :=
    (matrixApplyLength u x).trans (encodeHeight.trans shape)
  obtain ⟨v,z,hv,hz,he⟩ := splitAtLength r k (matrixApply u x) hu
  have hdecode : matrixApply t (v ++ z) = x :=
    (congrArg (matrixApply t) he).trans (certifiedInverseAction m t u decodeEncode x hx)
  refine ⟨v,z,hv,hz,hdecode,?_,?_⟩
  · exact (congrArg (matrixApply a) hdecode).symm.trans
      ((certifiedCompositionAction m a t _ blocks (v ++ z)).trans
        (matrixBlockAction basisWidth v z k hv))
  · intro vv zz hvv hzz hd
    have hlen : (vv ++ zz).length = m := by
      rw [appendLengthReverse, hvv, hzz, ← shape]
    have hlen' : (v ++ z).length = m := by
      rw [appendLengthReverse, hv, hz, ← shape]
    have hpair := inverseOnLengthInjective m (matrixApply t) (matrixApply u)
      (certifiedInverseAction m u t encodeDecode) (vv ++ zz) (v ++ z)
      hlen hlen' (hd.trans hdecode.symm)
    exact appendSplitUnique vv zz v z (hvv.trans hv.symm) hpair

theorem certifiedImageInjective (r : Nat) (b l : List (List Bool))
    (left : composeRows r l b = recursiveIdentity r)
    (v z : List Bool) (hv : v.length = r) (hz : z.length = r)
    (h : matrixApply b v = matrixApply b z) : v = z :=
  inverseOnLengthInjective r (matrixApply b) (matrixApply l)
    (certifiedInverseAction r l b left) v z hv hz h


-- Row equivalence: supplied inverse row transformations preserve zero sets.
theorem certifiedRowKernel (m n : Nat) (a p inv r : List (List Bool))
    (ha : a.length = n) (hi : inv.length = n)
    (hp : p.length = n) (forward : composeRows m p a = r)
    (back : composeRows n inv p = recursiveIdentity n) (x : List Bool) :
    matrixApply a x = List.replicate n false ↔ matrixApply r x = List.replicate n false := by
  have action := certifiedCompositionAction m p a r forward x
  constructor
  · intro h
    exact action.symm.trans ((congrArg (matrixApply p) h).trans
      ((matrixApplyZero p n).trans (congrArg (fun w => List.replicate w false) hp)))
  · intro h
    have hx : (matrixApply a x).length = n := (matrixApplyLength a x).trans ha
    have recover := certifiedInverseAction n inv p back (matrixApply a x) hx
    exact recover.symm.trans ((congrArg (matrixApply inv) (action.trans h)).trans
      ((matrixApplyZero inv n).trans (congrArg (fun w => List.replicate w false) hi)))

def matrixXor : List (List Bool) → List (List Bool) → List (List Bool)
  | [], b => b
  | a, [] => a
  | x :: xs, y :: ys => xorVector x y :: matrixXor xs ys

theorem matrixXorAction (a b : List (List Bool)) (x : List Bool) :
    matrixApply (matrixXor a b) x = xorVector (matrixApply a x) (matrixApply b x) := by
  induction a generalizing b with
  | nil => cases b <;> rfl
  | cons row rest ih =>
    cases b with
    | nil => rfl
    | cons q tail =>
      change dot (xorVector row q) x :: matrixApply (matrixXor rest tail) x =
        Bool.xor (dot row x) (dot q x) :: xorVector (matrixApply rest x) (matrixApply tail x)
      rw [dotAddLeft, ih tail]

theorem zeroRowsAction (n w : Nat) (x : List Bool) :
    matrixApply (List.replicate n (List.replicate w false)) x = List.replicate n false := by
  induction n with
  | zero => rfl
  | succ n ih =>
    change dot (List.replicate w false) x ::
      matrixApply (List.replicate n (List.replicate w false)) x =
      false :: List.replicate n false
    rw [dotZeroLeft, ih]

theorem certifiedZeroComposition (w : Nat) (a b : List (List Bool))
    (h : composeRows w a b = List.replicate a.length (List.replicate w false))
    (x : List Bool) : matrixApply a (matrixApply b x) = List.replicate a.length false :=
  (certifiedCompositionAction w a b _ h x).trans (zeroRowsAction a.length w x)

theorem xorVectorZeroRightFixed (x : List Bool) :
    xorVector x (List.replicate x.length false) = x := by
  exact (xorVectorCommFixed x _ (zeroVectorLength x.length).symm).trans (zeroVectorLeft x)

theorem xorVectorEqZeroFixed (x y : List Bool) (h : x.length = y.length) :
    xorVector x y = List.replicate y.length false ↔ x = y := by
  constructor
  · intro hz
    exact (xorVectorCancel x y h).symm.trans
      ((congrArg (fun z => xorVector z y) hz).trans (zeroVectorLeft y))
  · intro he
    cases he
    exact xorVectorSelf x

-- A chain pair is encoded by rectangular boundary matrices and polynomial-size
-- witnesses. The theorems below are conditional on these exact identities.
theorem certifiedCycleDecomposition (m : Nat) (a d j q l g : List (List Bool))
    (hd : d.length = m) (hj : j.length = m) (hg : g.length = m)
    (split : matrixXor (matrixXor (composeRows m d l) (composeRows m j q))
      (composeRows m g a) = recursiveIdentity m)
    (x : List Bool) (hx : x.length = m)
    (cycle : matrixApply a x = List.replicate a.length false) :
    xorVector (matrixApply d (matrixApply l x)) (matrixApply j (matrixApply q x)) = x := by
  have hs := congrArg (fun mat => matrixApply mat x) split
  change matrixApply (matrixXor (matrixXor (composeRows m d l) (composeRows m j q))
    (composeRows m g a)) x = matrixApply (recursiveIdentity m) x at hs
  rw [matrixXorAction, matrixXorAction, composeRowsAction, composeRowsAction, composeRowsAction] at hs
  have hz : matrixApply g (matrixApply a x) = List.replicate m false :=
    (congrArg (matrixApply g) cycle).trans ((matrixApplyZero g a.length).trans
      (congrArg (fun n => List.replicate n false) hg))
  rw [hz] at hs
  have hleft : (matrixApply d (matrixApply l x)).length = m :=
    (matrixApplyLength d _).trans hd
  have hright : (matrixApply j (matrixApply q x)).length = m :=
    (matrixApplyLength j _).trans hj
  have hsum : (xorVector (matrixApply d (matrixApply l x))
    (matrixApply j (matrixApply q x))).length = m :=
    (xorVectorLength _ _ (hleft.trans hright.symm)).trans hleft
  have hzero := xorVectorZeroRightFixed
    (xorVector (matrixApply d (matrixApply l x)) (matrixApply j (matrixApply q x)))
  rw [hsum] at hzero
  have hi := recursiveIdentityAction x
  rw [hx] at hi
  exact hzero.symm.trans (hs.trans hi)

theorem certifiedZeroClass (m p : Nat) (a d j q l g : List (List Bool))
    (hd : d.length = m) (hj : j.length = m) (hg : g.length = m)
    (hl : l.length = p)
    (split : matrixXor (matrixXor (composeRows m d l) (composeRows m j q))
      (composeRows m g a) = recursiveIdentity m)
    (kills : composeRows p q d = List.replicate q.length (List.replicate p false))
    (x : List Bool) (hx : x.length = m)
    (cycle : matrixApply a x = List.replicate a.length false) :
    matrixApply q x = List.replicate q.length false ↔
      ∃ v : List Bool, v.length = p ∧ matrixApply d v = x := by
  constructor
  · intro h
    have dec := certifiedCycleDecomposition m a d j q l g hd hj hg split x hx cycle
    rw [h, matrixApplyZero, hj] at dec
    have hz := xorVectorZeroRightFixed (matrixApply d (matrixApply l x))
    have hlen : (matrixApply d (matrixApply l x)).length = m :=
      (matrixApplyLength d _).trans hd
    rw [hlen] at hz
    exact ⟨matrixApply l x,(matrixApplyLength l x).trans hl,hz.symm.trans dec⟩
  · intro h
    obtain ⟨v,_hv,he⟩ := h
    exact (congrArg (matrixApply q) he).symm.trans (certifiedZeroComposition p q d kills v)

theorem certifiedHomologyClass (m p : Nat) (a d j q l g : List (List Bool))
    (hd : d.length = m) (hj : j.length = m) (hg : g.length = m)
    (hl : l.length = p)
    (split : matrixXor (matrixXor (composeRows m d l) (composeRows m j q))
      (composeRows m g a) = recursiveIdentity m)
    (kills : composeRows p q d = List.replicate q.length (List.replicate p false))
    (x y : List Bool) (hx : x.length = m) (hy : y.length = m)
    (cx : matrixApply a x = List.replicate a.length false)
    (cy : matrixApply a y = List.replicate a.length false) :
    matrixApply q x = matrixApply q y ↔
      ∃ v : List Bool, v.length = p ∧ matrixApply d v = xorVector x y := by
  have shape : (xorVector x y).length = m := (xorVectorLength x y (hx.trans hy.symm)).trans hx
  have cycle : matrixApply a (xorVector x y) = List.replicate a.length false := by
    rw [matrixApplyAdd, cx, cy, xorVectorSelf, zeroVectorLength]
  have hc := certifiedZeroClass m p a d j q l g hd hj hg hl split kills
    (xorVector x y) shape cycle
  have hqx := matrixApplyLength q x
  have hqy := matrixApplyLength q y
  have he := xorVectorEqZeroFixed (matrixApply q x) (matrixApply q y) (hqx.trans hqy.symm)
  rw [hqy] at he
  rw [matrixApplyAdd] at hc
  exact ⟨fun h => hc.1 (he.2 h),fun h => he.1 (hc.2 h)⟩

theorem certifiedHomologyRepresentative (h : Nat) (a j q : List (List Bool))
    (cycle : composeRows h a j = List.replicate a.length (List.replicate h false))
    (coords : composeRows h q j = recursiveIdentity h)
    (v : List Bool) (hv : v.length = h) :
    matrixApply a (matrixApply j v) = List.replicate a.length false ∧
    matrixApply q (matrixApply j v) = v :=
  ⟨certifiedZeroComposition h a j cycle v,certifiedInverseAction h q j coords v hv⟩


-- Exact cycle listing via boundary elements and homology coordinates.
theorem certifiedCycleListing (m p h : Nat) (a d j q l g : List (List Bool))
    (hd : d.length = m) (hj : j.length = m) (hg : g.length = m)
    (hl : l.length = p) (hq : q.length = h)
    (split : matrixXor (matrixXor (composeRows m d l) (composeRows m j q))
      (composeRows m g a) = recursiveIdentity m)
    (kills : composeRows p q d = List.replicate q.length (List.replicate p false))
    (cycleLift : composeRows h a j = List.replicate a.length (List.replicate h false))
    (coords : composeRows h q j = recursiveIdentity h)
    (boundary : composeRows p a d = List.replicate a.length (List.replicate p false)) :
    ExactListing
      (gridListing (fun b v => xorVector b (matrixApply j v))
        (matrixImageListing p d) (bitVectors h))
      (finiteKernel (fun x => x.length = m) (matrixApply a) (List.replicate a.length false)) := by
  have readCoord : ∀ b v : List Bool,
      finiteImage (fun x => x.length = p) (matrixApply d) b →
      v.length = h → matrixApply q (xorVector b (matrixApply j v)) = v := by
    intro b v hb hv
    obtain ⟨z,_hz,he⟩ := hb
    have qb : matrixApply q b = List.replicate h false :=
      (congrArg (matrixApply q) he).symm.trans
        ((certifiedZeroComposition p q d kills z).trans
          (congrArg (fun n => List.replicate n false) hq))
    rw [matrixApplyAdd, qb, certifiedInverseAction h q j coords v hv, ← hv]
    exact zeroVectorLeft v
  apply gridExact (fun b v => xorVector b (matrixApply j v))
    (matrixImageListing p d) (bitVectors h)
    (finiteImage (fun x => x.length = p) (matrixApply d))
    (fun x => x.length = h)
    (finiteKernel (fun x => x.length = m) (matrixApply a) (List.replicate a.length false))
    (matrixImageListingExact p d) (bitVectorsExact h)
  · intro b v c w hb hc hv hw same
    have ev : v = w := (readCoord b v hb hv).symm.trans
      ((congrArg (matrixApply q) same).trans (readCoord c w hc hw))
    refine ⟨?_,ev⟩
    rw [← ev] at same
    have hbLen := (imageOutputLength p d b hb).trans hd
    have hcLen := (imageOutputLength p d c hc).trans hd
    have hjLen := (matrixApplyLength j v).trans hj
    exact (xorVectorCancel b (matrixApply j v) (hbLen.trans hjLen.symm)).symm.trans
      ((congrArg (fun x => xorVector x (matrixApply j v)) same).trans
        (xorVectorCancel c (matrixApply j v) (hcLen.trans hjLen.symm)))
  · intro x
    constructor
    · intro hx
      exact ⟨matrixApply d (matrixApply l x),matrixApply q x,
        ⟨matrixApply l x,(matrixApplyLength l x).trans hl,rfl⟩,
        (matrixApplyLength q x).trans hq,
        certifiedCycleDecomposition m a d j q l g hd hj hg split x hx.1 hx.2⟩
    · intro hx
      obtain ⟨b,v,hb,_hv,he⟩ := hx
      obtain ⟨z,_hz,eb⟩ := hb
      have hbLen : b.length = m :=
        (congrArg List.length eb).symm.trans ((matrixApplyLength d z).trans hd)
      have hjLen := (matrixApplyLength j v).trans hj
      have hbCycle : matrixApply a b = List.replicate a.length false :=
        (congrArg (matrixApply a) eb).symm.trans (certifiedZeroComposition p a d boundary z)
      refine ⟨(congrArg List.length he).symm.trans
        ((xorVectorLength b (matrixApply j v) (hbLen.trans hjLen.symm)).trans hbLen),?_⟩
      rw [← he, matrixApplyAdd, hbCycle, certifiedZeroComposition h a j cycleLift v,
        xorVectorSelf, zeroVectorLength]

theorem certifiedCycleCount (m p h : Nat) (a d j q l g : List (List Bool))
    (hd : d.length = m) (hj : j.length = m) (hg : g.length = m)
    (hl : l.length = p) (hq : q.length = h)
    (split : matrixXor (matrixXor (composeRows m d l) (composeRows m j q))
      (composeRows m g a) = recursiveIdentity m)
    (kills : composeRows p q d = List.replicate q.length (List.replicate p false))
    (cycleLift : composeRows h a j = List.replicate a.length (List.replicate h false))
    (coords : composeRows h q j = recursiveIdentity h)
    (boundary : composeRows p a d = List.replicate a.length (List.replicate p false)) :
    (matrixKernelListing m a).length = (matrixImageListing p d).length * 2^h :=
  (exactListingCountInvariant _ _ _ (matrixKernelListingExact m a)
    (certifiedCycleListing m p h a d j q l g hd hj hg hl hq split kills cycleLift coords boundary)).trans
    ((gridLength (fun b v => xorVector b (matrixApply j v))
      (matrixImageListing p d) (bitVectors h)).trans
      (congrArg (Nat.mul (matrixImageListing p d).length) (bitVectorsCount h)))

-- r and s are ranks witnessed by the exact image cardinalities.
theorem certifiedHomologyDimension (m p h r s : Nat) (a d j q l g : List (List Bool))
    (hd : d.length = m) (hj : j.length = m) (hg : g.length = m)
    (hl : l.length = p) (hq : q.length = h)
    (split : matrixXor (matrixXor (composeRows m d l) (composeRows m j q))
      (composeRows m g a) = recursiveIdentity m)
    (kills : composeRows p q d = List.replicate q.length (List.replicate p false))
    (cycleLift : composeRows h a j = List.replicate a.length (List.replicate h false))
    (coords : composeRows h q j = recursiveIdentity h)
    (boundary : composeRows p a d = List.replicate a.length (List.replicate p false))
    (rankA : (matrixImageListing m a).length = 2^r)
    (rankD : (matrixImageListing p d).length = 2^s) :
    m = r+(s+h) := by
  have hc := certifiedCycleCount m p h a d j q l g hd hj hg hl hq split kills cycleLift coords boundary
  have hcard := matrixPowerCardinality m a
  rw [hc, rankA, rankD, ← powerTwoAdd s h, ← powerTwoAdd r (s+h)] at hcard
  exact powTwoInjective _ _ hcard

-- Finite rank-balanced dimension chains, indexed by the outgoing rank.
-- Natural-number cross sums avoid a dependency on quotient or integer libraries.
inductive RankBalanced : Nat → List Nat → List Nat → Prop where
  | nil : RankBalanced 0 [] []
  | cons {out incoming n b : Nat} {ns bs : List Nat} :
      n = out+(incoming+b) → RankBalanced incoming ns bs →
      RankBalanced out (n :: ns) (b :: bs)

def paritySums : List Nat → Nat × Nat
  | [] => (0,0)
  | x :: rest => (x+(paritySums rest).2,(paritySums rest).1)

theorem sumSwapMiddle (a b c : Nat) : a+(b+c) = b+(a+c) :=
  (Nat.add_assoc a b c).symm.trans
    ((congrArg (fun t => t+c) (Nat.add_comm a b)).trans (Nat.add_assoc b a c))

theorem rankBalancedEuler {out : Nat} {ns bs : List Nat}
    (balance : RankBalanced out ns bs) :
    (paritySums ns).1+(paritySums bs).2 =
      (paritySums ns).2+(paritySums bs).1+out := by
  induction balance with
  | nil => rfl
  | @cons out incoming n b ns bs hn _tail ih =>
    let en := (paritySums ns).1
    let on := (paritySums ns).2
    let eb := (paritySums bs).1
    let ob := (paritySums bs).2
    change en+ob = on+eb+incoming at ih
    change (n+on)+eb = en+(b+ob)+out
    calc
      (n+on)+eb = n+(on+eb) := Nat.add_assoc _ _ _
      _ = (out+(incoming+b))+(on+eb) := congrArg (fun t => t+(on+eb)) hn
      _ = out+((incoming+b)+(on+eb)) := Nat.add_assoc _ _ _
      _ = out+(incoming+(b+(on+eb))) := congrArg (Nat.add out) (Nat.add_assoc _ _ _)
      _ = out+(b+(incoming+(on+eb))) := congrArg (Nat.add out) (sumSwapMiddle _ _ _)
      _ = out+(b+((on+eb)+incoming)) :=
        congrArg (fun t => out+(b+t)) (Nat.add_comm _ _)
      _ = out+(b+(en+ob)) := congrArg (fun t => out+(b+t)) ih.symm
      _ = out+(en+(b+ob)) := congrArg (Nat.add out) (sumSwapMiddle _ _ _)
      _ = en+(b+ob)+out := Nat.add_comm _ _

theorem finiteEulerPoincare {ns bs : List Nat} (balance : RankBalanced 0 ns bs) :
    (paritySums ns).1+(paritySums bs).2 =
      (paritySums ns).2+(paritySums bs).1 :=
  rankBalancedEuler balance


-- Quotient coordinates implement addition and transport without quotient axioms.
theorem homologyCoordinateAdd (q : List (List Bool)) (x y : List Bool) :
    matrixApply q (xorVector x y) = xorVector (matrixApply q x) (matrixApply q y) :=
  matrixApplyAdd q x y

theorem chainMapPreservesCycle (m : Nat) (a atgt f lower : List (List Bool))
    (height : lower.length = atgt.length)
    (commutes : composeRows m atgt f = composeRows m lower a)
    (x : List Bool) (cycle : matrixApply a x = List.replicate a.length false) :
    matrixApply atgt (matrixApply f x) = List.replicate atgt.length false := by
  have he := certifiedCompositionAction m atgt f (composeRows m lower a) commutes x
  exact he.trans ((composeRowsAction m lower a x).trans
    ((congrArg (matrixApply lower) cycle).trans ((matrixApplyZero lower a.length).trans
      (congrArg (fun n => List.replicate n false) height))))

theorem chainMapPreservesBoundary (m p : Nat) (d dtgt f upper : List (List Bool))
    (upperHeight : upper.length = p)
    (commutes : composeRows m f d = composeRows m dtgt upper)
    (x : List Bool) (boundary : ∃ v : List Bool, matrixApply d v = x) :
    ∃ v : List Bool, v.length = p ∧ matrixApply dtgt v = matrixApply f x := by
  obtain ⟨v,he⟩ := boundary
  exact ⟨matrixApply upper v,(matrixApplyLength upper v).trans upperHeight,
    (composeRowsAction m dtgt upper v).symm.trans
      ((certifiedCompositionAction m f d (composeRows m dtgt upper) commutes v).symm.trans
        (congrArg (matrixApply f) he))⟩

theorem homologyMapClassInvariant (f d q : List (List Bool))
    (kills : ∀ v, matrixApply q (matrixApply f (matrixApply d v)) =
      List.replicate q.length false)
    (x y : List Bool) (same : ∃ v : List Bool, matrixApply d v = xorVector x y) :
    matrixApply q (matrixApply f x) = matrixApply q (matrixApply f y) := by
  obtain ⟨v,he⟩ := same
  have hz := (congrArg (fun t => matrixApply q (matrixApply f t)) he).symm.trans (kills v)
  change matrixApply q (matrixApply f (xorVector x y)) = List.replicate q.length false at hz
  rw [composeApplyAdd] at hz
  have hx := matrixApplyLength q (matrixApply f x)
  have hy := matrixApplyLength q (matrixApply f y)
  have eqz := xorVectorEqZeroFixed _ _ (hx.trans hy.symm)
  rw [hy] at eqz
  exact eqz.1 hz

theorem homologyMapOnCycle (m h : Nat) (a d j q l g f qtgt : List (List Bool))
    (hd : d.length = m) (hj : j.length = m) (hg : g.length = m)
    (split : matrixXor (matrixXor (composeRows m d l) (composeRows m j q))
      (composeRows m g a) = recursiveIdentity m)
    (kills : ∀ v, matrixApply qtgt (matrixApply f (matrixApply d v)) =
      List.replicate qtgt.length false)
    (x : List Bool) (hx : x.length = m)
    (cycle : matrixApply a x = List.replicate a.length false) :
    matrixApply qtgt (matrixApply f x) =
      matrixApply (composeRows h qtgt (composeRows h f j)) (matrixApply q x) := by
  have dec := certifiedCycleDecomposition m a d j q l g hd hj hg split x hx cycle
  have read := (congrArg (fun t => matrixApply qtgt (matrixApply f t)) dec).symm
  change matrixApply qtgt (matrixApply f x) =
    matrixApply qtgt (matrixApply f (xorVector (matrixApply d (matrixApply l x))
      (matrixApply j (matrixApply q x)))) at read
  rw [composeApplyAdd, kills] at read
  have len := matrixApplyLength qtgt (matrixApply f (matrixApply j (matrixApply q x)))
  have zero := zeroVectorLeft (matrixApply qtgt (matrixApply f (matrixApply j (matrixApply q x))))
  rw [len] at zero
  exact read.trans (zero.trans ((composeRowsAction h qtgt (composeRows h f j) (matrixApply q x)).trans
    (congrArg (matrixApply qtgt) (composeRowsAction h f j (matrixApply q x)))).symm)

-- Composition follows once the second induced action is known on all cycles
-- and the first representative is mapped into that cycle predicate.
theorem inducedMapComposition (X Y Z U V W : Type)
    (cycle : Y → Prop) (j : U → X) (f : X → Y) (g : Y → Z)
    (q : Y → V) (r : Z → W) (first : U → V) (second : V → W)
    (mapsCycle : ∀ u, cycle (f (j u)))
    (firstLaw : ∀ u, first u = q (f (j u)))
    (secondLaw : ∀ y, cycle y → second (q y) = r (g y))
    (u : U) : second (first u) = r (g (f (j u))) :=
  (congrArg second (firstLaw u)).trans (secondLaw (f (j u)) (mapsCycle u))


-- Cumulative rank of a birth/reversed-last multiplicity grid.
-- Prefix counts use exclusive indices; reversed last-stage index is N-1-last.
def intervalRowPrefix (cell : Nat → Nat → Nat) (i : Nat) : Nat → Nat
  | 0 => 0
  | j+1 => intervalRowPrefix cell i j + cell i j

def rectangleRank (cell : Nat → Nat → Nat) : Nat → Nat → Nat
  | 0, _ => 0
  | i+1, j => rectangleRank cell i j + intervalRowPrefix cell i j

theorem rectangleRankZeroLeft (cell : Nat → Nat → Nat) (j : Nat) :
    rectangleRank cell 0 j = 0 := rfl

theorem rectangleRankZeroRight (cell : Nat → Nat → Nat) (i : Nat) :
    rectangleRank cell i 0 = 0 := by
  induction i with
  | zero => rfl
  | succ i ih =>
    change rectangleRank cell i 0 + 0 = 0
    exact ih

-- The cross-sum form of the mixed difference avoids truncated subtraction.
theorem rectangleRankSquare (cell : Nat → Nat → Nat) (i j : Nat) :
    rectangleRank cell (i+1) (j+1) + rectangleRank cell i j =
      rectangleRank cell i (j+1) + rectangleRank cell (i+1) j + cell i j := by
  let a := rectangleRank cell i (j+1)
  let b := intervalRowPrefix cell i j
  let c := cell i j
  let d := rectangleRank cell i j
  change (a+(b+c))+d = (a+(d+b))+c
  calc
    (a+(b+c))+d = a+((b+c)+d) := Nat.add_assoc _ _ _
    _ = a+(d+(b+c)) := congrArg (Nat.add a) (Nat.add_comm _ _)
    _ = a+((d+b)+c) := congrArg (Nat.add a) (Nat.add_assoc _ _ _).symm
    _ = (a+(d+b))+c := (Nat.add_assoc _ _ _).symm

-- The rank invariant determines each multiplicity pointwise.
theorem rectangleRankDeterminesCell (a b : Nat → Nat → Nat)
    (same : ∀ i j, rectangleRank a i j = rectangleRank b i j)
    (i j : Nat) : a i j = b i j := by
  have ha := rectangleRankSquare a i j
  rw [same (i+1) (j+1), same i j, same i (j+1), same (i+1) j] at ha
  exact Nat.add_left_cancel (ha.symm.trans (rectangleRankSquare b i j))

-- Any rank table with zero axes and the given local square equations is
-- equal to the cumulative rank grid; no finite bound is needed for this law.
theorem rectangleRankUnique (cell rank : Nat → Nat → Nat)
    (left : ∀ j, rank 0 j = 0) (right : ∀ i, rank i 0 = 0)
    (square : ∀ i j, rank (i+1) (j+1) + rank i j =
      rank i (j+1) + rank (i+1) j + cell i j)
    (i j : Nat) : rank i j = rectangleRank cell i j := by
  induction i generalizing j with
  | zero => exact left j
  | succ i ih =>
    induction j with
    | zero => exact (right (i+1)).trans (rectangleRankZeroRight cell (i+1)).symm
    | succ j jh =>
      have hs := square i j
      rw [ih j, ih (j+1), jh] at hs
      exact Nat.add_right_cancel (hs.trans (rectangleRankSquare cell i j).symm)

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

#print axioms Palace.GraphContract.incidenceParity
#print axioms Palace.GraphContract.paritySwapHead
#print axioms Palace.GraphContract.parityPromoteAt
#print axioms Palace.GraphContract.cycleFromEndpoints
#print axioms Palace.GraphContract.endpointsFromCycle

#print axioms Palace.GraphContract.edgeLabel
#print axioms Palace.GraphContract.reachPreservesLabel
#print axioms Palace.GraphContract.rootPath
#print axioms Palace.GraphContract.componentPartition

#print axioms Palace.GraphContract.pureLift
#print axioms Palace.GraphContract.reachTransport
#print axioms Palace.GraphContract.wordMapSound
#print axioms Palace.GraphContract.wordToRoots
#print axioms Palace.GraphContract.h0WordIdentification
#print axioms Palace.GraphContract.wordParityInvariant

#print axioms Palace.GraphContract.splitFactorImage
#print axioms Palace.GraphContract.splitFactorCoordinates

#print axioms Palace.GraphContract.dotAdd
#print axioms Palace.GraphContract.matrixApplyAdd
#print axioms Palace.GraphContract.composeApplyAdd
#print axioms Palace.GraphContract.basisAgreementAt
#print axioms Palace.GraphContract.mapsAgreeOnWords
#print axioms Palace.GraphContract.splitKernel
#print axioms Palace.GraphContract.splitDecompose

#print axioms Palace.GraphContract.zeroVectorLeft
#print axioms Palace.GraphContract.shiftWord
#print axioms Palace.GraphContract.wordComplete
#print axioms Palace.GraphContract.mappedMember
#print axioms Palace.GraphContract.mappedInclusion
#print axioms Palace.GraphContract.encodeSupported
#print axioms Palace.GraphContract.mapsAgreeOnVectors

#print axioms Palace.GraphContract.splitPairUnique
#print axioms Palace.GraphContract.splitPairExistsUnique
#print axioms Palace.GraphContract.splitPairKernel

#print axioms Palace.GraphContract.dotComm
#print axioms Palace.GraphContract.dotAddLeft
#print axioms Palace.GraphContract.dotZeroLeft
#print axioms Palace.GraphContract.combineRowsAction
#print axioms Palace.GraphContract.composeRowsAction
#print axioms Palace.GraphContract.paddedRowsAction
#print axioms Palace.GraphContract.recursiveIdentityAction
#print axioms Palace.GraphContract.matrixApplyLength
#print axioms Palace.GraphContract.inverseOnLengthInjective

#print axioms Palace.GraphContract.appendLengthReverse
#print axioms Palace.GraphContract.splitAtLength
#print axioms Palace.GraphContract.appendSplitUnique
#print axioms Palace.GraphContract.dotPaddedBlock
#print axioms Palace.GraphContract.matrixBlockAction

#print axioms Palace.GraphContract.mapPreimage
#print axioms Palace.GraphContract.appendMemberLeft
#print axioms Palace.GraphContract.appendMemberRight
#print axioms Palace.GraphContract.appendMemberCases
#print axioms Palace.GraphContract.mapDistinct
#print axioms Palace.GraphContract.appendDistinct
#print axioms Palace.GraphContract.bitVectorMembership
#print axioms Palace.GraphContract.bitVectorsDistinct
#print axioms Palace.GraphContract.listMapLength
#print axioms Palace.GraphContract.listAppendLength
#print axioms Palace.GraphContract.bitVectorsCount
#print axioms Palace.GraphContract.bitVectorsExact
#print axioms Palace.GraphContract.mapExactListing

#print axioms Palace.GraphContract.gridMember
#print axioms Palace.GraphContract.gridDistinct
#print axioms Palace.GraphContract.gridLength
#print axioms Palace.GraphContract.gridExact
#print axioms Palace.GraphContract.fiberProductExact
#print axioms Palace.GraphContract.fiberProductCount
#print axioms Palace.GraphContract.eulerCountBalance

#print axioms Palace.GraphContract.distinctRemove
#print axioms Palace.GraphContract.distinctSameLength
#print axioms Palace.GraphContract.exactListingCountInvariant
#print axioms Palace.GraphContract.finiteFiberCardinality
#print axioms Palace.GraphContract.coordinateCountInvariant

#print axioms Palace.GraphContract.basisValuesZero
#print axioms Palace.GraphContract.translateRight
#print axioms Palace.GraphContract.translateBoth
#print axioms Palace.GraphContract.basisValuesClosed
#print axioms Palace.GraphContract.basisExtendDistinct
#print axioms Palace.GraphContract.basisValuesCount
#print axioms Palace.GraphContract.basisCoverFinite
#print axioms Palace.GraphContract.finiteBasisExists
#print axioms Palace.GraphContract.doubleSucc
#print axioms Palace.GraphContract.doubleInjective
#print axioms Palace.GraphContract.powTwoSuccForm
#print axioms Palace.GraphContract.powTwoInjective
#print axioms Palace.GraphContract.finiteBasisDimensionUnique

#print axioms Palace.GraphContract.uniqueValuesMember
#print axioms Palace.GraphContract.uniqueValuesDistinct
#print axioms Palace.GraphContract.selectValuesMember
#print axioms Palace.GraphContract.selectValuesDistinct
#print axioms Palace.GraphContract.finiteRepresentativeSpec
#print axioms Palace.GraphContract.generatedImageExact
#print axioms Palace.GraphContract.generatedKernelExact
#print axioms Palace.GraphContract.generatedRepresentative
#print axioms Palace.GraphContract.matrixImageListingExact
#print axioms Palace.GraphContract.matrixKernelListingExact
#print axioms Palace.GraphContract.matrixRepresentativeExact

#print axioms Palace.GraphContract.restrictedFiberProductExact
#print axioms Palace.GraphContract.xorVectorLength
#print axioms Palace.GraphContract.xorVectorCancel
#print axioms Palace.GraphContract.xorVectorSelf
#print axioms Palace.GraphContract.imageOutputLength
#print axioms Palace.GraphContract.matrixFiberListing
#print axioms Palace.GraphContract.matrixCardinalityProduct
#print axioms Palace.GraphContract.matrixPowerCardinality
#print axioms Palace.GraphContract.powerTwoAdd
#print axioms Palace.GraphContract.matrixBasisRankNullity

#print axioms Palace.GraphContract.restrictedTranslate
#print axioms Palace.GraphContract.restrictedTranslateBoth
#print axioms Palace.GraphContract.restrictedBasisStep
#print axioms Palace.GraphContract.restrictedBasisCover
#print axioms Palace.GraphContract.restrictedBasisExists
#print axioms Palace.GraphContract.xorVectorCommFixed
#print axioms Palace.GraphContract.xorVectorAssocFixed
#print axioms Palace.GraphContract.zeroVectorLength
#print axioms Palace.GraphContract.matrixApplyZero
#print axioms Palace.GraphContract.matrixImageBasisLaws
#print axioms Palace.GraphContract.matrixKernelBasisLaws
#print axioms Palace.GraphContract.matrixImageBasisExists
#print axioms Palace.GraphContract.matrixKernelBasisExists
#print axioms Palace.GraphContract.matrixRankNullityExists

#print axioms Palace.GraphContract.certifiedCompositionAction
#print axioms Palace.GraphContract.certifiedInverseAction
#print axioms Palace.GraphContract.certifiedSplitCoordinates
#print axioms Palace.GraphContract.certifiedImageInjective

#print axioms Palace.GraphContract.certifiedRowKernel
#print axioms Palace.GraphContract.matrixXorAction
#print axioms Palace.GraphContract.zeroRowsAction
#print axioms Palace.GraphContract.certifiedZeroComposition
#print axioms Palace.GraphContract.xorVectorZeroRightFixed
#print axioms Palace.GraphContract.xorVectorEqZeroFixed
#print axioms Palace.GraphContract.certifiedCycleDecomposition
#print axioms Palace.GraphContract.certifiedZeroClass
#print axioms Palace.GraphContract.certifiedHomologyClass
#print axioms Palace.GraphContract.certifiedHomologyRepresentative

#print axioms Palace.GraphContract.certifiedCycleListing
#print axioms Palace.GraphContract.certifiedCycleCount
#print axioms Palace.GraphContract.certifiedHomologyDimension
#print axioms Palace.GraphContract.sumSwapMiddle
#print axioms Palace.GraphContract.rankBalancedEuler
#print axioms Palace.GraphContract.finiteEulerPoincare

#print axioms Palace.GraphContract.homologyCoordinateAdd
#print axioms Palace.GraphContract.chainMapPreservesCycle
#print axioms Palace.GraphContract.chainMapPreservesBoundary
#print axioms Palace.GraphContract.homologyMapClassInvariant
#print axioms Palace.GraphContract.homologyMapOnCycle
#print axioms Palace.GraphContract.inducedMapComposition

#print axioms Palace.GraphContract.rectangleRankZeroLeft
#print axioms Palace.GraphContract.rectangleRankZeroRight
#print axioms Palace.GraphContract.rectangleRankSquare
#print axioms Palace.GraphContract.rectangleRankDeterminesCell
#print axioms Palace.GraphContract.rectangleRankUnique
