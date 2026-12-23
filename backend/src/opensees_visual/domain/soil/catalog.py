"""Perfiles de suelo típicos: G = ρ·Vs² [kPa], capacidad admisible q_adm [kPa]."""

from opensees_visual.domain.model import SoilProfile
from opensees_visual.errors import NotFoundError

SOILS: dict[str, SoilProfile] = {
    s.key: s
    for s in (
        SoilProfile("rigid", "Empotrado (sin suelo)", None, 0.30, None, "#d0d5dd"),
        SoilProfile("rock", "Roca (Vs≈760 m/s)", 1.2e6, 0.25, 1000.0, "#98a2b3"),
        SoilProfile("stiff", "Suelo firme / grava densa (Vs≈400 m/s)", 3.2e5, 0.30, 300.0, "#c4a77d"),
        SoilProfile("medium", "Arena media / arcilla firme (Vs≈250 m/s)", 1.2e5, 0.35, 150.0, "#d9b98b"),
        SoilProfile("soft", "Arcilla blanda (Vs≈130 m/s)", 3.0e4, 0.45, 60.0, "#a3b18a"),
    )
}


def get_soil(key: str) -> SoilProfile:
    try:
        return SOILS[key]
    except KeyError as exc:
        raise NotFoundError(f"Suelo desconocido: {key}") from exc
