"""Caso de uso principal: analizar un edificio de punta a punta."""

import itertools
from collections.abc import Sequence

from opensees_visual.domain.builders import FrameBuilder
from opensees_visual.domain.checks import DEFAULT_CHECKS, Check, CheckContext
from opensees_visual.domain.loads import LateralLoadProvider, NoLateralLoad, SeismicE030Provider, WindLoadProvider
from opensees_visual.domain.norms import e030
from opensees_visual.domain.norms.modal_spectral import spectral_analysis
from opensees_visual.domain.postprocessing import footing_responses, member_responses, story_drifts
from opensees_visual.domain.postprocessing.modal_floors import floor_modes_2d
from opensees_visual.domain.soil import foundation_model_for, get_soil
from opensees_visual.records import GroundMotionRepository
from opensees_visual.schemas.requests import AnalysisRequest
from opensees_visual.schemas.responses import AnalysisResponse
from opensees_visual.solver import StructuralSolver, TimeHistoryRequest

from . import mappers, norms
from .presenter import AnalysisBundle, present

MIN_MODES_FOR_DAMPING = 2
MAX_SPECTRAL_MODES = 12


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

        # el modal va primero: la E.030 necesita el periodo fundamental para C y k; para el modal espectral
        # se piden modos suficientes para acumular el 90 % de la masa (art. 29.3.2)
        n_modes = max(req.dynamics.modes, MIN_MODES_FOR_DAMPING, min(2 * frame.stories, MAX_SPECTRAL_MODES))
        modal = self.solver.run_modal(frame, springs, n_modes)
        T1 = modal.modes[0].period
        provider = self._lateral(req, frame, spec, params, T1)
        story_forces = provider.compute(frame)
        static = self.solver.run_static(frame, springs, story_forces)
        drifts = story_drifts(frame, static)
        design = getattr(provider, "design", None)
        seismic, spectral_drifts = None, None
        if design:
            heights = [b - a for a, b in itertools.pairwise(frame.elevations)]
            stiffness = norms.story_stiffness(
                list(design.forces), [d * h for d, h in zip(drifts, heights, strict=False)]
            )
            soft = e030.soft_story_class(stiffness)
            if soft != "regular":  # Tabla N° 8: R = R0·Ia y se repite el análisis
                provider = self._lateral(req, frame, spec, params, T1, Ia=e030.SOFT_STORY_IA[soft])
                story_forces = provider.compute(frame)
                static = self.solver.run_static(frame, springs, story_forces)
                drifts = story_drifts(frame, static)
                design = provider.design
            spectral = spectral_analysis(
                params, design.R, floor_modes_2d(frame, modal), heights, design.base_shear, design.regular
            )
            spectral_drifts = list(spectral.drifts)  # la deriva se verifica con el análisis dinámico
            seismic = norms.seismic_out(
                design,
                height=frame.elevations[-1],
                irregularities=[("soft", soft)],
                stiffness=stiffness,
                spectral=spectral,
            )
        members = member_responses(frame, static)
        footings = footing_responses(frame, static, footing, soil)
        drift_factor = design.inelastic_factor if design else 1.0
        governing = spectral_drifts if spectral_drifts is not None else drifts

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
            drifts=[d * drift_factor for d in governing],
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
                drifts=governing,
                drift_factor=drift_factor,
                modal=modal,
                n_modes_requested=req.dynamics.modes,
                time_history=time_history,
                motion=motion,
                record_scale=scale,
                target_sa=target,
                seismic=seismic,
                checks=[c.evaluate(ctx) for c in self.checks],
                solver_version=getattr(self.solver, "version", "desconocida"),
            )
        )

    @staticmethod
    def _lateral(req: AnalysisRequest, frame, spec, params, T1: float, Ia: float = 1.0) -> LateralLoadProvider:
        ld = req.loads
        if ld.lateral == "wind":
            return WindLoadProvider(ld.wind.speed, ld.tributary_width)
        if ld.lateral == "seismic":
            weights = [spec.mass_load * frame.span * frame.bays] * frame.stories
            return SeismicE030Provider(params, T1, weights, frame.elevations[1:], Ia=Ia)
        return NoLateralLoad()
