# Arquitectura de Agentes, Sub-Agentes y Bots Especializados

Este documento define el protocolo operativo del enjambre multi-agente (`ORQ-01` a `BOT-GITHUB-05`) y su correspondencia exacta con los sistemas físicos y robóticos del proyecto **Recolección de Helio-3 ($^3\text{He}$)**.

## 1. Matriz de Agentes Software vs. Sistemas Físicos del Proyecto

| Agente Principal | Sub-Agentes | Rol Computacional en el Repositorio | Correspondencia en Fuentes de Helio-3 | Estado de Evidencia |
| :--- | :--- | :--- | :--- | :--- |
| **`ORQ-01`** | `SUB-ORQ-PLAN`, `SUB-ORQ-AUDIT` | Planificación por fases (2026–2040), control estricto de unidades SI y trazabilidad `[HECHO]` / `[MODELO]` / `[HIPÓTESIS]` / `[NO_CONFIRMADO]`. | Protocolo de transición dual (Polo Sur Lunar -> L1) y auditoría de erratas (10^8 kg = 100.000 t vs. 1,5e8 t). | `[HECHO]` / `[MODELO]` |
| **`QMETA-02`** | `SUB-Q-CIRC`, `SUB-META-WAVE` | Evaluación de Hamiltonianos parametrizados $\hat{H}(\boldsymbol{\theta})$ en modo simulador y permitividad compleja $\varepsilon(\omega) = \varepsilon' - i\varepsilon''$. | Demanda cuántica de $^3\text{He}$ ($<50\text{ mK}$, TRL 7–8, contrato Bluefors) y hornos microondas resonantes ($700\text{--}800\ ^\circ\text{C}$). | `[HECHO]` (criogenia) / `[MODELO]` (hornos) / `[NO_CONFIRMADO]` (QPU) |
| **`CHEMBIO-03`** | `SUB-CHEM-KIN`, `SUB-BIO-SENS` | Cinética de desorción térmica (Arrhenius), destilación criogénica $<2{,}17\text{ K}$ y aislamiento de variables biológicas sin datos. | Extracción térmica de regolito ($1\text{--}15\text{ ppb}$) y separación isotópica; ausencia de biología sintética en operaciones *lights-out*. | `[HECHO]` (destilación) / `[NO_CONFIRMADO]` (bio) |
| **`ALGMATH-04`** | `SUB-ALG-OPT`, `SUB-MATH-ANAL` | Optimización híbrida cuántico-clásica con regularización logarítmica, integrador de Boris PIC 2D/3V y estabilidad en plano complejo. | Enjambres de robots reparadores con IA predictiva (*lights-out*), TWDEC con inyectores $\text{LaB}_6$ y lentes magnéticas L1. | `[HECHO]` (Boris) / `[MODELO]` (PIC/IA) / `[HIPÓTESIS]` (L1) |
| **`BOT-GITHUB-05`** | `SUB-BOT-REPO`, `SUB-BOT-DOC` | Higiene de repositorio, detección de duplicados por hash SHA-256, validación de `.env.example` y ejecución de `pytest`. | Sensores IoT redundantes para vigilancia criogénica; **nota operativa:** la programación automática diaria en plataforma externa está limitada por cuota (`User Prompt Limit exceeded`). | `[HECHO]` (auditoría local) |

## 2. Reglas de Protocolo Pre-Commit

1. Ningún módulo puede promover un parámetro `[NO_CONFIRMADO]` a constante fija sin referencia experimental.
2. El backend cuántico opera exclusivamente en `QUANTUM_BACKEND_MODE=simulator` mientras `QUANTUM_TARGET_BACKEND`, `MAX_QUBITS` y `SHOTS_PER_EVAL` permanezcan en `NO_CONFIRMADO`.
3. Todo commit debe superar `python3 src/bots/repo_auditor.py` y `pytest -q` con código de salida `0`.
