import json
import pathlib
import time
from io import BytesIO
from pathlib import Path
from typing import TYPE_CHECKING, Any
from unittest.mock import AsyncMock, Mock, call

import pandas as pd
import pytest
from pytest import MonkeyPatch
lazy from fastapi.testclient import TestClient

from mex.common.testing import Joker
from mex.drop.api import main as api_main
from mex.drop.api.main import get_subdirectory_stats
from mex.drop.files_io import ALLOWED_CONTENT_TYPES
from tests.conftest import TESTDATA_DIR
lazy from mex.drop.settings import DropSettings

if TYPE_CHECKING:
    from mex.drop.types import EntityType, XSystem


@pytest.fixture
def dropped_data(settings: DropSettings) -> dict[str, Any]:
    """Dictionary of api key, x-system name, entity type and content."""
    data = {
        "content": {"foo": "bar"},
        "api_key": "api-test-key",
        "x_system": "test_system",
        "entity_type": "foo.json",
    }
    x_system_dir = settings.drop_directory / str(data["x_system"])
    expected_file = x_system_dir / str(data["entity_type"])
    x_system_dir.mkdir(parents=True)
    with expected_file.open("w") as handle:
        json.dump(data["content"], handle)
    return data


@pytest.mark.parametrize(
    (
        "api_key",
        "x_system",
        "entity_type",
        "expected_response_code",
        "content_type",
        "expected_content",
    ),
    [
        pytest.param(
            "api-test-key",
            "test_system",
            "valid_entity_type",
            200,
            "application/json",
            {
                "asd": "def",
                "foo": 1,
                "bar": 1.2,
                "list": [1, 2, 3],
                "dict": {"a": "b"},
            },
            id="valid",
        ),
        pytest.param(
            "api-test-key",
            "foo_system",
            "valid_entity_type",
            200,
            "text/csv",
            "asd,foo,bar,list,dict.a\ndef,1,1.2,\"[1, 2, 3]\",\"{'a': 'b'}\"\n",
            id="valid csv",
        ),
        pytest.param(
            "api-test-key",
            "test_system",
            "valid_entity_type",
            200,
            "application/xml",
            (TESTDATA_DIR / "test.xml").read_text(),
            id="valid xml",
        ),
        pytest.param(
            "api-test-key",
            "test_system",
            "valid_entity_type",
            200,
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            (TESTDATA_DIR / "test.xlsx").read_bytes(),
            id="valid xlsx",
        ),
        pytest.param(
            "api-test-key",
            "test_system",
            "valid_entity_type",
            400,
            "application/pdf",
            "foo",
            id="invalid content type",
        ),
        pytest.param(
            "api-test-key",
            "test_system",
            "invalid entity type",
            422,
            "application/json",
            {
                "asd": "def",
                "foo": 1,
                "bar": 1.2,
                "list": [1, 2, 3],
                "dict": {"a": "b"},
            },
            id="invalid entity type",
        ),
        pytest.param(
            "api-test-key",
            "invalid x_system",
            "valid_entity_type",
            422,
            "application/json",
            {
                "asd": "def",
                "foo": 1,
                "bar": 1.2,
                "list": [1, 2, 3],
                "dict": {"a": "b"},
            },
            id="invalid x_system",
        ),
        pytest.param(
            None,
            "test_system",
            "valid_entity_type",
            401,
            "application/json",
            {
                "asd": "def",
                "foo": 1,
                "bar": 1.2,
                "list": [1, 2, 3],
                "dict": {"a": "b"},
            },
            id="missing header",
        ),
        pytest.param(
            "invalid-key",
            "test_system",
            "valid_entity_type",
            401,
            "application/json",
            {
                "asd": "def",
                "foo": 1,
                "bar": 1.2,
                "list": [1, 2, 3],
                "dict": {"a": "b"},
            },
            id="invalid api_key",
        ),
        pytest.param(
            "api-key-one",
            "foo_system",
            "valid_entity_type",
            403,
            "application/json",
            {
                "asd": "def",
                "foo": 1,
                "bar": 1.2,
                "list": [1, 2, 3],
                "dict": {"a": "b"},
            },
            id="unauthorized x_system",
        ),
    ],
)
def test_drop_data(  # noqa: PLR0913, PLR0917
    client: TestClient,
    api_key: str | None,
    x_system: XSystem,
    entity_type: EntityType,
    expected_response_code: int,
    content_type: str,
    expected_content: dict[str, Any] | str | bytes,
    monkeypatch: MonkeyPatch,
    settings: DropSettings,
) -> None:
    mocked_sink = AsyncMock(return_value=None)
    monkeypatch.setattr(api_main, "json_sink", mocked_sink)

    if api_key:
        client.headers.update({"X-API-Key": api_key})
    client.headers.update({"Content-Type": content_type})

    if content_type == "application/json":
        response = client.post(f"/v0/{x_system}/{entity_type}", json=expected_content)
    else:
        assert not isinstance(expected_content, dict)
        response = client.post(
            f"/v0/{x_system}/{entity_type}", content=expected_content
        )
    assert response.status_code == expected_response_code, response.text

    if 200 <= response.status_code < 300:
        base_path = settings.drop_directory / x_system / entity_type
        expected_file = base_path.with_suffix(ALLOWED_CONTENT_TYPES[content_type])

        if content_type == "application/json":
            assert mocked_sink.call_args == call(expected_content, expected_file)
        else:
            saved_content = expected_file.read_bytes()

            if content_type in {"text/csv", "text/tab-separated-values"}:
                assert saved_content.decode("utf-8") == expected_content
            elif content_type in {
                "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                "application/vnd.ms-excel",
            }:
                assert isinstance(expected_content, bytes)
                original_df = pd.read_excel(BytesIO(expected_content), sheet_name=None)
                saved_df = pd.read_excel(BytesIO(saved_content), sheet_name=None)

                assert original_df.keys() == saved_df.keys()

                for sheet in original_df:
                    pd.testing.assert_frame_equal(original_df[sheet], saved_df[sheet])


@pytest.mark.parametrize(
    ("api_key", "x_system", "expected_response_code", "files"),
    [
        pytest.param(
            "api-test-key",
            "test_system",
            202,
            [
                ("file1.json", "file1 content", "application/json"),
                ("file2.csv", "1,2,3", "text/csv"),
            ],
            id="valid",
        ),
        pytest.param(
            "api-test-key",
            "test_system",
            202,
            [("file1.xls", "file1 content", "application/vnd.ms-excel")],
            id="valid xls",
        ),
        pytest.param(
            "api-test-key",
            "test_system",
            422,
            [("file1.html", "file1 content", "text/html")],
            id="invalid file format",
        ),
        ("api-test-key", "foo_system", 422, {}),
        pytest.param(
            "api-test-key",
            "invalid x_system",
            422,
            [("file1.json", "file1 content", "application/json")],
            id="missing upload",
        ),
        pytest.param(
            None,
            "test_system",
            401,
            [("file1.json", "file1 content", "application/json")],
            id="invalid x_system",
        ),
        pytest.param(
            "invalid-key",
            "test_system",
            401,
            [("file1.json", "file1 content", "application/json")],
            id="missing header",
        ),
        pytest.param(
            "api-key-one",
            "foo_system",
            403,
            [("file1.json", "file1 content", "application/json")],
            id="invalid api_key",
        ),
        pytest.param(
            "api-test-key",
            "test_system",
            400,
            [
                ("file1.json", "file1 content", "application/json"),
                ("file1.json", "file1 different content", "application/json"),
            ],
            id="unauthorized x_system",
        ),
    ],
)
def test_drop_multiple_files(  # noqa: PLR0913, PLR0917
    client: TestClient,
    api_key: str | None,
    x_system: XSystem,
    expected_response_code: int,
    files: list[tuple[str, str, str]],
    settings: DropSettings,
) -> None:
    files_data = [
        ("files", (name, BytesIO(content.encode()), content_type))
        for name, content, content_type in files
    ]
    response = client.post(
        f"/v0/{x_system}",
        headers={"X-API-Key": api_key} if api_key else {},
        files=files_data,
    )
    assert response.status_code == expected_response_code, response.text
    if 200 <= response.status_code < 300 and files:
        for name, content, _ in files:
            expected_file1 = Path(settings.drop_directory, x_system, name)
            assert expected_file1.read_text() == content


def test_download_data(client: TestClient, dropped_data: dict[str, Any]) -> None:
    client.headers.update({"X-API-Key": dropped_data["api_key"]})
    response = client.get(
        f"/v0/{dropped_data['x_system']}/{dropped_data['entity_type']}",
    )
    assert response.status_code == 200, response
    assert response.json() == dropped_data["content"]

    response = client.get(
        f"/v0/{dropped_data['x_system']}/entity_that_does_not_exist",
    )
    assert response.status_code == 404, response


def test_list_x_systems(client: TestClient, dropped_data: dict[str, Any]) -> None:
    response = client.get("/v0/", headers={"X-API-Key": "i-do-what-i-want"})
    assert response.status_code == 200, response.text
    assert response.json() == {"x-systems": [f"{dropped_data['x_system']}"]}


def test_list_x_systems_forbidden(client: TestClient) -> None:
    response = client.get("/v0/", headers={"X-API-Key": "alice"})
    assert response.status_code == 403


def test_list_entity_types(client: TestClient, dropped_data: dict[str, Any]) -> None:
    client.headers.update({"X-API-Key": dropped_data["api_key"]})
    response = client.get(
        f"/v0/{dropped_data['x_system']}",
    )
    assert response.status_code == 200, response.text
    assert response.json() == {"entity-types": [f"{dropped_data['entity_type']}"]}

    response = client.get(
        "/v0/x_system_that_does_not_exist",
    )
    assert response.status_code == 404, response.text


def test_list_entity_types_forbidden(client: TestClient) -> None:
    client.headers.update({"X-API-Key": "alice"})
    response = client.get("/v0/test_system")
    assert response.status_code == 403, response.text


def test_health_check(client: TestClient) -> None:
    response = client.get("/_system/check")
    assert response.status_code == 200, response.text
    assert response.json() == {"status": "ok", "version": Joker()}


def test_get_subdirectory_stats(settings: DropSettings) -> None:
    pathlib.Path(settings.drop_directory).mkdir()

    # subdir 1: fake_dir
    subdir1 = settings.drop_directory / "fake_dir"
    subdir1.mkdir()
    (subdir1 / "file1.txt").write_text("test 1")
    time.sleep(0.01)  # Make sure modification times are different
    (subdir1 / "file2.pdf").write_text("test 2")
    fake_dir_mtime = (subdir1 / "file2.pdf").stat().st_mtime

    # subdir 2: other_fake_dir
    subdir2 = settings.drop_directory / "other_fake_dir"
    subdir2.mkdir()
    (subdir2 / "file.log").write_text("test 3")
    other_fake_dir_mtime = (subdir2 / "file.log").stat().st_mtime

    # subdir 3: empty
    subdir3 = settings.drop_directory / "empty"
    subdir3.mkdir()
    empty_mtime = subdir3.stat().st_mtime

    # files at root should be ignored
    (settings.drop_directory / "root_file.txt").write_text("ignore me")

    stats = get_subdirectory_stats(pathlib.Path(settings.drop_directory))

    stats_dict = {name: (count, mtime) for name, count, mtime in stats}

    assert len(stats_dict) == 3  # 3 subdirectories
    assert "root_file.txt" not in stats_dict  # ignored file in root

    # fake_dir
    assert "fake_dir" in stats_dict
    assert stats_dict["fake_dir"][0] == 2  # 2 files
    assert stats_dict["fake_dir"][1] == fake_dir_mtime

    # other_fake_dir
    assert "other_fake_dir" in stats_dict
    assert stats_dict["other_fake_dir"][0] == 1  # 1 file
    assert stats_dict["other_fake_dir"][1] == other_fake_dir_mtime

    # empty
    assert "empty" in stats_dict
    assert stats_dict["empty"][0] == 0  # 0 files
    assert stats_dict["empty"][1] == empty_mtime


def test_prometheus_metrics(monkeypatch: MonkeyPatch, client: TestClient) -> None:
    fake_stats = [("fakes", 5, 1761219898.0), ("other_fakes", 1, 1761219962.0)]

    mocked_get_stats = Mock(return_value=fake_stats)
    monkeypatch.setattr(api_main, "get_subdirectory_stats", mocked_get_stats)

    expected_output = (
        "# TYPE drop_directory_files_count gauge\n"
        'drop_directory_files_count{directory="fakes"} 5\n'
        'drop_directory_files_count{directory="other_fakes"} 1\n\n'
        "# TYPE drop_directory_last_modified_timestamp gauge\n"
        'drop_directory_last_modified_timestamp{directory="fakes"} 1761219898.0\n'
        'drop_directory_last_modified_timestamp{directory="other_fakes"} 1761219962.0\n'
    )

    response = client.get("/_system/metrics")

    assert response.status_code == 200, response.text
    assert response.text == expected_output


@pytest.mark.parametrize(
    ("chunked"),
    [False, True],
    ids=["content-length", "chunked"],
)
def test_drop_data_too_large(
    client: TestClient,
    settings: DropSettings,
    monkeypatch: MonkeyPatch,
    chunked: bool,  # noqa: FBT001
) -> None:
    monkeypatch.setattr(settings, "drop_max_upload_size", 10)
    body = b"a,b\n" * 10
    response = client.post(
        "/v0/test_system/foo",
        content=iter([body[:20], body[20:]]) if chunked else body,
        headers={"X-API-Key": "api-test-key", "Content-Type": "text/csv"},
    )
    assert response.status_code == 413, response.text
    assert response.json() == {
        "detail": "Request body exceeds the maximum size of 10 bytes."
    }
    assert not (settings.drop_directory / "test_system").exists()


def test_drop_multiple_files_too_large(
    client: TestClient, settings: DropSettings, monkeypatch: MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "drop_max_upload_size", 100)
    response = client.post(
        "/v0/test_system",
        files=[("files", ("foo.csv", b"a,b\n" * 100, "text/csv"))],
        headers={"X-API-Key": "api-test-key"},
    )
    assert response.status_code == 413, response.text
    assert not (settings.drop_directory / "test_system").exists()


def test_drop_data_within_limit(
    client: TestClient, settings: DropSettings, monkeypatch: MonkeyPatch
) -> None:
    monkeypatch.setattr(settings, "drop_max_upload_size", 100)
    response = client.post(
        "/v0/test_system/foo",
        content=b"a,b\n1,2\n",
        headers={"X-API-Key": "api-test-key", "Content-Type": "text/csv"},
    )
    assert response.status_code == 200, response.text
