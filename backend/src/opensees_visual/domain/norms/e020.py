"""Norma E.020 Cargas (RNE, Perú): viento (cap. 3, art. 12).

V_h = V·(h/10)^0.22 [km/h], con V ≥ 75 km/h; presión p_h = 0.005·C·V_h² [kgf/m²].
Edificios con superficies verticales: C = +0.8 a barlovento y −0.6 a sotavento (total 1.4).
"""

from opensees_visual.errors import DomainError

MIN_SPEED_KMH = 75.0
EXPONENT = 0.22
REFERENCE_HEIGHT = 10.0  # m
SHAPE_FACTOR = 0.8 + 0.6  # barlovento + succión a sotavento
KGF_M2_TO_KPA = 9.80665e-3


def design_speed(speed_kmh: float, h: float) -> float:
    if speed_kmh < MIN_SPEED_KMH:
        raise DomainError(f"La velocidad de diseño no puede ser menor que {MIN_SPEED_KMH:.0f} km/h (E.020)")
    return speed_kmh * (max(h, 0.0) / REFERENCE_HEIGHT) ** EXPONENT


def pressure_kpa(speed_kmh: float, h: float, shape: float = SHAPE_FACTOR) -> float:
    vh = design_speed(speed_kmh, h)
    return 0.005 * shape * vh**2 * KGF_M2_TO_KPA
