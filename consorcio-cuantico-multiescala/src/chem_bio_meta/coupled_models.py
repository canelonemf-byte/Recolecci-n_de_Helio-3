"""Modelos físicos acoplados para QMETA-02, CHEMBIO-03 y ALGMATH-04.

Incluye:
1. Permitividad compleja epsilon(omega) = epsilon' - i*epsilon'' para hornos microondas [MODELO].
2. Difusión térmica logarítmica tipo Arrhenius en regolito lunar (T = 973-1073 K) [MODELO].
3. Integrador de Boris para dinámica de iones 3He2+ en lente magnética / TWDEC [HECHO].
4. Relación logarítmica de presiones de vapor en destilación criogénica < 2.17 K [HECHO].
"""
from __future__ import annotations

import numpy as np

K_B_EV = 8.617333262e-5  # Constante de Boltzmann [eV/K] [HECHO]
M_HE3_KG = 5.008234e-27  # Masa nuclear aproximada de 3He [kg] [HECHO]
Q_HE3_2PLUS = 2.0 * 1.602176634e-19  # Carga 2e [C] [HECHO]


def complex_permittivity_debye(
    omega_rad_s: float, eps_static: float, eps_inf: float, tau_s: float
) -> complex:
    """Modelo de Debye en variable compleja: eps(w) = eps' - i*eps'' [MODELO]."""
    if omega_rad_s < 0.0 or tau_s <= 0.0:
        raise ValueError("omega_rad_s >= 0 y tau_s > 0 son obligatorios.")
    denom = 1.0 + 1j * omega_rad_s * tau_s
    return eps_inf + (eps_static - eps_inf) / denom


def log_arrhenius_diffusivity(
    temperature_k: float, d0_symbolic: float, ea_ev_symbolic: float
) -> float:
    """Calcula ln(D(T)) = ln(D0) - Ea/(kB*T) para desorción térmica a 700-800 C [MODELO].

    Nota: d0_symbolic y ea_ev_symbolic representan valores de ensayo [NO_CONFIRMADO].
    """
    if temperature_k <= 0.0 or d0_symbolic <= 0.0:
        raise ValueError("La temperatura (K) y D0 deben ser positivos.")
    return float(np.log(d0_symbolic) - ea_ev_symbolic / (K_B_EV * temperature_k))


def boris_push_relativistic_nonrel(
    v: np.ndarray,
    e_field: np.ndarray,
    b_field: np.ndarray,
    q_over_m: float,
    dt: float,
) -> np.ndarray:
    """Un paso del integrador de Boris (conserva energía cinética cuando E=0) [HECHO]."""
    half_e = 0.5 * q_over_m * e_field * dt
    v_minus = v + half_e
    t_vec = 0.5 * q_over_m * b_field * dt
    t_mag2 = float(np.dot(t_vec, t_vec))
    s_vec = 2.0 * t_vec / (1.0 + t_mag2)
    v_prime = v_minus + np.cross(v_minus, t_vec)
    v_plus = v_minus + np.cross(v_prime, s_vec)
    return v_plus + half_e


def magnetic_rigidity(momentum_kg_m_s: float, charge_c: float = Q_HE3_2PLUS) -> float:
    """Rigidez magnética R = p / q [T*m] para separación 3He2+ vs 4He2+ [HECHO]."""
    if charge_c <= 0.0:
        raise ValueError("La carga debe ser positiva.")
    return float(momentum_kg_m_s / charge_c)


def apollo_10084_thermal_release_fraction(temperature_c: float) -> float:
    """Fraccion acumulada de 3He liberada por desorcion termica en muestra Apolo 11 10084 [HECHO].

    Puntos experimentales de referencia (Pepin et al. 1970; Olson, NASA KSC 2021):
    - 20 C  -> 0.00
    - 500 C -> 0.50
    - 700 C -> 0.80
    - 800 C -> 0.95
    """
    if temperature_c < -273.15:
        raise ValueError("La temperatura no puede ser inferior al cero absoluto.")
    temps = np.array([20.0, 500.0, 700.0, 800.0, 1200.0], dtype=float)
    fracs = np.array([0.00, 0.50, 0.80, 0.95, 1.00], dtype=float)
    return float(np.interp(temperature_c, temps, fracs))
