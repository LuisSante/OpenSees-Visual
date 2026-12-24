"""Cuerpo de POST /api/v1/analyses. Todos los campos tienen valores por defecto razonables."""

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

SoilKey = Literal["rigid", "rock", "stiff", "medium", "soft"]
UseKey = Literal["vivienda", "oficinas", "comercio", "educacion"]
SystemKey = Literal["porticos", "dual", "muros", "mdl"]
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
    column: SectionIn = SectionIn(b=0.60, h=0.60)
    beam: SectionIn = SectionIn(b=0.30, h=0.60)
    overrides: dict[int, SectionIn] = Field(default_factory=dict, description="sección por id de elemento")


class WindIn(_In):
    speed: float = Field(75.0, ge=75, le=250, description="velocidad de diseño a 10 m [km/h], mínimo 75 (E.020)")


class SeismicIn(_In):
    """Parámetros de la E.030. El perfil de suelo S0–S3 sale del suelo elegido en cimentación."""

    zone: Literal[1, 2, 3, 4] = Field(4, description="zona sísmica (Tabla N° 1)")
    system: SystemKey = Field("porticos", description="sistema estructural de concreto armado (Tabla N° 7)")


class LoadsIn(_In):
    use: UseKey = Field("vivienda", description="uso: fija U (E.030) y la sobrecarga por defecto (E.020)")
    dead: float = Field(4.0, ge=0, le=30, description="carga muerta de losa CM [kPa]")
    live: float | None = Field(None, ge=0, le=30, description="carga viva CV [kPa]; vacío = la de la E.020 para el uso")
    tributary_width: float = Field(5.0, gt=0, le=20, description="ancho tributario del pórtico [m]")
    lateral: LateralKind = "seismic"
    wind: WindIn = WindIn()
    seismic: SeismicIn = SeismicIn()


class FoundationIn(_In):
    soil: SoilKey = "stiff"
    footing_width: float = Field(2.5, ge=0.5, le=10, description="B, en el plano del pórtico [m]")
    footing_length: float = Field(2.5, ge=0.5, le=10, description="L, perpendicular al pórtico [m]")


class TimeHistoryIn(_In):
    enabled: bool = True
    record: str = "tabas_fn"
    scale: float = Field(1.0, gt=0, le=3, description="factor adicional sobre el escalamiento al espectro E.030")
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
