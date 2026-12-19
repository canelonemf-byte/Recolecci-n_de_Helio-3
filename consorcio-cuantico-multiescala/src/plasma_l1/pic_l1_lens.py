"""Simulación Particle-in-Cell (PIC) 2D/3V para lente magnética en el punto L1 y TWDEC.

Clasificación de rigor científico:
- [HECHO]: Masas, cargas, rigidez magnética R = p/q e integrador de Boris.
- [MODELO]: Campo magnético dipolar/cuadrupolar simplificado en zona de deflexión,
  deposición de carga 2D y neutralización de carga espacial por inyector LaB6 en TWDEC.
- [NO_CONFIRMADO]: Eficiencia cinética experimental en vacío del convertidor TWDEC
  (TRL 3-4) y perfil magnético tridimensional de bobinas superconductoras reales (TRL 2-3).
"""
from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from src.chem_bio_meta.coupled_models import (
    M_HE3_KG,
    Q_HE3_2PLUS,
    boris_push_relativistic_nonrel,
    magnetic_rigidity,
)

E_CHARGE_C = 1.602176634e-19  # Carga elemental [C] [HECHO]
EPSILON_0 = 8.8541878128e-12  # Permitividad del vacío [F/m] [HECHO]
M_PROTON_KG = 1.67262192369e-27  # Masa del protón p+ [kg] [HECHO]
M_HE4_KG = 6.646477e-27  # Masa nuclear de 4He [kg] [HECHO]


@dataclass(frozen=True)
class IonSpecies:
    name: str
    mass_kg: float
    charge_c: float


SPECIES_PROTON = IonSpecies(name="p+", mass_kg=M_PROTON_KG, charge_c=E_CHARGE_C)
SPECIES_HE3 = IonSpecies(name="3He2+", mass_kg=M_HE3_KG, charge_c=Q_HE3_2PLUS)
SPECIES_HE4 = IonSpecies(name="4He2+", mass_kg=M_HE4_KG, charge_c=2.0 * E_CHARGE_C)


@dataclass(frozen=True)
class MagneticLensConfig:
    """Configuración geométrica y de campo para la lente magnética L1 [MODELO]."""

    lens_length_m: float = 12.0
    half_width_m: float = 6.0
    b_field_tesla: float = 0.002  # 2 mT: radio de Larmor ~2.3-4.7 m sin sobre-rotación [MODELO]
    solar_wind_speed_m_s: float = 4.5e5  # ~450 km/s [MODELO]
    dt_s: float = 3.0e-8
    n_steps: int = 110
    nx: int = 24
    ny: int = 24
    particles_per_species: int = 40
    lab6_neutralization_fraction: float = 0.95  # Mitigación de carga espacial [MODELO]
    macroparticle_weight: float = 1.0e8  # Factor de escala representativo [MODELO]


@dataclass(frozen=True)
class PICSimulationResult:
    """Resultados agregados de separación isotópica y conservación energética."""

    mean_y_final_m: dict[str, float]
    rigidity_t_m: dict[str, float]
    separation_3he_vs_proton_m: float
    separation_4he_vs_3he_m: float
    max_relative_energy_drift_pure_b: float
    steps_executed: int
    evidence_level: str = "MODELO"


def solve_2d_electrostatic_field(
    positions_xy: np.ndarray,
    charges_c: np.ndarray,
    cfg: MagneticLensConfig,
    poisson_iters: int = 30,
) -> np.ndarray:
    """Deposita carga en malla 2D (NGP) y resuelve -nabla^2 phi = rho/eps0 [MODELO]."""
    residual_factor = max(0.0, 1.0 - cfg.lab6_neutralization_fraction)
    if residual_factor == 0.0:
        return np.zeros((positions_xy.shape[0], 3), dtype=float)

    dx = cfg.lens_length_m / max(1, cfg.nx - 1)
    dy = (2.0 * cfg.half_width_m) / max(1, cfg.ny - 1)

    rho = np.zeros((cfg.nx, cfg.ny), dtype=float)
    ix = np.clip((positions_xy[:, 0] / dx).astype(int), 0, cfg.nx - 1)
    iy = np.clip(((positions_xy[:, 1] + cfg.half_width_m) / dy).astype(int), 0, cfg.ny - 1)
    cell_area = dx * dy * 1.0  # Profundidad unitaria 1 m en 2D/3V

    for p_idx in range(positions_xy.shape[0]):
        rho[ix[p_idx], iy[p_idx]] += (charges_c[p_idx] * cfg.macroparticle_weight * residual_factor) / cell_area

    phi = np.zeros_like(rho)
    denom = 2.0 * (1.0 / (dx * dx) + 1.0 / (dy * dy))
    rhs = rho / EPSILON_0
    inv_dx2 = 1.0 / (dx * dx)
    inv_dy2 = 1.0 / (dy * dy)

    for _ in range(poisson_iters):
        phi[1:-1, 1:-1] = (
            (phi[2:, 1:-1] + phi[:-2, 1:-1]) * inv_dx2
            + (phi[1:-1, 2:] + phi[1:-1, :-2]) * inv_dy2
            + rhs[1:-1, 1:-1]
        ) / denom

    ex_grid, ey_grid = np.gradient(-phi, dx, dy)
    e_particles = np.zeros((positions_xy.shape[0], 3), dtype=float)
    e_particles[:, 0] = ex_grid[ix, iy]
    e_particles[:, 1] = ey_grid[ix, iy]
    return e_particles


def run_pic_l1_simulation(
    cfg: MagneticLensConfig | None = None, seed: int = 42
) -> PICSimulationResult:
    """Ejecuta simulación PIC 2D/3V con integrador de Boris para p+, 3He2+ y 4He2+."""
    if cfg is None:
        cfg = MagneticLensConfig()
    if cfg.b_field_tesla <= 0.0 or cfg.dt_s <= 0.0 or cfg.n_steps <= 0:
        raise ValueError("b_field_tesla, dt_s y n_steps deben ser positivos.")

    rng = np.random.default_rng(seed)
    species_list = [SPECIES_PROTON, SPECIES_HE3, SPECIES_HE4]
    n_per = cfg.particles_per_species
    n_total = len(species_list) * n_per

    pos = np.zeros((n_total, 3), dtype=float)
    vel = np.zeros((n_total, 3), dtype=float)
    q_arr = np.zeros(n_total, dtype=float)
    m_arr = np.zeros(n_total, dtype=float)
    species_idx = np.zeros(n_total, dtype=int)

    for s_i, sp in enumerate(species_list):
        start = s_i * n_per
        end = start + n_per
        pos[start:end, 0] = 0.2
        pos[start:end, 1] = rng.uniform(-0.05, 0.05, size=n_per)
        vel[start:end, 0] = cfg.solar_wind_speed_m_s * (1.0 + rng.normal(0.0, 0.01, size=n_per))
        vel[start:end, 1] = rng.normal(0.0, 1.0e3, size=n_per)
        q_arr[start:end] = sp.charge_c
        m_arr[start:end] = sp.mass_kg
        species_idx[start:end] = s_i

    initial_speeds = np.linalg.norm(vel, axis=1)
    b_vec = np.array([0.0, 0.0, cfg.b_field_tesla], dtype=float)
    max_energy_drift = 0.0

    for _ in range(cfg.n_steps):
        e_particles = solve_2d_electrostatic_field(pos[:, :2], q_arr, cfg)
        for p_i in range(n_total):
            b_local = b_vec if 0.0 <= pos[p_i, 0] <= cfg.lens_length_m else np.zeros(3)
            vel[p_i] = boris_push_relativistic_nonrel(
                vel[p_i], e_particles[p_i], b_local, q_arr[p_i] / m_arr[p_i], cfg.dt_s
            )
        pos += vel * cfg.dt_s

        if cfg.lab6_neutralization_fraction >= 1.0:
            speeds = np.linalg.norm(vel, axis=1)
            drift = float(np.max(np.abs(speeds**2 - initial_speeds**2) / (initial_speeds**2)))
            max_energy_drift = max(max_energy_drift, drift)

    mean_y: dict[str, float] = {}
    rigidity: dict[str, float] = {}
    for s_i, sp in enumerate(species_list):
        mask = species_idx == s_i
        mean_y[sp.name] = float(np.mean(pos[mask, 1]))
        rigidity[sp.name] = magnetic_rigidity(sp.mass_kg * cfg.solar_wind_speed_m_s, sp.charge_c)

    return PICSimulationResult(
        mean_y_final_m=mean_y,
        rigidity_t_m=rigidity,
        separation_3he_vs_proton_m=abs(mean_y["3He2+"] - mean_y["p+"]),
        separation_4he_vs_3he_m=abs(mean_y["4He2+"] - mean_y["3He2+"]),
        max_relative_energy_drift_pure_b=max_energy_drift,
        steps_executed=cfg.n_steps,
    )


if __name__ == "__main__":
    result = run_pic_l1_simulation()
    print(result)
