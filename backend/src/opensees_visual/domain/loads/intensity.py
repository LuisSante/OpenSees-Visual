"""Intensidad sísmica de Mercalli Modificada (MMI) ↔ aceleración máxima del suelo (PGA).

Relación de Wald et al. (1999), California: MMI = 3.66·log10(PGA [cm/s²]) − 1.66, válida para MMI ≥ V.
Es una correlación empírica con mucha dispersión: sirve para orientar, no para diseñar.
"""

import math
from dataclasses import dataclass

G_CM = 981.0  # cm/s² por g


def pga_from_mmi(mmi: float) -> float:
    """PGA [g] asociada a una intensidad de Mercalli."""
    return 10 ** ((mmi + 1.66) / 3.66) / G_CM


def mmi_from_pga(pga_g: float) -> float:
    return 3.66 * math.log10(pga_g * G_CM) - 1.66 if pga_g > 0 else 0.0


@dataclass(frozen=True, slots=True)
class IntensityLevel:
    mmi: int
    roman: str
    label: str  # percepción y daño según la escala
    pga: float  # [g]


_LEVELS = (
    (5, "V", "Moderado: lo sienten casi todos"),
    (6, "VI", "Fuerte: daño leve"),
    (7, "VII", "Muy fuerte: daño moderado"),
    (8, "VIII", "Severo: daño considerable"),
    (9, "IX", "Violento: daño grave"),
    (10, "X", "Extremo: destrucción"),
)

INTENSITY_LEVELS: tuple[IntensityLevel, ...] = tuple(
    IntensityLevel(m, roman, label, round(pga_from_mmi(m), 3)) for m, roman, label in _LEVELS
)


def record_scale(record_pga: float, scale: float, target_pga: float | None) -> float:
    """Factor sobre el registro: lleva su PGA a la pedida o, sin PGA pedida, usa el factor directo."""
    return target_pga / record_pga if target_pga else scale
