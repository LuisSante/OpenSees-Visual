"""Punto de entrada: `uvicorn opensees_visual.main:app --app-dir src`."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from opensees_visual import __version__
from opensees_visual.api.errors import register_error_handlers
from opensees_visual.api.v1.router import router as v1_router
from opensees_visual.config import Settings, get_settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(
        title="OpenSees Visual API",
        version=__version__,
        description="Análisis de pórticos 2D de concreto sobre suelo con OpenSees: estático, modal y sísmico.",
    )
    app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["*"],
                       allow_headers=["*"])
    register_error_handlers(app)
    app.include_router(v1_router)
    return app


app = create_app()
