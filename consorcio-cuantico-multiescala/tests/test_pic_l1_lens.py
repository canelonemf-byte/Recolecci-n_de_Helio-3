"""Pruebas unitarias del módulo PIC 2D/3V para la lente magnética L1 y TWDEC."""
from __future__ import annotations

import unittest
from src.plasma_l1.pic_l1_lens import (
    MagneticLensConfig,
    run_pic_l1_simulation,
)


class TestPICL1Lens(unittest.TestCase):
    def test_magnetic_rigidity_separates_species(self) -> None:
        cfg = MagneticLensConfig(lab6_neutralization_fraction=1.0)
        res = run_pic_l1_simulation(cfg, seed=7)
        self.assertLess(res.rigidity_t_m["p+"], res.rigidity_t_m["3He2+"])
        self.assertLess(res.rigidity_t_m["3He2+"], res.rigidity_t_m["4He2+"])
        self.assertGreater(res.separation_3he_vs_proton_m, 0.1)
        self.assertGreater(res.separation_4he_vs_3he_m, 0.05)

    def test_boris_energy_conservation_when_lab6_fully_neutralizes(self) -> None:
        cfg = MagneticLensConfig(lab6_neutralization_fraction=1.0, n_steps=110)
        res = run_pic_l1_simulation(cfg, seed=11)
        self.assertLess(res.max_relative_energy_drift_pure_b, 1e-11)

    def test_space_charge_field_runs_with_partial_lab6_neutralization(self) -> None:
        cfg = MagneticLensConfig(lab6_neutralization_fraction=0.85, n_steps=90)
        res = run_pic_l1_simulation(cfg, seed=19)
        self.assertEqual(res.steps_executed, 90)
        self.assertEqual(res.evidence_level, "MODELO")
        self.assertGreater(res.separation_3he_vs_proton_m, 0.05)


if __name__ == "__main__":
    unittest.main()
