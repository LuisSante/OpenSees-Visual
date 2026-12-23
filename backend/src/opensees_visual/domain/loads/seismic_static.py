"""Sismo estático equivalente: V = Cs·W distribuido en altura proporcional a W·h."""
from opensees_visual.domain.builders.frame_builder import FALLBACK_MASS_LOAD
from opensees_visual.domain.model import Frame2D
from opensees_visual.errors import DomainError

from .base import LateralLoadProvider, StoryForce


class StaticSeismicProvider(LateralLoadProvider):
    key = "seismic"
    label = "Sismo estático"

    def __init__(self, cs: float) -> None:
        if not 0 <= cs <= 2:
            raise DomainError("Cs debe estar entre 0 y 2")
        self.cs = cs

    def compute(self, frame: Frame2D) -> list[StoryForce]:
        floor_weight = (frame.gravity_load or FALLBACK_MASS_LOAD) * frame.span * frame.bays
        base_shear = self.cs * floor_weight * frame.stories
        levels = range(1, frame.stories + 1)
        total = sum(floor_weight * frame.elevations[j] for j in levels)
        return [
            StoryForce(j, frame.elevations[j], base_shear * floor_weight * frame.elevations[j] / total)
            for j in levels
        ]

    @property
    def drift_limit(self) -> float:
        return 0.007
