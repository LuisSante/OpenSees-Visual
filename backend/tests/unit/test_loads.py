import pytest

from opensees_visual.domain.loads import NoLateralLoad, StaticSeismicProvider, WindLoadProvider
from opensees_visual.errors import DomainError


def test_wind_pressure_at_reference_height():
    wind = WindLoadProvider(speed=35, exposure="suburban", facade_width=6)
    assert wind.pressure_kpa(10) == pytest.approx(0.613 * 35**2 / 1000)


def test_wind_grows_with_height_and_roof_takes_half_story(frame):
    forces = WindLoadProvider(35, "suburban", 6).compute(frame)
    assert [f.level for f in forces] == [1, 2, 3, 4]
    assert forces[2].pressure > forces[1].pressure
    assert forces[-1].force < forces[-2].force  # el techo solo tributa medio entrepiso


def test_unknown_exposure_is_rejected():
    with pytest.raises(DomainError):
        WindLoadProvider(30, "marte", 6)


def test_static_seismic_base_shear_and_distribution(frame):
    forces = StaticSeismicProvider(cs=0.15).compute(frame)
    assert sum(f.force for f in forces) == pytest.approx(0.15 * 25 * 18 * 4)
    assert forces[-1].force / forces[0].force == pytest.approx(12.5 / 3.5)


def test_no_lateral_load(frame):
    assert NoLateralLoad().compute(frame) == [] and NoLateralLoad().drift_limit is None


def test_mercalli_pga_relation():
    from opensees_visual.domain.loads.intensity import INTENSITY_LEVELS, mmi_from_pga, pga_from_mmi, record_scale

    assert pga_from_mmi(8) == pytest.approx(0.44, abs=0.01)  # Wald et al. 1999
    assert mmi_from_pga(pga_from_mmi(7.3)) == pytest.approx(7.3)
    assert [i.roman for i in INTENSITY_LEVELS] == ["V", "VI", "VII", "VIII", "IX", "X"]
    assert all(a.pga < b.pga for a, b in zip(INTENSITY_LEVELS, INTENSITY_LEVELS[1:], strict=False))
    assert record_scale(0.9, 0.3, None) == 0.3
    assert record_scale(0.9, 0.3, 0.45) == pytest.approx(0.5)
