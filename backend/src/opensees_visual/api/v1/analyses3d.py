from typing import Annotated

from fastapi import APIRouter, Depends

from opensees_visual.api.dependencies import get_analysis3d_service
from opensees_visual.schemas.requests3d import Analysis3DRequest
from opensees_visual.schemas.responses3d import Analysis3DResponse
from opensees_visual.services import Analysis3DService

router = APIRouter(prefix="/analyses3d", tags=["analyses3d"])


@router.post("", response_model=Analysis3DResponse, summary="Analizar un edificio en 3D (prototipo)")
def create_analysis_3d(
    request: Analysis3DRequest, service: Annotated[Analysis3DService, Depends(get_analysis3d_service)]
) -> Analysis3DResponse:
    return service.analyze(request)
