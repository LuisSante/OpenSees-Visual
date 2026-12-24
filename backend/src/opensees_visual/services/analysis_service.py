"""Caso de uso principal: analizar un edificio de punta a punta."""

from collections.abc import Sequence

from opensees_visual.domain.builders import FrameBuilder
from opensees_visual.domain.checks import DEFAULT_CHECKS, Check, CheckContext
from opensees_visual.domain.loads.intensity import record_scale
from opensees_visual.domain.postprocessing import footing_responses, member_responses, story_drifts
from opensees_visual.domain.soil import foundation_model_for, get_soil
from opensees_visual.records import GroundMotionRepository
from opensees_visual.schemas.requests import AnalysisRequest
from opensees_visual.schemas.responses import AnalysisResponse
from opensees_visual.solver import StructuralSolver, TimeHistoryRequest

from . import mappers
from .presenter import AnalysisBundle, present

MIN_MODES_FOR_DAMPING = 2


class AnalysisService:
    def __init__(
        self,
        solver: StructuralSolver,
        records: GroundMotionRepository,
        builder: FrameBuilder | None = None,
        checks: Sequence[Check] = DEFAULT_CHECKS,
    ) -> None:
        self.solver, self.records = solver, records
        self.builder = builder or FrameBuilder()
        self.checks = checks

    def analyze(self, req: AnalysisRequest) -> AnalysisResponse:
        frame = self.builder.build(mappers.to_building_spec(req))
        soil, footing = get_soil(req.foundation.soil), mappers.to_footing(req)
        springs = foundation_model_for(soil).springs(footing, soil)
        provider = mappers.to_lateral_provider(req.loads)
        story_forces = provider.compute(frame)

        static = self.solver.run_static(frame, springs, story_forces)
        modal = self.solver.run_modal(frame, springs, max(req.dynamics.modes, MIN_MODES_FOR_DAMPING))

        members = member_responses(frame, static)
        footings = footing_responses(frame, static, footing, soil)
        drifts = story_drifts(frame, static)

        th_cfg, time_history, motion = req.dynamics.time_history, None, None
        if th_cfg.enabled:
            motion = self.records.get(th_cfg.record)
            time_history = self.solver.run_time_history(
                frame,
                springs,
                TimeHistoryRequest(
                    motion=motion,
                    scale=record_scale(motion.pga, th_cfg.scale, th_cfg.pga),
                    duration=th_cfg.duration,
                    damping_ratio=th_cfg.damping,
                ),
                omegas=(modal.modes[0].omega, modal.modes[1].omega),
            )

        ctx = CheckContext(
            drifts=drifts, drift_limit=provider.drift_limit, members=members, footings=footings, soil=soil
        )
        return present(
            AnalysisBundle(
                frame=frame,
                soil=soil,
                footing=footing,
                springs=springs,
                provider=provider,
                story_forces=story_forces,
                static=static,
                members=members,
                footings=footings,
                drifts=drifts,
                modal=modal,
                n_modes_requested=req.dynamics.modes,
                time_history=time_history,
                motion=motion,
                checks=[c.evaluate(ctx) for c in self.checks],
                solver_version=getattr(self.solver, "version", "desconocida"),
            )
        )
