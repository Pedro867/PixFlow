from fastapi import FastAPI, Request
from fastapi.testclient import TestClient
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded

from app.core.config import settings
from app.core.rate_limit import client_ip, rate_limit_exceeded_handler


def make_request(
    headers: dict[str, str] | None = None, client_host: str = "10.0.0.1"
) -> Request:
    raw = [(k.lower().encode(), v.encode()) for k, v in (headers or {}).items()]
    return Request({"type": "http", "headers": raw, "client": (client_host, 1234)})


def test_client_ip_uses_connection_address_by_default(monkeypatch):
    monkeypatch.setattr(settings, "CLIENT_IP_HEADER", "")
    request = make_request(
        {"X-Forwarded-For": "6.6.6.6", "CF-Connecting-IP": "7.7.7.7"}
    )
    assert client_ip(request) == "10.0.0.1"


def test_client_ip_uses_configured_header(monkeypatch):
    monkeypatch.setattr(settings, "CLIENT_IP_HEADER", "CF-Connecting-IP")
    request = make_request(
        {"CF-Connecting-IP": " 7.7.7.7 ", "X-Forwarded-For": "6.6.6.6"}
    )
    assert client_ip(request) == "7.7.7.7"


def test_client_ip_falls_back_when_header_is_missing(monkeypatch):
    monkeypatch.setattr(settings, "CLIENT_IP_HEADER", "CF-Connecting-IP")
    assert client_ip(make_request()) == "10.0.0.1"


def make_client() -> TestClient:
    limiter = Limiter(key_func=client_ip)
    app = FastAPI()
    app.state.limiter = limiter
    app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

    @app.get("/limited")
    @limiter.limit("2/minute")
    def limited(request: Request):
        return {"ok": True}

    return TestClient(app)


def test_exceeding_the_limit_returns_429_with_retry_after(monkeypatch):
    monkeypatch.setattr(settings, "CLIENT_IP_HEADER", "")
    client = make_client()
    assert [client.get("/limited").status_code for _ in range(2)] == [200, 200]

    response = client.get("/limited")
    assert response.status_code == 429
    assert response.headers["Retry-After"] == "60"
    assert "Limite de requisições" in response.json()["detail"]


def test_each_ip_has_its_own_limit(monkeypatch):
    monkeypatch.setattr(settings, "CLIENT_IP_HEADER", "CF-Connecting-IP")
    client = make_client()
    for _ in range(2):
        assert (
            client.get("/limited", headers={"CF-Connecting-IP": "1.1.1.1"}).status_code
            == 200
        )
    assert (
        client.get("/limited", headers={"CF-Connecting-IP": "1.1.1.1"}).status_code
        == 429
    )
    assert (
        client.get("/limited", headers={"CF-Connecting-IP": "2.2.2.2"}).status_code
        == 200
    )
