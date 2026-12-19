# Proyecto Cuántico-Multiescala: Recolección y Valorización de Helio-3 ($^3\text{He}$)

Marco científico, computacional y de auditoría multi-agente que acopla **criogenia cuántica ($<50\text{ mK}$)**, **física de plasmas y simulación PIC 2D/3V en L1**, **calentamiento dieléctrico complejo en regolito lunar**, **optimización híbrida cuántico-clásica** y **enjambres robóticos autónomos** sobre escalas logarítmicas y variable compleja.

## Criterio de Evidencia y Rigor Científico

Todo el contenido técnico, ecuaciones y parámetros de este repositorio se clasifica estrictamente en cuatro niveles:

* **`[HECHO]`**: principios físicos, matemáticos o resultados teóricos establecidos (p. ej., refrigeración por dilución $<50\text{ mK}$ en TRL 7–8, separación isotópica por superfluidez $<2{,}17\text{ K}$, integrador de Boris y rigidez magnética $R = p/q$).
* **`[MODELO]`**: formulación matemática, simulación o arquitectura propuesta pendiente de validación experimental integrada (p. ej., calentamiento por microondas $\varepsilon^*(\omega)$ a $700\text{--}800\ ^\circ\text{C}$, simulación PIC 2D/3V de la lente magnética L1 y neutralización por $\text{LaB}_6$ en TWDEC, optimización híbrida en simulador).
* **`[HIPÓTESIS]`**: acoplamiento o desempeño esperado sujeto a verificación empírica (p. ej., lentes magnéticas superconductoras en L1 en TRL 2–3, fusión comercial $\text{D}\text{-}^3\text{He}$, biosensado/biología sintética no presente en las fuentes de $^3\text{He}$).
* **`[NO_CONFIRMADO: <variable>]`**: parámetro físico, biológico o de hardware cuántico sin medición verificada asignada todavía.

## Arquitectura de Agentes, Sub-Agentes y Bots

* **`ORQ-01`** (`SUB-ORQ-PLAN`, `SUB-ORQ-AUDIT`): coordinación, control de unidades SI y trazabilidad de evidencias.
* **`QMETA-02`** (`SUB-Q-CIRC`, `SUB-META-WAVE`): Hamiltonianos parametrizados $\hat{H}(\boldsymbol{\theta})$ en modo simulador y respuesta electromagnética compleja $\varepsilon(\omega), \mu(\omega)$.
* **`CHEMBIO-03`** (`SUB-CHEM-KIN`, `SUB-BIO-SENS`): desorción térmica tipo Arrhenius, destilación criogénica y registro de parámetros biológicos `[NO_CONFIRMADO]`.
* **`ALGMATH-04`** (`SUB-ALG-OPT`, `SUB-MATH-ANAL`): optimización híbrida cuántico-clásica, regularización logarítmica, simulación PIC 2D/3V e integrador de Boris.
* **`BOT-GITHUB-05`** (`SUB-BOT-REPO`, `SUB-BOT-DOC`): higiene de archivos, ausencia de duplicados, flujo CI/CD de GitHub Actions y validación pre-commit.

## Estructura del Repositorio

* `.github/workflows/ci.yml`: integración continua automática en GitHub Actions (Python 3.11 y 3.12).
* `docs/`: arquitectura del enjambre de agentes, sub-agentes y bots.
* `src/`: núcleo cuántico (`quantum_core`), modelos físicos acoplados (`chem_bio_meta`), simulación PIC 2D/3V en L1 (`plasma_l1`), optimizador híbrido (`algorithms`) y auditor pre-commit (`bots`).
* `data/`: tabla canónica de variables simbólicas, unidades SI y estado de confirmación (`parametros_simbolicos.csv`).
* `tests/`: verificación automatizada con `unittest` y `pytest` de coherencia dimensional, conservación física, separación isotópica L1, etiquetas e I/O.

## Validación Local y Simulación

```bash
pip install -r requirements.txt
python3 src/bots/repo_auditor.py
python3 -m unittest discover -s tests -v
python3 -m src.plasma_l1.pic_l1_lens
```

## Subida a GitHub

Tras descomprimir este archivo y crear un repositorio vacío en GitHub:

```bash
cd proyecto-cuantico-multiescala
git init -b main
git add .
git commit -m "feat: arquitectura multiescala, PIC 2D/3V L1, auditoria multi-agente y CI GitHub Actions"
git remote add origin https://github.com/<tu-usuario>/proyecto-helio3-cuantico-multiescala.git
git push -u origin main
```
