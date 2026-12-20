import json

import pytest
from playwright.sync_api import expect

from backend_control import IsolatedBackend
from config import DATA_DIR
from pages.dashboard_page import DashboardPage

SEED_DATA = json.loads((DATA_DIR / "seeded_categories.json").read_text(encoding="utf-8"))
SEEDED_CATEGORIES: dict[str, list[list[str]]] = SEED_DATA["seeded_categories"]
CATEGORY_TABS: list[str] = SEED_DATA["category_tabs"]
SEEDED_APPEARANCE: dict[str, dict[str, str]] = SEED_DATA["seeded_appearance"]

GIFT_CARDS = "Gift Cards"
GIFT_CARDS_OTHER_CASE = "gift cards"


@pytest.fixture
def backend_with_lowercase_gift_cards(isolated_backend: IsolatedBackend) -> IsolatedBackend:
    """TC-SEED-08 setup: the seeded "Gift Cards" category is stored as "gift cards" (same id).

    The API cannot create this state (duplicate names are rejected with 409), so the setup renames the
    category in the isolated backend's database. That database is temporary, so no rename-back is needed.
    """
    isolated_backend.stop()
    isolated_backend.rename_category(GIFT_CARDS, GIFT_CARDS_OTHER_CASE)
    isolated_backend.start()
    return isolated_backend


class TestCategorySeeding:
    """Category Seeding feature: docs/test-cases/categorySeeding.md."""

    def test_tc_seed_01_seeded_categories_appear_as_tabs_on_first_launch(
        self, app_on_isolated_backend: DashboardPage
    ):
        """TC-SEED-01 (FR-01): on a fresh database the Categories tab list shows All plus the four seeded categories."""
        dashboard = app_on_isolated_backend.open()

        expect(
            dashboard.category_tabs,
            f"On first launch the 'Categories' tab list should show exactly {CATEGORY_TABS}",
        ).to_have_text(CATEGORY_TABS)

    def test_tc_seed_02_gift_cards_form_shows_seeded_fields_in_schema_order(
        self, return_to_dashboard: DashboardPage, categories_api
    ):
        """TC-SEED-02 (FR-01): Gift Cards add-item form and stored schema."""
        self._assert_form_and_schema_match_seed("Gift Cards", return_to_dashboard, categories_api)

    def test_tc_seed_03_invoices_and_warranties_form_shows_seeded_fields_in_schema_order(
        self, return_to_dashboard: DashboardPage, categories_api
    ):
        """TC-SEED-03 (FR-01): Invoices & Warranties add-item form and stored schema."""
        self._assert_form_and_schema_match_seed("Invoices & Warranties", return_to_dashboard, categories_api)

    def test_tc_seed_04_recipes_form_shows_seeded_fields_in_schema_order(
        self, return_to_dashboard: DashboardPage, categories_api
    ):
        """TC-SEED-04 (FR-01, Q-22): Recipes add-item form and stored schema (Prep Time and Servings are numbers)."""
        self._assert_form_and_schema_match_seed("Recipes", return_to_dashboard, categories_api)

    def test_tc_seed_05_credentials_and_notes_form_shows_seeded_fields_in_schema_order(
        self, return_to_dashboard: DashboardPage, categories_api
    ):
        """TC-SEED-05 (FR-01): Credentials & Notes add-item form and stored schema."""
        self._assert_form_and_schema_match_seed("Credentials & Notes", return_to_dashboard, categories_api)

    def test_tc_seed_07_restarting_backend_creates_no_duplicate_seeded_categories(
        self, isolated_backend: IsolatedBackend, isolated_categories_api
    ):
        """TC-SEED-07 (FR-01): a restart on a seeded database adds no category."""
        before = {category["name"]: category["id"] for category in isolated_categories_api.all()}

        isolated_backend.stop()
        isolated_backend.start()
        response = isolated_categories_api.get()

        assert response.status == 200, f"GET /api/categories after the restart should return 200, got {response.status}"
        after = response.json()
        assert len(after) == len(before), (
            f"The restart should add no category: {len(before)} before, {len(after)} after "
            f"({[category['name'] for category in after]})"
        )
        assert {category["name"]: category["id"] for category in after} == before, (
            "Every category should keep its id across the restart"
        )
        names = [category["name"] for category in after]
        assert {name: names.count(name) for name in SEEDED_CATEGORIES} == dict.fromkeys(SEEDED_CATEGORIES, 1), (
            f"Each seeded category should appear exactly once after the restart; categories: {names}"
        )

    def test_tc_seed_08_seeded_category_in_other_letter_case_is_not_seeded_again(
        self, backend_with_lowercase_gift_cards: IsolatedBackend, isolated_categories_api
    ):
        """TC-SEED-08 (FR-01, REQ-DATA-01): "gift cards" counts as the existing Gift Cards category."""
        backend = backend_with_lowercase_gift_cards
        before = isolated_categories_api.all()
        lowercase_id = next(c["id"] for c in before if c["name"] == GIFT_CARDS_OTHER_CASE)

        backend.stop()
        backend.start()
        response = isolated_categories_api.get()

        assert response.status == 200, f"GET /api/categories after the restart should return 200, got {response.status}"
        after = response.json()
        gift_cards = [c for c in after if c["name"].casefold() == GIFT_CARDS.casefold()]
        assert [(c["name"], c["id"]) for c in gift_cards] == [(GIFT_CARDS_OTHER_CASE, lowercase_id)], (
            f"Only '{GIFT_CARDS_OTHER_CASE}' (id {lowercase_id}) should match 'Gift Cards' ignoring case; "
            f"seeding must not add '{GIFT_CARDS}' again. Found: {[(c['name'], c['id']) for c in gift_cards]}"
        )
        assert len(after) == len(before), (
            f"The restart should add no category: {len(before)} before, {len(after)} after"
        )

    def test_tc_seed_09_seeded_categories_have_their_icon_and_color(self, isolated_categories_api):
        """TC-SEED-09 (FR-01, Q-13): on a fresh database each seeded category has its seeded icon and color."""
        stored = {
            category["name"]: {"icon": category["icon"], "color": category["color"]}
            for category in isolated_categories_api.all()
            if category["name"] in SEEDED_APPEARANCE
        }

        assert stored == SEEDED_APPEARANCE, (
            f"GET /api/categories should return the seeded icon and color of each seeded category; "
            f"expected {SEEDED_APPEARANCE}, got {stored}"
        )

    @staticmethod
    def _assert_form_and_schema_match_seed(category_name: str, dashboard: DashboardPage, categories_api) -> None:
        expected_fields = SEEDED_CATEGORIES[category_name]
        expected_labels = [label for label, _ in expected_fields]

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(category_name)

        expect(
            add_item.dynamic_field_inputs,
            f"{category_name} should show {len(expected_fields)} dynamic fields",
        ).to_have_count(len(expected_fields))
        assert add_item.dynamic_field_labels() == expected_labels, (
            f"{category_name} fields should be {expected_labels} in this order"
        )
        label_texts = add_item.dynamic_field_label_texts()
        assert all(text.endswith("(optional)") for text in label_texts), (
            f"Every {category_name} field should be labeled '(optional)'; labels: {label_texts}"
        )
        stored = [[field["label"], field["type"]] for field in categories_api.named(category_name)["dynamic_fields"]]
        assert stored == expected_fields, (
            f"GET /api/categories should return {category_name} with fields (label, type) {expected_fields}, got {stored}"
        )
