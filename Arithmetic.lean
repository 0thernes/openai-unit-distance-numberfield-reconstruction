import Std
namespace UnitDistanceMay20

theorem positive_norm_excludes_modular_defect {m b n : Nat}
    (hpos : 0 < n) (hn : n ≤ b) (hb : b < m) (hdvd : m ∣ n) : False :=
  (Nat.not_le_of_gt hb) (Nat.le_trans (Nat.le_of_dvd hpos hdvd) hn)

theorem modular_defect_zero {m b n : Nat}
    (hn : n ≤ b) (hb : b < m) (hdvd : m ∣ n) : n = 0 := by
  cases n with
  | zero => rfl
  | succ n => exact False.elim (positive_norm_excludes_modular_defect (Nat.zero_lt_succ n) hn hb hdvd)

theorem sawin_baseline_budget : 4 * (13+22+0+1 : Nat) = (13-1)^2 := by decide

theorem alternate_budget : 4 * (81+1264+254+1 : Nat) = (81-1)^2 := by decide

theorem alternate_partition : (82+254+928 : Nat) = 1264 := by decide

theorem gaussian_cutoff_example : (4*5 : Nat)^2 < 5^4 ∧ 5^3 ≤ (4*5 : Nat)^2 := by decide

#print axioms positive_norm_excludes_modular_defect
#print axioms modular_defect_zero
#print axioms sawin_baseline_budget
#print axioms alternate_budget
#print axioms alternate_partition
#print axioms gaussian_cutoff_example
end UnitDistanceMay20
