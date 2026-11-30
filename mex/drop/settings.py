from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator

from mex.common.settings import BaseSettings
from mex.common.types import WorkPath
from mex.drop.types import APIKey, UserDatabase, XSystem


class DropSettings(BaseSettings):
    """Settings definition for the drop server."""

    drop_host: str = Field(
        "localhost",
        min_length=1,
        max_length=250,
        description="Host that the drop server will run on.",
        validation_alias="MEX_DROP_HOST",
    )
    drop_port: int = Field(
        8020,
        gt=0,
        lt=65536,
        description="Port that the drop server should listen on.",
        validation_alias="MEX_DROP_PORT",
    )
    drop_base_href: Literal["/", "/drop/"] = Field(
        "/",
        description="Base path that the drop server and frontend are served under.",
        validation_alias="MEX_DROP_BASE_HREF",
    )
    drop_cors_allowed_origins: list[str] = Field(
        [],
        description=(
            "Origins that browsers may call the drop api from, e.g. "
            '`["https://admin.example.org"]`. Empty means same-origin only.'
        ),
        validation_alias="MEX_DROP_CORS_ALLOWED_ORIGINS",
    )
    drop_client_dir: Path = Field(
        Path(__file__).parent.resolve() / "client" / "dist",
        description="Directory containing the pre-built frontends, one subdirectory "
        "per base href, i.e. `browser` for `/` and `drop/browser` for `/drop/`.",
        validation_alias="MEX_DROP_CLIENT_DIR",
    )
    drop_directory: WorkPath = Field(
        WorkPath("data"),
        description="Root directory that the drop server should save files in, "
        "absolute or relative to `work_dir`.",
        validation_alias="MEX_DROP_DIRECTORY",
    )
    drop_max_upload_size: int = Field(
        100 * 1024 * 1024,
        gt=0,
        description="Maximum size in bytes of a single upload request to the drop "
        "server. Also used as the per-file limit of the upload page.",
        validation_alias="MEX_DROP_MAX_UPLOAD_SIZE",
    )
    drop_api_key_database: UserDatabase = Field(
        UserDatabase({}),
        description="Database of API keys.",
        validation_alias="MEX_DROP_API_KEY_DATABASE",
    )

    @field_validator("drop_api_key_database", mode="before")
    @classmethod
    def validate_user_database(cls, value: dict[str, list[str]]) -> UserDatabase:
        """Ensure keys are APIKeys and values are XSystems."""
        return UserDatabase(
            {
                key if isinstance(key, APIKey) else APIKey(key): [
                    XSystem(x) for x in x_systems
                ]
                for key, x_systems in value.items()
            }
        )
