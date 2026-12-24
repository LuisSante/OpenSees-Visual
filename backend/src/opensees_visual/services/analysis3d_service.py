"""Caso de uso del prototipo espacial: analizar un edificio 3D y presentar el resultado."""

from opensees_visual.domain.builders import Building3DSpec, Frame3DBuilder
from opensees_visual.domain.checks import DEFAULT_CHECKS, CheckContext, CheckResult
from opensees_visual.domain.checks.base import status_for
from opensees_visual.domain.loads.intensity import record_scale
from opensees_visual.domain.loads.lateral3d import LateralCase3D, no_lateral, seismic_case, wind_case
from opensees_visual.domain.model import Concrete, Footing, Frame3D
from opensees_visual.domain.postprocessing.response3d import (
    footing_responses_3d,
    member_responses_3d,
    story_drifts_3d,
)
from opensees_visual.domain.results import Mode3D
from opensees_visual.domain.soil import get_soil
from opensees_visual.domain.soil.springs3d import springs_3d
from opensees_visual.records import GroundMotionRepository
from opensees_visual.schemas import responses3d as r
from opensees_visual.schemas.requests3d import Analysis3DRequest
from opensees_visual.schemas.responses import CheckOut, FootingGeometryOut, SoilOut
from opensees_visual.solver import Frame3DSolver, TimeHistoryRequest

from .mappers import to_section

TORSION_LIMIT = 1.4  # Δmáx/Δcentro: irregularidad torsional extrema (ASCE 7, tabla 12.3-1)


class Analysis3DService:
    def __init__(
        self, solver: Frame3DSolver, records: GroundMotionRepository, builder: Frame3DBuilder | None = None
    ) -> None:
        self.solver, self.records = solver, records
        self.builder = builder or Frame3DBuilder()

    def analyze(self, req: Analysis3DRequest) -> r.Analysis3DResponse:
        g, ld = req.geometry, req.loads
        frame = self.builder.build(
            Building3DSpec(
                stories=g.stories,
                bays_x=g.bays_x,
                bays_y=g.bays_y,
                span_x=g.span_x,
                span_y=g.span_y,
                story_height=g.story_height,
                first_story_height=g.first_story_height,
                concrete=Concrete(req.material.fc),
                column_section=to_section(req.sections.column),
                beam_section=to_section(req.sections.beam),
                floor_load=ld.floor,
                mass_eccentricity=ld.mass_eccentricity,
            )
        )
        soil = get_soil(req.foundation.soil)
        footing = Footing(req.foundation.footing_width, req.foundation.footing_length)
        springs = springs_3d(footing, soil)
        case = self._lateral(frame, req)

        static = self.solver.run_static_3d(frame, springs, case)
        modal = self.solver.run_modal_3d(frame, springs, req.modes)
        th_cfg, time_history = req.time_history, None
        if th_cfg.enabled:
            motion = self.records.get(th_cfg.record)
            th = self.solver.run_time_history_3d(
                frame,
                springs,
                TimeHistoryRequest(
                    motion=motion,
                    scale=record_scale(motion.pga, th_cfg.scale, th_cfg.pga),
                    duration=th_cfg.duration,
                    damping_ratio=th_cfg.damping,
                ),
                omegas=(modal.modes[0].omega, modal.modes[1].omega),
                direction=th_cfg.direction,
            )
            comp = 0 if th_cfg.direction == "x" else 1
            roof = [1000 * f[-1][comp] for f in th.floors]
            rotation = [1000 * f[-1][2] for f in th.floors]
            time_history = r.TimeHistory3DOut(
                record_key=motion.key,
                record_name=motion.name,
                pga=th.pga,
                direction=th_cfg.direction,
                levels=list(th.levels),
                times=th.times,
                floors=[[list(u) for u in f] for f in th.floors],
                roof_displacement_mm=roof,
                roof_rotation_mrad=rotation,
                base_shear=th.base_shear,
                ground_acceleration=th.ground_acceleration,
                max_roof_displacement_mm=max(map(abs, roof), default=0.0),
                max_roof_rotation_mrad=max(map(abs, rotation), default=0.0),
                max_base_shear=max(map(abs, th.base_shear), default=0.0),
            )
        members = member_responses_3d(frame, static)
        footings = footing_responses_3d(frame, static, footing, soil)
        drifts = story_drifts_3d(frame, static, case.direction)

        ctx = CheckContext(
            drifts=[d.max_edge for d in drifts],
            drift_limit=case.drift_limit,
            members=members,  # type: ignore[arg-type]  # mismos campos que MemberResponse
            footings=footings,  # type: ignore[arg-type]
            soil=soil,
        )
        torsion = max((d.torsion_ratio for d in drifts), default=1.0) if case.forces else 1.0
        checks = [c.evaluate(ctx) for c in DEFAULT_CHECKS]
        checks.append(
            CheckResult(
                "torsion",
                "Irregularidad torsional (Δmáx / Δcentro)",
                torsion,
                TORSION_LIMIT if case.forces else None,
                "",
                status_for(torsion, TORSION_LIMIT if case.forces else None),
            )
        )
        roof = static.diaphragm_displacements[frame.stories]
        comp = 0 if case.direction == "x" else 1
        return r.Analysis3DResponse(
            model=self._model(frame, soil, footing),
            static=r.Static3DOut(
                lateral_kind=case.kind,
                lateral_label=case.label,
                direction=case.direction,
                story_forces=[f.force for f in case.forces],
                displacements={nid: list(u) for nid, u in static.displacements.items()},
                members=[
                    r.Member3DOut(
                        id=m.element_id,
                        axial=m.axial,
                        moment_strong=m.moment_strong,
                        moment_weak=m.moment_weak,
                        torsion=m.torsion,
                        utilization=m.utilization,
                    )
                    for m in members
                ],
                footings=[
                    r.Footing3DOut(
                        node_id=f.node_id,
                        axial=f.axial,
                        max_pressure=f.max_pressure,
                        min_pressure=f.min_pressure,
                        settlement_mm=f.settlement_mm,
                        ok=f.ok,
                    )
                    for f in footings
                ],
                drifts=[
                    r.StoryDriftOut(
                        level=d.level,
                        center=d.center,
                        max_edge=d.max_edge,
                        rotation=d.rotation,
                        torsion_ratio=d.torsion_ratio,
                    )
                    for d in drifts
                ],
            ),
            modes=[self._mode(m) for m in modal.modes],
            time_history=time_history,
            checks=[
                CheckOut(
                    key=c.key,
                    label=c.label,
                    value=c.value,
                    limit=c.limit,
                    unit=c.unit,
                    status=c.status.value,
                    detail=c.detail,
                )
                for c in checks
            ],
            summary=r.Summary3DOut(
                roof_displacement_mm=1000 * roof[comp],
                max_drift=max(d.max_edge for d in drifts),
                torsion_ratio=torsion,
                base_shear=sum(f.force for f in case.forces),
                total_weight=frame.total_weight,
                max_utilization=max(m.utilization for m in members),
                max_bearing_pressure=max(f.max_pressure for f in footings),
                fundamental_period=modal.modes[0].period,
                solver_version=getattr(self.solver, "version", "desconocida"),
            ),
        )

    @staticmethod
    def _lateral(frame: Frame3D, req: Analysis3DRequest) -> LateralCase3D:
        ld = req.loads
        if ld.lateral == "wind":
            return wind_case(frame, ld.direction, ld.wind_speed, ld.exposure)
        if ld.lateral == "seismic":
            return seismic_case(frame, ld.direction, ld.cs)
        return no_lateral(ld.direction)

    @staticmethod
    def _model(frame: Frame3D, soil, footing: Footing) -> r.Model3DOut:
        return r.Model3DOut(
            nodes=[
                r.Node3DOut(id=n.id, x=n.x, y=n.y, z=n.z, level=n.level, is_support=n.level == 0) for n in frame.nodes
            ],
            elements=[
                r.Element3DOut(
                    id=e.id,
                    kind=e.kind.value,
                    node_i=e.node_i,
                    node_j=e.node_j,
                    story=e.story,
                    length=frame.element_length(e),
                    b=e.section.b,
                    h=e.section.h,
                )
                for e in frame.elements
            ],
            diaphragms=[r.DiaphragmOut(level=d.level, x=d.x, y=d.y, z=d.z, mass=d.mass) for d in frame.diaphragms],
            elevations=list(frame.elevations),
            bays_x=frame.bays_x,
            bays_y=frame.bays_y,
            span_x=frame.span_x,
            span_y=frame.span_y,
            soil=SoilOut(
                key=soil.key,
                name=soil.name,
                color=soil.color,
                shear_modulus=soil.shear_modulus_kpa,
                allowable_bearing=soil.allowable_bearing_kpa,
            ),
            footing=FootingGeometryOut(width=footing.width, length=footing.length),
        )

    @staticmethod
    def _mode(m: Mode3D) -> r.Mode3DOut:
        peak = max((max(abs(u[0]), abs(u[1]), abs(u[2])) for u in m.shape.values()), default=1.0) or 1.0
        px, py, pr = m.participation
        dominant = "x" if px >= max(py, pr) else "y" if py >= pr else "torsion"
        return r.Mode3DOut(
            number=m.number,
            period=m.period,
            frequency=1 / m.period,
            dominant=dominant,
            participation=[px, py, pr],
            shape={nid: [u[0] / peak, u[1] / peak, u[2] / peak] for nid, u in m.shape.items()},
        )
