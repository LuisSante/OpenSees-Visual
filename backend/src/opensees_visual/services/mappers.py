"""DTO de entrada → objetos de dominio."""

from opensees_visual.domain.builders import BuildingSpec
from opensees_visual.domain.model import Concrete, Footing, RectangularSection
from opensees_visual.schemas.requests import AnalysisRequest, SectionIn

from .norms import live_load, seismic_weight_load


def to_section(s: SectionIn) -> RectangularSection:
    return RectangularSection(b=s.b, h=s.h)


def to_building_spec(req: AnalysisRequest) -> BuildingSpec:
    """Cargas de losa [kPa] × ancho tributario → carga lineal sobre las vigas del pórtico [kN/m]."""
    g, ld = req.geometry, req.loads
    live = live_load(ld.use, ld.live)
    return BuildingSpec(
        stories=g.stories,
        bays=g.bays,
        span=g.span,
        story_height=g.story_height,
        first_story_height=g.first_story_height,
        concrete=Concrete(req.material.fc),
        column_section=to_section(req.sections.column),
        beam_section=to_section(req.sections.beam),
        gravity_load=(ld.dead + live) * ld.tributary_width,
        mass_load=seismic_weight_load(ld.use, ld.dead, live) * ld.tributary_width,
        section_overrides={eid: to_section(s) for eid, s in req.sections.overrides.items()},
    )


def to_footing(req: AnalysisRequest) -> Footing:
    return Footing(width=req.foundation.footing_width, length=req.foundation.footing_length)
