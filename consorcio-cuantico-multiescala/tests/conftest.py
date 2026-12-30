# Autoría: Lázaro López Paz, El Prat de Llobregat, Barcelona, España, con asistencia de IA. ORCID 0000-0001-8601-1963. Licencia: MIT (ver LICENSE).
"""Añade consorcio-cuantico-multiescala/ a sys.path para que `src.*` se resuelva
también cuando pytest se lanza desde la raíz del repositorio."""
import sys
from pathlib import Path

_BASE = str(Path(__file__).resolve().parents[1])
if _BASE not in sys.path:
    sys.path.insert(0, _BASE)
