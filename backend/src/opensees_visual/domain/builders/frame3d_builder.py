"""Construcción del pórtico espacial a partir de una especificación paramétrica."""

from dataclasses import dataclass

from opensees_visual.domain.model import (
    Concrete,
    Diaphragm,
    Element3D,
    ElementKind3D,
    Frame3D,
    Node3D,
    RectangularSection,
)
from opensees_visual.errors import DomainError

from .frame_builder import GRAVITY

DIAPHRAGM_TAG_OFFSET = 100_000  # nudos maestros: DIAPHRAGM_TAG_OFFSET + nivel


@dataclass(frozen=True)
class Building3DSpec:
    stories: int
    bays_x: int
    bays_y: int
    span_x: float
    span_y: float
    story_height: float
    first_story_height: float
    concrete: Concrete
    column_section: RectangularSection
    beam_section: RectangularSection
    floor_load: float = 0.0  # carga de servicio de losa, CM + CV [kPa]
    mass_load: float | None = None  # peso sísmico de losa, CM + %CV (E.030 art. 26) [kPa]
    mass_eccentricity: float = 0.0  # desplazamiento del centro de masa en X, fracción de la planta

    def __post_init__(self) -> None:
        if not 1 <= self.stories <= 30:
            raise DomainError("El número de pisos debe estar entre 1 y 30")
        if not (1 <= self.bays_x <= 10 and 1 <= self.bays_y <= 10):
            raise DomainError("El número de vanos por dirección debe estar entre 1 y 10")
        if min(self.span_x, self.span_y, self.story_height, self.first_story_height) <= 0:
            raise DomainError("Luces y alturas deben ser positivas")
        if self.floor_load < 0:
            raise DomainError("La carga de losa no puede ser negativa")
        if not 0 <= abs(self.mass_eccentricity) <= 0.3:
            raise DomainError("La excentricidad de masa debe estar entre -0.3 y 0.3")


class Frame3DBuilder:
    """Numeración de nudos por nivel, luego por eje Y y por eje X. Elementos: columnas, vigas X, vigas Y.

    La carga de losa se reparte mitad a las vigas X y mitad a las vigas Y, por ancho tributario.
    La masa de cada piso (carga de losa × área / g) se concentra en el nudo maestro del diafragma.
    """

    def build(self, spec: Building3DSpec) -> Frame3D:
        elevations = (0.0,) + tuple(spec.first_story_height + k * spec.story_height for k in range(spec.stories))
        return Frame3D(
            nodes=self._nodes(spec, elevations),
            elements=self._elements(spec),
            diaphragms=self._diaphragms(spec, elevations),
            material=spec.concrete,
            elevations=elevations,
            bays_x=spec.bays_x,
            bays_y=spec.bays_y,
            span_x=spec.span_x,
            span_y=spec.span_y,
            floor_load=spec.floor_load,
        )

    @staticmethod
    def _node_id(spec: Building3DSpec, ix: int, iy: int, level: int) -> int:
        return level * (spec.bays_x + 1) * (spec.bays_y + 1) + iy * (spec.bays_x + 1) + ix + 1

    def _nodes(self, spec: Building3DSpec, elevations: tuple[float, ...]) -> tuple[Node3D, ...]:
        return tuple(
            Node3D(self._node_id(spec, ix, iy, k), ix * spec.span_x, iy * spec.span_y, z, k, ix, iy)
            for k, z in enumerate(elevations)
            for iy in range(spec.bays_y + 1)
            for ix in range(spec.bays_x + 1)
        )

    @staticmethod
    def _tributary(index: int, bays: int, span: float) -> float:
        return span / 2 if index in (0, bays) else span

    def _elements(self, spec: Building3DSpec) -> tuple[Element3D, ...]:
        out: list[Element3D] = []
        nid = self._node_id

        def add(kind: ElementKind3D, ni: int, nj: int, story: int, section: RectangularSection, w: float) -> None:
            out.append(Element3D(len(out) + 1, kind, ni, nj, story, section, w))

        for k in range(spec.stories):
            for iy in range(spec.bays_y + 1):
                for ix in range(spec.bays_x + 1):
                    add(
                        ElementKind3D.COLUMN,
                        nid(spec, ix, iy, k),
                        nid(spec, ix, iy, k + 1),
                        k + 1,
                        spec.column_section,
                        0.0,
                    )
        for k in range(1, spec.stories + 1):
            for iy in range(spec.bays_y + 1):
                w = 0.5 * spec.floor_load * self._tributary(iy, spec.bays_y, spec.span_y)
                for ix in range(spec.bays_x):
                    add(ElementKind3D.BEAM_X, nid(spec, ix, iy, k), nid(spec, ix + 1, iy, k), k, spec.beam_section, w)
            for ix in range(spec.bays_x + 1):
                w = 0.5 * spec.floor_load * self._tributary(ix, spec.bays_x, spec.span_x)
                for iy in range(spec.bays_y):
                    add(ElementKind3D.BEAM_Y, nid(spec, ix, iy, k), nid(spec, ix, iy + 1, k), k, spec.beam_section, w)
        return tuple(out)

    def _diaphragms(self, spec: Building3DSpec, elevations: tuple[float, ...]) -> tuple[Diaphragm, ...]:
        lx, ly = spec.bays_x * spec.span_x, spec.bays_y * spec.span_y
        load = spec.mass_load if spec.mass_load is not None else spec.floor_load
        mass = load * lx * ly / GRAVITY
        inertia = mass * (lx**2 + ly**2) / 12
        x = lx / 2 + spec.mass_eccentricity * lx
        return tuple(
            Diaphragm(k, DIAPHRAGM_TAG_OFFSET + k, x, ly / 2, elevations[k], mass, inertia)
            for k in range(1, spec.stories + 1)
        )
