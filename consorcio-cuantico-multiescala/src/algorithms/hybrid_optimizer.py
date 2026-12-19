"""Optimizador híbrido cuántico-clásico con regularización logarítmica para ALGMATH-04.

Implementa el bucle de diseño inverso descrito en la especificación del consorcio:
- Minimiza J(theta) = <psi(theta)|H|psi(theta)> + lambda_log * sum(log(1 + theta^2))
- Criterio de parada: ||theta_k - theta_{k-1}|| < tol_x y |J_k - J_{k-1}| < tol_J.
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from src.quantum_core.ansatz_hamiltonian import evaluate_expectation


@dataclass(frozen=True)
class OptimizationTrace:
    theta_opt: np.ndarray
    cost_opt: float
    iterations: int
    converged: bool
    delta_x: float
    delta_j: float


def objective_j(
    theta: np.ndarray, lambda_log: float = 0.05, h_field: float = 0.5, j_coupling: float = 1.0
) -> float:
    """Funcional objetivo J(theta) con regularización logarítmica [MODELO]."""
    res = evaluate_expectation(theta, h_field=h_field, j_coupling=j_coupling)
    reg = lambda_log * float(np.sum(np.log1p(theta**2)))
    return res.energy_expectation + reg


def finite_diff_grad(
    theta: np.ndarray, lambda_log: float = 0.05, eps: float = 1e-5
) -> np.ndarray:
    """Gradiente por diferencias finitas centradas O(d) [MODELO]."""
    grad = np.zeros_like(theta, dtype=np.float64)
    for idx in range(len(theta)):
        step = np.zeros_like(theta, dtype=np.float64)
        step[idx] = eps
        j_plus = objective_j(theta + step, lambda_log=lambda_log)
        j_minus = objective_j(theta - step, lambda_log=lambda_log)
        grad[idx] = (j_plus - j_minus) / (2.0 * eps)
    return grad


def run_hybrid_optimization(
    theta_init: np.ndarray | None = None,
    lambda_log: float = 0.05,
    lr: float = 0.25,
    max_iter: int = 300,
    tol_x: float = 1e-6,
    tol_j: float = 1e-7,
) -> OptimizationTrace:
    """Ejecuta descenso de gradiente híbrido hasta convergencia [MODELO]."""
    theta = np.array([0.8, -0.6], dtype=np.float64) if theta_init is None else theta_init.astype(float)
    j_prev = objective_j(theta, lambda_log=lambda_log)
    dx = np.inf
    dj = np.inf
    converged = False
    iters = 0

    for k in range(1, max_iter + 1):
        iters = k
        grad = finite_diff_grad(theta, lambda_log=lambda_log)
        theta_next = theta - lr * grad
        j_next = objective_j(theta_next, lambda_log=lambda_log)
        dx = float(np.linalg.norm(theta_next - theta))
        dj = abs(j_next - j_prev)
        theta = theta_next
        j_prev = j_next
        if dx < tol_x and dj < tol_j:
            converged = True
            break

    return OptimizationTrace(
        theta_opt=theta,
        cost_opt=float(j_prev),
        iterations=iters,
        converged=converged,
        delta_x=dx,
        delta_j=dj,
    )
