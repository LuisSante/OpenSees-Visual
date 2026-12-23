"""Esfuerzos internos a lo largo de los elementos y utilización."""
from dataclasses import dataclass

from opensees_visual.domain.model import Frame2D
from opensees_visual.domain.results import LocalForces, StaticResult


def max_moment(forces: LocalForces, w: float, length: float) -> float:
    """|M| máximo con carga uniforme w en eje local y: M(x) = -Mi + Vi·x + w·x²/2."""
    _, vi, mi = forces[0], forces[1], forces[2]

    def moment(x: float) -> float:
        return -mi + vi * x + w * x * x / 2

    candidates = [0.0, length]
    if w:
        x0 = -vi / w
        if 0 < x0 < length:
            candidates.append(x0)
    return max(abs(moment(x)) for x in candidates)


@dataclass(frozen=True, slots=True)
class MemberResponse:
    element_id: int
    forces: LocalForces
    max_moment: float
    stress: float           # σ = |N|/A + |M|max/S [kPa]
    utilization: float      # σ / σ_adm


def member_responses(frame: Frame2D, static: StaticResult) -> list[MemberResponse]:
    allowable = frame.material.allowable_stress_kpa
    out = []
    for e in frame.elements:
        f = static.element_forces[e.id]
        m = max_moment(f, e.distributed_load, frame.element_length(e))
        stress = abs(f[0]) / e.section.area + m / e.section.section_modulus
        out.append(MemberResponse(e.id, f, m, stress, stress / allowable))
    return out
