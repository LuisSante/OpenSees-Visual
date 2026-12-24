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


def test_matches_pilot_reference(default_result):
    s = default_result.summary
    assert s.roof_displacement_mm == pytest.approx(4.139, abs=1e-3)
    assert s.fundamental_period == pytest.approx(0.6703, abs=1e-4)
    assert s.max_bearing_pressure == pytest.approx(174.82, abs=0.01)
    assert s.max_utilization == pytest.approx(0.6319, abs=1e-4)
    assert default_result.time_history.max_roof_displacement_mm == pytest.approx(51.6, abs=0.1)
    assert default_result.time_history.pga == pytest.approx(0.27, abs=0.001)  # 0.90 g × 0.3


def test_equilibrium(default_result):
    s = default_result.summary
    assert s.total_weight == pytest.approx(25 * 18 * 4)  # ΣRy = carga gravitatoria total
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


def test_target_pga_scales_the_record():
    req = AnalysisRequest.model_validate({"dynamics": {"time_history": {"pga": 0.45, "duration": 20}}})
    th = AnalysisService(SOLVER, get_records()).analyze(req).time_history
    assert th.pga == pytest.approx(0.45, rel=1e-6)
