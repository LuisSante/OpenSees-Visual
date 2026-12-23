from fastapi import APIRouter

from . import analyses, catalog, health

router = APIRouter(prefix="/api/v1")
router.include_router(health.router)
router.include_router(catalog.router)
router.include_router(analyses.router)
