import pytest

from opensees_visual.domain.builders import BuildingSpec, FrameBuilder
from opensees_visual.domain.model import Concrete, RectangularSection


@pytest.fixture
def spec() -> BuildingSpec:
    """Edificio de referencia del piloto: 4 pisos, 3 vanos."""
    return BuildingSpec(
        stories=4,
        bays=3,
        span=6.0,
        story_height=3.0,
        first_story_height=3.5,
        concrete=Concrete(28),
        column_section=RectangularSection(0.40, 0.40),
        beam_section=RectangularSection(0.30, 0.50),
        gravity_load=25.0,
    )


@pytest.fixture
def frame(spec):
    return FrameBuilder().build(spec)
