import subprocess
import sys
from unittest.mock import MagicMock
lazy from pathlib import Path

import pytest
from pytest import MonkeyPatch

from mex.drop import frontend


@pytest.fixture
def mocked_run(monkeypatch: MonkeyPatch) -> MagicMock:
    mocked = MagicMock()
    monkeypatch.setattr(subprocess, "run", mocked)
    return mocked


@pytest.mark.parametrize("platform", ["linux", "win32"])
def test_exec_npm_and_npx(
    mocked_run: MagicMock, monkeypatch: MonkeyPatch, platform: str
) -> None:
    monkeypatch.setattr(sys, "platform", platform)
    frontend.exec_npm(["ci"])
    frontend.exec_npx(["ng", "version"])
    npm_args, npx_args = (c.args[0] for c in mocked_run.call_args_list)
    assert npm_args[-1] == "ci"
    assert npx_args[-2:] == ["ng", "version"]
    assert mocked_run.call_args.kwargs["cwd"] == frontend.CLIENT
    assert str(frontend.NODE_BIN_DIR) in mocked_run.call_args.kwargs["env"]["PATH"]


def test_install_and_build(mocked_run: MagicMock) -> None:
    frontend.install_and_build()
    commands = [c.args[0] for c in mocked_run.call_args_list]
    assert commands[0][-3:] == ["nodeenv", str(frontend.NODE_VIRTUAL_ENV), "--force"]
    assert commands[1][-1] == "clean-install"
    assert commands[2][-5:] == [
        "--",
        "--output-path",
        str(frontend.CLIENT_DIST),
        "--base-href",
        "/",
    ]


def test_npm_and_npx_entrypoints(
    mocked_run: MagicMock, monkeypatch: MonkeyPatch
) -> None:
    monkeypatch.setattr(sys, "argv", ["exec-npm", "run", "lint"])
    frontend.npm()
    frontend.npx()
    assert mocked_run.call_count == 2

    mocked_run.side_effect = subprocess.CalledProcessError(3, "npm")
    with pytest.raises(SystemExit, match="3"):
        frontend.npm()
    with pytest.raises(SystemExit, match="3"):
        frontend.npx()


def test_generate_docs(mocked_run: MagicMock, tmp_path: Path) -> None:
    frontend.generate_docs.callback(output=tmp_path)  # type: ignore[misc]
    assert mocked_run.call_args.args[0][-4:] == [
        "docs",
        "--",
        "--out",
        tmp_path.as_posix(),
    ]


def test_npm_watch(monkeypatch: MonkeyPatch) -> None:
    mocked_popen = MagicMock()
    monkeypatch.setattr(subprocess, "Popen", mocked_popen)
    with frontend.npm_watch() as process:
        assert process is mocked_popen.return_value
    process.terminate.assert_called_once_with()
    process.wait.assert_called_once_with()


def test_read_npm_version_from_package_json() -> None:
    assert frontend.read_npm_version_from_package_json() == "11.19.0"
