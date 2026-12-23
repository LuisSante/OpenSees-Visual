"""Secciones transversales."""

from dataclasses import dataclass

from opensees_visual.errors import DomainError


@dataclass(frozen=True, slots=True)
class RectangularSection:
    """Sección rectangular de ancho b y peralte h [m] (flexión alrededor del eje fuerte)."""

    b: float
    h: float

    def __post_init__(self) -> None:
        if self.b <= 0 or self.h <= 0:
            raise DomainError(f"Sección inválida: {self.b} × {self.h} m")

    @property
    def area(self) -> float:
        return self.b * self.h

    @property
    def inertia(self) -> float:
        return self.b * self.h**3 / 12.0

    @property
    def section_modulus(self) -> float:
        return self.b * self.h**2 / 6.0
