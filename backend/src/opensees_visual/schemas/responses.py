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
    profile: str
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
    record_scale: float  # factor aplicado al registro (escalamiento E.030 × factor adicional)
    target_sa: float  # Sa/g del espectro elástico E.030 (R = 1) en T1
    frame_dt: float
    node_ids: list[int]
    times: list[float]
    frames: list[list[Vec3]]
    roof_displacement_mm: list[float]
    base_shear: list[float]
    ground_acceleration: list[float]
    max_roof_displacement_mm: float
    max_base_shear: float


class SpectralOut(BaseModel):
    """Análisis dinámico modal espectral (E.030 art. 29) en la dirección de análisis."""

    modes_used: int
    mass_ratio: float  # suma de masas efectivas (la norma pide ≥ 0.90)
    periods: list[float]
    base_shear: float  # V dinámico [kN]
    min_fraction: float  # 0.80 regular / 0.90 irregular
    scale_factor: float  # factor para fuerzas de diseño si V dinámico < fracción·V estático
    story_shears: list[float]  # [kN]
    drifts: list[float]  # inelásticas, en el centro de masas
    edge_drifts: list[float]  # inelásticas, en el borde más exigido
    displacements_mm: list[float]  # inelásticos del centro de masas, por nivel
    max_drift: float


class SeismicOut(BaseModel):
    """Parámetros y resultado del análisis sísmico de la E.030 (estático equivalente y modal espectral)."""

    zone: int
    Z: float
    profile: str
    profile_label: str
    S: float
    TP: float
    TL: float
    use: str
    category: str
    U: float
    system: str
    R0: float
    Ia: float
    Ip: float
    R: float
    T: float
    C: float
    k: float
    coefficient: float  # Z·U·C·S/R con el mínimo C/R ≥ 0.11
    weight: float  # peso sísmico P [kN]
    base_shear: float  # V [kN]
    inelastic_factor: float  # 0.75·R (regular) u 0.85·R (irregular)
    height: float  # altura total hn [m]
    empirical_period: float  # hn / CT (art. 28.4.1), solo como referencia
    irregularities: list[str]  # irregularidades detectadas
    static_allowed: bool  # art. 28.1.2
    story_stiffness: list[float]  # Ki = Vi / Δi [kN/m] (Tabla N° 8)
    spectral: SpectralOut | None = None
    direction: Literal["x", "y"] | None = None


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
    max_drift: float  # inelástica para sismo (× 0.75R), elástica para viento
    drift_factor: float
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
    seismic: SeismicOut | None
    checks: list[CheckOut]
    summary: SummaryOut


class RecordOut(BaseModel):
    key: str
    name: str
    dt: float
    duration: float
    pga: float


class ZoneOut(BaseModel):
    zone: int
    Z: float


class UseOut(BaseModel):
    key: str
    label: str
    category: str
    U: float
    live: float  # sobrecarga E.020 [kPa]
    live_fraction: float  # fracción de CV en el peso sísmico


class SystemOut(BaseModel):
    key: str
    label: str
    R0: float


class CatalogOut(BaseModel):
    soils: list[SoilOut]
    records: list[RecordOut]
    zones: list[ZoneOut]
    uses: list[UseOut]
    systems: list[SystemOut]


class HealthOut(BaseModel):
    status: Literal["ok"]
    solver_version: str
