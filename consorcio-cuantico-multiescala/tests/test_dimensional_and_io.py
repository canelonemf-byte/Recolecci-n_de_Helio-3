"""Pruebas unitarias de coherencia física, cuántica, dimensional y de auditoría I/O.

Compatible tanto con `pytest` como con `python3 -m unittest discover -s tests -v`.
"""
from __future__ import annotations

import unittest
import numpy as np

from src.algorithms.hybrid_optimizer import run_hybrid_optimization
from src.bots.repo_auditor import audit_repository
from src.chem_bio_meta.coupled_models import (
    M_HE3_KG,
    Q_HE3_2PLUS,
    boris_push_relativistic_nonrel,
    complex_permittivity_debye,
    log_arrhenius_diffusivity,
    magnetic_rigidity,
)
from src.quantum_core.ansatz_hamiltonian import (
    QUANTUM_BACKEND_MODE,
    QUANTUM_TARGET_BACKEND,
    evaluate_expectation,
)


class TestQuantumMultiscaleSuite(unittest.TestCase):
    def test_quantum_simulator_hermiticity_and_norm(self) -> None:
        self.assertEqual(QUANTUM_BACKEND_MODE, "simulator")
        self.assertEqual(QUANTUM_TARGET_BACKEND, "NO_CONFIRMADO")
        res = evaluate_expectation(np.array([0.4, -0.7]))
        self.assertTrue(res.is_hermitian)
        self.assertTrue(np.isclose(res.state_norm, 1.0, atol=1e-12))

    def test_hybrid_optimizer_converges(self) -> None:
        trace = run_hybrid_optimization()
        self.assertTrue(trace.converged)
        self.assertLessEqual(trace.iterations, 300)
        self.assertLess(trace.cost_opt, 0.0)

    def test_boris_conserves_kinetic_energy_in_pure_b_field(self) -> None:
        v0 = np.array([4.0e5, 1.5e5, 0.0])  # ~400 km/s viento solar
        e_zero = np.zeros(3)
        b_field = np.array([0.0, 0.0, 5.0])  # 5 Tesla
        q_over_m = Q_HE3_2PLUS / M_HE3_KG
        v = v0.copy()
        for _ in range(200):
            v = boris_push_relativistic_nonrel(v, e_zero, b_field, q_over_m, dt=1e-10)
        self.assertTrue(np.isclose(np.linalg.norm(v), np.linalg.norm(v0), rtol=1e-12))

    def test_debye_arrhenius_and_rigidity(self) -> None:
        eps = complex_permittivity_debye(
            omega_rad_s=2.45e9 * 2 * np.pi, eps_static=6.5, eps_inf=3.2, tau_s=1e-10
        )
        self.assertGreater(eps.real, 0.0)
        self.assertLess(eps.imag, 0.0)
        ln_d_973 = log_arrhenius_diffusivity(973.15, d0_symbolic=1e-6, ea_ev_symbolic=1.2)
        ln_d_1073 = log_arrhenius_diffusivity(1073.15, d0_symbolic=1e-6, ea_ev_symbolic=1.2)
        self.assertGreater(ln_d_1073, ln_d_973)
        r = magnetic_rigidity(M_HE3_KG * 4.5e5)
        self.assertGreater(r, 0.0)

    def test_repo_auditor_passes_cleanly(self) -> None:
        errors = audit_repository()
        self.assertEqual(errors, [], f"Errores de auditoría: {errors}")


if __name__ == "__main__":
    unittest.main()
