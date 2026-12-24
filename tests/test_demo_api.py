import pytest
from fastapi.testclient import TestClient

from src.lab.demo_api import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app, client=("198.51.100.10", 12345))


def test_public_endpoint_needs_no_authentication(client: TestClient) -> None:
    response = client.get("/public")

    assert response.status_code == 200


@pytest.mark.parametrize(
    "authorization",
    [None, "Bearer invalid-token"],
)
def test_protected_endpoint_rejects_missing_or_invalid_auth(
    client: TestClient,
    authorization: str | None,
) -> None:
    headers = {} if authorization is None else {"Authorization": authorization}
    response = client.get("/protected", headers=headers)

    assert response.status_code == 401


@pytest.mark.parametrize(
    "token",
    ["reader-token", "admin-token"],
)
def test_protected_endpoint_accepts_demo_tokens(
    client: TestClient,
    token: str,
) -> None:
    response = client.get(
        "/protected",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200


@pytest.mark.parametrize(
    "authorization",
    [None, "Bearer invalid-token"],
)
def test_admin_endpoint_rejects_missing_or_invalid_auth(
    client: TestClient,
    authorization: str | None,
) -> None:
    headers = {} if authorization is None else {"Authorization": authorization}
    response = client.get("/admin", headers=headers)

    assert response.status_code == 401


def test_admin_endpoint_forbids_reader_token(client: TestClient) -> None:
    response = client.get(
        "/admin",
        headers={"Authorization": "Bearer reader-token"},
    )

    assert response.status_code == 403


def test_admin_endpoint_accepts_admin_token(client: TestClient) -> None:
    response = client.get(
        "/admin",
        headers={"Authorization": "Bearer admin-token"},
    )

    assert response.status_code == 200


def test_limited_endpoint_returns_429_after_three_calls_per_client() -> None:
    first_client = TestClient(app, client=("198.51.100.20", 12345))
    second_client = TestClient(app, client=("198.51.100.21", 12345))

    for _ in range(3):
        assert first_client.get("/limited").status_code == 200

    limited_response = first_client.get("/limited")
    other_client_response = second_client.get("/limited")

    assert limited_response.status_code == 429
    assert int(limited_response.headers["Retry-After"]) > 0
    assert other_client_response.status_code == 200


def test_error_endpoint_returns_generic_500_without_traceback(
    client: TestClient,
) -> None:
    response = client.get("/error")

    assert response.status_code == 500
    assert response.json() == {"detail": "Internal server error."}
    assert "Traceback" not in response.text


def test_unavailable_endpoint_returns_503_with_retry_after(
    client: TestClient,
) -> None:
    response = client.get("/unavailable")

    assert response.status_code == 503
    assert response.headers["Retry-After"] == "30"


def test_slow_endpoint_returns_after_short_async_delay(client: TestClient) -> None:
    response = client.get("/slow?seconds=0.01")

    assert response.status_code == 200
    assert response.json() == {"message": "Response after delay."}
