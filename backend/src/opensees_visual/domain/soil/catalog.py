"""Suelos típicos clasificados según la E.030 (Tabla N° 2, por Vs): G = ρ·Vs² [kPa] y q_adm [kPa].

La capacidad admisible es referencial: la E.050 exige obtenerla de un estudio de mecánica de suelos.
"""

from opensees_visual.domain.model import SoilProfile
from opensees_visual.errors import NotFoundError

SOILS: dict[str, SoilProfile] = {
    s.key: s
    for s in (
        SoilProfile("rigid", "Empotrado (S0 roca dura, sin interacción)", None, 0.30, None, "#d0d5dd", "S0"),
        SoilProfile("rock", "S1 roca o suelo muy rígido (Vs≈760 m/s)", 1.2e6, 0.25, 1000.0, "#98a2b3", "S1"),
        SoilProfile("stiff", "S2 grava densa (Vs≈400 m/s)", 3.2e5, 0.30, 300.0, "#c4a77d", "S2"),
        SoilProfile("medium", "S2 arena media / arcilla firme (Vs≈250 m/s)", 1.2e5, 0.35, 150.0, "#d9b98b", "S2"),
        SoilProfile("soft", "S3 arcilla blanda (Vs≈130 m/s)", 3.0e4, 0.45, 60.0, "#a3b18a", "S3"),
    )
}


def get_soil(key: str) -> SoilProfile:
    try:
        return SOILS[key]
    except KeyError as exc:
        raise NotFoundError(f"Suelo desconocido: {key}") from exc
