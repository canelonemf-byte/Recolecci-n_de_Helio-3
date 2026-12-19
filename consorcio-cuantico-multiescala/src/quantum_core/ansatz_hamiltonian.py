"""Núcleo cuántico simbólico/numérico en modo simulador para QMETA-02 (SUB-Q-CIRC).

Etiquetas de evidencia:
- [HECHO]: Álgebra de operadores de Pauli, hermiticidad de H(theta) y norma unitaria de |psi>.
- [MODELO]: Ansatz variacional de 2 cúbits en simulador clásico de vector de estado.
- [NO_CONFIRMADO]: Parámetros de hardware cuántico real (QUANTUM_TARGET_BACKEND, MAX_QUBITS, SHOTS_PER_EVAL).
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

QUANTUM_BACKEND_MODE = "simulator"
QUANTUM_TARGET_BACKEND = "NO_CONFIRMADO"
MAX_QUBITS = "NO_CONFIRMADO"
SHOTS_PER_EVAL = "NO_CONFIRMADO"

I2 = np.eye(2, dtype=np.complex128)
X = np.array([[0.0, 1.0], [1.0, 0.0]], dtype=np.complex128)
Y = np.array([[0.0, -1.0j], [1.0j, 0.0]], dtype=np.complex128)
Z = np.array([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128)


@dataclass(frozen=True)
class HamiltonianResult:
    energy_expectation: float
    state_norm: float
    is_hermitian: bool
    backend_mode: str = QUANTUM_BACKEND_MODE


def ry_gate(theta: float) -> np.ndarray:
    """Puerta unitaria de rotación RY(theta) [HECHO]."""
    c = np.cos(theta / 2.0)
    s = np.sin(theta / 2.0)
    return np.array([[c, -s], [s, c]], dtype=np.complex128)


def build_ising_hamiltonian(h_field: float = 0.5, j_coupling: float = 1.0) -> np.ndarray:
    """Construye H = J (Z⊗Z) + h (X⊗I + I⊗X) para acoplamiento dipolar simple [MODELO]."""
    zz = np.kron(Z, Z)
    xi = np.kron(X, I2)
    ix = np.kron(I2, X)
    return j_coupling * zz + h_field * (xi + ix)


def prepare_ansatz_state(theta: np.ndarray) -> np.ndarray:
    """Prepara estado variacional |psi(theta)> en 2 cúbits con entrelazamiento CNOT [MODELO]."""
    if len(theta) != 2:
        raise ValueError(f"Se esperaban 2 parámetros theta, se recibieron {len(theta)}")
    psi0 = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.complex128)
    u_rot = np.kron(ry_gate(float(theta[0])), ry_gate(float(theta[1])))
    cnot = np.array(
        [
            [1.0, 0.0, 0.0, 0.0],
            [0.0, 1.0, 0.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
            [0.0, 0.0, 1.0, 0.0],
        ],
        dtype=np.complex128,
    )
    return cnot @ (u_rot @ psi0)


def evaluate_expectation(
    theta: np.ndarray, h_field: float = 0.5, j_coupling: float = 1.0
) -> HamiltonianResult:
    """Evalúa <psi(theta)|H|psi(theta)> en simulador exacto sin ruido de hardware [MODELO]."""
    H = build_ising_hamiltonian(h_field=h_field, j_coupling=j_coupling)
    is_hermitian = bool(np.allclose(H, H.conj().T, atol=1e-12))
    psi = prepare_ansatz_state(theta)
    norm = float(np.real(np.vdot(psi, psi)))
    energy = float(np.real(np.vdot(psi, H @ psi)))
    return HamiltonianResult(
        energy_expectation=energy,
        state_norm=norm,
        is_hermitian=is_hermitian,
    )
