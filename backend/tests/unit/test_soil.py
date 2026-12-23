import pytest

from opensees_visual.domain.model import Footing
from opensees_visual.domain.soil import ElasticHalfSpace, FixedBase, foundation_model_for, get_soil
from opensees_visual.errors import NotFoundError


def test_rigid_soil_uses_fixed_base():
    assert isinstance(foundation_model_for(get_soil("rigid")), FixedBase)
    assert FixedBase().springs(Footing(2, 2), get_soil("rigid")) is None


def test_softer_soil_gives_softer_springs():
    f = Footing(2, 2)
    stiff, soft = ElasticHalfSpace().springs(f, get_soil("stiff")), ElasticHalfSpace().springs(f, get_soil("soft"))
    assert soft.vertical < stiff.vertical and soft.rocking < stiff.rocking


def test_larger_footing_is_stiffer():
    soil = get_soil("medium")
    small, big = ElasticHalfSpace().springs(Footing(2, 2), soil), ElasticHalfSpace().springs(Footing(3, 3), soil)
    assert big.vertical == pytest.approx(1.5 * small.vertical)       # ∝ radio
    assert big.rocking == pytest.approx(1.5**3 * small.rocking)      # ∝ radio³


def test_unknown_soil():
    with pytest.raises(NotFoundError):
        get_soil("lava")
