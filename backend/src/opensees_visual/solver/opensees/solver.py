"""Adaptador: implementa StructuralSolver con OpenSees."""

from collections.abc import Sequence
from pathlib import Path

from opensees_visual.domain.loads import StoryForce
from opensees_visual.domain.model import FoundationSprings, Frame2D
from opensees_visual.domain.results import ModalResult, StaticResult, TimeHistoryResult
from opensees_visual.solver.ports import StructuralSolver, TimeHistoryRequest

from . import modal, static, transient
from .loader import load_opensees
from .session import OpenSeesSession


class OpenSeesSolver(StructuralSolver):
    def __init__(self, module_dir: Path | None = None) -> None:
        self._ops = load_opensees(module_dir)

    @property
    def version(self) -> str:
        return getattr(self._ops, "version", lambda: "desconocida")()

    def run_static(
        self, frame: Frame2D, springs: FoundationSprings | None, lateral: Sequence[StoryForce]
    ) -> StaticResult:
        with OpenSeesSession(self._ops) as ops:
            return static.run_static(ops, frame, springs, lateral)

    def run_modal(self, frame: Frame2D, springs: FoundationSprings | None, n_modes: int) -> ModalResult:
        with OpenSeesSession(self._ops) as ops:
            return modal.run_modal(ops, frame, springs, n_modes)

    def run_time_history(
        self,
        frame: Frame2D,
        springs: FoundationSprings | None,
        request: TimeHistoryRequest,
        omegas: tuple[float, float],
    ) -> TimeHistoryResult:
        with OpenSeesSession(self._ops) as ops:
            return transient.run_time_history(ops, frame, springs, request, omegas)
