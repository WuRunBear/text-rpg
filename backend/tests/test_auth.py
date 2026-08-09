import pytest
from fastapi.testclient import TestClient

from app.config import get_settings


@pytest.fixture
def client():
    from app.main import app

    return TestClient(app)


def _set_auth(username: str, password: str) -> None:
    settings = get_settings()
    settings.admin_username = username
    settings.admin_password = password


def _clear_auth() -> None:
    get_settings().admin_password = ""


def test_login_disabled_when_no_password(client: TestClient) -> None:
    _clear_auth()
    res = client.post(
        "/api/auth/login", json={"username": "admin", "password": "whatever"}
    )
    assert res.status_code == 401


def test_login_success(client: TestClient) -> None:
    _set_auth("admin", "secret")
    res = client.post(
        "/api/auth/login", json={"username": "admin", "password": "secret"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["username"] == "admin"
    assert data["token"]


def test_login_wrong_password(client: TestClient) -> None:
    _set_auth("admin", "secret")
    res = client.post(
        "/api/auth/login", json={"username": "admin", "password": "wrong"}
    )
    assert res.status_code == 401


def test_protected_endpoint_no_token_when_enabled(client: TestClient) -> None:
    _set_auth("admin", "secret")
    res = client.get("/api/sessions")
    assert res.status_code == 401
    res = client.get("/api/npcs")
    assert res.status_code == 401


def test_protected_endpoint_with_token(client: TestClient) -> None:
    _set_auth("admin", "secret")
    login = client.post(
        "/api/auth/login", json={"username": "admin", "password": "secret"}
    ).json()
    token = login["token"]
    res = client.get("/api/sessions", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200


def test_protected_endpoint_invalid_token(client: TestClient) -> None:
    _set_auth("admin", "secret")
    res = client.get(
        "/api/sessions", headers={"Authorization": "Bearer not-a-valid-token"}
    )
    assert res.status_code == 401


def test_me(client: TestClient) -> None:
    _set_auth("admin", "secret")
    token = client.post(
        "/api/auth/login", json={"username": "admin", "password": "secret"}
    ).json()["token"]
    res = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert res.status_code == 200
    assert res.json()["username"] == "admin"


def test_health_open(client: TestClient) -> None:
    _set_auth("admin", "secret")
    res = client.get("/api/health")
    assert res.status_code == 200
