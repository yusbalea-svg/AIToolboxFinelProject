# Add Item — Test Cases

**Feature:** Add Item  
**Scenarios covered:** S-ADDITEM-01 · S-ADDITEM-02 · S-ADDITEM-03 · S-ADDITEM-04 · S-ADDITEM-05 · S-ADDITEM-06 · S-ADDITEM-07 · S-ADDITEM-08 · S-ADDITEM-09 · S-ADDITEM-10 · S-ADDITEM-11 · S-ADDITEM-12 · S-ADDITEM-13  
**Requirements covered:** FR-02a, FR-02b, FR-02c, REQ-ITEM-01 (FR-01: field lists checked in TC-ADDITEM-06)  
**Case count:** P1 — 12 · P2 — 1

---

## Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
- The database contains the four seeded categories: Gift Cards, Invoices & Warranties, Recipes, Credentials & Notes (FR-01, Q-21).

## Test data definitions

| Placeholder | Concrete value |
|---|---|
| `<valid image>` | A `.png` file, 1 MB; e.g., `sample.png` |
| `<valid PDF>` | A `.pdf` file, 1 MB; e.g., `sample.pdf` |
| `<future date>` | Today + 180 days, in YYYY-MM-DD (computed when the case runs, so it never goes stale) |
| `<past date>` | A date before today in YYYY-MM-DD; use `2020-01-01` |

---

## Skipped scenarios

None. All 13 ADDITEM scenarios are written as test cases below.

---

## Test Cases

### TC-ADDITEM-01 — Add item with a valid image file via the file picker

- **Requirement:** FR-02a
- **Scenario:** S-ADDITEM-01
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: file access)
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_01_add_item_with_image_via_file_picker_shows_image_thumbnail`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Title: "Test Image Item"
  - File: `<valid image>`
  - Category: Gift Cards
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Gift Cards" button in the Category fieldset
  3. Fill in the Title field with "Test Image Item"
  4. Click the "Drop a file here or click to choose" button and select `<valid image>` via the file picker
  5. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog closes
  2. A card titled "Test Image Item" appears at the top of the dashboard grid
  3. The card shows the uploaded image as its thumbnail
  4. The card shows the "Gift Cards" category badge

---

### TC-ADDITEM-02 — Add item with a valid PDF file via the file picker

- **Requirement:** FR-02a
- **Scenario:** S-ADDITEM-02
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: file access)
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_02_add_item_with_pdf_via_file_picker_shows_pdf_badge`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Title: "Test PDF Item"
  - File: `<valid PDF>`
  - Category: Invoices & Warranties
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Invoices & Warranties" button in the Category fieldset
  3. Fill in the Title field with "Test PDF Item"
  4. Click the "Drop a file here or click to choose" button and select `<valid PDF>` via the file picker
  5. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog closes
  2. A card titled "Test PDF Item" appears at the top of the dashboard grid
  3. The card shows a `"PDF"` badge on the thumbnail

---

### TC-ADDITEM-03 — Add item with both a file and notes

- **Requirement:** FR-02a
- **Scenario:** S-ADDITEM-03
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: file access)
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_03_add_item_with_file_and_notes_shows_image_thumbnail`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Title: "File And Notes Item"
  - File: `<valid image>`
  - Notes: "Combined file and notes."
  - Category: Recipes
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Recipes" button in the Category fieldset
  3. Fill in the Title field with "File And Notes Item"
  4. Click the "Drop a file here or click to choose" button and select `<valid image>` via the file picker
  5. Fill in the Notes field with "Combined file and notes."
  6. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog closes
  2. A card titled "File And Notes Item" appears at the top of the dashboard grid
  3. The card shows the uploaded image as its thumbnail
  4. `GET /api/items` returns the item titled "File And Notes Item" with `notes` = "Combined file and notes."

---

### TC-ADDITEM-04 — Add item with notes only (no file)

- **Requirement:** FR-02b
- **Scenario:** S-ADDITEM-04
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_04_add_item_with_notes_only_shows_category_icon_thumbnail`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Title: "Notes Only Item"
  - Notes: "These are the item notes."
  - Category: Credentials & Notes
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Credentials & Notes" button in the Category fieldset
  3. Fill in the Title field with "Notes Only Item"
  4. Fill in the Notes field with "These are the item notes."
  5. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog closes
  2. A card titled "Notes Only Item" appears at the top of the dashboard grid
  3. The card thumbnail shows the Credentials & Notes category icon (the `icon` value that `GET /api/categories` returns for Credentials & Notes)
  4. The card shows no image thumbnail and no "PDF" badge

---

### TC-ADDITEM-05 — Add item with title only (no file, no notes)

- **Requirement:** FR-02b
- **Scenario:** S-ADDITEM-05
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_05_add_item_with_title_only_shows_category_icon_thumbnail`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Title: "Title Only Item"
  - Category: Credentials & Notes
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Credentials & Notes" button in the Category fieldset
  3. Fill in the Title field with "Title Only Item"
  4. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog closes
  2. A card titled "Title Only Item" appears at the top of the dashboard grid
  3. The card thumbnail shows the Credentials & Notes category icon (the `icon` value that `GET /api/categories` returns for Credentials & Notes)
  4. The card shows no image thumbnail and no "PDF" badge

---

### TC-ADDITEM-06 — Switching category updates the dynamic fields

- **Requirement:** FR-02c, FR-01
- **Scenario:** S-ADDITEM-06
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_06_switching_category_replaces_dynamic_fields`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - None
- **Steps:**
  1. Click the "Add item" button in the header
  2. Click the "Invoices & Warranties" button in the Category fieldset
- **Expected result:**
  1. The "Add item" dialog opens with Gift Cards selected by default, showing the fields "Store Name", "Voucher Code", "Amount (ILS)", "Expiration Date"
  2. After step 2, the dynamic fields section shows the Invoices & Warranties fields in order: "Store Name", "Purchase Date", "Price (ILS)", "Warranty Expiration"
  3. The Gift Cards–exclusive fields "Voucher Code", "Amount (ILS)", "Expiration Date" are no longer visible

---

### TC-ADDITEM-07 — Submitting with all dynamic fields empty succeeds

- **Requirement:** FR-02c
- **Scenario:** S-ADDITEM-07
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_07_add_item_with_all_dynamic_fields_empty_succeeds`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Title: "Empty Fields Item"
  - Category: Gift Cards
  - Store Name, Voucher Code, Amount (ILS), Expiration Date, File and Notes: left empty
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Gift Cards" button in the Category fieldset
  3. Fill in the Title field with "Empty Fields Item"
  4. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog closes
  2. A card titled "Empty Fields Item" appears at the top of the dashboard grid

---

### TC-ADDITEM-08 — Number field accepts a decimal value

- **Requirement:** FR-02c
- **Scenario:** S-ADDITEM-08
- **Priority:** P1
- **Type:** Boundary
- **Automation:** Automate
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_08_amount_field_accepts_decimal_value`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Title: "Decimal Amount Item"
  - Category: Gift Cards
  - Amount (ILS): "49.99"
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Gift Cards" button in the Category fieldset
  3. Fill in the Title field with "Decimal Amount Item"
  4. Fill in the Amount (ILS) field with "49.99"
  5. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog closes
  2. A card titled "Decimal Amount Item" appears at the top of the dashboard grid
  3. `GET /api/items` returns the item titled "Decimal Amount Item" with `custom_data.amount` = 49.99 (a number)

---

### TC-ADDITEM-09 — Number field accepts a negative value

- **Requirement:** FR-02c
- **Scenario:** S-ADDITEM-09
- **Priority:** P1
- **Type:** Boundary
- **Automation:** Automate
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_09_amount_field_accepts_negative_value`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Title: "Negative Amount Item"
  - Category: Gift Cards
  - Amount (ILS): "-10"
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Gift Cards" button in the Category fieldset
  3. Fill in the Title field with "Negative Amount Item"
  4. Fill in the Amount (ILS) field with "-10"
  5. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog closes
  2. A card titled "Negative Amount Item" appears at the top of the dashboard grid
  3. `GET /api/items` returns the item titled "Negative Amount Item" with `custom_data.amount` = -10 (a number)

---

### TC-ADDITEM-10 — Date field rejects a past date

- **Requirement:** FR-02c
- **Scenario:** S-ADDITEM-10
- **Priority:** P1
- **Type:** Negative
- **Automation:** Automate
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_10_expiration_date_rejects_past_date`
- **Preconditions:**
  - Shared preconditions apply
  - There is no item titled "Past Date Test": the test setup deletes any leftover item with this title (for example from an earlier failed run) with `DELETE /api/items/{id}`
- **Test data:**
  - Title: "Past Date Test"
  - Category: Gift Cards
  - Expiration Date: `<past date>`
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Gift Cards" button in the Category fieldset
  3. Fill in the Title field with "Past Date Test"
  4. Fill in the Expiration Date field with `<past date>` (e.g., "2020-01-01")
  5. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog remains open
  2. The Expiration Date field is flagged invalid (no exact message text is asserted, Q-20)
  3. No card titled "Past Date Test" appears on the dashboard

---

### TC-ADDITEM-11 — Date field value is stored as a YYYY-MM-DD string

- **Requirement:** FR-02c
- **Scenario:** S-ADDITEM-11
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_11_date_field_is_stored_as_iso_date_string`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Title: "Date Format Test"
  - Expiration Date value: `<future date>`
  - `<gift-cards-id>`: obtained in step 1
- **Steps:**
  1. Send `GET /api/categories` and note the `id` of the "Gift Cards" entry as `<gift-cards-id>`
  2. Send `POST /api/items` with `multipart/form-data`: `category_id` = `<gift-cards-id>`, `title` = "Date Format Test", `custom_data` with `expiration_date` = `<future date>`
  3. Note the `id` from the 201 Created response body
  4. Send `GET /api/items`
  5. Locate the item with the noted `id` in the response array
- **Expected result:**
  1. `POST /api/items` returns `201 Created`
  2. The item's `custom_data.expiration_date` in the `GET /api/items` response equals `<future date>`

---

### TC-ADDITEM-12 — Cancel closes the form without creating an item

- **Requirement:** FR-02a, FR-02b
- **Scenario:** S-ADDITEM-12
- **Priority:** P1
- **Type:** Negative
- **Automation:** Automate
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_12_cancel_closes_dialog_without_creating_item`
- **Preconditions:**
  - Shared preconditions apply
  - There is no item titled "Cancelled Item": the test setup deletes any leftover item with this title with `DELETE /api/items/{id}`
- **Test data:**
  - Title: "Cancelled Item"
  - Category: Gift Cards
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Gift Cards" button in the Category fieldset
  3. Fill in the Title field with "Cancelled Item"
  4. Click the "Cancel" button
  5. Confirm the browser dialog "Discard this item? What you entered will be lost."
- **Expected result:**
  1. The "Add item" dialog closes
  2. No card titled "Cancelled Item" appears on the dashboard

---

### TC-ADDITEM-13 — File added by drag-and-drop onto the upload zone

- **Requirement:** REQ-ITEM-01
- **Scenario:** S-ADDITEM-13
- **Priority:** P2
- **Type:** Happy path
- **Automation:** Automate (needs: file access)
- **Test file:** `tests/test_add_item.py::TestAddItem::test_tc_additem_13_add_item_with_image_via_drag_and_drop_shows_image_thumbnail`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Title: "Drag Drop Item"
  - File: `<valid image>`
  - Category: Recipes
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Recipes" button in the Category fieldset
  3. Fill in the Title field with "Drag Drop Item"
  4. Drag `<valid image>` and drop it onto the "Drop a file here or click to choose" zone
  5. Click the "Save item" button
- **Expected result:**
  1. The "Add item" dialog closes
  2. A card titled "Drag Drop Item" appears at the top of the dashboard grid
  3. The card shows the uploaded image as its thumbnail

---

## Open items

| # | Question | Test case(s) |
|---|---|---|
| Q-20 | Resolved 2026-12-20: no exact message text is asserted; TC-ADDITEM-10 checks that the field is flagged invalid, the dialog stays open and no item is created | TC-ADDITEM-10 |
| Q-24 | Open: FR-02a and FR-02b do not specify cancelling the add-item form. The "Cancel" button and the "Discard this item? What you entered will be lost." confirmation in TC-ADDITEM-12 come from the app, not from a requirement. Confirm the intended cancel behavior | TC-ADDITEM-12 |
| — | **Coverage gap:** REQ-DATA-03 (title is required, P1) has no Negative UI case in this feature. The matrix places missing-title validation at the API level only (S-API-10, S-API-11). Consider adding a UI negative scenario for submitting the add-item form with an empty Title to the strategy matrix. | — |

---

## Traceability

| Requirement | Priority | Scenario(s) | Test case(s) |
|---|---|---|---|
| FR-02a | P1 | S-ADDITEM-01, S-ADDITEM-02, S-ADDITEM-03, S-ADDITEM-12 | TC-ADDITEM-01, TC-ADDITEM-02, TC-ADDITEM-03, TC-ADDITEM-12 |
| FR-02b | P1 | S-ADDITEM-04, S-ADDITEM-05, S-ADDITEM-12 | TC-ADDITEM-04, TC-ADDITEM-05, TC-ADDITEM-12 |
| FR-01 | P1 | S-ADDITEM-06 | TC-ADDITEM-06 (field lists of Gift Cards and Invoices & Warranties; seeding itself is covered in categorySeeding.md) |
| FR-02c | P1 | S-ADDITEM-06, S-ADDITEM-07, S-ADDITEM-08, S-ADDITEM-09, S-ADDITEM-10, S-ADDITEM-11 | TC-ADDITEM-06, TC-ADDITEM-07, TC-ADDITEM-08, TC-ADDITEM-09, TC-ADDITEM-10, TC-ADDITEM-11 |
| REQ-ITEM-01 | P2 | S-ADDITEM-13 | TC-ADDITEM-13 |
