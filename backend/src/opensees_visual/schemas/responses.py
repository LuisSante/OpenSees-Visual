"""Respuestas de la API."""

from typing import Literal

from pydantic import BaseModel

Vec3 = list[float]  # [ux, uy, rz]
Forces6 = list[float]  # [Ni, Vi, Mi, Nj, Vj, Mj] en ejes locales


class NodeOut(BaseModel):
    id: int
    x: float
    y: float
    level: int
    is_support: bool


class SectionOut(BaseModel):
    b: float
    h: float
    area: float
    inertia: float
    section_modulus: float


class ElementOut(BaseModel):
    id: int
    kind: Literal["column", "beam"]
    node_i: int
    node_j: int
    story: int
    length: float
    section: SectionOut
    distributed_load: float
    flexural_rigidity: float
    overridden: bool


class SoilOut(BaseModel):
    key: str
    name: str
    color: str
    shear_modulus: float | None
    allowable_bearing: float | None


class SpringsOut(BaseModel):
    horizontal: float
    vertical: float
    rocking: float


class FootingGeometryOut(BaseModel):
    width: float
    length: float


class ModelOut(BaseModel):
    nodes: list[NodeOut]
    elements: list[ElementOut]
    elevations: list[float]
    span: float
    bays: int
    elastic_modulus_mpa: float
    soil: SoilOut
    footing: FootingGeometryOut
    springs: SpringsOut | None


class StoryForceOut(BaseModel):
    level: int
    elevation: float
    force: float
    pressure: float | None


class MemberOut(BaseModel):
    id: int
    forces: Forces6
    max_moment: float
    stress: float
    utilization: float


class FootingOut(BaseModel):
    node_id: int
    x: float
    shear: float
    axial: float
    moment: float
    max_pressure: float
    min_pressure: float
    settlement_mm: float
    rotation: float
    ok: bool


class StaticOut(BaseModel):
    lateral_kind: Literal["wind", "seismic", "none"]
    lateral_label: str
    story_forces: list[StoryForceOut]
    displacements: dict[int, Vec3]
    members: list[MemberOut]
    footings: list[FootingOut]
    drifts: list[float]


class ModeOut(BaseModel):
    number: int
    period: float
    frequency: float
    shape: dict[int, Vec3]


class TimeHistoryOut(BaseModel):
    record_key: str
    record_name: str
    pga: float
    frame_dt: float
    node_ids: list[int]
    times: list[float]
    frames: list[list[Vec3]]
    roof_displacement_mm: list[float]
    base_shear: list[float]
    ground_acceleration: list[float]
    max_roof_displacement_mm: float
    max_base_shear: float


class CheckOut(BaseModel):
    key: str
    label: str
    value: float
    limit: float | None
    unit: str
    status: Literal["ok", "warn", "fail", "na"]
    detail: str


class SummaryOut(BaseModel):
    roof_displacement_mm: float
    max_drift: float
    base_shear: float
    total_weight: float
    max_utilization: float
    max_bearing_pressure: float
    fundamental_period: float | None
    solver_version: str


class AnalysisResponse(BaseModel):
    model: ModelOut
    static: StaticOut
    modes: list[ModeOut]
    time_history: TimeHistoryOut | None
    checks: list[CheckOut]
    summary: SummaryOut


class ExposureOut(BaseModel):
    key: str
    label: str
    alpha: float


class RecordOut(BaseModel):
    key: str
    name: str
    dt: float
    duration: float
    pga: float


class IntensityOut(BaseModel):
    mmi: int
    roman: str
    label: str
    pga: float


class CatalogOut(BaseModel):
    soils: list[SoilOut]
    exposures: list[ExposureOut]
    records: list[RecordOut]
    intensities: list[IntensityOut]


class HealthOut(BaseModel):
    status: Literal["ok"]
    solver_version: str
