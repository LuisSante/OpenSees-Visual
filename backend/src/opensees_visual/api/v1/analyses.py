from typing import Annotated

from fastapi import APIRouter, Depends

from opensees_visual.api.dependencies import get_analysis_service
from opensees_visual.schemas.requests import AnalysisRequest
from opensees_visual.schemas.responses import AnalysisResponse
from opensees_visual.services import AnalysisService

router = APIRouter(prefix="/analyses", tags=["analyses"])


@router.post("", response_model=AnalysisResponse, summary="Analizar un edificio")
def create_analysis(
    request: AnalysisRequest, service: Annotated[AnalysisService, Depends(get_analysis_service)]
) -> AnalysisResponse:
    # función síncrona: FastAPI la ejecuta en un hilo y no bloquea el event loop
    return service.analyze(request)
