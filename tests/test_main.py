from typing import Literal

import pytest
from fastapi.testclient import TestClient
from starlette.routing import Mount

from mex.drop.api.main import router as api_router
from mex.drop.main import create_fastapi


@pytest.mark.parametrize(
    ("startup", "expect_api", "expect_static"),
    [
        ("both", True, True),
        ("api", True, False),
        ("frontend", False, True),
    ],
    ids=["both", "api-only", "frontend-only"],
)
def test_create_fastapi(
    startup: Literal["api", "frontend", "both"],
    expect_api: bool,  # noqa: FBT001
    expect_static: bool,  # noqa: FBT001
) -> None:
    app = create_fastapi(startup)
    mount_paths = [r.path for r in app.routes if isinstance(r, Mount)]
    assert ("" in mount_paths) == expect_static
    included_routers = [
        x for r in app.routes if (x := getattr(r, "original_router", None))
    ]
    assert (api_router in included_routers) == expect_api


@pytest.mark.parametrize(
    ("path", "accept", "expected_status", "expected_body"),
    [
        ("/favicon.ico", "*/*", 200, None),
        ("/nonexistent", "text/html", 200, "MEx Drop"),
        ("/missing.js", "application/javascript", 404, None),
        ("/_system/check", "application/json", 200, '"status":"ok"'),
    ],
    ids=["existing-file", "spa-fallback", "missing-asset-404", "api-route"],
)
def test_spa_static_files(
    path: str,
    accept: str,
    expected_status: int,
    expected_body: str | None,
) -> None:
    with TestClient(create_fastapi("both")) as client:
        response = client.get(path, headers={"accept": accept})
    assert response.status_code == expected_status
    if expected_body:
        assert expected_body in response.text
