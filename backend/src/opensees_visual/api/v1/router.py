from fastapi import APIRouter

from . import analyses, analyses3d, catalog, health

router = APIRouter(prefix="/api/v1")
router.include_router(health.router)
router.include_router(catalog.router)
router.include_router(analyses.router)
router.include_router(analyses3d.router)
