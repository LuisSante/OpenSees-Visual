"""Contrato de los generadores de carga lateral estática."""
from abc import ABC, abstractmethod
from dataclasses import dataclass

from opensees_visual.domain.model import Frame2D


@dataclass(frozen=True, slots=True)
class StoryForce:
    level: int
    elevation: float
    force: float                  # [kN], aplicada en el nudo de barlovento del nivel
    pressure: float | None = None  # [kPa] (solo viento)


class LateralLoadProvider(ABC):
    """Calcula las fuerzas laterales por nivel para un pórtico."""

    key: str
    label: str

    @abstractmethod
    def compute(self, frame: Frame2D) -> list[StoryForce]: ...

    @property
    @abstractmethod
    def drift_limit(self) -> float | None:
        """Deriva admisible asociada a este tipo de carga (None = sin verificación)."""
