import Std

namespace DistributedForge
/-- Three voting replicas. Bounded quorum represented by any distinct pair. -/
abbrev Replica := Fin 3
structure Quorum where
  a : Replica
  b : Replica
  distinct : a ≠ b

def InQ (r : Replica) (q : Quorum) : Prop := r = q.a ∨ r = q.b

/-- Any two 2-of-3 quorums share a replica. -/
theorem intersection (p q : Quorum) : ∃ r, InQ r p ∧ InQ r q := by
  by_cases h1 : p.a = q.a
  · exact ⟨p.a, Or.inl rfl, Or.inl h1⟩
  by_cases h2 : p.a = q.b
  · exact ⟨p.a, Or.inl rfl, Or.inr h2⟩
  by_cases h3 : p.b = q.a
  · exact ⟨p.b, Or.inr rfl, Or.inl h3⟩
  by_cases h4 : p.b = q.b
  · exact ⟨p.b, Or.inr rfl, Or.inr h4⟩
  have n1 : p.a.val ≠ q.a.val := fun h => h1 (Fin.ext h)
  have n2 : p.a.val ≠ q.b.val := fun h => h2 (Fin.ext h)
  have n3 : p.b.val ≠ q.a.val := fun h => h3 (Fin.ext h)
  have n4 : p.b.val ≠ q.b.val := fun h => h4 (Fin.ext h)
  have n5 : p.a.val ≠ p.b.val := fun h => p.distinct (Fin.ext h)
  have n6 : q.a.val ≠ q.b.val := fun h => q.distinct (Fin.ext h)
  have l1 := p.a.isLt
  have l2 := p.b.isLt
  have l3 := q.a.isLt
  have l4 := q.b.isLt
  omega

/-- A committed ledger never rewrites an existing position. -/
def Prefix (x y : List Nat) : Prop := ∃ z, y = x ++ z

def Safe (ledger : List Nat) (replicas : Replica → List Nat) : Prop :=
  ∀ r, Prefix (replicas r) ledger

def repair (ledger : List Nat) (r : Replica) (logs : Replica → List Nat) :
    Replica → List Nat := fun i => if i = r then ledger else logs i

theorem repairPreserves (ledger : List Nat) (r : Replica) (logs : Replica → List Nat)
    (h : Safe ledger logs) : Safe ledger (repair ledger r logs) := by
  intro i
  by_cases hi : i = r
  · simp [repair, hi, Prefix]
  · simpa [repair, hi] using h i

def commit (q : Quorum) (ledger suffix : List Nat) (logs : Replica → List Nat) :
    Replica → List Nat := fun i => if i = q.a ∨ i = q.b then ledger ++ suffix else logs i

theorem appendPreserves (q : Quorum) (ledger suffix : List Nat) (logs : Replica → List Nat)
    (h : Safe ledger logs) : Safe (ledger ++ suffix) (commit q ledger suffix logs) := by
  intro i
  by_cases hi : i = q.a ∨ i = q.b
  · simp [commit, hi, Prefix]
  · obtain ⟨z,hz⟩ := h i
    refine ⟨z ++ suffix, ?_⟩
    simp [commit, hi, hz, List.append_assoc]

/-- A certified commit agrees with every complete voter log before appending. -/
def Certified (q : Quorum) (ledger : List Nat) (logs : Replica → List Nat) : Prop :=
  ∀ i, InQ i q → logs i = ledger

theorem certifiedAgreement (p q : Quorum) (x y : List Nat) (logs : Replica → List Nat)
    (hp : Certified p x logs) (hq : Certified q y logs) : x = y := by
  obtain ⟨r,hr,hs⟩ := intersection p q
  exact (hp r hr).symm.trans (hq r hs)

/-- Transfer conserves the balance of the two touched accounts when permitted. -/
theorem conservation (a b n : Nat) (h : n ≤ a) : (a-n)+(b+n)=a+b := by omega

#print axioms intersection
#print axioms repairPreserves
#print axioms appendPreserves
#print axioms certifiedAgreement
#print axioms conservation
end DistributedForge
