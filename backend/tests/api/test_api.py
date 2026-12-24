"""Contrato HTTP con un solver falso: no necesita OpenSees."""

import pytest
from fastapi.testclient import TestClient

from opensees_visual.api.dependencies import get_solver
from opensees_visual.domain.results import ModalResult, Mode, StaticResult
from opensees_visual.main import create_app
from opensees_visual.solver import StructuralSolver


class FakeSolver(StructuralSolver):
    version = "fake"

    def run_static(self, frame, springs, lateral):
        return StaticResult(
            displacements={n.id: (0.001 * n.level, 0.0, 0.0) for n in frame.nodes},
            element_forces={e.id: (10.0, 1.0, 2.0, -10.0, -1.0, 3.0) for e in frame.elements},
            support_reactions={n.id: (0.0, 100.0, 0.0) for n in frame.base_nodes},
        )

    def run_modal(self, frame, springs, n_modes):
        return ModalResult(
            tuple(
                Mode(k, 10.0 * k, {n: (0.0, 0.0, 0.0) for n in frame.structural_node_ids})
                for k in range(1, n_modes + 1)
            )
        )

    def run_time_history(self, frame, springs, request, omegas):  # pragma: no cover
        raise AssertionError("no debería llamarse en estos tests")


@pytest.fixture
def client():
    app = create_app()
    app.dependency_overrides[get_solver] = FakeSolver
    return TestClient(app)


NO_TH = {"dynamics": {"time_history": {"enabled": False}}}


def test_analysis_contract(client):
    r = client.post("/api/v1/analyses", json=NO_TH)
    assert r.status_code == 200
    body = r.json()
    assert set(body) == {"model", "static", "modes", "time_history", "seismic", "checks", "summary"}
    assert len(body["model"]["elements"]) == 28 and body["time_history"] is None
    assert {c["key"] for c in body["checks"]} == {"drift", "stress", "bearing"}


def test_validation_error(client):
    r = client.post("/api/v1/analyses", json={"geometry": {"stories": 0}})
    assert r.status_code == 422


def test_unknown_field_is_rejected(client):
    assert client.post("/api/v1/analyses", json={"geometria": {}}).status_code == 422


def test_domain_error_maps_to_422(client):
    r = client.post("/api/v1/analyses", json={**NO_TH, "sections": {"overrides": {"999": {"b": 0.5, "h": 0.5}}}})
    assert r.status_code == 422 and r.json()["type"] == "DomainError"


def test_catalog(client):
    body = client.get("/api/v1/catalog").json()
    assert {s["key"] for s in body["soils"]} == {"rigid", "rock", "stiff", "medium", "soft"}
    assert {s["profile"] for s in body["soils"]} == {"S0", "S1", "S2", "S3"}
    assert [z["Z"] for z in body["zones"]] == [0.10, 0.25, 0.35, 0.45]
    assert {u["key"]: u["U"] for u in body["uses"]}["educacion"] == 1.5
    assert body["records"][0]["key"] == "tabas_fn"
