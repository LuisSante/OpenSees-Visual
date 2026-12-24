import pytest

from opensees_visual.domain.loads import NoLateralLoad, SeismicE030Provider, WindLoadProvider
from opensees_visual.domain.norms import e020, e030
from opensees_visual.domain.norms.spectrum import scale_to_spectrum, spectral_acceleration
from opensees_visual.errors import DomainError


def params(zone=4, profile="S2", use="vivienda", system="porticos") -> e030.SeismicParameters:
    return e030.SeismicParameters(zone, profile, e030.USES[use], e030.SYSTEMS[system])


# --- E.020 viento --------------------------------------------------------------------------------
def test_e020_pressure_at_10_m():
    # p = 0.005·C·V² [kgf/m²] con C = 1.4 y V = 75 km/h
    assert e020.pressure_kpa(75, 10) == pytest.approx(0.005 * 1.4 * 75**2 * 9.80665e-3)


def test_e020_minimum_speed():
    with pytest.raises(DomainError):
        WindLoadProvider(60, 5)


def test_wind_grows_with_height_and_roof_takes_half_story(frame):
    forces = WindLoadProvider(75, 6).compute(frame)
    assert [f.level for f in forces] == [1, 2, 3, 4]
    assert forces[2].pressure > forces[1].pressure
    assert forces[-1].force < forces[-2].force  # el techo solo tributa medio entrepiso


# --- E.030 sismo ---------------------------------------------------------------------------------
@pytest.mark.parametrize(
    ("zone", "profile", "S"), [(4, "S1", 1.00), (4, "S2", 1.05), (4, "S3", 1.10), (3, "S3", 1.20), (1, "S3", 2.00)]
)
def test_soil_factor_table(zone, profile, S):
    assert params(zone, profile).S == S


def test_amplification_factor_branches():
    p = params(profile="S2")  # TP = 0.6, TL = 2.0
    assert p.C(0.3) == 2.5
    assert p.C(1.2) == pytest.approx(2.5 * 0.6 / 1.2)
    assert p.C(3.0) == pytest.approx(2.5 * 0.6 * 2.0 / 9)


def test_height_exponent():
    assert e030.height_exponent(0.4) == 1.0
    assert e030.height_exponent(1.0) == pytest.approx(1.25)
    assert e030.height_exponent(4.0) == 2.0


def test_static_design_base_shear_and_distribution():
    d = e030.static_design(params(), T=0.5, floor_weights=[500.0] * 4, elevations=[3.5, 6.5, 9.5, 12.5])
    # V = Z·U·C·S/R·P = 0.45·1·2.5·1.05/8 · 2000
    assert d.base_shear == pytest.approx(0.45 * 2.5 * 1.05 / 8 * 2000)
    assert sum(d.forces) == pytest.approx(d.base_shear)
    assert d.forces[-1] / d.forces[0] == pytest.approx(12.5 / 3.5)  # k = 1 para T ≤ 0.5 s
    assert d.inelastic_factor == pytest.approx(0.75 * 8)


def test_minimum_c_over_r():
    d = e030.static_design(params(profile="S1"), T=6.0, floor_weights=[100.0], elevations=[3.0])
    assert d.coefficient == pytest.approx(0.45 * 1.0 * 0.11 * 1.0)


def test_use_and_irregularity_change_R_and_U():
    d = e030.static_design(params(use="educacion"), 0.5, [100.0], [3.0], Ip=0.75)
    assert d.params.U == 1.5 and pytest.approx(6.0) == d.R and not d.regular
    assert d.inelastic_factor == pytest.approx(0.85 * 6.0)


def test_torsion_classes():
    assert e030.torsion_class(1.6, 0.002, 0.007) == "regular"  # Δmáx < 50 % del límite: no aplica
    assert e030.torsion_class(1.2, 0.005, 0.007) == "regular"
    assert e030.torsion_class(1.4, 0.005, 0.007) == "irregular"
    assert e030.torsion_class(1.6, 0.005, 0.007) == "extreme"


def test_seismic_provider(frame):
    forces = SeismicE030Provider(params(), 0.5, [450.0] * 4, frame.elevations[1:]).compute(frame)
    assert [f.level for f in forces] == [1, 2, 3, 4]
    assert NoLateralLoad().compute(frame) == [] and NoLateralLoad().drift_limit is None


# --- Espectro y escalamiento ---------------------------------------------------------------------
def test_spectrum_of_short_period_is_pga():
    pulse = [0.0] * 20 + [0.3, -0.2, 0.1] + [0.0] * 200
    assert spectral_acceleration(pulse, 0.01, 0.01) == pytest.approx(0.3, rel=0.05)


def test_scaling_reaches_target_spectrum_in_range():
    import math

    record = [0.2 * math.sin(2 * math.pi * k * 0.01 / 0.5) for k in range(2000)]
    factor = scale_to_spectrum(record, 0.01, 0.6, lambda t: 1.0)
    periods = [0.2 * 0.6 * 7.5 ** (i / 13) for i in range(14)]
    assert min(factor * spectral_acceleration(record, 0.01, t) for t in periods) == pytest.approx(1.0)


# --- Irregularidades y modal espectral (E.030 art. 29, Tabla N° 8) -------------------------------
def test_soft_story_classes():
    assert e030.soft_story_class([100, 100, 100, 100]) == "regular"
    assert e030.soft_story_class([68, 100, 90, 80]) == "irregular"  # < 0.70 del superior
    assert e030.soft_story_class([55, 100, 100, 100]) == "extreme"  # < 0.60 del superior
    assert e030.soft_story_class([75, 90, 100, 110]) == "irregular"  # < 0.80 del promedio de los tres superiores


def test_static_method_applicability():
    assert e030.static_allowed(4, regular=True, height=25)
    assert not e030.static_allowed(4, regular=True, height=35)
    assert not e030.static_allowed(3, regular=False, height=12)
    assert e030.static_allowed(1, regular=False, height=50)


def test_irregularity_reduces_R():
    d = e030.static_design(params(), 0.5, [100.0], [3.0], Ip=0.75, Ia=0.75)
    assert pytest.approx(8 * 0.75 * 0.75) == d.R and not d.regular


def test_cqc_coefficient():
    from opensees_visual.domain.norms.modal_spectral import cqc, cqc_coefficient

    assert cqc_coefficient(10.0, 10.0) == pytest.approx(1.0)
    assert cqc_coefficient(10.0, 30.0) < 0.01  # modos bien separados: casi SRSS
    assert cqc([3.0, 4.0], [10.0, 100.0]) == pytest.approx(5.0, rel=1e-3)


def test_single_mode_spectral_equals_static_shear():
    """Un oscilador de un piso con toda la masa: V dinámico = Sa·m (sin mínimo C/R)."""
    import math

    from opensees_visual.domain.norms.modal_spectral import FloorMode, spectral_analysis

    p, m, T = params(), 50.0, 0.4
    mode = FloorMode(2 * math.pi / T, 1.0, 1.0, (m,), (0.0, 1.0))
    sp = spectral_analysis(p, 8.0, [mode], [3.0], static_shear=100.0, regular=True)
    sa = p.spectral_acceleration(T, 8.0) * 9.80665
    assert sp.base_shear == pytest.approx(sa * m)
    assert sp.displacements[0] == pytest.approx(sa / (2 * math.pi / T) ** 2)
    assert sp.scale_factor == pytest.approx(max(1.0, 0.8 * 100.0 / sp.base_shear))
