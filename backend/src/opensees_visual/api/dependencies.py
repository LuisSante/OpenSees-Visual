"""Inyección de dependencias: aquí se elige la implementación concreta de cada puerto."""

from functools import lru_cache
from typing import Annotated

from fastapi import Depends

from opensees_visual.config import get_settings
from opensees_visual.records import FileGroundMotionRepository, GroundMotionRepository
from opensees_visual.services import Analysis3DService, AnalysisService
from opensees_visual.solver import StructuralSolver
from opensees_visual.solver.opensees import OpenSeesSolver


@lru_cache
def get_solver() -> StructuralSolver:
    return OpenSeesSolver(get_settings().opensees_dir)


@lru_cache
def get_records() -> GroundMotionRepository:
    return FileGroundMotionRepository(get_settings().records_dir)


def get_analysis_service(
    solver: Annotated[StructuralSolver, Depends(get_solver)],
    records: Annotated[GroundMotionRepository, Depends(get_records)],
) -> AnalysisService:
    return AnalysisService(solver, records)


def get_analysis3d_service(
    solver: Annotated[StructuralSolver, Depends(get_solver)],
    records: Annotated[GroundMotionRepository, Depends(get_records)],
) -> Analysis3DService:
    return Analysis3DService(solver, records)  # type: ignore[arg-type]  # OpenSeesSolver implementa ambos puertos
