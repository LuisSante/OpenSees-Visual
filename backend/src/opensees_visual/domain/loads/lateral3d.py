"""Fuerzas laterales por piso para el pórtico espacial, en una dirección de planta."""

from dataclasses import dataclass
from typing import Literal

from opensees_visual.domain.model import Frame3D
from opensees_visual.domain.norms import e030
from opensees_visual.domain.norms.e030 import SeismicDesign, SeismicParameters

from .base import StoryForce
from .wind import WIND_DRIFT_REFERENCE, WindLoadProvider

Direction = Literal["x", "y"]


@dataclass(frozen=True, slots=True)
class LateralCase3D:
    """Fuerzas por piso y punto de aplicación en planta.

    accidental: excentricidad adicional [m] perpendicular a la dirección de la carga (E.030 art. 28.5).
    """

    kind: Literal["wind", "seismic", "none"]
    label: str
    direction: Direction
    forces: list[StoryForce]
    at_mass_center: bool
    drift_limit: float | None
    accidental: float = 0.0
    design: SeismicDesign | None = None


def wind_case(frame: Frame3D, direction: Direction, speed_kmh: float) -> LateralCase3D:
    """Viento E.020 sobre la fachada perpendicular a la dirección: la resultante pasa por el centro geométrico."""
    facade = frame.length_y if direction == "x" else frame.length_x
    forces = WindLoadProvider(speed_kmh, facade).compute(frame)
    return LateralCase3D("wind", "Viento (E.020)", direction, forces, False, WIND_DRIFT_REFERENCE)


def seismic_case(
    frame: Frame3D,
    direction: Direction,
    params: SeismicParameters,
    T: float,
    floor_weight: float,
    Ip: float = 1.0,
    eccentricity_sign: float = 1.0,
    Ia: float = 1.0,
) -> LateralCase3D:
    """E.030: fuerzas en el centro de masa de cada piso más la excentricidad accidental del 5 %."""
    z = frame.elevations
    design = e030.static_design(params, T, [floor_weight] * frame.stories, list(z[1:]), Ip, Ia)
    forces = [StoryForce(j, z[j], f) for j, f in enumerate(design.forces, start=1)]
    perpendicular = frame.length_x if direction == "y" else frame.length_y
    accidental = eccentricity_sign * e030.ACCIDENTAL_ECCENTRICITY * perpendicular
    return LateralCase3D(
        "seismic", "Sismo estático (E.030)", direction, forces, True, e030.DRIFT_LIMIT_CONCRETE, accidental, design
    )


def no_lateral(direction: Direction = "x") -> LateralCase3D:
    return LateralCase3D("none", "Sin carga lateral", direction, [], True, None)
