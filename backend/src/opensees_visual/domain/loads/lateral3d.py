"""Fuerzas laterales por piso para el pórtico espacial, en una dirección de planta."""

from dataclasses import dataclass
from typing import Literal

from opensees_visual.domain.model import Frame3D

from .base import StoryForce
from .wind import WindLoadProvider

Direction = Literal["x", "y"]

WIND_DRIFT_LIMIT = 1 / 400
SEISMIC_DRIFT_LIMIT = 0.007


@dataclass(frozen=True, slots=True)
class LateralCase3D:
    """Fuerzas por piso y punto de aplicación en planta (centro geométrico o centro de masa)."""

    kind: Literal["wind", "seismic", "none"]
    label: str
    direction: Direction
    forces: list[StoryForce]
    at_mass_center: bool
    drift_limit: float | None


def wind_case(frame: Frame3D, direction: Direction, speed: float, exposure: str) -> LateralCase3D:
    """Viento sobre la fachada perpendicular a la dirección: la resultante pasa por el centro geométrico."""
    facade = frame.length_y if direction == "x" else frame.length_x
    forces = WindLoadProvider(speed, exposure, facade).compute(frame)  # solo usa elevations y stories
    return LateralCase3D("wind", "Viento", direction, forces, False, WIND_DRIFT_LIMIT)


def seismic_case(frame: Frame3D, direction: Direction, cs: float) -> LateralCase3D:
    """Estático equivalente: V = Cs·W repartido ∝ W·h, aplicado en el centro de masa de cada piso."""
    floor_weight = frame.floor_load * frame.length_x * frame.length_y
    z, levels = frame.elevations, range(1, frame.stories + 1)
    base_shear = cs * floor_weight * frame.stories
    total = sum(floor_weight * z[j] for j in levels)
    forces = [StoryForce(j, z[j], base_shear * floor_weight * z[j] / total if total else 0.0) for j in levels]
    return LateralCase3D("seismic", "Sismo estático", direction, forces, True, SEISMIC_DRIFT_LIMIT)


def no_lateral(direction: Direction = "x") -> LateralCase3D:
    return LateralCase3D("none", "Sin carga lateral", direction, [], True, None)
