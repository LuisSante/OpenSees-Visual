"""Cuerpo de POST /api/v1/analyses. Todos los campos tienen valores por defecto razonables."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SoilKey = Literal["rigid", "rock", "stiff", "medium", "soft"]
ExposureKey = Literal["open", "suburban", "urban"]
LateralKind = Literal["wind", "seismic", "none"]


class _In(BaseModel):
    model_config = ConfigDict(extra="forbid")


class SectionIn(_In):
    b: float = Field(gt=0, le=3, description="ancho [m]")
    h: float = Field(gt=0, le=3, description="peralte [m]")


class GeometryIn(_In):
    stories: int = Field(4, ge=1, le=20)
    bays: int = Field(3, ge=1, le=10)
    span: float = Field(6.0, gt=0, le=20, description="luz de vano [m]")
    story_height: float = Field(3.0, gt=0, le=10, description="altura de pisos típicos [m]")
    first_story_height: float = Field(3.5, gt=0, le=10, description="altura del primer piso [m]")


class MaterialIn(_In):
    fc: float = Field(28.0, ge=10, le=80, description="f'c del concreto [MPa]")


class SectionsIn(_In):
    column: SectionIn = SectionIn(b=0.40, h=0.40)
    beam: SectionIn = SectionIn(b=0.30, h=0.50)
    overrides: dict[int, SectionIn] = Field(default_factory=dict, description="sección por id de elemento")


class WindIn(_In):
    speed: float = Field(35.0, ge=0, le=90, description="velocidad básica [m/s]")
    exposure: ExposureKey = "suburban"
    facade_width: float = Field(6.0, gt=0, le=40, description="ancho tributario de fachada [m]")


class SeismicStaticIn(_In):
    cs: float = Field(0.15, ge=0, le=1.5, description="coeficiente sísmico")


class LoadsIn(_In):
    gravity: float = Field(25.0, ge=0, le=200, description="carga uniforme sobre vigas [kN/m]")
    lateral: LateralKind = "wind"
    wind: WindIn = WindIn()
    seismic: SeismicStaticIn = SeismicStaticIn()


class FoundationIn(_In):
    soil: SoilKey = "medium"
    footing_width: float = Field(2.0, ge=0.5, le=10, description="B, en el plano del pórtico [m]")
    footing_length: float = Field(2.0, ge=0.5, le=10, description="L, perpendicular al pórtico [m]")


class TimeHistoryIn(_In):
    enabled: bool = True
    record: str = "tabas_fn"
    scale: float = Field(0.3, gt=0, le=3)
    pga: float | None = Field(None, gt=0, le=2, description="PGA objetivo [g]; si se indica, reemplaza a scale")
    duration: float = Field(20.0, gt=0, le=60, description="[s]")
    damping: float = Field(0.05, ge=0, le=0.3, description="ξ de Rayleigh")


class DynamicsIn(_In):
    modes: int = Field(3, ge=0, le=10)
    time_history: TimeHistoryIn = TimeHistoryIn()


class AnalysisRequest(_In):
    geometry: GeometryIn = GeometryIn()
    material: MaterialIn = MaterialIn()
    sections: SectionsIn = SectionsIn()
    loads: LoadsIn = LoadsIn()
    foundation: FoundationIn = FoundationIn()
    dynamics: DynamicsIn = DynamicsIn()
