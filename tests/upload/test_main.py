lazy from collections.abc import Callable

import httpx
import pytest
from playwright.sync_api import Page, expect

from tests.conftest import TESTDATA_DIR, build_ui_label_regex


@pytest.fixture
def upload_page(
    page: Page,
    base_url: str,
    get_test_key: Callable[[str], str],
) -> Page:
    page.goto(base_url)
    page.get_by_test_id("input-api-key").fill(get_test_key("test"))
    page.get_by_test_id("input-x-system").fill("test")
    page.get_by_test_id("login-button").click()
    return page


@pytest.mark.integration
def test_upload(
    upload_page: Page,
    api_url: str,
    get_test_key: Callable[[str], str],
) -> None:
    page = upload_page
    with page.expect_file_chooser() as fc_info:
        page.get_by_test_id("select-files-button").click()
    file_chooser = fc_info.value
    file_chooser.set_files(str(TESTDATA_DIR / "test.csv"))

    expect(page.get_by_text("test.csv")).to_be_visible()
    page.screenshot(path="tests_test_main_test_index-after-select.png")

    page.get_by_test_id("submit-button").click()
    page.screenshot(path="tests_test_main_test_index-after-submit.png")

    expect(page.get_by_text("test.csv")).not_to_be_visible()

    response = httpx.get(
        f"{api_url}/v0/test/test.csv",
        headers={"X-API-Key": get_test_key("test")},
    )
    assert response.status_code == 200
    assert response.text == (TESTDATA_DIR / "test.csv").read_text()


@pytest.mark.integration
def test_empty_upload(upload_page: Page) -> None:
    page = upload_page
    page.get_by_test_id("submit-button").click()
    page.screenshot(path="tests_test_main_test_empty_after-submit.png")
    expect(
        page.get_by_text(build_ui_label_regex("upload.no_files_to_upload"))
    ).to_be_visible()


@pytest.mark.integration
def test_remove_selected_file(upload_page: Page) -> None:
    page = upload_page
    with page.expect_file_chooser() as fc_info:
        page.get_by_test_id("select-files-button").click()
    file_chooser = fc_info.value
    file_chooser.set_files(str(TESTDATA_DIR / "test.xml"))

    expect(page.get_by_text("test.xml")).to_be_visible()
    page.screenshot(path="tests_test_main_test_index-after-select2.png")
    page.get_by_test_id("remove-file-button").click()
    page.screenshot(path="tests_test_main_test_index-after-delete.png")

    expect(page.get_by_text("test.xml")).not_to_be_visible()
