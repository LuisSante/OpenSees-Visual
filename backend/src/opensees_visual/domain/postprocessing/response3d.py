"""Respuesta del pórtico espacial: esfuerzos en elementos, derivas con torsión y presiones en zapatas."""

from dataclasses import dataclass

from opensees_visual.domain.model import Footing, Frame3D, SoilProfile
from opensees_visual.domain.results import Static3DResult

from .members import max_moment


@dataclass(frozen=True, slots=True)
class Member3DResponse:
    element_id: int
    axial: float  # [kN], tracción positiva, en el nudo i
    moment_strong: float  # |M| máximo alrededor del eje fuerte [kN·m]
    moment_weak: float  # |M| máximo alrededor del eje débil [kN·m]
    torsion: float  # [kN·m]
    stress: float  # σ = |N|/A + |Mfuerte|/S + |Mdébil|/S' [kPa]
    utilization: float


def member_responses_3d(frame: Frame3D, static: Static3DResult) -> list[Member3DResponse]:
    """Fuerzas locales de OpenSees: (N, Vy, Vz, T, My, Mz) en i y luego en j.

    La flexión fuerte es alrededor del eje local z (Mz), con la carga de losa en el eje local y.
    """
    allowable = frame.material.allowable_stress_kpa
    out = []
    for e in frame.elements:
        f = static.element_forces[e.id]
        length = frame.element_length(e)
        strong = max_moment((f[0], f[1], f[5]), -e.distributed_load, length)
        weak = max(abs(f[4]), abs(f[10]))
        s = e.section
        stress = abs(f[0]) / s.area + strong / s.section_modulus + weak / s.section_modulus_weak
        out.append(Member3DResponse(e.id, -f[0], strong, weak, abs(f[3]), stress, stress / allowable))
    return out


@dataclass(frozen=True, slots=True)
class StoryDrift3D:
    level: int
    center: float  # deriva del centro de masa en la dirección de la carga
    max_edge: float  # mayor deriva entre las columnas de esquina (incluye torsión)
    min_edge: float  # deriva simultánea en el extremo opuesto
    rotation: float  # giro del piso [rad]

    @property
    def torsion_ratio(self) -> float:
        """Δmáx / Δprom (E.030, Tabla N° 9): Δprom promedia el extremo más desplazado y el opuesto."""
        average = (self.max_edge + self.min_edge) / 2
        return self.max_edge / average if average > 1e-12 else 1.0


def story_drifts_3d(frame: Frame3D, static: Static3DResult, direction: str) -> list[StoryDrift3D]:
    comp = 0 if direction == "x" else 1
    z, out = frame.elevations, []
    for k in range(1, frame.stories + 1):
        h = z[k] - z[k - 1]
        below = static.diaphragm_displacements.get(k - 1)
        top = static.diaphragm_displacements[k]
        center = abs(top[comp] - (below[comp] if below else _mean_base(frame, static, comp))) / h
        edges = [
            abs(
                static.displacements[frame.node_at(ix, iy, k).id][comp]
                - static.displacements[frame.node_at(ix, iy, k - 1).id][comp]
            )
            / h
            for ix, iy in frame.corner_columns
        ]
        rotation = top[5] - (below[5] if below else 0.0)
        out.append(StoryDrift3D(k, center, max(edges), min(edges), rotation))
    return out


def _mean_base(frame: Frame3D, static: Static3DResult, comp: int) -> float:
    return sum(static.displacements[n.id][comp] for n in frame.base_nodes) / len(frame.base_nodes)


@dataclass(frozen=True, slots=True)
class Footing3DResponse:
    node_id: int
    x: float
    y: float
    axial: float  # [kN] compresión positiva
    shear_x: float
    shear_y: float
    moment_x: float
    moment_y: float
    max_pressure: float  # q = N/A + |Mx|/Sx + |My|/Sy [kPa]
    min_pressure: float
    settlement_mm: float
    ok: bool


def footing_responses_3d(
    frame: Frame3D, static: Static3DResult, footing: Footing, soil: SoilProfile
) -> list[Footing3DResponse]:
    B, L = footing.width, footing.length  # B en X, L en Y
    area, s_about_x, s_about_y = B * L, B * L**2 / 6, L * B**2 / 6
    out = []
    for n in frame.base_nodes:
        fx, fy, fz, mx, my, _ = static.support_reactions[n.id]
        bending = abs(mx) / s_about_x + abs(my) / s_about_y
        qmax = fz / area + bending
        out.append(
            Footing3DResponse(
                node_id=n.id,
                x=n.x,
                y=n.y,
                axial=fz,
                shear_x=-fx,
                shear_y=-fy,
                moment_x=mx,
                moment_y=my,
                max_pressure=qmax,
                min_pressure=fz / area - bending,
                settlement_mm=-1000 * static.displacements[n.id][2],
                ok=soil.allowable_bearing_kpa is None or qmax <= soil.allowable_bearing_kpa,
            )
        )
    return out
