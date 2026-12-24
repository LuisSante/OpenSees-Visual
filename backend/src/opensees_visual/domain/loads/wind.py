"""Viento según la E.020: presión p_h = 0.005·C·V_h² sobre la fachada tributaria de cada nivel."""

from opensees_visual.domain.norms import e020

from .base import LateralLoadProvider, StoryForce

# La E.020 no fija una deriva admisible para viento: se usa h/400 como referencia de servicio.
WIND_DRIFT_REFERENCE = 1 / 400


class WindLoadProvider(LateralLoadProvider):
    key = "wind"
    label = "Viento (E.020)"

    def __init__(self, speed_kmh: float, facade_width: float) -> None:
        e020.design_speed(speed_kmh, e020.REFERENCE_HEIGHT)  # valida la velocidad mínima
        self.speed, self.facade_width = speed_kmh, facade_width

    def pressure_kpa(self, z: float) -> float:
        return e020.pressure_kpa(self.speed, z)

    def compute(self, frame) -> list[StoryForce]:
        """frame: cualquier pórtico con `elevations` y `stories` (2D o 3D)."""
        ys, forces = frame.elevations, []
        for level in range(1, frame.stories + 1):
            above = (ys[level + 1] - ys[level]) / 2 if level < frame.stories else 0.0
            tributary_height = (ys[level] - ys[level - 1]) / 2 + above
            q = self.pressure_kpa(ys[level])
            forces.append(StoryForce(level, ys[level], q * self.facade_width * tributary_height, q))
        return forces

    @property
    def drift_limit(self) -> float:
        return WIND_DRIFT_REFERENCE
