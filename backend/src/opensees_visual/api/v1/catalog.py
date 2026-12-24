from typing import Annotated

from fastapi import APIRouter, Depends

from opensees_visual.api.dependencies import get_records
from opensees_visual.domain.norms.e030 import SYSTEMS, USES, ZONE_FACTOR
from opensees_visual.domain.soil import SOILS
from opensees_visual.records import GroundMotionRepository
from opensees_visual.schemas.responses import CatalogOut, RecordOut, SoilOut, SystemOut, UseOut, ZoneOut

router = APIRouter(prefix="/catalog", tags=["catalog"])


@router.get("", response_model=CatalogOut, summary="Opciones disponibles (suelos, registros, parámetros E.030)")
def get_catalog(records: Annotated[GroundMotionRepository, Depends(get_records)]) -> CatalogOut:
    return CatalogOut(
        soils=[
            SoilOut(
                key=s.key,
                name=s.name,
                color=s.color,
                profile=s.profile,
                shear_modulus=s.shear_modulus_kpa,
                allowable_bearing=s.allowable_bearing_kpa,
            )
            for s in SOILS.values()
        ],
        records=[RecordOut(key=m.key, name=m.name, dt=m.dt, duration=m.duration, pga=m.pga) for m in records.list()],
        zones=[ZoneOut(zone=z, Z=v) for z, v in sorted(ZONE_FACTOR.items())],
        uses=[
            UseOut(key=u.key, label=u.label, category=u.category, U=u.U, live=u.live_kpa, live_fraction=u.live_fraction)
            for u in USES.values()
        ],
        systems=[SystemOut(key=x.key, label=x.label, R0=x.R0) for x in SYSTEMS.values()],
    )
