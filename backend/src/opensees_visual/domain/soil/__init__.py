from .base import FoundationModel
from .catalog import SOILS, get_soil
from .elastic_halfspace import ElasticHalfSpace
from .fixed import FixedBase


def foundation_model_for(soil) -> FoundationModel:
    """Elige el modelo de cimentación adecuado para el suelo."""
    return FixedBase() if soil.is_rigid else ElasticHalfSpace()


__all__ = ["SOILS", "ElasticHalfSpace", "FixedBase", "FoundationModel", "foundation_model_for", "get_soil"]
