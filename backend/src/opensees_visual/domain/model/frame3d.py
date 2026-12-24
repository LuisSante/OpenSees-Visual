"""Pórtico espacial: ejes en X e Y, pisos en Z, losas como diafragma rígido.

Convención de ejes: X e Y en planta, Z vertical hacia arriba. Inmutable y sin dependencia del motor.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from functools import cached_property

from .materials import Concrete
from .sections import RectangularSection


class ElementKind3D(StrEnum):
    COLUMN = "column"
    BEAM_X = "beam_x"  # viga paralela al eje X
    BEAM_Y = "beam_y"  # viga paralela al eje Y


@dataclass(frozen=True, slots=True)
class Node3D:
    id: int
    x: float
    y: float
    z: float
    level: int  # 0 = base
    ix: int  # eje en X (0 … bays_x)
    iy: int  # eje en Y (0 … bays_y)


@dataclass(frozen=True, slots=True)
class Element3D:
    """Columnas: h en X y b en Y. Vigas: h vertical y b horizontal."""

    id: int
    kind: ElementKind3D
    node_i: int
    node_j: int
    story: int  # columnas: entrepiso; vigas: nivel
    section: RectangularSection
    distributed_load: float = 0.0  # carga vertical uniforme [kN/m], positiva hacia abajo (solo vigas)


@dataclass(frozen=True, slots=True)
class Diaphragm:
    """Losa rígida en su plano: el nudo maestro está en el centro de masa del piso."""

    level: int
    node_id: int
    x: float
    y: float
    z: float
    mass: float  # [t] en X y en Y
    rotational_inertia: float  # [t·m²] alrededor de Z, respecto del centro de masa


@dataclass(frozen=True)
class Frame3D:
    nodes: tuple[Node3D, ...]
    elements: tuple[Element3D, ...]
    diaphragms: tuple[Diaphragm, ...]
    material: Concrete
    elevations: tuple[float, ...]  # cota de cada nivel, elevations[0] = 0
    bays_x: int
    bays_y: int
    span_x: float
    span_y: float
    floor_load: float  # [kPa] carga gravitatoria por unidad de área de losa
    _by_id: Mapping[int, Node3D] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "_by_id", {n.id: n for n in self.nodes})

    @property
    def stories(self) -> int:
        return len(self.elevations) - 1

    @property
    def length_x(self) -> float:
        return self.bays_x * self.span_x

    @property
    def length_y(self) -> float:
        return self.bays_y * self.span_y

    @property
    def center(self) -> tuple[float, float]:
        """Centro geométrico de la planta."""
        return self.length_x / 2, self.length_y / 2

    def node(self, node_id: int) -> Node3D:
        return self._by_id[node_id]

    def node_at(self, ix: int, iy: int, level: int) -> Node3D:
        return self._by_id[level * (self.bays_x + 1) * (self.bays_y + 1) + iy * (self.bays_x + 1) + ix + 1]

    @cached_property
    def base_nodes(self) -> tuple[Node3D, ...]:
        return tuple(n for n in self.nodes if n.level == 0)

    @cached_property
    def corner_columns(self) -> tuple[tuple[int, int], ...]:
        """Ejes (ix, iy) de las cuatro esquinas: allí la torsión produce la mayor deriva."""
        return tuple((ix, iy) for iy in (0, self.bays_y) for ix in (0, self.bays_x))

    def element_length(self, element: Element3D) -> float:
        a, b = self.node(element.node_i), self.node(element.node_j)
        return ((b.x - a.x) ** 2 + (b.y - a.y) ** 2 + (b.z - a.z) ** 2) ** 0.5

    @property
    def total_weight(self) -> float:
        """Peso gravitatorio total de las losas [kN]."""
        return self.floor_load * self.length_x * self.length_y * self.stories
