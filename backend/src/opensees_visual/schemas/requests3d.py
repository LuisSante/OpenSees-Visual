"""Cuerpo de POST /api/v1/analyses3d (prototipo espacial). Valores por defecto razonables."""

from typing import Literal

from pydantic import Field

from .requests import ExposureKey, FoundationIn, LateralKind, MaterialIn, SectionIn, TimeHistoryIn, _In


class Geometry3DIn(_In):
    stories: int = Field(5, ge=1, le=20)
    bays_x: int = Field(3, ge=1, le=8)
    bays_y: int = Field(2, ge=1, le=8)
    span_x: float = Field(6.0, gt=0, le=15, description="luz de vano en X [m]")
    span_y: float = Field(5.0, gt=0, le=15, description="luz de vano en Y [m]")
    story_height: float = Field(3.0, gt=0, le=10, description="altura de pisos típicos [m]")
    first_story_height: float = Field(3.5, gt=0, le=10, description="altura del primer piso [m]")


class Sections3DIn(_In):
    column: SectionIn = SectionIn(b=0.50, h=0.50)
    beam: SectionIn = SectionIn(b=0.30, h=0.55)


class Loads3DIn(_In):
    floor: float = Field(5.0, ge=0, le=30, description="carga de losa [kPa]")
    mass_eccentricity: float = Field(0.0, ge=-0.3, le=0.3, description="centro de masa desplazado en X [fracción]")
    lateral: LateralKind = "seismic"
    direction: Literal["x", "y"] = "y"
    wind_speed: float = Field(35.0, ge=0, le=90, description="[m/s]")
    exposure: ExposureKey = "suburban"
    cs: float = Field(0.12, ge=0, le=1.5, description="coeficiente sísmico")


class TimeHistory3DIn(TimeHistoryIn):
    direction: Literal["x", "y"] = "y"


class Analysis3DRequest(_In):
    geometry: Geometry3DIn = Geometry3DIn()
    material: MaterialIn = MaterialIn()
    sections: Sections3DIn = Sections3DIn()
    loads: Loads3DIn = Loads3DIn()
    foundation: FoundationIn = FoundationIn(soil="stiff", footing_width=2.5, footing_length=2.5)
    modes: int = Field(6, ge=2, le=12)
    time_history: TimeHistory3DIn = TimeHistory3DIn()
