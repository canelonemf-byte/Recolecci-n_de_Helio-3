"""Prueba unitaria de ahorro energetico: agitacion en frio + calentamiento residual (parametros Mark-III)."""
from __future__ import annotations

import unittest


def calcular_potencia_mark_iii(
    t_objetivo_c: float,
    t_entrada_c: float = 30.0,
    flujo_kg_s: float = 157.0,
    eficiencia_recuperacion: float = 0.85,
) -> tuple[float, float]:
    """Devuelve (potencia_bruta_MW, potencia_neta_MW) usando el cp efectivo implicito del Mark-III."""
    if t_objetivo_c < t_entrada_c:
        raise ValueError("La temperatura objetivo no puede ser inferior a la de entrada.")
    cp_ef = 82.0e6 / (157.0 * (700.0 - 30.0))  # ~779.54 J/(kg*K)
    delta_t = t_objetivo_c - t_entrada_c
    p_bruta_mw = (flujo_kg_s * cp_ef * delta_t) / 1.0e6
    p_neta_mw = p_bruta_mw * (1.0 - eficiencia_recuperacion)
    return p_bruta_mw, p_neta_mw


class TestAhorroMarkIII(unittest.TestCase):
    def test_punto_referencia_mark_iii_700c(self) -> None:
        """Verifica los valores de referencia de diseno: 82.0 MW brutos y 12.3 MW netos a 700 C."""
        p_bruta, p_neta = calcular_potencia_mark_iii(700.0)
        self.assertAlmostEqual(p_bruta, 82.00, places=2)
        self.assertAlmostEqual(p_neta, 12.30, places=2)

    def test_ahorro_calentamiento_residual_tras_agitacion_en_frio(self) -> None:
        """Verifica el ahorro termico al reducir T_objetivo a 400 C y 500 C tras pre-extraccion en frio."""
        _, p_base = calcular_potencia_mark_iii(700.0)

        p_bruta_400, p_neta_400 = calcular_potencia_mark_iii(400.0)
        ahorro_400 = (p_base - p_neta_400) / p_base * 100.0
        self.assertAlmostEqual(p_bruta_400, 45.28, places=2)
        self.assertAlmostEqual(p_neta_400, 6.79, places=2)
        self.assertAlmostEqual(ahorro_400, 44.8, places=1)

        p_bruta_500, p_neta_500 = calcular_potencia_mark_iii(500.0)
        ahorro_500 = (p_base - p_neta_500) / p_base * 100.0
        self.assertAlmostEqual(p_bruta_500, 57.52, places=2)
        self.assertAlmostEqual(p_neta_500, 8.63, places=2)
        self.assertAlmostEqual(ahorro_500, 29.9, places=1)


if __name__ == "__main__":
    unittest.main()
