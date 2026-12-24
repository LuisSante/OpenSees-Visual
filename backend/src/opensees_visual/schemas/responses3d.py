"""Respuesta de POST /api/v1/analyses3d."""

from typing import Literal

from pydantic import BaseModel

from .responses import CheckOut, FootingGeometryOut, SeismicOut, SoilOut

Vec6 = list[float]  # [ux, uy, uz, rx, ry, rz]


class Node3DOut(BaseModel):
    id: int
    x: float
    y: float
    z: float
    level: int
    is_support: bool


class Element3DOut(BaseModel):
    id: int
    kind: Literal["column", "beam_x", "beam_y"]
    node_i: int
    node_j: int
    story: int
    length: float
    b: float
    h: float


class DiaphragmOut(BaseModel):
    level: int
    x: float
    y: float
    z: float
    mass: float


class Model3DOut(BaseModel):
    nodes: list[Node3DOut]
    elements: list[Element3DOut]
    diaphragms: list[DiaphragmOut]
    elevations: list[float]
    bays_x: int
    bays_y: int
    span_x: float
    span_y: float
    soil: SoilOut
    footing: FootingGeometryOut


class Member3DOut(BaseModel):
    id: int
    axial: float
    moment_strong: float
    moment_weak: float
    torsion: float
    utilization: float


class Footing3DOut(BaseModel):
    node_id: int
    axial: float
    max_pressure: float
    min_pressure: float
    settlement_mm: float
    ok: bool


class StoryDriftOut(BaseModel):
    level: int
    center: float
    max_edge: float
    min_edge: float
    rotation: float
    torsion_ratio: float


class Static3DOut(BaseModel):
    lateral_kind: Literal["wind", "seismic", "none"]
    lateral_label: str
    direction: Literal["x", "y"]
    story_forces: list[float]
    displacements: dict[int, Vec6]
    members: list[Member3DOut]
    footings: list[Footing3DOut]
    drifts: list[StoryDriftOut]


class Mode3DOut(BaseModel):
    number: int
    period: float
    frequency: float
    dominant: Literal["x", "y", "torsion"]
    participation: list[float]  # razón de masa efectiva [X, Y, giro Z]
    shape: dict[int, list[float]]  # traslaciones [ux, uy, uz] normalizadas a 1


class TimeHistory3DOut(BaseModel):
    record_key: str
    record_name: str
    pga: float
    record_scale: float
    target_sa: float
    direction: Literal["x", "y"]
    levels: list[int]
    times: list[float]
    floors: list[list[list[float]]]  # [cuadro][nivel] = [ux, uy, rz] en el centro de masa
    roof_displacement_mm: list[float]  # en la dirección del sismo
    roof_rotation_mrad: list[float]
    base_shear: list[float]
    ground_acceleration: list[float]
    max_roof_displacement_mm: float
    max_roof_rotation_mrad: float
    max_base_shear: float


class Summary3DOut(BaseModel):
    roof_displacement_mm: float
    max_drift: float  # inelástica para sismo
    drift_factor: float
    torsion_ratio: float
    base_shear: float
    total_weight: float
    max_utilization: float
    max_bearing_pressure: float
    fundamental_period: float
    solver_version: str


class Analysis3DResponse(BaseModel):
    model: Model3DOut
    static: Static3DOut
    modes: list[Mode3DOut]
    time_history: TimeHistory3DOut | None
    seismic: SeismicOut | None
    checks: list[CheckOut]
    summary: Summary3DOut
