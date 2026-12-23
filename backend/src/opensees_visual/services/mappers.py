"""DTO de entrada → objetos de dominio."""

from opensees_visual.domain.builders import BuildingSpec
from opensees_visual.domain.loads import (
    LateralLoadProvider,
    NoLateralLoad,
    StaticSeismicProvider,
    WindLoadProvider,
)
from opensees_visual.domain.model import Concrete, Footing, RectangularSection
from opensees_visual.schemas.requests import AnalysisRequest, LoadsIn, SectionIn


def to_section(s: SectionIn) -> RectangularSection:
    return RectangularSection(b=s.b, h=s.h)


def to_building_spec(req: AnalysisRequest) -> BuildingSpec:
    g = req.geometry
    return BuildingSpec(
        stories=g.stories,
        bays=g.bays,
        span=g.span,
        story_height=g.story_height,
        first_story_height=g.first_story_height,
        concrete=Concrete(req.material.fc),
        column_section=to_section(req.sections.column),
        beam_section=to_section(req.sections.beam),
        gravity_load=req.loads.gravity,
        section_overrides={eid: to_section(s) for eid, s in req.sections.overrides.items()},
    )


def to_footing(req: AnalysisRequest) -> Footing:
    return Footing(width=req.foundation.footing_width, length=req.foundation.footing_length)


def to_lateral_provider(loads: LoadsIn) -> LateralLoadProvider:
    if loads.lateral == "wind":
        w = loads.wind
        return WindLoadProvider(speed=w.speed, exposure=w.exposure, facade_width=w.facade_width)
    if loads.lateral == "seismic":
        return StaticSeismicProvider(cs=loads.seismic.cs)
    return NoLateralLoad()
