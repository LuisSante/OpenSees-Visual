"""Análisis estático lineal."""
from collections.abc import Sequence
from types import ModuleType

from opensees_visual.domain.loads import StoryForce
from opensees_visual.domain.model import FoundationSprings, Frame2D
from opensees_visual.domain.results import StaticResult
from opensees_visual.errors import SolverError

from .model_writer import ModelWriter

PATTERN_TAG = 1


def run_static(ops: ModuleType, frame: Frame2D, springs: FoundationSprings | None,
               lateral: Sequence[StoryForce]) -> StaticResult:
    writer = ModelWriter(ops)
    supports = writer.write(frame, springs)
    writer.gravity_pattern(frame, PATTERN_TAG, lateral)
    writer.static_analysis()
    if ops.analyze(1) != 0:
        raise SolverError("El análisis estático no convergió")
    ops.reactions()
    return StaticResult(
        displacements={n.id: tuple(ops.nodeDisp(n.id)) for n in frame.nodes},
        element_forces={e.id: tuple(ops.eleResponse(e.id, "localForce")) for e in frame.elements},
        support_reactions={base: tuple(ops.nodeReaction(r)) for base, r in supports.items()},
    )
