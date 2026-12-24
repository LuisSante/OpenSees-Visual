"""Caso de uso principal: analizar un edificio de punta a punta."""

from collections.abc import Sequence

from opensees_visual.domain.builders import FrameBuilder
from opensees_visual.domain.checks import DEFAULT_CHECKS, Check, CheckContext
from opensees_visual.domain.loads import LateralLoadProvider, NoLateralLoad, SeismicE030Provider, WindLoadProvider
from opensees_visual.domain.postprocessing import footing_responses, member_responses, story_drifts
from opensees_visual.domain.soil import foundation_model_for, get_soil
from opensees_visual.records import GroundMotionRepository
from opensees_visual.schemas.requests import AnalysisRequest
from opensees_visual.schemas.responses import AnalysisResponse
from opensees_visual.solver import StructuralSolver, TimeHistoryRequest

from . import mappers, norms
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
        spec = mappers.to_building_spec(req)
        frame = self.builder.build(spec)
        soil, footing = get_soil(req.foundation.soil), mappers.to_footing(req)
        springs = foundation_model_for(soil).springs(footing, soil)
        params = norms.seismic_parameters(req.loads.seismic, req.loads.use, soil)

        # el modal va primero: la E.030 necesita el periodo fundamental para C y k
        modal = self.solver.run_modal(frame, springs, max(req.dynamics.modes, MIN_MODES_FOR_DAMPING))
        T1 = modal.modes[0].period
        provider = self._lateral(req, frame, spec, params, T1)
        story_forces = provider.compute(frame)
        static = self.solver.run_static(frame, springs, story_forces)
        members = member_responses(frame, static)
        footings = footing_responses(frame, static, footing, soil)
        drifts = story_drifts(frame, static)
        design = getattr(provider, "design", None)
        drift_factor = design.inelastic_factor if design else 1.0

        th_cfg, time_history, motion, scale, target = req.dynamics.time_history, None, None, 0.0, 0.0
        if th_cfg.enabled:
            motion = self.records.get(th_cfg.record)
            scale, target = norms.record_scale(motion, th_cfg.duration, params, T1, th_cfg.scale)
            time_history = self.solver.run_time_history(
                frame,
                springs,
                TimeHistoryRequest(motion=motion, scale=scale, duration=th_cfg.duration, damping_ratio=th_cfg.damping),
                omegas=(modal.modes[0].omega, modal.modes[1].omega),
            )

        ctx = CheckContext(
            drifts=[d * drift_factor for d in drifts],
            drift_limit=provider.drift_limit,
            members=members,
            footings=footings,
            soil=soil,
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
                drift_factor=drift_factor,
                modal=modal,
                n_modes_requested=req.dynamics.modes,
                time_history=time_history,
                motion=motion,
                record_scale=scale,
                target_sa=target,
                seismic=norms.seismic_out(design) if design else None,
                checks=[c.evaluate(ctx) for c in self.checks],
                solver_version=getattr(self.solver, "version", "desconocida"),
            )
        )

    @staticmethod
    def _lateral(req: AnalysisRequest, frame, spec, params, T1: float) -> LateralLoadProvider:
        ld = req.loads
        if ld.lateral == "wind":
            return WindLoadProvider(ld.wind.speed, ld.tributary_width)
        if ld.lateral == "seismic":
            weights = [spec.mass_load * frame.span * frame.bays] * frame.stories
            return SeismicE030Provider(params, T1, weights, frame.elevations[1:])
        return NoLateralLoad()
