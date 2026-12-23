"""Entidades geométricas del pórtico 2D. Inmutables y sin dependencia del motor de análisis."""
from collections.abc import Mapping
from dataclasses import dataclass, field
from enum import StrEnum
from functools import cached_property

from .materials import Concrete
from .sections import RectangularSection


class ElementKind(StrEnum):
    COLUMN = "column"
    BEAM = "beam"


@dataclass(frozen=True, slots=True)
class Node:
    id: int
    x: float
    y: float
    level: int          # 0 = base
    axis: int           # eje de columnas (0 = barlovento / izquierda)


@dataclass(frozen=True, slots=True)
class Element:
    id: int
    kind: ElementKind
    node_i: int
    node_j: int
    story: int                        # columnas: entrepiso; vigas: nivel
    section: RectangularSection
    distributed_load: float = 0.0     # carga uniforme en eje local y [kN/m] (negativa = hacia abajo en vigas)
    overridden: bool = False          # la sección fue editada por el usuario


@dataclass(frozen=True, slots=True)
class NodalMass:
    node_id: int
    mass: float         # [t] en ambas traslaciones


@dataclass(frozen=True)
class Frame2D:
    """Pórtico plano regular: niveles × ejes, con material único."""

    nodes: tuple[Node, ...]
    elements: tuple[Element, ...]
    masses: tuple[NodalMass, ...]
    material: Concrete
    elevations: tuple[float, ...]     # cota de cada nivel, elevations[0] = 0
    bays: int
    span: float
    gravity_load: float               # [kN/m] sobre vigas
    _by_id: Mapping[int, Node] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        object.__setattr__(self, "_by_id", {n.id: n for n in self.nodes})

    @property
    def stories(self) -> int:
        return len(self.elevations) - 1

    def node(self, node_id: int) -> Node:
        return self._by_id[node_id]

    def node_at(self, axis: int, level: int) -> Node:
        return self._by_id[level * (self.bays + 1) + axis + 1]

    @cached_property
    def base_nodes(self) -> tuple[Node, ...]:
        return tuple(n for n in self.nodes if n.level == 0)

    @cached_property
    def structural_node_ids(self) -> tuple[int, ...]:
        return tuple(n.id for n in self.nodes)

    @property
    def roof_node(self) -> Node:
        return self.node_at(0, self.stories)

    def element_length(self, element: Element) -> float:
        a, b = self.node(element.node_i), self.node(element.node_j)
        return ((b.x - a.x) ** 2 + (b.y - a.y) ** 2) ** 0.5
