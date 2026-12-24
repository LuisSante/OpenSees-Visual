from typing import Annotated

from fastapi import APIRouter, Depends

from opensees_visual.api.dependencies import get_records
from opensees_visual.domain.loads import EXPOSURE_ALPHA
from opensees_visual.domain.loads.intensity import INTENSITY_LEVELS
from opensees_visual.domain.soil import SOILS
from opensees_visual.records import GroundMotionRepository
from opensees_visual.schemas.responses import CatalogOut, ExposureOut, IntensityOut, RecordOut, SoilOut

router = APIRouter(prefix="/catalog", tags=["catalog"])
EXPOSURE_LABELS = {"open": "Abierto (campo)", "suburban": "Suburbano", "urban": "Urbano denso"}


@router.get("", response_model=CatalogOut, summary="Opciones disponibles (suelos, exposiciones, registros)")
def get_catalog(records: Annotated[GroundMotionRepository, Depends(get_records)]) -> CatalogOut:
    return CatalogOut(
        soils=[
            SoilOut(
                key=s.key,
                name=s.name,
                color=s.color,
                shear_modulus=s.shear_modulus_kpa,
                allowable_bearing=s.allowable_bearing_kpa,
            )
            for s in SOILS.values()
        ],
        exposures=[ExposureOut(key=k, label=EXPOSURE_LABELS[k], alpha=a) for k, a in EXPOSURE_ALPHA.items()],
        records=[RecordOut(key=m.key, name=m.name, dt=m.dt, duration=m.duration, pga=m.pga) for m in records.list()],
        intensities=[IntensityOut(mmi=i.mmi, roman=i.roman, label=i.label, pga=i.pga) for i in INTENSITY_LEVELS],
    )
