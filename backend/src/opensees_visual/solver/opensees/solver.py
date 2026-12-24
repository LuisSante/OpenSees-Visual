"""Adaptador: implementa StructuralSolver con OpenSees."""

from collections.abc import Sequence
from pathlib import Path

from opensees_visual.domain.loads import StoryForce
from opensees_visual.domain.loads.lateral3d import Direction, LateralCase3D
from opensees_visual.domain.model import FoundationSprings, Frame2D, Frame3D
from opensees_visual.domain.results import (
    Modal3DResult,
    ModalResult,
    Static3DResult,
    StaticResult,
    TimeHistory3DResult,
    TimeHistoryResult,
)
from opensees_visual.domain.soil.springs3d import FoundationSprings3D
from opensees_visual.solver.ports import Frame3DSolver, StructuralSolver, TimeHistoryRequest

from . import frame3d, modal, static, transient
from .loader import load_opensees
from .session import OpenSeesSession


class OpenSeesSolver(StructuralSolver, Frame3DSolver):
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

    def run_static_3d(
        self, frame: Frame3D, springs: FoundationSprings3D | None, lateral: LateralCase3D
    ) -> Static3DResult:
        with OpenSeesSession(self._ops) as ops:
            return frame3d.run_static(ops, frame, springs, lateral)

    def run_modal_3d(self, frame: Frame3D, springs: FoundationSprings3D | None, n_modes: int) -> Modal3DResult:
        with OpenSeesSession(self._ops) as ops:
            return frame3d.run_modal(ops, frame, springs, n_modes)

    def run_time_history_3d(
        self,
        frame: Frame3D,
        springs: FoundationSprings3D | None,
        request: TimeHistoryRequest,
        omegas: tuple[float, float],
        direction: Direction,
    ) -> TimeHistory3DResult:
        with OpenSeesSession(self._ops) as ops:
            return frame3d.run_time_history(ops, frame, springs, request, omegas, direction)
