"""Traducción de la entrada a parámetros de las normas peruanas y de vuelta a la respuesta."""

from opensees_visual.domain.model import SoilProfile
from opensees_visual.domain.norms import e030
from opensees_visual.domain.norms.modal_spectral import SpectralResult
from opensees_visual.domain.norms.spectrum import scale_to_spectrum
from opensees_visual.records import GroundMotion
from opensees_visual.schemas.requests import SeismicIn
from opensees_visual.schemas.responses import SeismicOut, SpectralOut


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


IRREGULARITY_LABEL = {
    ("soft", "irregular"): "Irregularidad de rigidez (piso blando) · Ia 0.75",
    ("soft", "extreme"): "Irregularidad extrema de rigidez · Ia 0.50",
    ("torsion", "irregular"): "Irregularidad torsional · Ip 0.75",
    ("torsion", "extreme"): "Irregularidad torsional extrema · Ip 0.60",
}


def story_stiffness(forces: list[float], story_displacements: list[float]) -> list[float]:
    """Rigidez lateral de entrepiso Ki = Vi / Δi (Tabla N° 8), con Vi el cortante del entrepiso."""
    shears = [sum(forces[j:]) for j in range(len(forces))]
    return [v / d if abs(d) > 1e-12 else float("inf") for v, d in zip(shears, story_displacements, strict=True)]


def spectral_out(sp: SpectralResult, factor: float) -> SpectralOut:
    return SpectralOut(
        modes_used=sp.modes_used,
        mass_ratio=sp.mass_ratio,
        periods=list(sp.periods),
        base_shear=sp.base_shear,
        min_fraction=sp.min_fraction,
        scale_factor=sp.scale_factor,
        story_shears=list(sp.story_shears),
        drifts=[factor * d for d in sp.drifts],
        edge_drifts=[factor * d for d in sp.edge_drifts],
        displacements_mm=[1000 * factor * u for u in sp.displacements],
        max_drift=factor * max(sp.edge_drifts, default=0.0),
    )


def seismic_out(
    d: e030.SeismicDesign,
    direction: str | None = None,
    *,
    height: float,
    irregularities: list[tuple[str, str]] = (),
    stiffness: list[float] = (),
    spectral: SpectralResult | None = None,
) -> SeismicOut:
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
        Ia=d.Ia,
        Ip=d.Ip,
        R=d.R,
        T=d.T,
        C=d.C,
        k=d.k,
        coefficient=d.coefficient,
        weight=d.weight,
        base_shear=d.base_shear,
        inelastic_factor=d.inelastic_factor,
        height=height,
        empirical_period=height / p.system.CT,
        irregularities=[IRREGULARITY_LABEL[i] for i in irregularities if i[1] != "regular"],
        static_allowed=e030.static_allowed(p.zone, d.regular, height),
        story_stiffness=[k if k != float("inf") else 0.0 for k in stiffness],
        spectral=spectral_out(spectral, d.inelastic_factor) if spectral else None,
        direction=direction,
    )
