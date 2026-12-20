from dataclasses import dataclass, field

import pytest
from playwright.sync_api import expect

from pages.dashboard_page import DashboardPage

GIFT_CARDS = "Gift Cards"
RECIPES = "Recipes"

# Category created for TC-SEARCH-03 / TC-SEARCH-10: icon and color from context/web/new_category.yaml.
CATEGORY_ICON = "folder"
CATEGORY_COLOR = "slate"


@dataclass(frozen=True)
class SearchItem:
    """An item created through POST /api/items before a test. `{token}` is replaced by the run token."""

    category: str
    title: str
    notes: str | None = None
    custom_data: dict = field(default_factory=dict)


def with_token(text: str, token: str) -> str:
    return text.format(token=token)


@pytest.fixture
def dashboard_with_items(request, run_token: str, items_api, return_to_dashboard: DashboardPage):
    """Create the items of the test's `@pytest.mark.search_items(...)` marker, reload the dashboard,
    and delete the items after the test."""
    marker = request.node.get_closest_marker("search_items")
    assert marker, "Tests that use dashboard_with_items need a @pytest.mark.search_items(...) marker"
    created_ids = []
    for item in marker.args:
        response = items_api.create_item(
            items_api.category_id(item.category),
            with_token(item.title, run_token),
            {key: with_token(value, run_token) for key, value in item.custom_data.items()},
            with_token(item.notes, run_token) if item.notes else None,
        )
        assert response.status == 201, f"Setup: POST /api/items failed with {response.status}: {response.text()}"
        created_ids.append(response.json()["id"])
    yield return_to_dashboard.open()
    for item_id in created_ids:
        items_api.delete_item(item_id)


@pytest.fixture
def dashboard_with_empty_category(run_token: str, isolated_categories_api, app_on_isolated_backend: DashboardPage):
    """TC-SEARCH-03 setup: a category with no items, on a private backend with a temporary database,
    so the app's real database gets no new category tab."""
    name = f"Empty {run_token}"
    isolated_categories_api.create(
        name, CATEGORY_ICON, CATEGORY_COLOR, [{"key": "label", "label": "Label", "type": "text"}]
    )
    return app_on_isolated_backend.open(), name


@pytest.fixture
def dashboard_with_keyed_item(
    run_token: str, isolated_categories_api, isolated_items_api, app_on_isolated_backend: DashboardPage
):
    """TC-SEARCH-10 setup: category "Keyed <token>" with the one-word field "Fieldkey<token>" (stored key
    "fieldkey<token>"), and one item in it, on a private backend with a temporary database."""
    label = f"Fieldkey{run_token}"
    key = label.lower()
    category = isolated_categories_api.create(
        f"Keyed {run_token}", CATEGORY_ICON, CATEGORY_COLOR, [{"key": key, "label": label, "type": "text"}]
    )
    title = "Key Holder Item"
    response = isolated_items_api.create_item(category["id"], title, {key: "plainvalue"})
    assert response.status == 201, f"Setup: POST /api/items failed with {response.status}: {response.text()}"
    return app_on_isolated_backend.open(), title, key


class TestSearch:
    """Search feature: docs/test-cases/search.md."""

    @pytest.mark.search_items(
        SearchItem(GIFT_CARDS, "Default Gift {token}"),
        SearchItem(RECIPES, "Default Recipe {token}"),
    )
    def test_tc_search_01_all_tab_is_selected_by_default_and_shows_every_category(
        self, dashboard_with_items: DashboardPage, items_api, run_token: str
    ):
        """TC-SEARCH-01 (FR-04a): the "All" tab is selected by default and shows items of every category."""
        dashboard = dashboard_with_items.open()
        total = len(items_api.items())

        expect(dashboard.grid_heading("All items"), "The grid heading should read 'All items' by default").to_be_visible()
        expect(dashboard.item_count, f"The count should read '{total} items'").to_have_text(f"{total} items")
        gift_card = dashboard.item_card(f"Default Gift {run_token}")
        recipe = dashboard.item_card(f"Default Recipe {run_token}")
        expect(gift_card, "The Gift Cards item should be shown on the All tab").to_be_visible()
        expect(recipe, "The Recipes item should be shown on the All tab").to_be_visible()
        expect(dashboard.card_category_badge(gift_card, GIFT_CARDS), "Badge 'Gift Cards'").to_be_visible()
        expect(dashboard.card_category_badge(recipe, RECIPES), "Badge 'Recipes'").to_be_visible()

    @pytest.mark.search_items(
        SearchItem(GIFT_CARDS, "Tab Gift One {token}"),
        SearchItem(GIFT_CARDS, "Tab Gift Two {token}"),
        SearchItem(RECIPES, "Tab Recipe {token}"),
    )
    def test_tc_search_02_category_tab_shows_only_its_items(
        self, dashboard_with_items: DashboardPage, items_api, run_token: str
    ):
        """TC-SEARCH-02 (FR-04a): clicking a category tab shows only that category's items."""
        dashboard = dashboard_with_items
        gift_cards_total = len(items_api.items(category_id=items_api.category_id(GIFT_CARDS)))

        dashboard.select_category_tab(GIFT_CARDS)

        expect(dashboard.grid_heading(GIFT_CARDS), "The grid heading should read 'Gift Cards'").to_be_visible()
        expect(dashboard.item_count, f"The count should read '{gift_cards_total} items'").to_have_text(
            f"{gift_cards_total} items"
        )
        expect(dashboard.item_card(f"Tab Gift One {run_token}"), "First Gift Cards item should show").to_be_visible()
        expect(dashboard.item_card(f"Tab Gift Two {run_token}"), "Second Gift Cards item should show").to_be_visible()
        expect(
            dashboard.item_card(f"Tab Recipe {run_token}"), "The Recipes item should not show on the Gift Cards tab"
        ).to_have_count(0)
        expect(dashboard.item_cards, "The grid should hold every Gift Cards item").to_have_count(gift_cards_total)
        expect(
            dashboard.item_cards_with_category_badge(GIFT_CARDS),
            "Every card on the Gift Cards tab should show the 'Gift Cards' badge",
        ).to_have_count(gift_cards_total)

    def test_tc_search_03_empty_category_tab_shows_empty_state(self, dashboard_with_empty_category):
        """TC-SEARCH-03 (FR-04a): a category tab with no items shows the empty state."""
        dashboard, category_name = dashboard_with_empty_category

        dashboard.select_category_tab(category_name)

        expect(dashboard.grid_heading(category_name), f"The grid heading should read '{category_name}'").to_be_visible()
        expect(dashboard.item_count, "The count should read '0 items'").to_have_text("0 items")
        expect(dashboard.item_cards, "No item cards should be shown").to_have_count(0)
        expect(dashboard.empty_state_heading, "The 'Nothing here yet' heading should be shown").to_be_visible()
        expect(dashboard.empty_state_text, "The empty-state hint should be shown").to_be_visible()

    @pytest.mark.search_items(
        SearchItem(GIFT_CARDS, "Voucher {token} Title"),
        SearchItem(GIFT_CARDS, "Control {token} Other"),
    )
    def test_tc_search_04_keyword_matches_part_of_title_regardless_of_case(
        self, dashboard_with_items: DashboardPage, run_token: str
    ):
        """TC-SEARCH-04 (FR-04b): a keyword matches part of an item title, case-insensitively."""
        dashboard = dashboard_with_items

        dashboard.search_for(f"{run_token.lower()} tit")

        expect(dashboard.item_card(f"Voucher {run_token} Title"), "The title match should be shown").to_be_visible()
        expect(
            dashboard.item_card(f"Control {run_token} Other"), "The item whose title does not match should be hidden"
        ).to_have_count(0)

    @pytest.mark.search_items(
        SearchItem(GIFT_CARDS, "Notes Carrier {token}", notes="Hidden phrase {token}NOTE inside the notes"),
        SearchItem(GIFT_CARDS, "Notes Control {token}", notes="Nothing relevant here"),
    )
    def test_tc_search_05_keyword_matches_part_of_notes_regardless_of_case(
        self, dashboard_with_items: DashboardPage, run_token: str
    ):
        """TC-SEARCH-05 (FR-04b): a keyword matches part of an item's notes, case-insensitively."""
        dashboard = dashboard_with_items

        dashboard.search_for(f"{run_token.lower()}note")

        expect(dashboard.item_card(f"Notes Carrier {run_token}"), "The notes match should be shown").to_be_visible()
        expect(
            dashboard.item_card(f"Notes Control {run_token}"), "The item whose notes do not match should be hidden"
        ).to_have_count(0)

    @pytest.mark.search_items(
        SearchItem(GIFT_CARDS, "Value Carrier {token}", custom_data={"code": "VC-{token}-77"}),
        SearchItem(GIFT_CARDS, "Value Control {token}", custom_data={"code": "OTHER-1234"}),
    )
    def test_tc_search_06_keyword_matches_part_of_dynamic_field_value(
        self, dashboard_with_items: DashboardPage, run_token: str
    ):
        """TC-SEARCH-06 (FR-04b): a keyword matches part of a dynamic field (custom_data) value."""
        dashboard = dashboard_with_items

        dashboard.search_for(f"vc-{run_token.lower()}")

        match = dashboard.item_card(f"Value Carrier {run_token}")
        expect(match, "The item whose Voucher Code matches should be shown").to_be_visible()
        expect(match, "The card should show the matching Voucher Code value").to_contain_text(f"VC-{run_token}-77")
        expect(
            dashboard.item_card(f"Value Control {run_token}"), "The item whose Voucher Code does not match should be hidden"
        ).to_have_count(0)

    @pytest.mark.search_items(
        SearchItem(GIFT_CARDS, "Keystroke {token} Apple"),
        SearchItem(GIFT_CARDS, "Keystroke {token} Apricot"),
    )
    def test_tc_search_07_results_update_with_each_keystroke(self, dashboard_with_items: DashboardPage, run_token: str):
        """TC-SEARCH-07 (FR-04b): results update while typing, without Enter or a button."""
        dashboard = dashboard_with_items
        apple = dashboard.item_card(f"Keystroke {run_token} Apple")
        apricot = dashboard.item_card(f"Keystroke {run_token} Apricot")

        dashboard.type_into_search(f"{run_token.lower()} ap")
        expect(apple, "After typing '<token> ap' the Apple item should still be shown").to_be_visible()
        expect(apricot, "After typing '<token> ap' the Apricot item should still be shown").to_be_visible()

        dashboard.type_into_search("r")
        expect(apricot, "After typing 'r' the Apricot item should be shown").to_be_visible()
        expect(apple, "After typing 'r' the Apple item should be hidden, with no Enter pressed").to_have_count(0)

    @pytest.mark.search_items(
        SearchItem(GIFT_CARDS, "Combo {token} Gift"),
        SearchItem(RECIPES, "Combo {token} Recipe"),
        SearchItem(GIFT_CARDS, "Plain {token} Gift"),
    )
    def test_tc_search_08_category_tab_and_keyword_combine(self, dashboard_with_items: DashboardPage, run_token: str):
        """TC-SEARCH-08 (FR-04b): the selected category tab and the keyword combine with AND."""
        dashboard = dashboard_with_items

        dashboard.select_category_tab(GIFT_CARDS)
        dashboard.search_for(f"combo {run_token.lower()}")

        expect(dashboard.item_card(f"Combo {run_token} Gift"), "The item matching tab and keyword should show").to_be_visible()
        expect(
            dashboard.item_card(f"Combo {run_token} Recipe"), "The keyword match in another category should be hidden"
        ).to_have_count(0)
        expect(
            dashboard.item_card(f"Plain {run_token} Gift"), "The Gift Cards item without the keyword should be hidden"
        ).to_have_count(0)

    @pytest.mark.search_items(SearchItem(GIFT_CARDS, "Existing {token} Item"))
    def test_tc_search_09_keyword_without_match_returns_empty_result(
        self, dashboard_with_items: DashboardPage, run_token: str
    ):
        """TC-SEARCH-09 (FR-04b, Q-23): a keyword that matches no item leaves the grid empty."""
        dashboard = dashboard_with_items
        expect(dashboard.item_card(f"Existing {run_token} Item"), "Setup: the item should show before the search").to_be_visible()

        dashboard.search_for(f"{run_token.lower()}nomatch")

        expect(dashboard.item_card(f"Existing {run_token} Item"), "The non-matching item should be hidden").to_have_count(0)
        expect(dashboard.item_cards, "No item cards should be shown when nothing matches").to_have_count(0)

    def test_tc_search_10_keyword_matching_only_a_field_name_returns_empty_result(self, dashboard_with_keyed_item):
        """TC-SEARCH-10 (FR-04b): a keyword that matches only a field label / custom_data key finds nothing.

        Known defect: docs/bugs/BUG-SEARCH-matches-custom-data-keys.md. This test fails until it is fixed.
        """
        dashboard, title, field_key = dashboard_with_keyed_item
        expect(dashboard.item_card(title), "Setup: the item should show before the search").to_be_visible()

        dashboard.search_for(field_key)

        expect(
            dashboard.item_card(title),
            f"DEFECT (FR-04b): the keyword '{field_key}' matches only the custom_data key / field label, "
            f"but the item '{title}' is still shown. Search must match custom_data values, not keys. "
            f"See docs/bugs/BUG-SEARCH-matches-custom-data-keys.md",
        ).to_have_count(0)
        expect(dashboard.item_cards, "No item cards should be shown").to_have_count(0)
