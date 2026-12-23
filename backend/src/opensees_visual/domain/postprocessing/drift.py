"""Derivas de entrepiso medidas en el eje de barlovento."""

from opensees_visual.domain.model import Frame2D
from opensees_visual.domain.results import StaticResult


def story_drifts(frame: Frame2D, static: StaticResult) -> list[float]:
    ys, drifts = frame.elevations, []
    for level in range(1, frame.stories + 1):
        top = static.displacements[frame.node_at(0, level).id][0]
        bottom = static.displacements[frame.node_at(0, level - 1).id][0]
        drifts.append((top - bottom) / (ys[level] - ys[level - 1]))
    return drifts
