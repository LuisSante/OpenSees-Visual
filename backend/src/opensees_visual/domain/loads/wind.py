"""Viento: presión dinámica con perfil de potencia y coeficiente de forma global."""
from opensees_visual.domain.model import Frame2D
from opensees_visual.errors import DomainError

from .base import LateralLoadProvider, StoryForce

EXPOSURE_ALPHA: dict[str, float] = {"open": 0.14, "suburban": 0.22, "urban": 0.33}
AIR_DENSITY_FACTOR = 0.613      # ½ρ [kg/m³] → q [Pa] = 0.613 V²
REFERENCE_HEIGHT = 10.0         # m
MIN_HEIGHT = 5.0                # m, por debajo la presión se mantiene constante


class WindLoadProvider(LateralLoadProvider):
    key = "wind"
    label = "Viento"

    def __init__(self, speed: float, exposure: str, facade_width: float, cp: float = 1.3) -> None:
        if exposure not in EXPOSURE_ALPHA:
            raise DomainError(f"Exposición desconocida: {exposure}")
        if speed < 0 or facade_width <= 0:
            raise DomainError("Velocidad y ancho de fachada deben ser positivos")
        self.speed, self.alpha, self.facade_width, self.cp = speed, EXPOSURE_ALPHA[exposure], facade_width, cp

    def pressure_kpa(self, z: float) -> float:
        profile = (max(z, MIN_HEIGHT) / REFERENCE_HEIGHT) ** (2 * self.alpha)
        return AIR_DENSITY_FACTOR * self.speed**2 * profile / 1000.0

    def compute(self, frame: Frame2D) -> list[StoryForce]:
        ys, forces = frame.elevations, []
        for level in range(1, frame.stories + 1):
            above = (ys[level + 1] - ys[level]) / 2 if level < frame.stories else 0.0
            tributary_height = (ys[level] - ys[level - 1]) / 2 + above
            q = self.pressure_kpa(ys[level])
            forces.append(StoryForce(level, ys[level], q * self.cp * self.facade_width * tributary_height, q))
        return forces

    @property
    def drift_limit(self) -> float:
        return 1 / 400
