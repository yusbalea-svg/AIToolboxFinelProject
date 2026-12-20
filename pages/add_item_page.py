import base64
import mimetypes
from pathlib import Path

from playwright.sync_api import Dialog, Locator, Page

from pages.base_page import BasePage

_DROP_FILE_SCRIPT = """(zone, file) => {
    const bytes = Uint8Array.from(atob(file.base64), c => c.charCodeAt(0));
    const transfer = new DataTransfer();
    transfer.items.add(new File([bytes], file.name, { type: file.mimeType }));
    for (const type of ['dragenter', 'dragover', 'drop']) {
        zone.dispatchEvent(new DragEvent(type, { bubbles: true, cancelable: true, dataTransfer: transfer }));
    }
}"""


class AddItemPage(BasePage):
    """The Add item dialog (context/web/add_item.yaml, add_item_2.yaml).

    The dynamic field ids follow `field-<key>` (add_item.yaml for Gift Cards, edit_item.yaml for
    Invoices & Warranties).
    """

    def __init__(self, page: Page):
        super().__init__(page)
        self._dialog = page.get_by_role("dialog", name="Add item")
        self._category_fieldset = self._dialog.get_by_role("group", name="Category")
        self._title_input = self._dialog.locator("#item-title")
        self._notes_input = self._dialog.locator("#item-notes")
        self._dynamic_field_inputs = self._dialog.locator("[id^='field-']")
        self._file_drop_zone = self._dialog.get_by_role("button", name="Drop a file here or click to choose")
        self._save_button = self._dialog.get_by_role("button", name="Save item")
        self._cancel_button = self._dialog.get_by_role("button", name="Cancel")
        self._form_error = self._dialog.get_by_role("alert")
        self._flagged_dynamic_fields = self._dialog.locator("[id^='field-'][aria-invalid='true']")

    @property
    def dialog(self) -> Locator:
        return self._dialog

    def wait_until_open(self) -> "AddItemPage":
        self.wait_for_visible(self._dialog)
        return self

    def select_category(self, category_name: str) -> "AddItemPage":
        self._category_fieldset.get_by_role("button", name=category_name, exact=True).click()
        return self

    def fill_title(self, title: str) -> "AddItemPage":
        self._title_input.fill(title)
        return self

    def fill_notes(self, notes: str) -> "AddItemPage":
        self._notes_input.fill(notes)
        return self

    def dynamic_field(self, field_key: str) -> Locator:
        """The input of a category's dynamic field, by its key (e.g. `amount`, `expiration_date`)."""
        return self._dialog.locator(f"#field-{field_key}")

    def fill_dynamic_field(self, field_key: str, value: str) -> "AddItemPage":
        self.dynamic_field(field_key).fill(value)
        return self

    def invalid_dynamic_field(self, field_key: str) -> Locator:
        """The dynamic field input, matched only while the form marks it invalid (native or ARIA validation)."""
        return self._dialog.locator(f"#field-{field_key}:invalid, #field-{field_key}[aria-invalid='true']")

    @property
    def dynamic_field_inputs(self) -> Locator:
        """All dynamic-field inputs of the selected category, in display order."""
        return self._dynamic_field_inputs

    @property
    def title_input(self) -> Locator:
        return self._title_input

    @property
    def notes_input(self) -> Locator:
        return self._notes_input

    @property
    def file_drop_zone(self) -> Locator:
        return self._file_drop_zone

    @property
    def save_button(self) -> Locator:
        return self._save_button

    @property
    def cancel_button(self) -> Locator:
        return self._cancel_button

    def dynamic_field_label_texts(self) -> list[str]:
        """Full label texts of the dynamic fields in display order, e.g. "Store Name(optional)"."""
        self.wait_for_visible(self._dynamic_field_inputs.first)
        return self._dynamic_field_inputs.evaluate_all(
            "inputs => inputs.map(input => (input.labels[0]?.textContent ?? '').trim())"
        )

    def dynamic_field_labels(self) -> list[str]:
        """Labels of the dynamic fields in display order, without the "(optional)" suffix."""
        return [text.replace("(optional)", "").strip() for text in self.dynamic_field_label_texts()]

    def choose_file(self, file_path: Path) -> "AddItemPage":
        """Pick a file through the file chooser opened by the drop zone."""
        with self.page.expect_file_chooser() as chooser_info:
            self._file_drop_zone.click()
        chooser_info.value.set_files(file_path)
        return self

    def drop_file(self, file_path: Path) -> "AddItemPage":
        """Drag a file from outside the browser and drop it onto the drop zone."""
        mime_type = mimetypes.guess_type(file_path.name)[0] or "application/octet-stream"
        self._file_drop_zone.evaluate(
            _DROP_FILE_SCRIPT,
            {
                "name": file_path.name,
                "mimeType": mime_type,
                "base64": base64.b64encode(file_path.read_bytes()).decode("ascii"),
            },
        )
        return self

    def save(self) -> None:
        self._save_button.click()

    def wait_for_save_outcome(self, saved_card: Locator) -> None:
        """Wait until a save ends: the form flags a field or shows an error (save rejected),
        or the item's card appears on the dashboard (save accepted)."""
        rejected = self._flagged_dynamic_fields.or_(self._form_error)
        self.wait_for_visible(rejected.or_(saved_card).first)

    def cancel_and_discard(self) -> None:
        """Cancel a form that has input: the app asks with a native confirm
        ("Discard this item? What you entered will be lost.") and the user accepts it."""
        def accept_discard(confirm: Dialog) -> None:
            confirm.accept()

        self.page.once("dialog", accept_discard)
        try:
            self._cancel_button.click()
        finally:
            self.page.remove_listener("dialog", accept_discard)
