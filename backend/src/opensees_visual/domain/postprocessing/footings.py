"""Presiones de contacto y movimientos de cada zapata."""

from dataclasses import dataclass

from opensees_visual.domain.model import Footing, Frame2D, SoilProfile
from opensees_visual.domain.results import StaticResult


@dataclass(frozen=True, slots=True)
class FootingResponse:
    node_id: int
    x: float
    shear: float  # [kN]
    axial: float  # [kN] compresión positiva
    moment: float  # [kN·m]
    max_pressure: float  # [kPa]
    min_pressure: float  # [kPa] (negativa = despegue)
    settlement_mm: float
    rotation: float  # [rad]
    ok: bool


def footing_responses(
    frame: Frame2D, static: StaticResult, footing: Footing, soil: SoilProfile
) -> list[FootingResponse]:
    out = []
    for node in frame.base_nodes:
        fx, fy, mz = static.support_reactions[node.id]
        q_axial, q_bending = fy / footing.area, abs(mz) / footing.section_modulus
        u = static.displacements[node.id]
        qmax = q_axial + q_bending
        out.append(
            FootingResponse(
                node_id=node.id,
                x=node.x,
                shear=-fx,
                axial=fy,
                moment=mz,
                max_pressure=qmax,
                min_pressure=q_axial - q_bending,
                settlement_mm=-1000 * u[1],
                rotation=u[2],
                ok=soil.allowable_bearing_kpa is None or qmax <= soil.allowable_bearing_kpa,
            )
        )
    return out
