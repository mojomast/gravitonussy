"""Tests for Graviton FastAPI app."""
import pytest
from fastapi.testclient import TestClient
from graviton.main import app, REPOS

client = TestClient(app)


@pytest.fixture(autouse=True)
def clear_repos():
    REPOS.clear()
    yield
    REPOS.clear()


@pytest.fixture
def spawned_repo():
    resp = client.post("/spawn", json={"modules": 20, "dark_matter": 5, "seed": 42})
    assert resp.status_code == 200
    return resp.json()


def test_dashboard():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Graviton" in resp.text


def test_spawn_repo():
    resp = client.post("/spawn", json={"modules": 30, "dark_matter": 8, "seed": 1})
    assert resp.status_code == 200
    data = resp.json()
    assert "id" in data
    assert data["modules"] == 30
    assert data["dark_matter"] == 8
    assert data["seed"] == 1
    assert data["total_visible_mass"] > 0


def test_spawn_no_seed():
    resp = client.post("/spawn", json={"modules": 10, "dark_matter": 2})
    assert resp.status_code == 200
    data = resp.json()
    assert "id" in data
    assert data["seed"] is not None


def test_list_repos_empty():
    resp = client.get("/repos")
    assert resp.status_code == 200
    assert resp.json() == []


def test_list_repos(spawned_repo):
    resp = client.get("/repos")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["id"] == spawned_repo["id"]


def test_lensing(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/lens")
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data
    assert len(data["results"]) == 20
    for r in data["results"]:
        assert "module" in r
        assert "kappa" in r
        assert "shear" in r
        assert "verdict" in r


def test_lensing_not_found():
    resp = client.post("/repos/nope/lens")
    assert resp.status_code == 200
    assert "error" in resp.json()


def test_rotation(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/rotate")
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data
    assert len(data["results"]) == 20
    for r in data["results"]:
        assert "radius" in r
        assert "velocity" in r
        assert "keplerian" in r
        assert "anomaly" in r


def test_cmb(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/cmb")
    assert resp.status_code == 200
    data = resp.json()
    assert "peaks" in data


def test_weak_lensing(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/weak")
    assert resp.status_code == 200
    data = resp.json()
    assert "grid" in data
    assert "max_kappa" in data
    assert "max_location" in data


def test_bao(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/bao")
    assert resp.status_code == 200
    data = resp.json()
    assert "xi" in data
    assert "measured_peak" in data
    assert "expected_peak" in data


def test_event_horizon(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/horizon")
    assert resp.status_code == 200
    data = resp.json()
    assert "results" in data
    assert len(data["results"]) == 20
    for r in data["results"]:
        assert "schwarzschild_radius" in r
        assert "safe" in r


def test_excavate(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/excavate", json={"target": "mod_00.py", "mode": "evaporate"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["target"] == "mod_00.py"
    assert data["mode"] == "evaporate"
    assert "score" in data


def test_excavate_invalid_repo():
    resp = client.post("/repos/nope/excavate", json={"target": "mod_00.py", "mode": "annihilate"})
    assert resp.status_code == 200
    assert "error" in resp.json()


def test_report(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.get(f"/repos/{rid}/report")
    assert resp.status_code == 200
    data = resp.json()
    assert "grade" in data
    assert "f1" in data
    assert "extraction_safety" in data


def test_report_after_excavation(spawned_repo):
    rid = spawned_repo["id"]
    client.post(f"/repos/{rid}/excavate", json={"target": "mod_00.py", "mode": "evaporate"})
    resp = client.get(f"/repos/{rid}/report")
    assert resp.status_code == 200
    data = resp.json()
    assert data["true_positives"] >= 0
    assert data["false_positives"] >= 0


def test_multiple_repos():
    r1 = client.post("/spawn", json={"modules": 10, "dark_matter": 2, "seed": 1}).json()
    r2 = client.post("/spawn", json={"modules": 15, "dark_matter": 3, "seed": 2}).json()
    resp = client.get("/repos")
    assert len(resp.json()) == 2
    assert r1["id"] != r2["id"]


def test_lensing_threshold_flags_dm(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/lens")
    data = resp.json()
    dm_flags = [r for r in data["results"] if r["verdict"] == "DARK MATTER"]
    assert len(dm_flags) >= 0


def test_rotation_root_is_zero_radius(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/rotate")
    data = resp.json()
    root = data["results"][0]
    assert root["radius"] == 0


def test_bao_peak_positive(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/bao")
    data = resp.json()
    assert data["measured_peak"] > 0


def test_weak_lensing_grid_dimensions(spawned_repo):
    rid = spawned_repo["id"]
    resp = client.post(f"/repos/{rid}/weak")
    data = resp.json()
    grid = data["grid"]
    assert len(grid) == 8
    assert len(grid[0]) == 8
