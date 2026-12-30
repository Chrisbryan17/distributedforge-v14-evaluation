import Reachability
open DistributedForge TraceSafety
namespace CongestionSafety
inductive Allocation where
  | left | balanced | right
def capacity : Allocation → Nat × Nat
  | .left => (3,1)
  | .balanced => (2,2)
  | .right => (1,3)
theorem exactCapacity (a : Allocation) :
    (capacity a).1 + (capacity a).2 = 4 := by cases a <;> decide
theorem boundedCapacity (a : Allocation) (u v : Nat)
    (hu : u ≤ (capacity a).1) (hv : v ≤ (capacity a).2) : u+v ≤ 4 := by
  have h := exactCapacity a
  omega
/-- A current connected quorum intersects the prior durable quorum. This
    gives a complete repair source under durable crash-only prefix semantics. -/
theorem recoverySource (previous current : Quorum) (ledger : List Nat)
    (replicas : Replica → List Nat) (h : Certified previous ledger replicas) :
    ∃ r, InQ r current ∧ replicas r = ledger := by
  obtain ⟨r,hp,hc⟩ := intersection previous current
  exact ⟨r,hc,h r hp⟩
structure Gateway where
  left : TraceSafety.State
  right : TraceSafety.State
  committed : Allocation
def SafeGateway (s : Gateway) :=
  Safe s.left.ledger s.left.replicas ∧ Safe s.right.ledger s.right.replicas
structure Tick (s t : Gateway) where
  chosenNext : Allocation
  nextContract : t.committed = chosenNext
  usedLeft : Nat
  usedRight : Nat
  leftBound : usedLeft ≤ (capacity s.committed).1
  rightBound : usedRight ≤ (capacity s.committed).2
  leftStep : Reach s.left t.left
  rightStep : Reach s.right t.right
theorem boundedTick {s t : Gateway} (r : Tick s t) :
    r.usedLeft+r.usedRight ≤ 4 :=
  boundedCapacity s.committed r.usedLeft r.usedRight r.leftBound r.rightBound
theorem safeTick {s t : Gateway} (r : Tick s t) (h : SafeGateway s) :
    SafeGateway t := ⟨reachableSafe r.leftStep h.1, reachableSafe r.rightStep h.2⟩
inductive History : Gateway → Gateway → Prop where
  | refl (s : Gateway) : History s s
  | next {s t u : Gateway} : History s t → Tick t u → History s u
theorem safeHistory {s t : Gateway} (h : History s t) (hs : SafeGateway s) :
    SafeGateway t := by
  induction h with
  | refl => exact hs
  | next _ tick ih => exact safeTick tick ih
#print axioms exactCapacity
#print axioms boundedCapacity
#print axioms recoverySource
#print axioms boundedTick
#print axioms safeTick
#print axioms safeHistory
end CongestionSafety
