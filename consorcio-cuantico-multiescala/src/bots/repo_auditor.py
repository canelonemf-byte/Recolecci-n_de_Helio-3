"""Auditor pre-commit para BOT-GITHUB-05 y SUB-ORQ-AUDIT."""
from __future__ import annotations

import csv
import hashlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FORBIDDEN_SUFFIXES = {".tmp", ".temp", ".bak", ".swp", ".swo", ".log", ".orig"}
IGNORED_DIRS = {"__pycache__", ".pytest_cache", ".git"}
REQUIRED_FILES = [
    "README.md",
    ".env.example",
    ".gitignore",
    "CITATION.cff",
    "requirements.txt",
    "pyproject.toml",
    ".github/workflows/ci.yml",
    "docs/arquitectura_agentes.md",
    "data/parametros_simbolicos.csv",
    "src/quantum_core/ansatz_hamiltonian.py",
    "src/chem_bio_meta/coupled_models.py",
    "src/plasma_l1/pic_l1_lens.py",
    "src/algorithms/hybrid_optimizer.py",
    "src/bots/repo_auditor.py",
    "tests/test_dimensional_and_io.py",
    "tests/test_pic_l1_lens.py",
]
ALLOWED_EVIDENCE = {"HECHO", "MODELO", "HIPOTESIS", "NO_CONFIRMADO"}


def audit_repository(root: Path = ROOT) -> list[str]:
    """Ejecuta comprobaciones estructurales, duplicados por hash y etiquetas CSV."""
    errors: list[str] = []

    for rel in REQUIRED_FILES:
        if not (root / rel).is_file():
            errors.append(f"Falta archivo obligatorio: {rel}")

    seen_hashes: dict[str, str] = {}
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in IGNORED_DIRS for part in path.parts):
            continue
        if path.suffix in FORBIDDEN_SUFFIXES:
            errors.append(f"Archivo temporal/prohibido detectado: {path.relative_to(root)}")
        if path.name.endswith("__init__.py") and path.stat().st_size == 0:
            continue
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        rel_str = str(path.relative_to(root))
        if digest in seen_hashes:
            errors.append(f"Contenido duplicado entre {seen_hashes[digest]} y {rel_str}")
        else:
            seen_hashes[digest] = rel_str

    env_path = root / ".env.example"
    if env_path.is_file():
        env_text = env_path.read_text(encoding="utf-8")
        for expected in [
            "QUANTUM_BACKEND_MODE=simulator",
            "QUANTUM_TARGET_BACKEND=NO_CONFIRMADO",
            "AUDIT_STRICT_MODE=true",
        ]:
            if expected not in env_text:
                errors.append(f".env.example no contiene '{expected}'")

    csv_path = root / "data/parametros_simbolicos.csv"
    if csv_path.is_file():
        with csv_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            for idx, row in enumerate(reader, start=2):
                estado = row.get("estado_evidencia", "").strip()
                if estado not in ALLOWED_EVIDENCE:
                    errors.append(f"CSV línea {idx}: estado_evidencia inválido '{estado}'")
                if estado == "NO_CONFIRMADO" and row.get("valor_o_rango_simbolico", "").strip() != "NO_CONFIRMADO":
                    errors.append(f"CSV línea {idx}: variable NO_CONFIRMADO debe tener valor_o_rango_simbolico='NO_CONFIRMADO'")

    return errors


def main() -> int:
    errors = audit_repository()
    if errors:
        print("AUDIT_STATUS: BLOCK")
        for err in errors:
            print(f" - {err}")
        return 1
    print("AUDIT_STATUS: PASS (0 errores, trazabilidad y estructura verificadas)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
