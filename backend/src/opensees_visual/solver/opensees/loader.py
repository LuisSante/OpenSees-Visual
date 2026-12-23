"""Carga del módulo `opensees` compilado localmente (o el de pip como alternativa)."""

import importlib
import sys
from functools import cache
from pathlib import Path
from types import ModuleType

from opensees_visual.errors import SolverError


@cache
def load_opensees(module_dir: Path | None) -> ModuleType:
    if module_dir is not None and str(module_dir) not in sys.path:
        sys.path.insert(0, str(module_dir))
    for name in ("opensees", "openseespy.opensees"):
        try:
            return importlib.import_module(name)
        except ImportError:
            continue
    raise SolverError(f"No se pudo importar OpenSees (buscado en {module_dir} y en openseespy)")
