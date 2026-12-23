"""Contrato de los modelos de interacción suelo-cimentación."""

from abc import ABC, abstractmethod

from opensees_visual.domain.model import Footing, FoundationSprings, SoilProfile


class FoundationModel(ABC):
    @abstractmethod
    def springs(self, footing: Footing, soil: SoilProfile) -> FoundationSprings | None:
        """Rigideces del apoyo; None indica empotramiento perfecto."""
