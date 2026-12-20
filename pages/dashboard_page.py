import re

from playwright.sync_api import Locator, Page

from config import BASE_URL
from pages.add_item_page import AddItemPage
from pages.base_page import BasePage


class DashboardPage(BasePage):
    """The All items dashboard (context/web/all_items.yaml)."""

    def __init__(self, page: Page):
        super().__init__(page)
        self._header = page.get_by_role("banner")
        self._add_item_button = self._header.get_by_role("button", name="Add item")
        self._main = page.get_by_role("main")
        self._all_items_heading = self._main.get_by_role("heading", name="All items", exact=True)
        self._item_cards = self._main.get_by_role("button", name=re.compile(r"^Open "))
        self._category_tab_list = page.get_by_role("tablist", name="Categories")
        self._category_tabs = self._category_tab_list.get_by_role("tab")
        # all_items.yaml lists the field as a textbox labeled "Search items"; the live input is type="search"
        # (role searchbox), so it is located by its label, which both agree on.
        self._search_input = self._header.get_by_label("Search items", exact=True)
        self._item_count = self._main.get_by_text(re.compile(r"^\d+ items?$"))
        self._empty_state_heading = self._main.get_by_role("heading", name="Nothing here yet", exact=True)
        self._empty_state_text = self._main.get_by_text(
            "Items you save in this category will show up here.", exact=True
        )

    def open(self) -> "DashboardPage":
        """Open the app at its configured base URL and wait for the All items dashboard."""
        self.page.goto(BASE_URL)
        return self.wait_until_loaded()

    @property
    def category_tabs(self) -> Locator:
        """The tabs of the "Categories" tab list in the header (context/web/all_items.yaml)."""
        return self._category_tabs

    @property
    def item_cards(self) -> Locator:
        """Every item card of the grid (context/web/all_items.yaml: buttons named "Open <title>")."""
        return self._item_cards

    @property
    def item_count(self) -> Locator:
        """The item count next to the grid heading, e.g. "7 items" (all_items.yaml, attachments.yaml)."""
        return self._item_count

    @property
    def empty_state_heading(self) -> Locator:
        """The "Nothing here yet" heading of an empty grid (context/web/attachments.yaml)."""
        return self._empty_state_heading

    @property
    def empty_state_text(self) -> Locator:
        """The empty-grid hint text (context/web/attachments.yaml)."""
        return self._empty_state_text

    def grid_heading(self, name: str) -> Locator:
        """The heading above the card grid: "All items" or the selected category name."""
        return self._main.get_by_role("heading", level=2, name=name, exact=True)

    def select_category_tab(self, category_name: str) -> "DashboardPage":
        self._category_tab_list.get_by_role("tab", name=category_name, exact=True).click()
        return self

    def search_for(self, keyword: str) -> "DashboardPage":
        """Fill in the "Search items" field (no Enter: results update while typing, FR-04b)."""
        self._search_input.fill(keyword)
        return self

    def type_into_search(self, text: str) -> "DashboardPage":
        """Type into the "Search items" field one character at a time, without pressing Enter."""
        self._search_input.press_sequentially(text)
        return self

    def wait_until_loaded(self) -> "DashboardPage":
        self.wait_for_visible(self._all_items_heading)
        return self

    def open_add_item_dialog(self) -> AddItemPage:
        self._add_item_button.click()
        return AddItemPage(self.page).wait_until_open()

    def top_item_card(self) -> Locator:
        """The first card of the dashboard grid (newest item)."""
        return self._item_cards.first

    def item_card(self, title: str) -> Locator:
        return self._main.get_by_role("button", name=f"Open {title}", exact=True)

    def item_card_with_heading(self, title: str) -> Locator:
        """A card found by its title heading; also matches cards whose name has a suffix such as "(Expired)"."""
        return self._item_cards.filter(has=self.page.get_by_role("heading", name=title, exact=True))

    def card_thumbnail_image(self, card: Locator) -> Locator:
        """The thumbnail image of a card; a card shows at most one image."""
        return card.locator("img")

    def card_thumbnail_category_icon(self, card: Locator, icon_name: str) -> Locator:
        """The Lucide category icon shown as the thumbnail of an item that has no file.

        No stable attribute exists for the thumbnail, so this is scoped to the card block that does not hold
        the title heading and matched by the icon library's class. Replace it when the app adds
        `data-testid="item-thumbnail"` / `data-icon`.
        """
        thumbnail = card.locator(":scope > div").filter(has_not=self.page.get_by_role("heading"))
        return thumbnail.locator(f"svg.lucide-{icon_name}")

    def card_thumbnail_badge(self, card: Locator, badge_text: str) -> Locator:
        """A badge drawn on the thumbnail, such as "PDF" (context/web/all_items.yaml)."""
        return card.get_by_text(badge_text, exact=True)

    def item_cards_with_category_badge(self, category_name: str) -> Locator:
        """The cards whose category badge shows the given category name."""
        return self._item_cards.filter(has=self.page.get_by_text(category_name, exact=True))

    def card_category_badge(self, card: Locator, category_name: str) -> Locator:
        """The category badge of a card, found by the category name (context/web/all_items.yaml)."""
        return card.get_by_text(category_name, exact=True)
