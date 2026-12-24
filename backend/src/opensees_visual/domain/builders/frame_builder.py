"""Construcción del pórtico a partir de una especificación paramétrica."""

from collections.abc import Mapping
from dataclasses import dataclass, field

from opensees_visual.domain.model import (
    Concrete,
    Element,
    ElementKind,
    Frame2D,
    NodalMass,
    Node,
    RectangularSection,
)
from opensees_visual.errors import DomainError

GRAVITY = 9.81  # m/s²
FALLBACK_MASS_LOAD = 20.0  # kN/m usado para la masa si no hay carga gravitatoria


@dataclass(frozen=True)
class BuildingSpec:
    stories: int
    bays: int
    span: float
    story_height: float
    first_story_height: float
    concrete: Concrete
    column_section: RectangularSection
    beam_section: RectangularSection
    gravity_load: float = 0.0  # carga de servicio sobre vigas, CM + CV [kN/m]
    mass_load: float | None = None  # peso sísmico sobre vigas, CM + %CV (E.030 art. 26) [kN/m]
    section_overrides: Mapping[int, RectangularSection] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if not 1 <= self.stories <= 30:
            raise DomainError("El número de pisos debe estar entre 1 y 30")
        if not 1 <= self.bays <= 12:
            raise DomainError("El número de vanos debe estar entre 1 y 12")
        if min(self.span, self.story_height, self.first_story_height) <= 0:
            raise DomainError("Luces y alturas deben ser positivas")
        if self.gravity_load < 0:
            raise DomainError("La carga gravitatoria no puede ser negativa")


class FrameBuilder:
    """Numeración: nodos por nivel de izquierda a derecha; primero columnas, luego vigas."""

    def build(self, spec: BuildingSpec) -> Frame2D:
        elevations = (0.0,) + tuple(spec.first_story_height + k * spec.story_height for k in range(spec.stories))
        nodes = self._nodes(spec, elevations)
        elements = self._elements(spec)
        unknown = set(spec.section_overrides) - {e.id for e in elements}
        if unknown:
            raise DomainError(f"Secciones para elementos inexistentes: {sorted(unknown)}")
        return Frame2D(
            nodes=nodes,
            elements=elements,
            masses=self._masses(spec),
            material=spec.concrete,
            elevations=elevations,
            bays=spec.bays,
            span=spec.span,
            gravity_load=spec.gravity_load,
        )

    @staticmethod
    def _node_id(spec: BuildingSpec, axis: int, level: int) -> int:
        return level * (spec.bays + 1) + axis + 1

    def _nodes(self, spec: BuildingSpec, elevations: tuple[float, ...]) -> tuple[Node, ...]:
        return tuple(
            Node(id=self._node_id(spec, axis, level), x=axis * spec.span, y=y, level=level, axis=axis)
            for level, y in enumerate(elevations)
            for axis in range(spec.bays + 1)
        )

    def _elements(self, spec: BuildingSpec) -> tuple[Element, ...]:
        elements: list[Element] = []

        def add(kind: ElementKind, ni: int, nj: int, story: int, default: RectangularSection, w: float) -> None:
            eid = len(elements) + 1
            override = spec.section_overrides.get(eid)
            elements.append(
                Element(
                    id=eid,
                    kind=kind,
                    node_i=ni,
                    node_j=nj,
                    story=story,
                    section=override or default,
                    distributed_load=w,
                    overridden=override is not None,
                )
            )

        for level in range(spec.stories):
            for axis in range(spec.bays + 1):
                add(
                    ElementKind.COLUMN,
                    self._node_id(spec, axis, level),
                    self._node_id(spec, axis, level + 1),
                    level + 1,
                    spec.column_section,
                    0.0,
                )
        for level in range(1, spec.stories + 1):
            for axis in range(spec.bays):
                add(
                    ElementKind.BEAM,
                    self._node_id(spec, axis, level),
                    self._node_id(spec, axis + 1, level),
                    level,
                    spec.beam_section,
                    -spec.gravity_load,
                )
        return tuple(elements)

    def _masses(self, spec: BuildingSpec) -> tuple[NodalMass, ...]:
        load = (spec.mass_load if spec.mass_load is not None else spec.gravity_load) or FALLBACK_MASS_LOAD
        masses = []
        for level in range(1, spec.stories + 1):
            for axis in range(spec.bays + 1):
                tributary = spec.span / 2 if axis in (0, spec.bays) else spec.span
                masses.append(NodalMass(self._node_id(spec, axis, level), load * tributary / GRAVITY))
        return tuple(masses)
