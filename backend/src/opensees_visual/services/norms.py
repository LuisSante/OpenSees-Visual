"""Traducción de la entrada a parámetros de las normas peruanas y de vuelta a la respuesta."""

from opensees_visual.domain.model import SoilProfile
from opensees_visual.domain.norms import e030
from opensees_visual.domain.norms.spectrum import scale_to_spectrum
from opensees_visual.records import GroundMotion
from opensees_visual.schemas.requests import SeismicIn
from opensees_visual.schemas.responses import SeismicOut


def seismic_parameters(seismic: SeismicIn, use: str, soil: SoilProfile) -> e030.SeismicParameters:
    return e030.SeismicParameters(seismic.zone, soil.profile, e030.USES[use], e030.SYSTEMS[seismic.system])


def live_load(use: str, live: float | None) -> float:
    """Carga viva pedida o, si no se indica, la sobrecarga de la E.020 para el uso."""
    return e030.USES[use].live_kpa if live is None else live


def seismic_weight_load(use: str, dead: float, live: float) -> float:
    """Carga por m² que entra al peso sísmico: CM + %CV según la categoría (E.030, art. 26)."""
    return dead + e030.USES[use].live_fraction * live


def record_scale(
    motion: GroundMotion, duration: float, params: e030.SeismicParameters, T1: float, extra: float
) -> tuple[float, float]:
    """Factor sobre el registro para cumplir el espectro elástico E.030 (R = 1) entre 0.2·T1 y 1.5·T1."""
    steps = min(len(motion.accelerations), int(round(duration / motion.dt)))
    segment = motion.accelerations[:steps]
    factor = scale_to_spectrum(segment, motion.dt, T1, params.spectral_acceleration)
    return factor * extra, params.spectral_acceleration(T1)


def seismic_out(d: e030.SeismicDesign, direction: str | None = None) -> SeismicOut:
    p = d.params
    return SeismicOut(
        zone=p.zone,
        Z=p.Z,
        profile=p.profile,
        profile_label=e030.PROFILE_LABEL[p.profile],
        S=p.S,
        TP=p.TP,
        TL=p.TL,
        use=p.use.label,
        category=p.use.category,
        U=p.U,
        system=p.system.label,
        R0=p.system.R0,
        Ip=d.Ip,
        R=d.R,
        T=d.T,
        C=d.C,
        k=d.k,
        coefficient=d.coefficient,
        weight=d.weight,
        base_shear=d.base_shear,
        inelastic_factor=d.inelastic_factor,
        direction=direction,
    )
