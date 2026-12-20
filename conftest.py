import json
import os
import random
import string
from pathlib import Path
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import APIRequestContext, APIResponse, Page, Playwright, Route

from backend_control import IsolatedBackend
from config import (
    BACKEND_START_TIMEOUT_SECONDS,
    BASE_URL,
    HEADLESS,
    SMARTPOCKET_BACKEND_DIR,
    SMARTPOCKET_BACKEND_PYTHON,
    VIEWPORT,
)
from pages.dashboard_page import DashboardPage


@pytest.fixture(scope="class", autouse=True)
def setup_class(playwright: Playwright, request):
    """Class lifecycle: set up before the first test of the class, tear down after the last."""
    browser = playwright.chromium.launch(headless=HEADLESS)
    context = browser.new_context(viewport=VIEWPORT)
    page = context.new_page()
    page.goto(BASE_URL)
    request.cls.page = page
    yield page
    page.close()
    context.close()
    browser.close()


@pytest.fixture(autouse=True)
def return_to_dashboard(setup_class: Page, remove_leftover_item) -> DashboardPage:
    """Per-test state healing: bring the app back to the All items dashboard.

    The app has no login, so navigating to the base URL is enough; it also discards
    any dialog a previous test left open. Client storage is kept as is.
    Depends on remove_leftover_item so the dashboard loads after last run's item is deleted.
    """
    setup_class.goto(BASE_URL)
    return DashboardPage(setup_class).wait_until_loaded()


class ItemsApi:
    """Thin REST helper for test setup / cleanup (endpoints from context/PRDSmartPocket.md)."""

    def __init__(self, request: APIRequestContext, api_root: str = f"{BASE_URL.rstrip('/')}/api"):
        self._request = request
        self._api = api_root.rstrip("/")

    def _category(self, category_name: str) -> dict:
        response = self._request.get(f"{self._api}/categories")
        assert response.ok, f"GET /api/categories failed with {response.status}"
        category = next((c for c in response.json() if c["name"] == category_name), None)
        assert category is not None, f"GET /api/categories should list the category '{category_name}'"
        return category

    def category_icon(self, category_name: str) -> str:
        return self._category(category_name)["icon"]

    def category_id(self, category_name: str) -> int:
        return self._category(category_name)["id"]

    def items(self, category_id: int | None = None) -> list[dict]:
        params = {"category_id": category_id} if category_id is not None else None
        response = self._request.get(f"{self._api}/items", params=params)
        assert response.ok, f"GET /api/items failed with {response.status}"
        return response.json()

    def items_titled(self, title: str) -> list[dict]:
        return [item for item in self.items() if item["title"] == title]

    def saved_item_titled(self, title: str) -> dict:
        matches = self.items_titled(title)
        assert len(matches) == 1, f"GET /api/items should hold exactly one item titled '{title}', found {len(matches)}"
        return matches[0]

    def create_item(self, category_id: int, title: str, custom_data: dict, notes: str | None = None) -> APIResponse:
        """POST /api/items as multipart/form-data; returns the raw response for the test to assert on."""
        form = {"category_id": str(category_id), "title": title, "custom_data": json.dumps(custom_data)}
        if notes:
            form["notes"] = notes
        return self._request.post(f"{self._api}/items", multipart=form)

    def delete_item(self, item_id: int) -> None:
        deleted = self._request.delete(f"{self._api}/items/{item_id}")
        assert deleted.ok, f"DELETE /api/items/{item_id} failed with {deleted.status}"

    def delete_items_titled(self, title: str) -> None:
        for item in self.items_titled(title):
            deleted = self._request.delete(f"{self._api}/items/{item['id']}")
            assert deleted.ok, f"DELETE /api/items/{item['id']} failed with {deleted.status}"


@pytest.fixture
def items_api(setup_class: Page) -> ItemsApi:
    return ItemsApi(setup_class.request)


@pytest.fixture
def item_title(request) -> str:
    """The title given by the test's `@pytest.mark.item_title(...)` marker (one place for the title)."""
    marker = request.node.get_closest_marker("item_title")
    assert marker, "Tests that use the item_title fixture need a @pytest.mark.item_title(...) marker"
    return marker.args[0]


@pytest.fixture(autouse=True)
def remove_leftover_item(request, setup_class: Page) -> None:
    """Delete items left by earlier runs for tests marked `@pytest.mark.item_title(...)`.

    The item a test creates is kept afterwards so it can be inspected in the app.
    """
    marker = request.node.get_closest_marker("item_title")
    if marker:
        ItemsApi(setup_class.request).delete_items_titled(marker.args[0])


class CategoriesApi:
    """REST helper for GET /api/categories (context/PRDSmartPocket.md, section 6)."""

    def __init__(self, request: APIRequestContext, api_root: str):
        self._request = request
        self._api = api_root.rstrip("/")

    def get(self) -> APIResponse:
        return self._request.get(f"{self._api}/categories")

    def all(self) -> list[dict]:
        response = self.get()
        assert response.ok, f"GET /api/categories failed with {response.status}"
        return response.json()

    def create(self, name: str, icon: str, color: str, dynamic_fields: list[dict]) -> dict:
        """POST /api/categories (PRD section 6); returns the created category."""
        response = self._request.post(
            f"{self._api}/categories",
            data={"name": name, "icon": icon, "color": color, "dynamic_fields": dynamic_fields},
        )
        assert response.status == 201, f"POST /api/categories should return 201, got {response.status}: {response.text()}"
        return response.json()

    def named(self, name: str) -> dict:
        matches = [category for category in self.all() if category["name"] == name]
        assert len(matches) == 1, f"GET /api/categories should list the category '{name}' once, found {len(matches)}"
        return matches[0]


@pytest.fixture
def categories_api(setup_class: Page) -> CategoriesApi:
    """Categories API of the app under test (BASE_URL)."""
    return CategoriesApi(setup_class.request, f"{BASE_URL.rstrip('/')}/api")


@pytest.fixture
def isolated_backend(tmp_path: Path) -> IsolatedBackend:
    """A private backend on a new, empty database (seeding runs on its first start); stopped after the test."""
    if not SMARTPOCKET_BACKEND_DIR:
        pytest.fail("Set SMARTPOCKET_BACKEND_DIR (and SMARTPOCKET_BACKEND_PYTHON) in .env to run this test")
    backend_dir = Path(SMARTPOCKET_BACKEND_DIR)
    venv_python = backend_dir / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    python = Path(SMARTPOCKET_BACKEND_PYTHON) if SMARTPOCKET_BACKEND_PYTHON else venv_python
    backend = IsolatedBackend(backend_dir, python, tmp_path, BACKEND_START_TIMEOUT_SECONDS)
    backend.start()
    yield backend
    backend.stop()


@pytest.fixture
def isolated_categories_api(playwright: Playwright, isolated_backend: IsolatedBackend) -> CategoriesApi:
    context = playwright.request.new_context()
    yield CategoriesApi(context, f"{isolated_backend.url}/api")
    context.dispose()


@pytest.fixture
def app_on_isolated_backend(setup_class: Page, isolated_backend: IsolatedBackend) -> DashboardPage:
    """The real frontend, with its /api and /uploads calls served by the isolated backend."""

    def forward_to_isolated_backend(route: Route) -> None:
        parts = urlsplit(route.request.url)
        target = f"{isolated_backend.url}{parts.path}" + (f"?{parts.query}" if parts.query else "")
        route.fulfill(response=route.fetch(url=target))

    setup_class.route("**/api/**", forward_to_isolated_backend)
    setup_class.route("**/uploads/**", forward_to_isolated_backend)
    yield DashboardPage(setup_class)
    setup_class.unroute_all(behavior="ignoreErrors")


@pytest.fixture
def isolated_items_api(playwright: Playwright, isolated_backend: IsolatedBackend) -> ItemsApi:
    context = playwright.request.new_context()
    yield ItemsApi(context, f"{isolated_backend.url}/api")
    context.dispose()


@pytest.fixture(scope="session")
def run_token() -> str:
    """Six random upper-case letters, one value per test run, so search data never matches other data."""
    return "".join(random.choices(string.ascii_uppercase, k=6))
