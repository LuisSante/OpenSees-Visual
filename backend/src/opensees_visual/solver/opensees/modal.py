"""Análisis modal."""

import math
from types import ModuleType

from opensees_visual.domain.model import FoundationSprings, Frame2D
from opensees_visual.domain.results import ModalResult, Mode
from opensees_visual.errors import SolverError

from .model_writer import ModelWriter


def run_modal(ops: ModuleType, frame: Frame2D, springs: FoundationSprings | None, n_modes: int) -> ModalResult:
    ModelWriter(ops).write(frame, springs)
    # fullGenLapack tolera grados de libertad sin masa (giros); el modelo es pequeño
    n = max(1, min(n_modes, 2 * frame.stories))
    eigenvalues = ops.eigen("-fullGenLapack", n)
    if not eigenvalues or any(v <= 0 or math.isinf(v) for v in eigenvalues):
        raise SolverError("El análisis modal no produjo valores propios válidos")
    return ModalResult(
        tuple(
            Mode(
                number=k,
                omega=math.sqrt(lam),
                shape={nid: tuple(ops.nodeEigenvector(nid, k)) for nid in frame.structural_node_ids},
            )
            for k, lam in enumerate(eigenvalues, start=1)
        )
    )
