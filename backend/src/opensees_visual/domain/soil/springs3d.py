"""Resortes de zapata en 3D: seis rigideces del semiespacio elástico (disco rígido equivalente)."""

import math
from dataclasses import dataclass

from opensees_visual.domain.model import Footing, SoilProfile


@dataclass(frozen=True, slots=True)
class FoundationSprings3D:
    """Rigideces [kN/m] y [kN·m/rad]. B (width) va en X y L (length) en Y."""

    horizontal: float  # igual en X y en Y
    vertical: float
    rocking_x: float  # giro alrededor de X (flexión en el plano Y-Z)
    rocking_y: float  # giro alrededor de Y (flexión en el plano X-Z)
    torsion: float


def springs_3d(footing: Footing, soil: SoilProfile) -> FoundationSprings3D | None:
    """None para suelo rígido (empotramiento)."""
    if soil.shear_modulus_kpa is None:
        return None
    G, nu = soil.shear_modulus_kpa, soil.poisson
    B, L = footing.width, footing.length
    r_area = math.sqrt(B * L / math.pi)

    def rocking(inertia: float) -> float:
        r = (4 * inertia / math.pi) ** 0.25
        return 8 * G * r**3 / (3 * (1 - nu))

    r_polar = (2 * (B * L**3 + L * B**3) / 12 / math.pi) ** 0.25
    return FoundationSprings3D(
        horizontal=8 * G * r_area / (2 - nu),
        vertical=4 * G * r_area / (1 - nu),
        rocking_x=rocking(B * L**3 / 12),
        rocking_y=rocking(L * B**3 / 12),
        torsion=16 * G * r_polar**3 / 3,
    )
