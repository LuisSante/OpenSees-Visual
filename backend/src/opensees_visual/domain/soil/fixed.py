from opensees_visual.domain.model import Footing, FoundationSprings, SoilProfile

from .base import FoundationModel


class FixedBase(FoundationModel):
    """Base empotrada: el suelo no se deforma."""

    def springs(self, footing: Footing, soil: SoilProfile) -> FoundationSprings | None:
        return None
