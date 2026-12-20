from datetime import date, timedelta

import pytest
from playwright.sync_api import expect

from config import DATA_DIR
from pages.dashboard_page import DashboardPage

GIFT_CARDS = "Gift Cards"
INVOICES_AND_WARRANTIES = "Invoices & Warranties"
RECIPES = "Recipes"
CREDENTIALS_AND_NOTES = "Credentials & Notes"

VALID_IMAGE = DATA_DIR / "sample.png"
VALID_PDF = DATA_DIR / "sample.pdf"


class TestAddItem:
    """Add Item feature: docs/test-cases/addItem.md."""

    @pytest.mark.item_title("Test Image Item")
    def test_tc_additem_01_add_item_with_image_via_file_picker_shows_image_thumbnail(
        self, item_title: str, return_to_dashboard: DashboardPage, items_api
    ):
        """TC-ADDITEM-01 (FR-02a): add item with a valid image file via the file picker."""
        dashboard = return_to_dashboard
        title = item_title

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(GIFT_CARDS)
        add_item.fill_title(title)
        add_item.choose_file(VALID_IMAGE)
        add_item.save()

        expect(add_item.dialog, "The Add item dialog should close after saving").to_be_hidden()
        top_card = dashboard.top_item_card()
        expect(top_card, f"The top card of the grid should be the new item '{title}'").to_have_accessible_name(
            f"Open {title}"
        )
        saved_item = items_api.saved_item_titled(title)
        expect(
            dashboard.card_thumbnail_image(top_card),
            "The card thumbnail should be the uploaded image",
        ).to_have_attribute("src", saved_item["thumbnail_url"])
        expect(
            dashboard.card_category_badge(top_card, GIFT_CARDS),
            "The card should show the 'Gift Cards' category badge",
        ).to_be_visible()

    @pytest.mark.item_title("Test PDF Item")
    def test_tc_additem_02_add_item_with_pdf_via_file_picker_shows_pdf_badge(
        self, item_title: str, return_to_dashboard: DashboardPage
    ):
        """TC-ADDITEM-02 (FR-02a): add item with a valid PDF file via the file picker."""
        dashboard = return_to_dashboard
        title = item_title

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(INVOICES_AND_WARRANTIES)
        add_item.fill_title(title)
        add_item.choose_file(VALID_PDF)
        add_item.save()

        expect(add_item.dialog, "The Add item dialog should close after saving").to_be_hidden()
        top_card = dashboard.top_item_card()
        expect(top_card, f"The top card of the grid should be the new item '{title}'").to_have_accessible_name(
            f"Open {title}"
        )
        expect(
            dashboard.card_thumbnail_badge(top_card, "PDF"),
            "A PDF item should show a 'PDF' badge on its thumbnail",
        ).to_be_visible()

    @pytest.mark.item_title("File And Notes Item")
    def test_tc_additem_03_add_item_with_file_and_notes_shows_image_thumbnail(
        self, item_title: str, return_to_dashboard: DashboardPage, items_api
    ):
        """TC-ADDITEM-03 (FR-02a): add item with both a file and notes."""
        dashboard = return_to_dashboard
        title = item_title
        notes = "Combined file and notes."

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(RECIPES)
        add_item.fill_title(title)
        add_item.choose_file(VALID_IMAGE)
        add_item.fill_notes(notes)
        add_item.save()

        expect(add_item.dialog, "The Add item dialog should close after saving").to_be_hidden()
        top_card = dashboard.top_item_card()
        expect(top_card, f"The top card of the grid should be the new item '{title}'").to_have_accessible_name(
            f"Open {title}"
        )
        saved_item = items_api.saved_item_titled(title)
        expect(
            dashboard.card_thumbnail_image(top_card),
            "An item with a file and notes should show the uploaded image as its thumbnail",
        ).to_have_attribute("src", saved_item["thumbnail_url"])
        assert saved_item["notes"] == notes, (
            f"The item should be stored with the notes '{notes}' next to its file, got {saved_item['notes']!r}"
        )

    @pytest.mark.item_title("Notes Only Item")
    def test_tc_additem_04_add_item_with_notes_only_shows_category_icon_thumbnail(
        self, item_title: str, return_to_dashboard: DashboardPage, items_api
    ):
        """TC-ADDITEM-04 (FR-02b): add item with notes only (no file)."""
        dashboard = return_to_dashboard
        title = item_title
        category_icon = items_api.category_icon(CREDENTIALS_AND_NOTES)

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(CREDENTIALS_AND_NOTES)
        add_item.fill_title(title)
        add_item.fill_notes("These are the item notes.")
        add_item.save()

        expect(add_item.dialog, "The Add item dialog should close after saving").to_be_hidden()
        top_card = dashboard.top_item_card()
        expect(top_card, f"The top card of the grid should be the new item '{title}'").to_have_accessible_name(
            f"Open {title}"
        )
        expect(
            dashboard.card_thumbnail_category_icon(top_card, category_icon),
            f"A notes-only item should show the Credentials & Notes category icon ('{category_icon}') as its thumbnail",
        ).to_be_visible()
        expect(
            dashboard.card_thumbnail_image(top_card),
            "A notes-only item should not show an image thumbnail",
        ).to_have_count(0)
        expect(
            dashboard.card_thumbnail_badge(top_card, "PDF"),
            "A notes-only item should not show a 'PDF' badge",
        ).to_have_count(0)

    @pytest.mark.item_title("Title Only Item")
    def test_tc_additem_05_add_item_with_title_only_shows_category_icon_thumbnail(
        self, item_title: str, return_to_dashboard: DashboardPage, items_api
    ):
        """TC-ADDITEM-05 (FR-02b): add item with title only (no file, no notes)."""
        dashboard = return_to_dashboard
        title = item_title
        category_icon = items_api.category_icon(CREDENTIALS_AND_NOTES)

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(CREDENTIALS_AND_NOTES)
        add_item.fill_title(title)
        add_item.save()

        expect(add_item.dialog, "The Add item dialog should close after saving").to_be_hidden()
        top_card = dashboard.top_item_card()
        expect(top_card, f"The top card of the grid should be the new item '{title}'").to_have_accessible_name(
            f"Open {title}"
        )
        expect(
            dashboard.card_thumbnail_category_icon(top_card, category_icon),
            f"A title-only item should show the Credentials & Notes category icon ('{category_icon}') as its thumbnail",
        ).to_be_visible()
        expect(
            dashboard.card_thumbnail_image(top_card),
            "A title-only item should not show an image thumbnail",
        ).to_have_count(0)
        expect(
            dashboard.card_thumbnail_badge(top_card, "PDF"),
            "A title-only item should not show a 'PDF' badge",
        ).to_have_count(0)

    def test_tc_additem_06_switching_category_replaces_dynamic_fields(self, return_to_dashboard: DashboardPage):
        """TC-ADDITEM-06 (FR-02c, FR-01): switching category updates the dynamic fields."""
        dashboard = return_to_dashboard

        add_item = dashboard.open_add_item_dialog()
        default_labels = add_item.dynamic_field_labels()
        assert default_labels == ["Store Name", "Voucher Code", "Amount (ILS)", "Expiration Date"], (
            f"The dialog should open on Gift Cards and show its fields; got {default_labels}"
        )

        add_item.select_category(INVOICES_AND_WARRANTIES)

        expect(
            add_item.dynamic_field("purchase_date"),
            "The Invoices & Warranties field 'Purchase Date' should appear after switching category",
        ).to_be_visible()
        invoices_labels = add_item.dynamic_field_labels()
        assert invoices_labels == ["Store Name", "Purchase Date", "Price (ILS)", "Warranty Expiration"], (
            f"The dynamic fields should be the Invoices & Warranties fields, in order; got {invoices_labels}"
        )
        for gift_cards_only_key in ("code", "amount", "expiration_date"):
            expect(
                add_item.dynamic_field(gift_cards_only_key),
                f"The Gift Cards field '{gift_cards_only_key}' should no longer be shown",
            ).to_be_hidden()

    @pytest.mark.item_title("Empty Fields Item")
    def test_tc_additem_07_add_item_with_all_dynamic_fields_empty_succeeds(
        self, item_title: str, return_to_dashboard: DashboardPage
    ):
        """TC-ADDITEM-07 (FR-02c): submitting with all dynamic fields empty succeeds."""
        dashboard = return_to_dashboard
        title = item_title

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(GIFT_CARDS)
        add_item.fill_title(title)
        add_item.save()

        expect(add_item.dialog, "The Add item dialog should close when all optional fields are empty").to_be_hidden()
        expect(
            dashboard.top_item_card(), f"The top card of the grid should be the new item '{title}'"
        ).to_have_accessible_name(f"Open {title}")

    @pytest.mark.item_title("Decimal Amount Item")
    def test_tc_additem_08_amount_field_accepts_decimal_value(
        self, item_title: str, return_to_dashboard: DashboardPage, items_api
    ):
        """TC-ADDITEM-08 (FR-02c): number field accepts a decimal value."""
        dashboard = return_to_dashboard
        title = item_title

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(GIFT_CARDS)
        add_item.fill_title(title)
        add_item.fill_dynamic_field("amount", "49.99")
        add_item.save()

        expect(add_item.dialog, "The Add item dialog should close with a decimal Amount (ILS)").to_be_hidden()
        expect(
            dashboard.top_item_card(), f"The top card of the grid should be the new item '{title}'"
        ).to_have_accessible_name(f"Open {title}")
        stored_amount = items_api.saved_item_titled(title)["custom_data"].get("amount")
        assert stored_amount == 49.99, f"Amount (ILS) should be stored as 49.99, got {stored_amount}"

    @pytest.mark.item_title("Negative Amount Item")
    def test_tc_additem_09_amount_field_accepts_negative_value(
        self, item_title: str, return_to_dashboard: DashboardPage, items_api
    ):
        """TC-ADDITEM-09 (FR-02c): number field accepts a negative value."""
        dashboard = return_to_dashboard
        title = item_title

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(GIFT_CARDS)
        add_item.fill_title(title)
        add_item.fill_dynamic_field("amount", "-10")
        add_item.save()

        expect(add_item.dialog, "The Add item dialog should close with a negative Amount (ILS)").to_be_hidden()
        expect(
            dashboard.top_item_card(), f"The top card of the grid should be the new item '{title}'"
        ).to_have_accessible_name(f"Open {title}")
        stored_amount = items_api.saved_item_titled(title)["custom_data"].get("amount")
        assert stored_amount == -10, f"Amount (ILS) should be stored as -10, got {stored_amount}"

    @pytest.mark.item_title("Past Date Test")
    def test_tc_additem_10_expiration_date_rejects_past_date(
        self, item_title: str, return_to_dashboard: DashboardPage, items_api
    ):
        """TC-ADDITEM-10 (FR-02c, Q-02): a past date in a date field is rejected.

        Known defect: docs/bugs/BUG-ADDITEM-past-date-accepted.md. This test fails until it is fixed.
        Q-20 (decided 2026-12-20): no exact message text is asserted; the field must be flagged invalid.
        """
        dashboard = return_to_dashboard
        title = item_title
        past_date = "2020-01-01"

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(GIFT_CARDS)
        add_item.fill_title(title)
        add_item.fill_dynamic_field("expiration_date", past_date)
        add_item.save()

        add_item.wait_for_save_outcome(dashboard.item_card_with_heading(title))

        saved_items = items_api.items_titled(title)
        assert saved_items == [], (
            f"DEFECT (FR-02c / Q-02): a past Expiration Date was accepted. "
            f"Expected: the Add item dialog stays open, the Expiration Date field shows a validation message "
            f"and no item is created. "
            f"Actual: the dialog closed and the item '{title}' was saved with "
            f"custom_data={saved_items[0]['custom_data'] if saved_items else None}. "
            f"See docs/bugs/BUG-ADDITEM-past-date-accepted.md"
        )
        expect(
            add_item.invalid_dynamic_field("expiration_date"),
            f"The Expiration Date field should be flagged invalid for the past date {past_date}",
        ).to_be_visible()
        expect(add_item.dialog, "The Add item dialog should stay open for a past date").to_be_visible()

    @pytest.mark.item_title("Date Format Test")
    def test_tc_additem_11_date_field_is_stored_as_iso_date_string(self, item_title: str, items_api):
        """TC-ADDITEM-11 (FR-02c): a date field value is stored as a YYYY-MM-DD string."""
        title = item_title
        future_date = (date.today() + timedelta(days=180)).isoformat()  # <future date>: after today, YYYY-MM-DD
        gift_cards_id = items_api.category_id(GIFT_CARDS)

        response = items_api.create_item(gift_cards_id, title, {"expiration_date": future_date})

        assert response.status == 201, f"POST /api/items should return 201 Created, got {response.status}"
        created_id = response.json()["id"]
        stored_item = next((item for item in items_api.items() if item["id"] == created_id), None)
        assert stored_item is not None, f"GET /api/items should list the created item id {created_id}"
        assert stored_item["custom_data"].get("expiration_date") == future_date, (
            f"custom_data.expiration_date should be stored as '{future_date}', got {stored_item['custom_data']}"
        )

    @pytest.mark.item_title("Cancelled Item")
    def test_tc_additem_12_cancel_closes_dialog_without_creating_item(
        self, item_title: str, return_to_dashboard: DashboardPage, items_api
    ):
        """TC-ADDITEM-12 (FR-02a, FR-02b): Cancel closes the form without creating an item."""
        dashboard = return_to_dashboard
        title = item_title

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(GIFT_CARDS)
        add_item.fill_title(title)
        add_item.cancel_and_discard()

        expect(add_item.dialog, "The Add item dialog should close after Cancel").to_be_hidden()
        expect(
            dashboard.item_card(title), f"No card titled '{title}' should appear on the dashboard"
        ).to_have_count(0)
        assert items_api.items_titled(title) == [], f"Cancel should not store an item titled '{title}'"

    @pytest.mark.item_title("Drag Drop Item")
    def test_tc_additem_13_add_item_with_image_via_drag_and_drop_shows_image_thumbnail(
        self, item_title: str, return_to_dashboard: DashboardPage, items_api
    ):
        """TC-ADDITEM-13 (REQ-ITEM-01): file added by drag-and-drop onto the upload zone."""
        dashboard = return_to_dashboard
        title = item_title

        add_item = dashboard.open_add_item_dialog()
        add_item.select_category(RECIPES)
        add_item.fill_title(title)
        add_item.drop_file(VALID_IMAGE)
        add_item.save()

        expect(add_item.dialog, "The Add item dialog should close after saving").to_be_hidden()
        top_card = dashboard.top_item_card()
        expect(top_card, f"The top card of the grid should be the new item '{title}'").to_have_accessible_name(
            f"Open {title}"
        )
        saved_item = items_api.saved_item_titled(title)
        expect(
            dashboard.card_thumbnail_image(top_card),
            "A dropped image should be shown as the card thumbnail",
        ).to_have_attribute("src", saved_item["thumbnail_url"])
