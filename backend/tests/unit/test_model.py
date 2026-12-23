import math

import pytest

from opensees_visual.domain.model import Concrete, Footing, RectangularSection
from opensees_visual.errors import DomainError


def test_concrete_modulus_follows_aci():
    assert Concrete(28).elastic_modulus_kpa == pytest.approx(4700 * math.sqrt(28) * 1000)
    assert Concrete(28).allowable_stress_kpa == pytest.approx(12_600)


def test_concrete_rejects_out_of_range():
    with pytest.raises(DomainError):
        Concrete(5)


def test_rectangular_section_properties():
    s = RectangularSection(0.3, 0.5)
    assert (s.area, s.inertia, s.section_modulus) == pytest.approx((0.15, 0.003125, 0.0125))


def test_footing_properties():
    f = Footing(2.0, 3.0)
    assert f.area == 6.0
    assert f.section_modulus == pytest.approx(3.0 * 4 / 6)
