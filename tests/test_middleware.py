from typing import TYPE_CHECKING

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pytest import MonkeyPatch
from starlette.responses import PlainTextResponse

from mex.drop.main import create_fastapi
from mex.drop.middleware import (
    API_CSP,
    APP_CSP,
    DOCS_CSP,
    SECURITY_HEADERS,
    RequestSizeLimitMiddleware,
    add_security_headers,
)
lazy from mex.drop.settings import DropSettings

if TYPE_CHECKING:
    from starlette.types import Receive, Scope, Send


@pytest.mark.parametrize(
    ("path", "expected_csp", "expected_cache_control"),
    [
        ("/", APP_CSP, "no-cache"),
        ("/docs", DOCS_CSP, "no-cache"),
        ("/v0/foo", API_CSP, "no-store"),
        ("/_system/check", API_CSP, "no-store"),
    ],
    ids=["app", "docs", "api", "system"],
)
def test_add_security_headers(
    path: str, expected_csp: str, expected_cache_control: str
) -> None:
    app = FastAPI()

    @app.get("/{path:path}")
    def catch_all(path: str) -> dict[str, str]:
        return {"path": path}

    add_security_headers(app)

    with TestClient(app) as client:
        response = client.get(path)

    assert response.headers["Content-Security-Policy"] == expected_csp
    assert response.headers["Cache-Control"] == expected_cache_control
    for name, value in SECURITY_HEADERS.items():
        assert response.headers[name] == value


def test_redoc_is_disabled() -> None:
    assert create_fastapi("api").redoc_url is None


def test_request_size_limit_middleware_without_exception_handling(
    settings: DropSettings, monkeypatch: MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "drop_max_upload_size", 10)

    async def raw_app(scope: Scope, receive: Receive, send: Send) -> None:
        while (await receive()).get("more_body"):
            pass
        await PlainTextResponse("ok")(scope, receive, send)

    client = TestClient(RequestSizeLimitMiddleware(raw_app))
    response = client.post("/", content=iter([b"x" * 8, b"x" * 8]))
    assert response.status_code == 413
    assert response.json() == {
        "detail": "Request body exceeds the maximum size of 10 bytes."
    }
    assert client.post("/", content=iter([b"x" * 4, b"x" * 4])).text == "ok"
