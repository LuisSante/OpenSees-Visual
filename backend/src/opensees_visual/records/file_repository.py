"""Repositorio de registros en archivos de texto (una aceleración en g por valor)."""

from functools import cache
from pathlib import Path

from opensees_visual.errors import NotFoundError

from .base import GroundMotion, GroundMotionRepository

# metadatos de los archivos disponibles: clave → (archivo, nombre, dt)
CATALOG: dict[str, tuple[str, str, float]] = {
    "tabas_fn": ("tabas_fn.txt", "Tabas, Irán 1978 (componente FN)", 0.02),
}


class FileGroundMotionRepository(GroundMotionRepository):
    def __init__(self, directory: Path) -> None:
        self.directory = directory

    def list(self) -> list[GroundMotion]:
        return [self.get(k) for k in CATALOG if (self.directory / CATALOG[k][0]).exists()]

    def get(self, key: str) -> GroundMotion:
        if key not in CATALOG:
            raise NotFoundError(f"Registro sísmico desconocido: {key}")
        return _load(self.directory / CATALOG[key][0], key, *CATALOG[key][1:])


@cache
def _load(path: Path, key: str, name: str, dt: float) -> GroundMotion:
    if not path.exists():
        raise NotFoundError(f"No se encontró el archivo del registro: {path}")
    values = tuple(float(v) for v in path.read_text().split())
    return GroundMotion(key=key, name=name, dt=dt, accelerations=values)
