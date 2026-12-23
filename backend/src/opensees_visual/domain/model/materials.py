"""Materiales estructurales."""

import math
from dataclasses import dataclass

from opensees_visual.errors import DomainError


@dataclass(frozen=True, slots=True)
class Concrete:
    """Concreto caracterizado por su resistencia a compresión f'c [MPa]."""

    fc_mpa: float

    def __post_init__(self) -> None:
        if not 10 <= self.fc_mpa <= 100:
            raise DomainError(f"f'c fuera de rango: {self.fc_mpa} MPa")

    @property
    def elastic_modulus_kpa(self) -> float:
        """E = 4700 √f'c (ACI 318), convertido a kPa."""
        return 4700.0 * math.sqrt(self.fc_mpa) * 1000.0

    @property
    def allowable_stress_kpa(self) -> float:
        """Esfuerzo admisible simplificado en compresión por flexión: 0.45 f'c."""
        return 0.45 * self.fc_mpa * 1000.0
