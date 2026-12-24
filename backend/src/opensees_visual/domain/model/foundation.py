"""Suelo y cimentación superficial."""

from dataclasses import dataclass

from opensees_visual.errors import DomainError


@dataclass(frozen=True, slots=True)
class SoilProfile:
    key: str
    name: str
    shear_modulus_kpa: float | None  # None = base rígida (empotramiento ideal)
    poisson: float
    allowable_bearing_kpa: float | None
    color: str
    profile: str = "S1"  # perfil de suelo de la E.030 (Tabla N° 2)

    @property
    def is_rigid(self) -> bool:
        return self.shear_modulus_kpa is None


@dataclass(frozen=True, slots=True)
class Footing:
    """Zapata aislada rectangular: B en el plano del pórtico, L perpendicular [m]."""

    width: float
    length: float

    def __post_init__(self) -> None:
        if self.width <= 0 or self.length <= 0:
            raise DomainError("Las dimensiones de la zapata deben ser positivas")

    @property
    def area(self) -> float:
        return self.width * self.length

    @property
    def section_modulus(self) -> float:
        """Módulo resistente de la planta para flexión en el plano del pórtico."""
        return self.length * self.width**2 / 6.0

    @property
    def in_plane_inertia(self) -> float:
        return self.length * self.width**3 / 12.0


@dataclass(frozen=True, slots=True)
class FoundationSprings:
    """Rigideces del resorte suelo-zapata [kN/m, kN/m, kN·m/rad]."""

    horizontal: float
    vertical: float
    rocking: float
