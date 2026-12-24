"""Análisis dinámico modal espectral de la E.030 (art. 29), independiente del motor de cálculo.

Cada modo llega reducido a los niveles del edificio (diafragma rígido): su desplazamiento modal en el
centro de masas y, opcionalmente, en el borde más exigido. Con el espectro Sa = Z·U·C·S/R·g se obtienen
la respuesta de cada modo y se combinan con la CQC (art. 29.3.3, ξ = 5 %).
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

from .e030 import DYNAMIC_MIN_FRACTION, SeismicParameters

GRAVITY = 9.80665  # m/s²
MASS_TARGET = 0.90  # art. 29.3.2: modos cuya suma de masas efectivas sea al menos el 90 %


@dataclass(frozen=True, slots=True)
class FloorMode:
    """Un modo de vibración expresado por nivel, en la dirección de análisis.

    gamma: factor de participación Γ = Σ m·φ / Σ m·φ² (con todas las componentes en el denominador).
    floor_inertia: Σ m·φ de cada nivel 1..N [t]; la fuerza modal del nivel es Γ·Sa·floor_inertia.
    center: φ del centro de masas de los niveles 0..N (el 0 es la base, que se mueve si hay resortes);
    edges: lo mismo para cada borde (columnas de esquina).
    """

    omega: float
    gamma: float
    mass_ratio: float
    floor_inertia: tuple[float, ...]
    center: tuple[float, ...]
    edges: tuple[tuple[float, ...], ...] = ()

    @property
    def period(self) -> float:
        return 2 * math.pi / self.omega


@dataclass(frozen=True, slots=True)
class SpectralResult:
    modes_used: int
    mass_ratio: float  # suma de masas efectivas en la dirección
    periods: tuple[float, ...]
    base_shear: float  # V dinámico (antes de escalar) [kN]
    story_shears: tuple[float, ...]  # [kN] por entrepiso, de abajo hacia arriba
    drifts: tuple[float, ...]  # deriva elástica en el centro de masas
    edge_drifts: tuple[float, ...]  # mayor deriva elástica entre los bordes
    displacements: tuple[float, ...]  # desplazamiento elástico combinado del centro de masas [m]
    min_fraction: float  # 0.80 regular / 0.90 irregular
    static_shear: float
    scale_factor: float  # para fuerzas de diseño: max(1, fracción·V estático / V dinámico)


def cqc_coefficient(wi: float, wj: float, xi: float = 0.05) -> float:
    """ρij de la combinación cuadrática completa (art. 29.3.3)."""
    r = wj / wi
    return 8 * xi**2 * (1 + r) * r**1.5 / ((1 - r**2) ** 2 + 4 * xi**2 * r * (1 + r) ** 2)


def cqc(values: Sequence[float], omegas: Sequence[float], xi: float = 0.05) -> float:
    total = sum(
        values[i] * cqc_coefficient(omegas[i], omegas[j], xi) * values[j]
        for i in range(len(values))
        for j in range(len(values))
    )
    return math.sqrt(max(total, 0.0))


def spectral_analysis(
    params: SeismicParameters,
    R: float,
    modes: Sequence[FloorMode],
    heights: Sequence[float],
    static_shear: float,
    regular: bool,
) -> SpectralResult:
    """heights: altura de cada entrepiso [m], de abajo hacia arriba."""
    n = len(heights)
    omegas = [m.omega for m in modes]
    shears, drifts, disps, edge = [], [], [], []
    for mode in modes:
        sa = params.spectral_acceleration(mode.period, R) * GRAVITY  # [m/s²]
        sd = sa / mode.omega**2  # [m]
        forces = [mode.gamma * sa * f for f in mode.floor_inertia]
        shears.append([sum(forces[j:]) for j in range(n)])
        u = [mode.gamma * sd * phi for phi in mode.center]
        disps.append(u[1:])
        drifts.append([(u[j + 1] - u[j]) / heights[j] for j in range(n)])
        edge.append([[mode.gamma * sd * (e[j + 1] - e[j]) / heights[j] for j in range(n)] for e in mode.edges])

    def combine(per_mode: list[list[float]], j: int) -> float:
        return cqc([v[j] for v in per_mode], omegas)

    story_shears = tuple(combine(shears, j) for j in range(n))
    center = tuple(combine(drifts, j) for j in range(n))
    n_edges = len(modes[0].edges) if modes else 0
    edge_drifts = tuple(
        max([center[j]] + [cqc([edge[m][c][j] for m in range(len(modes))], omegas) for c in range(n_edges)])
        for j in range(n)
    )
    base = story_shears[0] if n else 0.0
    fraction = DYNAMIC_MIN_FRACTION[regular]
    return SpectralResult(
        modes_used=len(modes),
        mass_ratio=sum(m.mass_ratio for m in modes),
        periods=tuple(m.period for m in modes),
        base_shear=base,
        story_shears=story_shears,
        drifts=center,
        edge_drifts=edge_drifts,
        displacements=tuple(combine(disps, j) for j in range(n)),
        min_fraction=fraction,
        static_shear=static_shear,
        scale_factor=max(1.0, fraction * static_shear / base) if base > 0 else 1.0,
    )
