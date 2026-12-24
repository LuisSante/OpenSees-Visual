"""Sismo estático equivalente según la E.030 (art. 28)."""

from collections.abc import Sequence

from opensees_visual.domain.norms.e030 import DRIFT_LIMIT_CONCRETE, SeismicDesign, SeismicParameters, static_design

from .base import LateralLoadProvider, StoryForce


class SeismicE030Provider(LateralLoadProvider):
    """Necesita el periodo fundamental T (del análisis modal) y el peso sísmico de cada piso."""

    key = "seismic"
    label = "Sismo estático (E.030)"

    def __init__(
        self,
        params: SeismicParameters,
        T: float,
        floor_weights: Sequence[float],
        elevations: Sequence[float],
        Ip=1.0,
        Ia=1.0,
    ) -> None:
        self.design: SeismicDesign = static_design(params, T, list(floor_weights), list(elevations), Ip, Ia)

    def compute(self, frame) -> list[StoryForce]:
        return [StoryForce(level, frame.elevations[level], f) for level, f in enumerate(self.design.forces, start=1)]

    @property
    def drift_limit(self) -> float:
        return DRIFT_LIMIT_CONCRETE
