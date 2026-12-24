"""El modelo espacial contra el plano: misma rigidez y masa por pórtico deben dar la misma respuesta."""

import pytest

from opensees_visual.api.dependencies import get_records, get_solver
from opensees_visual.domain.builders import Building3DSpec, BuildingSpec, Frame3DBuilder, FrameBuilder
from opensees_visual.domain.loads import StoryForce, WindLoadProvider
from opensees_visual.domain.loads.lateral3d import LateralCase3D, seismic_case
from opensees_visual.domain.model import Concrete, Footing, RectangularSection
from opensees_visual.domain.norms import e030
from opensees_visual.domain.soil import get_soil
from opensees_visual.domain.soil.springs3d import springs_3d
from opensees_visual.errors import SolverError
from opensees_visual.schemas.requests3d import Analysis3DRequest
from opensees_visual.services import Analysis3DService

try:
    SOLVER = get_solver()
except SolverError:  # pragma: no cover
    SOLVER = None

pytestmark = [pytest.mark.opensees, pytest.mark.skipif(SOLVER is None, reason="OpenSees no disponible")]

COL, BEAM, FC = RectangularSection(0.4, 0.4), RectangularSection(0.3, 0.5), Concrete(28)


def two_frames(floor_load: float, **kw):
    """Dos pórticos de 3 vanos en X separados 6 m: equivale a dos veces el pórtico plano."""
    spec = Building3DSpec(4, 3, 1, 6.0, 6.0, 3.0, 3.5, FC, COL, BEAM, floor_load=floor_load, **kw)
    return Frame3DBuilder().build(spec)


def test_period_in_x_matches_plane_frame():
    plane = FrameBuilder().build(BuildingSpec(4, 3, 6.0, 3.0, 3.5, FC, COL, BEAM, 25.0))
    t_plane = SOLVER.run_modal(plane, None, 3).modes[0].period
    # misma masa por pórtico: q·6 m / 2 = 25 kN/m
    modes = SOLVER.run_modal_3d(two_frames(2 * 25 / 6), None, 6).modes
    x_mode = max(modes, key=lambda m: m.participation[0])
    assert x_mode.period == pytest.approx(t_plane, rel=1e-3)


def test_roof_drift_matches_plane_frame():
    plane = FrameBuilder().build(BuildingSpec(4, 3, 6.0, 3.0, 3.5, FC, COL, BEAM, 0.0))
    forces = WindLoadProvider(75, 6).compute(plane)
    u_plane = SOLVER.run_static(plane, None, forces).displacements[plane.roof_node.id][0]
    case = LateralCase3D(
        "wind", "Viento", "x", [StoryForce(f.level, f.elevation, 2 * f.force) for f in forces], False, None
    )
    u_space = SOLVER.run_static_3d(two_frames(0.0), None, case).diaphragm_displacements[4][0]
    # el diafragma rígido elimina el acortamiento axial de las vigas: diferencia < 1 %
    assert u_space == pytest.approx(u_plane, rel=0.01)


def test_equilibrium_with_soil_and_eccentricity():
    frame = two_frames(5.0, mass_eccentricity=0.15)
    params = e030.SeismicParameters(4, "S2", e030.USES["vivienda"], e030.SYSTEMS["porticos"])
    case = seismic_case(frame, "y", params, 0.5, 5.0 * frame.length_x * frame.length_y)
    res = SOLVER.run_static_3d(frame, springs_3d(Footing(2.5, 2.5), get_soil("medium")), case)
    reactions = res.support_reactions.values()
    assert sum(r[2] for r in reactions) == pytest.approx(frame.total_weight, rel=1e-6)
    assert -sum(r[1] for r in reactions) == pytest.approx(case.design.base_shear, rel=1e-6)
    assert abs(res.diaphragm_displacements[4][5]) > 1e-5  # la excentricidad hace girar el piso


def test_service_defaults_pass_checks_and_eccentricity_adds_torsion():
    service = Analysis3DService(SOLVER, get_records())
    base = service.analyze(Analysis3DRequest())
    assert all(c.status in ("ok", "warn") for c in base.checks)
    # excentricidad accidental del 5 % (E.030 art. 28.5): algo de torsión aun siendo simétrico
    assert 1.0 < base.summary.torsion_ratio < 1.3
    assert {m.dominant for m in base.modes[:3]} == {"x", "y", "torsion"}
    eccentric = service.analyze(Analysis3DRequest.model_validate({"loads": {"mass_eccentricity": 0.25}}))
    torsion = next(c for c in eccentric.checks if c.key == "torsion")
    assert eccentric.summary.torsion_ratio > 1.3 and torsion.status in ("warn", "fail")
    assert eccentric.seismic.Ip < 1 and eccentric.seismic.R < 8  # R = R0·Ia·Ip
    assert any("torsional" in i for i in eccentric.seismic.irregularities)
    assert base.seismic.spectral.mass_ratio >= 0.90
    assert eccentric.summary.drift_factor == pytest.approx(0.85 * eccentric.seismic.R)


def test_http_contract():
    from fastapi.testclient import TestClient

    from opensees_visual.main import create_app

    client = TestClient(create_app())
    body = client.post("/api/v1/analyses3d", json={"geometry": {"stories": 3, "bays_x": 2, "bays_y": 2}}).json()
    assert len(body["model"]["nodes"]) == 4 * 3 * 3
    assert set(body["modes"][0]["shape"]) == {str(n["id"]) for n in body["model"]["nodes"]}
    assert len(body["static"]["drifts"]) == 3
    bad = client.post("/api/v1/analyses3d", json={"loads": {"direction": "z"}})
    assert bad.status_code == 422


@pytest.mark.parametrize(("stories", "modes"), [(1, 3), (2, 6), (3, 6), (3, 9)])
def test_modal_on_low_buildings(stories, modes):
    """Pocos pisos: se piden casi tantos modos como GDL con masa (3 por losa)."""
    req = Analysis3DRequest.model_validate({"geometry": {"stories": stories, "bays_x": 2, "bays_y": 2}, "modes": modes})
    res = Analysis3DService(SOLVER, get_records()).analyze(req)
    assert len(res.modes) == min(modes, 3 * stories)
    assert all(m.period > 0 for m in res.modes)


def test_time_history_3d_and_dynamic_torsion():
    service = Analysis3DService(SOLVER, get_records())
    base = service.analyze(Analysis3DRequest.model_validate({"time_history": {"duration": 8}})).time_history
    assert base is not None and base.direction == "y"
    assert len(base.floors[0]) == len(base.levels) == 5
    assert base.max_roof_displacement_mm > 1
    assert base.max_roof_rotation_mrad < 1e-6  # simétrico: no gira (el sismo en el tiempo no lleva accidental)
    assert base.max_base_shear > 100

    eccentric = service.analyze(
        Analysis3DRequest.model_validate({"loads": {"mass_eccentricity": 0.2}, "time_history": {"duration": 8}})
    ).time_history
    assert (
        eccentric.max_roof_rotation_mrad > 0.1
    )  # con el centro de masa desplazado, el sismo en Y hace girar el edificio


def test_time_history_can_be_disabled():
    req = Analysis3DRequest.model_validate({"time_history": {"enabled": False}})
    assert Analysis3DService(SOLVER, get_records()).analyze(req).time_history is None
