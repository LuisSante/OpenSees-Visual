"""Objetos de dominio y resultados → DTO de respuesta."""

from dataclasses import dataclass

from opensees_visual.domain.checks import CheckResult
from opensees_visual.domain.loads import LateralLoadProvider, StoryForce
from opensees_visual.domain.model import Footing, FoundationSprings, Frame2D, SoilProfile
from opensees_visual.domain.postprocessing import FootingResponse, MemberResponse
from opensees_visual.domain.results import ModalResult, StaticResult, TimeHistoryResult
from opensees_visual.records import GroundMotion
from opensees_visual.schemas import responses as r


@dataclass(frozen=True)
class AnalysisBundle:
    """Todo lo producido por un análisis, listo para presentarse."""

    frame: Frame2D
    soil: SoilProfile
    footing: Footing
    springs: FoundationSprings | None
    provider: LateralLoadProvider
    story_forces: list[StoryForce]
    static: StaticResult
    members: list[MemberResponse]
    footings: list[FootingResponse]
    drifts: list[float]
    drift_factor: float
    modal: ModalResult
    n_modes_requested: int
    time_history: TimeHistoryResult | None
    motion: GroundMotion | None
    record_scale: float
    target_sa: float
    seismic: r.SeismicOut | None
    checks: list[CheckResult]
    solver_version: str


def present(b: AnalysisBundle) -> r.AnalysisResponse:
    return r.AnalysisResponse(
        model=_model(b),
        static=_static(b),
        modes=_modes(b),
        time_history=_time_history(b),
        seismic=b.seismic,
        checks=[
            r.CheckOut(
                key=c.key,
                label=c.label,
                value=c.value,
                limit=c.limit,
                unit=c.unit,
                status=c.status.value,
                detail=c.detail,
            )
            for c in b.checks
        ],
        summary=_summary(b),
    )


def _soil(s: SoilProfile) -> r.SoilOut:
    return r.SoilOut(
        key=s.key,
        name=s.name,
        color=s.color,
        profile=s.profile,
        shear_modulus=s.shear_modulus_kpa,
        allowable_bearing=s.allowable_bearing_kpa,
    )


def _model(b: AnalysisBundle) -> r.ModelOut:
    f = b.frame
    return r.ModelOut(
        nodes=[r.NodeOut(id=n.id, x=n.x, y=n.y, level=n.level, is_support=n.level == 0) for n in f.nodes],
        elements=[
            r.ElementOut(
                id=e.id,
                kind=e.kind.value,
                node_i=e.node_i,
                node_j=e.node_j,
                story=e.story,
                length=f.element_length(e),
                section=r.SectionOut(
                    b=e.section.b,
                    h=e.section.h,
                    area=e.section.area,
                    inertia=e.section.inertia,
                    section_modulus=e.section.section_modulus,
                ),
                distributed_load=e.distributed_load,
                flexural_rigidity=f.material.elastic_modulus_kpa * e.section.inertia,
                overridden=e.overridden,
            )
            for e in f.elements
        ],
        elevations=list(f.elevations),
        span=f.span,
        bays=f.bays,
        elastic_modulus_mpa=f.material.elastic_modulus_kpa / 1000,
        soil=_soil(b.soil),
        footing=r.FootingGeometryOut(width=b.footing.width, length=b.footing.length),
        springs=r.SpringsOut(horizontal=b.springs.horizontal, vertical=b.springs.vertical, rocking=b.springs.rocking)
        if b.springs
        else None,
    )


def _static(b: AnalysisBundle) -> r.StaticOut:
    return r.StaticOut(
        lateral_kind=b.provider.key,
        lateral_label=b.provider.label,
        story_forces=[
            r.StoryForceOut(level=s.level, elevation=s.elevation, force=s.force, pressure=s.pressure)
            for s in b.story_forces
        ],
        displacements={k: list(v) for k, v in b.static.displacements.items()},
        members=[
            r.MemberOut(
                id=m.element_id,
                forces=list(m.forces),
                max_moment=m.max_moment,
                stress=m.stress,
                utilization=m.utilization,
            )
            for m in b.members
        ],
        footings=[r.FootingOut(**{k: getattr(fr, k) for k in r.FootingOut.model_fields}) for fr in b.footings],
        drifts=b.drifts,
    )


def _modes(b: AnalysisBundle) -> list[r.ModeOut]:
    return [
        r.ModeOut(
            number=m.number, period=m.period, frequency=1 / m.period, shape={k: list(v) for k, v in m.shape.items()}
        )
        for m in b.modal.modes[: b.n_modes_requested]
    ]


def _time_history(b: AnalysisBundle) -> r.TimeHistoryOut | None:
    th, m = b.time_history, b.motion
    if th is None or m is None:
        return None
    roof_mm = [1000 * u for u in th.roof_displacement]
    return r.TimeHistoryOut(
        record_key=m.key,
        record_name=m.name,
        pga=th.pga,
        record_scale=b.record_scale,
        target_sa=b.target_sa,
        frame_dt=th.times[1] - th.times[0] if len(th.times) > 1 else m.dt,
        node_ids=list(th.node_ids),
        times=th.times,
        frames=[[list(v) for v in fr] for fr in th.frames],
        roof_displacement_mm=roof_mm,
        base_shear=th.base_shear,
        ground_acceleration=th.ground_acceleration,
        max_roof_displacement_mm=max(map(abs, roof_mm)),
        max_base_shear=max(map(abs, th.base_shear)),
    )


def _summary(b: AnalysisBundle) -> r.SummaryOut:
    return r.SummaryOut(
        roof_displacement_mm=1000 * b.static.displacements[b.frame.roof_node.id][0],
        max_drift=b.drift_factor * max((abs(d) for d in b.drifts), default=0.0),
        drift_factor=b.drift_factor,
        base_shear=sum(s.force for s in b.story_forces),
        total_weight=sum(fr.axial for fr in b.footings),
        max_utilization=max(m.utilization for m in b.members),
        max_bearing_pressure=max(fr.max_pressure for fr in b.footings),
        fundamental_period=b.modal.modes[0].period if b.modal.modes else None,
        solver_version=b.solver_version,
    )
