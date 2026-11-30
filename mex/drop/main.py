from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, Literal

import click
import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from starlette import status
from starlette.datastructures import Headers
from starlette.exceptions import HTTPException as StarletteHTTPException

from mex.common.logging import logger
from mex.drop.api.main import router as api_router
from mex.drop.frontend import STATIC_DIR, npm_watch
from mex.drop.logging import UVICORN_LOGGING_CONFIG
from mex.drop.middleware import RequestSizeLimitMiddleware, add_security_headers
from mex.drop.settings import DropSettings

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator

    from starlette.responses import Response
    from starlette.types import Scope


class SPAStaticFiles(StaticFiles):
    """Custom implementation of StaticFiles for Single Page Applications (SPA)."""

    async def get_response(self, path: str, scope: Scope) -> Response:
        """Try to serve the file at 'path', or fall back to 'index.html' for SPA.

        This allows browser-based navigation to work correctly.
        """
        try:
            return await super().get_response(path, scope)
        except (HTTPException, StarletteHTTPException) as error:
            if error.status_code != status.HTTP_404_NOT_FOUND:
                raise
            # Only fall back to index.html for SPA navigation requests
            # (i.e. browsers asking for HTML). Asset requests get a real 404.
            if "text/html" not in Headers(scope=scope).get("accept", ""):
                raise
            return await super().get_response("index.html", scope)


def get_root_path() -> str:
    """Get the root path the app is served under, derived from the base href."""
    settings = DropSettings.get()
    return "" if settings.drop_base_href == "/" else settings.drop_base_href.rstrip("/")


@asynccontextmanager
async def dev_lifespan(_: FastAPI) -> AsyncGenerator[None]:  # pragma: no cover
    """Run npm watch during dev mode."""
    logger.info("Starting npm run watch")
    with npm_watch():
        yield
    logger.info("Stopped npm run watch")


def create_fastapi(
    startup: Literal["api", "frontend", "both"] = "both",
    mode: Literal["dev"] | None = None,
) -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = DropSettings.get()
    app = FastAPI(
        title="mex-drop",
        version="v0",
        contact={"name": "MEx Team", "email": "mex@rki.de"},
        description="Upload and download data for the MEx service.",
        redoc_url=None,
        lifespan=dev_lifespan if mode == "dev" else None,
        root_path=get_root_path(),
    )
    # added first so it runs inside the security headers middleware, which would
    # otherwise wrap the 413 raised while reading the body into an ExceptionGroup
    app.add_middleware(RequestSizeLimitMiddleware)
    add_security_headers(app)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.drop_cors_allowed_origins,
        allow_methods=["GET", "POST"],
        allow_headers=["Accept", "Content-Type", "X-API-Key"],
    )
    if startup in ["api", "both"]:
        app.include_router(api_router)
    if startup in ["frontend", "both"]:
        app.mount(
            "/",
            SPAStaticFiles(directory=STATIC_DIR, html=True),
            name="spa-static-files",
        )
    return app


@click.command()
@click.option(
    "--startup",
    type=click.Choice(["api", "frontend", "both"]),
    default="both",
    help="Define what should start 'api', 'frontend' or 'both'.",
)
@click.option(
    "--dev",
    "-d",
    is_flag=True,
    default=False,
    help="Define if started in dev mode to watch angular src and rebuild on change.",
)
def main(
    *,
    startup: Literal["api", "frontend", "both"] = "both",
    dev: bool = False,
) -> None:  # pragma: no cover
    """Start the mex-drop api and frontend."""
    settings = DropSettings.get()
    app = create_fastapi(startup, "dev" if dev else None)
    uvicorn.run(
        app,
        host=settings.drop_host,
        port=settings.drop_port,
        root_path=get_root_path(),
        log_config=UVICORN_LOGGING_CONFIG,
        headers=[("server", "mex-drop")],
    )


if __name__ == "__main__":  # pragma: no cover
    main()
