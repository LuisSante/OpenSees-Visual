"""Zapata superficial sobre semiespacio elástico (fórmulas de disco rígido equivalente)."""
import math

from opensees_visual.domain.model import Footing, FoundationSprings, SoilProfile
from opensees_visual.errors import DomainError

from .base import FoundationModel


class ElasticHalfSpace(FoundationModel):
    def springs(self, footing: Footing, soil: SoilProfile) -> FoundationSprings:
        if soil.shear_modulus_kpa is None:
            raise DomainError("ElasticHalfSpace requiere un suelo deformable")
        G, nu = soil.shear_modulus_kpa, soil.poisson
        r_area = math.sqrt(footing.area / math.pi)                        # radio equivalente por área
        r_rock = (4 * footing.in_plane_inertia / math.pi) ** 0.25         # radio equivalente por inercia
        return FoundationSprings(
            horizontal=8 * G * r_area / (2 - nu),
            vertical=4 * G * r_area / (1 - nu),
            rocking=8 * G * r_rock**3 / (3 * (1 - nu)),
        )
