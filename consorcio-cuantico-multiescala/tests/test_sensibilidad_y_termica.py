"""Pruebas de sensibilidad de regularizacion (lambda_log) y acoplamiento termico Apolo 11 10084."""
from __future__ import annotations

import math
import unittest
import numpy as np

from src.algorithms.hybrid_optimizer import run_hybrid_optimization
from src.chem_bio_meta.coupled_models import (
    apollo_10084_thermal_release_fraction,
    complex_permittivity_debye,
)
from src.quantum_core.ansatz_hamiltonian import (
    build_ising_hamiltonian,
    evaluate_expectation,
)


class TestSensibilidadYTermica(unittest.TestCase):
    def test_exact_formula_matches_matrix_expectation(self) -> None:
        """Verifica <H> = J*cos(theta2) + h*(sin(theta1)*sin(theta2) + sin(theta2))."""
        for t1, t2 in [(0.8, -0.6), (1.4410, -2.3326), (math.pi / 2, -3 * math.pi / 4)]:
            res = evaluate_expectation(np.array([t1, t2]), h_field=0.5, j_coupling=1.0)
            analytic = 1.0 * math.cos(t2) + 0.5 * (
                math.sin(t1) * math.sin(t2) + math.sin(t2)
            )
            self.assertAlmostEqual(res.energy_expectation, analytic, places=12)

    def test_lambda_zero_recovers_exact_ground_state(self) -> None:
        """Con lambda_log = 0, el optimizador converge al minimo exacto -sqrt(2)."""
        h_mat = build_ising_hamiltonian(h_field=0.5, j_coupling=1.0)
        e0_exact = float(np.min(np.linalg.eigvalsh(h_mat)))
        self.assertAlmostEqual(e0_exact, -math.sqrt(2.0), places=12)

        trace = run_hybrid_optimization(lambda_log=0.0, lr=0.25, max_iter=300)
        self.assertTrue(trace.converged)
        self.assertAlmostEqual(trace.cost_opt, e0_exact, places=9)

    def test_lambda_monotonic_gap_increase(self) -> None:
        """A mayor lambda_log, mayor brecha respecto al estado fundamental sin regularizar."""
        e0_exact = -math.sqrt(2.0)
        gaps = []
        for lam in (0.0, 0.01, 0.05, 0.10, 0.25):
            trace = run_hybrid_optimization(lambda_log=lam, lr=0.25, max_iter=300)
            self.assertTrue(trace.converged)
            res = evaluate_expectation(trace.theta_opt, h_field=0.5, j_coupling=1.0)
            gaps.append(res.energy_expectation - e0_exact)

        for i in range(len(gaps) - 1):
            self.assertLessEqual(gaps[i], gaps[i + 1] + 1e-12)

    def test_apollo_10084_thermal_cost_optimum(self) -> None:
        """Para pesos de coste energetico estandar (0.10-0.30), T_opt se estabiliza en 800 C."""
        temps = np.linspace(200.0, 1100.0, 19)
        for alpha in (0.10, 0.20, 0.30):
            best_t = min(
                temps,
                key=lambda t: -apollo_10084_thermal_release_fraction(float(t))
                + alpha * ((float(t) - 30.0) / 770.0),
            )
            self.assertAlmostEqual(float(best_t), 800.0, places=6)

    def test_debye_microwave_losses_positive(self) -> None:
        """A 2.45 GHz, el modelo de Debye produce perdida dielectrica fisica."""
        eps = complex_permittivity_debye(
            omega_rad_s=2.0 * math.pi * 2.45e9,
            eps_static=8.0,
            eps_inf=3.5,
            tau_s=1e-10,
        )
        self.assertGreater(eps.real, 3.5)
        self.assertLess(eps.imag, 0.0)


if __name__ == "__main__":
    unittest.main()
