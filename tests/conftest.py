import json
import re
from pathlib import Path
from re import Pattern
from typing import Any, cast
lazy from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from mex.drop.main import create_fastapi
from mex.drop.settings import DropSettings
from mex.drop.types import APIKey, UserDatabase

pytest_plugins = ("mex.common.testing.plugin",)
TESTDATA_DIR = Path(__file__).parent / "test_files"
I18N_DIR = Path(__file__).parent.parent / "mex" / "drop" / "client" / "public" / "i18n"


TEST_USER_DATABASE = UserDatabase(
    {
        APIKey("api-key-one"): ["test_system"],
        APIKey("john-doe"): ["test_system", "foo_system"],
        APIKey("api-test-key"): [
            "test_system",
            "foo_system",
            "x_system_that_does_not_exist",
        ],
        APIKey("alice"): ["foo_system"],
        APIKey("i-do-what-i-want"): ["admin"],
    }
)


@pytest.fixture(scope="session")
def browser_context_args(
    browser_context_args: dict[str, Any],
) -> dict[str, Any]:
    """Run the playwright test browser in a larger resolution than its default."""
    return {
        **browser_context_args,
        "viewport": {
            "width": 1600,
            "height": 900,
        },
    }


@pytest.fixture(autouse=True)
def isolate_work_dir(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    is_integration_test: bool,  # noqa: FBT001
) -> None:
    """Set the `MEX_WORK_DIR` environment variable to a temp path for all tests."""
    if not is_integration_test:
        monkeypatch.setenv("MEX_WORK_DIR", str(tmp_path))


@pytest.fixture(autouse=True)
def settings(
    is_integration_test: bool,  # noqa: FBT001
) -> DropSettings:
    """Load the settings for this pytest session."""
    settings = DropSettings.get()
    if not is_integration_test:
        settings.drop_api_key_database = TEST_USER_DATABASE
    return settings


@pytest.fixture
def api_url(settings: DropSettings) -> str:
    """Return the base url of the running drop api."""
    return f"http://{settings.drop_host}:{settings.drop_port}"


@pytest.fixture
def client() -> TestClient:
    """Return a fastAPI test client initialized with our app."""
    with TestClient(
        create_fastapi("api"), raise_server_exceptions=False
    ) as test_client:
        return test_client


@pytest.fixture
def get_test_key() -> Callable[[str], str]:
    def _get_test_key(system: str) -> str:
        settings = DropSettings.get()
        secret_key = [
            key
            for key, x_sys in settings.drop_api_key_database.items()
            if system in x_sys
        ]
        if not secret_key:
            msg = f"Test key not found in database: {settings.drop_api_key_database}"
            raise ValueError(msg)
        return secret_key[0].get_secret_value()

    return _get_test_key


def get_ui_label(locale_id: str, label_id: str) -> str:
    """Get the ui label for the given label_id in the given locale."""
    translations = json.loads(
        (I18N_DIR / f"{locale_id}.json").read_text(encoding="utf-8")
    )
    return cast("str", translations[label_id])


def build_ui_label_regex(label_id: str) -> Pattern[str]:
    """Match the label for the given label_id in any of the available locales."""
    ui_labels = (
        re.escape(get_ui_label(i18n_file.stem, label_id))
        for i18n_file in sorted(I18N_DIR.glob("*.json"))
    )
    return re.compile(f"({'|'.join(ui_labels)})")
