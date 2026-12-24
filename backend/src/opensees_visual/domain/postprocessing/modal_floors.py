"""Reducción de los modos del motor a modos por nivel para el análisis modal espectral."""

from collections import defaultdict

from opensees_visual.domain.model import Frame2D, Frame3D
from opensees_visual.domain.norms.modal_spectral import FloorMode
from opensees_visual.domain.results import Modal3DResult, ModalResult


def floor_modes_2d(frame: Frame2D, modal: ModalResult) -> list[FloorMode]:
    """Pórtico plano: masas nodales en X e Y; φ de cada nivel = promedio ponderado por masa de sus nudos."""
    mass = {m.node_id: m.mass for m in frame.masses}
    total = sum(mass.values())
    by_level: dict[int, list[int]] = defaultdict(list)
    for n in frame.nodes:
        by_level[n.level].append(n.id)
    out = []
    for mode in modal.modes:
        shape = mode.shape
        generalized = sum(m * (shape[i][0] ** 2 + shape[i][1] ** 2) for i, m in mass.items())
        if generalized <= 0:
            continue
        L = sum(m * shape[i][0] for i, m in mass.items())
        inertia = tuple(sum(mass.get(i, 0.0) * shape[i][0] for i in by_level[j]) for j in range(1, frame.stories + 1))
        center = [sum(shape[i][0] for i in by_level[0]) / len(by_level[0]) if 0 in shape else 0.0]
        for j in range(1, frame.stories + 1):
            mj = sum(mass.get(i, 0.0) for i in by_level[j])
            center.append(inertia[j - 1] / mj if mj else 0.0)
        out.append(FloorMode(mode.omega, L / generalized, L**2 / generalized / total, inertia, tuple(center)))
    return out


def floor_modes_3d(frame: Frame3D, modal: Modal3DResult, direction: str) -> list[FloorMode]:
    """Diafragma rígido: movimiento (ux, uy, rz) del centro de masas reconstruido desde un nudo del nivel."""
    comp = 0 if direction == "x" else 1
    out = []
    for mode in modal.modes:
        shape = mode.shape
        floors = []
        for d in frame.diaphragms:
            node = frame.node_at(0, 0, d.level)
            ux, uy, rz = shape[node.id][0], shape[node.id][1], shape[node.id][5]
            floors.append((d, ux + rz * (node.y - d.y), uy - rz * (node.x - d.x), rz))
        floors.sort(key=lambda f: f[0].level)
        generalized = sum(d.mass * (ux**2 + uy**2) + d.rotational_inertia * rz**2 for d, ux, uy, rz in floors)
        if generalized <= 0:
            continue
        L = sum(d.mass * (ux if comp == 0 else uy) for d, ux, uy, _ in floors)
        inertia = tuple(d.mass * (ux if comp == 0 else uy) for d, ux, uy, _ in floors)
        base = sum(shape[n.id][comp] for n in frame.base_nodes) / len(frame.base_nodes)
        center = (base, *(ux if comp == 0 else uy for _, ux, uy, _ in floors))
        edges = tuple(
            tuple(shape[frame.node_at(ix, iy, k).id][comp] for k in range(frame.stories + 1))
            for ix, iy in frame.corner_columns
        )
        out.append(FloorMode(mode.omega, L / generalized, mode.participation[comp], inertia, center, edges))
    return out
