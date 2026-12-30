import Safety
open DistributedForge
namespace TraceSafety

structure State where
  ledger : List Nat
  replicas : Replica → List Nat

/-- Abstract trusted transition layer. A repair's source must already be complete;
    a commit requires two distinct complete voters. Crash/partition is a no-op
    on the durable histories, not on the availability of voters. -/
inductive Step : State → State → Prop where
  | idle (s : State) : Step s s
  | fix (s : State) (source target : Replica)
      (h : s.replicas source = s.ledger) :
      Step s ⟨s.ledger, repair s.ledger target s.replicas⟩
  | append (s : State) (q : Quorum) (suffix : List Nat)
      (h : Certified q s.ledger s.replicas) :
      Step s ⟨s.ledger ++ suffix, commit q s.ledger suffix s.replicas⟩

theorem stepSafe {s t : State} (h : Step s t)
    (hs : Safe s.ledger s.replicas) : Safe t.ledger t.replicas := by
  cases h with
  | idle => exact hs
  | fix source target h => exact repairPreserves _ _ _ hs
  | append q suffix h => exact appendPreserves _ _ _ _ hs

theorem stepMonotone {s t : State} (h : Step s t) :
    Prefix s.ledger t.ledger := by
  cases h with
  | idle => exact ⟨[], by simp⟩
  | fix => exact ⟨[], by simp⟩
  | append q suffix h => exact ⟨suffix, rfl⟩

inductive Reach : State → State → Prop where
  | refl (s : State) : Reach s s
  | next {s t u : State} : Reach s t → Step t u → Reach s u

theorem reachableSafe {s t : State} (h : Reach s t)
    (hs : Safe s.ledger s.replicas) : Safe t.ledger t.replicas := by
  induction h with
  | refl => exact hs
  | next _ step ih => exact stepSafe step ih

theorem reachableMonotone {s t : State} (h : Reach s t) :
    Prefix s.ledger t.ledger := by
  induction h with
  | refl => exact ⟨[], by simp⟩
  | next _ step ih =>
    obtain ⟨a,ha⟩ := ih
    obtain ⟨b,hb⟩ := stepMonotone step
    exact ⟨a++b, by rw [hb,ha,List.append_assoc]⟩

#print axioms stepSafe
#print axioms stepMonotone
#print axioms reachableSafe
#print axioms reachableMonotone

end TraceSafety
