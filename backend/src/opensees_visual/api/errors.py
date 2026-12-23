"""Traducción de errores de la aplicación a respuestas HTTP."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from opensees_visual.errors import DomainError, NotFoundError, OpenSeesVisualError, SolverError

STATUS = {DomainError: 422, NotFoundError: 404, SolverError: 500}


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(OpenSeesVisualError)
    async def handle(_: Request, exc: OpenSeesVisualError) -> JSONResponse:
        status = next((code for cls, code in STATUS.items() if isinstance(exc, cls)), 500)
        return JSONResponse(status_code=status, content={"detail": str(exc), "type": type(exc).__name__})
