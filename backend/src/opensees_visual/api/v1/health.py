from typing import Annotated

from fastapi import APIRouter, Depends

from opensees_visual.api.dependencies import get_solver
from opensees_visual.schemas.responses import HealthOut
from opensees_visual.solver import StructuralSolver

router = APIRouter(prefix="/health", tags=["health"])


@router.get("", response_model=HealthOut)
def health(solver: Annotated[StructuralSolver, Depends(get_solver)]) -> HealthOut:
    return HealthOut(status="ok", solver_version=getattr(solver, "version", "desconocida"))
