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

    @property
    def inertia_weak(self) -> float:
        """Inercia alrededor del eje débil (flexión en la dirección de b)."""
        return self.h * self.b**3 / 12.0

    @property
    def section_modulus_weak(self) -> float:
        return self.h * self.b**2 / 6.0

    @property
    def torsion_constant(self) -> float:
        """Constante de Saint-Venant de un rectángulo (aproximación de Roark)."""
        a, c = max(self.b, self.h), min(self.b, self.h)
        return a * c**3 * (1 / 3 - 0.21 * c / a * (1 - c**4 / (12 * a**4)))
