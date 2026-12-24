"""Ejecuta el solver real y compara con los resultados del piloto validado."""

import pytest

from opensees_visual.api.dependencies import get_records, get_solver
from opensees_visual.errors import SolverError
from opensees_visual.schemas.requests import AnalysisRequest
from opensees_visual.services import AnalysisService

try:
    SOLVER = get_solver()
except SolverError:  # pragma: no cover
    SOLVER = None

pytestmark = [pytest.mark.opensees, pytest.mark.skipif(SOLVER is None, reason="OpenSees no disponible")]


@pytest.fixture(scope="module")
def default_result():
    return AnalysisService(SOLVER, get_records()).analyze(AnalysisRequest())


def test_default_building_meets_e030(default_result):
    """Valores de referencia del edificio por defecto (zona 4, S2, vivienda, pórticos de concreto)."""
    s, sx = default_result.summary, default_result.seismic
    assert (sx.Z, sx.U, sx.S, sx.R, sx.TP) == (0.45, 1.0, 1.05, 8.0, 0.6)
    assert pytest.approx(s.fundamental_period) == sx.T
    assert sx.base_shear == pytest.approx(sx.coefficient * sx.weight)
    assert s.base_shear == pytest.approx(sx.base_shear)
    assert s.drift_factor == pytest.approx(0.75 * 8)
    assert all(c.status in ("ok", "warn") for c in default_result.checks)
    sp = sx.spectral  # modal espectral (art. 29): masa ≥ 90 % y V dinámico cerca del estático
    assert sp.mass_ratio >= 0.90 and 0.8 <= sp.base_shear / sx.base_shear <= 1.0
    assert s.max_drift == pytest.approx(sp.max_drift)  # la deriva se verifica con el análisis dinámico
    assert sx.empirical_period == pytest.approx(12.5 / 35) and sx.static_allowed
    th = default_result.time_history
    assert th.target_sa == pytest.approx(sx.Z * sx.U * sx.C * sx.S)  # espectro elástico (R = 1) en T1


def test_equilibrium(default_result):
    s = default_result.summary
    assert s.total_weight == pytest.approx((4.0 + 2.0) * 5.0 * 18 * 4)  # (CM + CV)·ancho tributario·L·pisos
    assert default_result.seismic.weight == pytest.approx((4.0 + 0.25 * 2.0) * 5.0 * 18 * 4)  # CM + 25 % CV
    footing_shear = sum(f.shear for f in default_result.static.footings)
    assert footing_shear == pytest.approx(s.base_shear, rel=1e-6)  # el suelo toma todo el cortante basal


def test_soft_soil_lengthens_period():
    rigid = AnalysisService(SOLVER, get_records()).analyze(
        AnalysisRequest.model_validate(
            {"foundation": {"soil": "rigid"}, "dynamics": {"time_history": {"enabled": False}}}
        )
    )
    soft = AnalysisService(SOLVER, get_records()).analyze(
        AnalysisRequest.model_validate(
            {"foundation": {"soil": "soft"}, "dynamics": {"time_history": {"enabled": False}}}
        )
    )
    assert soft.summary.fundamental_period > rigid.summary.fundamental_period
    assert soft.static.footings[1].settlement_mm > 0


def test_record_scaled_to_e030_spectrum():
    """Zona 1 pide mucho menos que zona 4: el registro se escala en proporción a Z·S."""
    service = AnalysisService(SOLVER, get_records())

    def scale(zone):
        req = AnalysisRequest.model_validate({"loads": {"seismic": {"zone": zone}}, "foundation": {"soil": "rock"}})
        return service.analyze(req).time_history.record_scale

    assert scale(1) / scale(4) == pytest.approx(0.10 / 0.45)
