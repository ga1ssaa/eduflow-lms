from concurrent.futures import ThreadPoolExecutor
from math import ceil

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError
from sqlalchemy.engine import make_url
from uvicorn.middleware.proxy_headers import ProxyHeadersMiddleware

from app.auth import limits, service
from app.core.config import Settings, get_settings
from app.db import session
from app.db.session import get_db
from app.main import create_app

AUTH_HEADERS = {"Origin": "http://localhost:5173", "X-CSRF-Token": "1"}
LOGIN = {"email": "student@example.com", "password": "example-password"}


def assert_security_headers(response, *, production=False):
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "no-referrer"
    assert response.headers["Cache-Control"] == "no-store"
    if production:
        assert response.headers["Strict-Transport-Security"] == "max-age=31536000"
    else:
        assert "Strict-Transport-Security" not in response.headers


@pytest.mark.parametrize(
    ("route", "limit", "payload", "handler"),
    [
        ("login", 10, LOGIN, "login"),
        (
            "register",
            5,
            {
                "email": "student@example.com",
                "password": "example-password1",
                "full_name": "Student",
            },
            "register_user",
        ),
    ],
)
def test_auth_throttle_precedes_credential_work(
    client, monkeypatch, route, limit, payload, handler
):
    clock = [100.0]
    monkeypatch.setattr(limits, "monotonic", lambda: clock[0])
    client.app.dependency_overrides[get_db] = lambda: None
    calls = []

    def reject(*args):
        calls.append(None)
        if route == "login":
            raise service.AuthenticationFailed
        raise service.EmailAlreadyRegistered

    monkeypatch.setattr(service, handler, reject)
    for index in range(limit + 1):
        response = client.post(
            f"/api/v1/auth/{route}",
            json=payload,
            headers={**AUTH_HEADERS, "X-Forwarded-For": f"192.0.2.{index + 1}"},
        )
        assert response.status_code == (429 if index == limit else 401 if route == "login" else 409)
    assert len(calls) == limit
    assert response.headers["Retry-After"] == "60"
    assert_security_headers(response)
    clock[0] += 59.9
    response = client.post(f"/api/v1/auth/{route}", json=payload, headers=AUTH_HEADERS)
    assert response.status_code == 429
    assert response.headers["Retry-After"] == "1"
    clock[0] = 160.0
    client.post(f"/api/v1/auth/{route}", json=payload, headers=AUTH_HEADERS)
    assert len(calls) == limit + 1


def test_limiter_independent_clients_scopes_and_bounded_memory(monkeypatch):
    clock = [100.0]
    monkeypatch.setattr(limits, "monotonic", lambda: clock[0])
    limiter = limits.AuthAttemptLimiter(capacity=3)
    assert limiter.retry_after("login", "192.0.2.1", 1) is None
    assert limiter.retry_after("login", "192.0.2.1", 1) == 60
    clock[0] += 5.2
    assert limiter.retry_after("login", "192.0.2.2", 1) is None
    assert limiter.retry_after("registration", "192.0.2.1", 1) is None
    for index in range(100):
        assert limiter.retry_after("login", f"198.51.100.{index}", 1) == ceil(54.8)
    assert len(limiter.entries) == 3
    # Saturation preserves existing budgets instead of evicting blocked clients.
    assert limiter.retry_after("login", "192.0.2.1", 1) == ceil(54.8)
    clock[0] = 160.0
    assert limiter.retry_after("login", "198.51.100.1", 1) is None
    assert len(limiter.entries) == 3
    clock[0] = 220.0
    assert limiter.retry_after("login", "198.51.100.2", 1) is None
    assert len(limiter.entries) == 1


def test_limiter_concurrent_attempts_observe_one_shared_budget(monkeypatch):
    monkeypatch.setattr(limits, "monotonic", lambda: 100.0)
    limiter = limits.AuthAttemptLimiter()
    with ThreadPoolExecutor(max_workers=16) as executor:
        results = list(
            executor.map(lambda _: limiter.retry_after("login", "client", 10), range(64))
        )
    assert results.count(None) == 10
    assert results.count(60) == 54
    assert limiter.entries[("login", "client")] == (10, 160.0)


@pytest.mark.parametrize("trusted", [False, True])
def test_only_explicitly_trusted_proxy_can_resolve_independent_clients(
    client, monkeypatch, trusted
):
    def reject(*args):
        raise service.AuthenticationFailed

    monkeypatch.setattr(service, "login", reject)
    client.app.dependency_overrides[get_db] = lambda: None
    app = ProxyHeadersMiddleware(client.app, trusted_hosts=["10.0.0.1"])
    peer = "10.0.0.1" if trusted else "198.51.100.5"
    with TestClient(app, client=(peer, 1234)) as proxy:
        for _ in range(10):
            assert (
                proxy.post(
                    "/api/v1/auth/login",
                    json=LOGIN,
                    headers={**AUTH_HEADERS, "X-Forwarded-For": "192.0.2.1"},
                ).status_code
                == 401
            )
        response = proxy.post(
            "/api/v1/auth/login",
            json=LOGIN,
            headers={**AUTH_HEADERS, "X-Forwarded-For": "192.0.2.2"},
        )
        assert response.status_code == (401 if trusted else 429)


@pytest.mark.parametrize("production", [False, True])
def test_security_headers_cover_success_errors_cors_and_server_errors(monkeypatch, production):
    monkeypatch.setenv("ENVIRONMENT", "production" if production else "development")
    monkeypatch.setenv(
        "DATABASE_URL", "postgresql+psycopg://test@localhost/test?sslmode=verify-full"
    )
    monkeypatch.setenv("REFRESH_COOKIE_SECURE", "true" if production else "false")
    origin = "https://eduflow.example" if production else AUTH_HEADERS["Origin"]
    monkeypatch.setenv("AUTH_ALLOWED_ORIGINS", f'["{origin}"]')
    monkeypatch.setenv("CORS_ORIGINS", f'["{origin}"]')
    get_settings.cache_clear()
    app = create_app()
    app.dependency_overrides[get_db] = lambda: None

    @app.get("/api/v1/test-error")
    def fail():
        raise RuntimeError("private server details")

    with TestClient(app, raise_server_exceptions=False) as browser:
        requests = [
            ("GET", "/api/v1/health", {}, 200),
            ("GET", "/api/v1/missing", {}, 404),
            ("GET", "/api/v1", {}, 404),
            ("GET", "/api/v1/users/me", {}, 401),
            ("POST", "/api/v1/auth/login", {"json": {}}, 403),
            (
                "POST",
                "/api/v1/auth/login",
                {"json": {}, "headers": {"Origin": origin, "X-CSRF-Token": "1"}},
                422,
            ),
            ("GET", "/api/v1/test-error", {}, 500),
        ]
        for method, path, kwargs, status in requests:
            response = browser.request(method, path, **kwargs)
            assert response.status_code == status
            assert_security_headers(response, production=production)
            assert "private server details" not in response.text
        response = browser.get("/api/v1/test-error", headers={"Origin": origin})
        assert response.status_code == 500
        assert response.headers["Access-Control-Allow-Origin"] == origin
        assert_security_headers(response, production=production)
        for allowed in (True, False):
            response = browser.options(
                "/api/v1/auth/login",
                headers={
                    "Origin": origin if allowed else "https://unapproved.example",
                    "Access-Control-Request-Method": "POST",
                    "Access-Control-Request-Headers": "content-type,x-csrf-token",
                },
            )
            assert response.status_code == (200 if allowed else 400)
            assert_security_headers(response, production=production)
            assert ("Access-Control-Allow-Origin" in response.headers) == allowed


@pytest.mark.parametrize("host", ["ep-example.neon.tech", "ep-example-pooler.neon.tech"])
@pytest.mark.parametrize(
    "query",
    ["sslmode=verify-full", "sslmode=require&channel_binding=require"],
)
def test_production_tls_accepts_neon_direct_and_pooled_without_connecting(monkeypatch, host, query):
    settings = Settings(
        _env_file=None,
        environment="production",
        database_url=f"postgresql://test@{host}/test?{query}",
        refresh_cookie_secure=True,
        auth_allowed_origins=["https://eduflow.example"],
        cors_origins=[],
    )
    calls = []
    monkeypatch.setattr(session, "get_settings", lambda: settings)
    monkeypatch.setattr(session, "create_engine", lambda url, **kwargs: calls.append((url, kwargs)))
    session.get_engine.cache_clear()
    try:
        session.get_engine()
        url = make_url(calls[0][0])
        assert url.drivername == "postgresql+psycopg"
        assert url.host == host
        assert str(url.query["sslmode"]) in {"require", "verify-full"}
        assert calls[0][1]["connect_args"] == {"connect_timeout": 5}
    finally:
        session.get_engine.cache_clear()


@pytest.mark.parametrize(
    "query",
    [
        "",
        "sslmode=disable",
        "sslmode=allow",
        "sslmode=prefer",
        "sslmode=require",
        "sslmode=verify-ca",
        "sslmode=require&channel_binding=prefer",
        "sslmode=verify-full&sslmode=disable",
        "sslmode=verify-full&channel_binding=require&channel_binding=disable",
        "sslmode=require&channel_binding=require&channel_binding=disable",
    ],
)
def test_production_settings_reject_unverified_or_ambiguous_tls(query):
    with pytest.raises(ValidationError, match="requires verified TLS"):
        Settings(
            _env_file=None,
            environment="production",
            database_url=f"postgresql+psycopg://test@localhost/test?{query}",
            refresh_cookie_secure=True,
            auth_allowed_origins=["https://eduflow.example"],
            cors_origins=[],
        )


@pytest.mark.parametrize("query", ["", "?sslmode=disable"])
def test_development_settings_preserve_local_postgres_compatibility(query):
    settings = Settings(
        _env_file=None,
        environment="development",
        database_url=f"postgresql+psycopg://test@localhost/test{query}",
    )
    assert str(settings.database_url).endswith(f"/test{query}")
