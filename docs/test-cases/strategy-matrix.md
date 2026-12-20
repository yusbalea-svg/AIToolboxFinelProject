# Test Strategy Matrix — Smart Pocket

Scope: all 33 requirements in `docs/specs/requirements.md`.
Screen context: 25 files in `context/web/` (extracted 2026-12-03).
Clarifications: 23 questions — all resolved — see `docs/specs/clarifications.md`.

---

## Legend

| Column | Values |
|---|---|
| **Type** | Happy path · Negative · Boundary · Data-driven · Failure mode · Security · Performance |
| **Level** | UI — exercised through the browser · API — exercised through HTTP calls · UI+API — UI action verified via API |
| **Priority** | P1 release blocker · P2 important · P3 edge case |
| **Review** | ✓ after the scenario is reviewed and approved |

---

## Items confirmed by screen context

The following [TO CONFIRM] requirements in `requirements.md` can now be resolved:

| Requirement | Was [TO CONFIRM] | Now confirmed |
|---|---|---|
| FR-01 (Q-13) | Fields of Invoices & Warranties, Recipes, Credentials & Notes, icons/colors | Fields confirmed from edit screens. Icons/colors not visible in a11y tree — still unknown |
| FR-03 (Q-10) | Empty-state text | "Nothing here yet" / "Items you save in this category will show up here." |
| FR-05, REQ-DATA-02 (Q-07) | Icon list, color list | 25 icons and 12 colors confirmed from `new_category.yaml` |
| FR-07 (Q-03) | Which fields get a Copy button | Screen context shows only **text-type** fields with a non-empty value get "Copy [field name]"; Number and Date fields do **not** get a Copy button — this narrows FR-07 |
| FR-06 (Q-02) | "Expired" badge text | Confirmed: "Expired N days ago" (e.g. "Expired 15 days ago") |

## Discrepancies requiring attention

| # | Description | Requirements affected |
|---|---|---|
| D-01 | FR-01 lists 4 seeded categories; screens show 5 (Attachments is an extra). **Resolved by Q-21:** the seed is the four PRD categories; Attachments is not seeded | FR-01 |
| D-02 | FR-03 says cards show "first 2 dynamic fields with values"; screens show up to 3 (e.g., Computer lenovo card shows Store Name, Purchase Date, Price (ILS)) | FR-03 |
| D-03 | FR-07 / Q-03 resolution says "every dynamic field with a value" gets a Copy button; screens show only text-type fields get Copy — Number and Date type fields do not | FR-07 |
| D-04 | File hint in UI reads "Supported: PNG, JPG, WEBP or PDF" — JPEG is not listed, but REQ-NFR-04 names it as accepted | REQ-NFR-04 |

---

## Scenarios

### SEED — Category Seeding (FR-01)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-SEED-01 | The four seeded categories (Gift Cards, Invoices & Warranties, Recipes, Credentials & Notes) appear as category tabs on first launch | FR-01 | Happy path | P1 | UI | |
| S-SEED-02 | Gift Cards add-item form shows Store Name (text), Voucher Code (text), Amount (ILS) (number), Expiration Date (date) in that order | FR-01 | Happy path | P1 | UI | |
| S-SEED-03 | Invoices & Warranties add-item form shows Store Name (text), Purchase Date (date), Price (ILS) (number), Warranty Expiration (date) in that order | FR-01 | Happy path | P1 | UI | |
| S-SEED-04 | Recipes add-item form shows Cuisine (text), Prep Time (min) (number), Servings (number) in that order (types per Q-22) | FR-01 | Happy path | P1 | UI | |
| S-SEED-05 | Credentials & Notes add-item form shows Website / Service (text), Username (text), Code / PIN (text) in that order | FR-01 | Happy path | P1 | UI | |
| S-SEED-06 | change: obsolete after Q-21 — Attachments is not a seeded category. Was: Attachments add-item form has no dynamic fields (Title, File, Notes only) | FR-01 | Happy path | P1 | UI | |
| S-SEED-07 | Restarting the app does not create duplicate seeded categories | FR-01 | Boundary | P1 | API | |
| S-SEED-09 | Each seeded category has its seeded icon and color: Gift Cards gift/emerald, Invoices & Warranties receipt/amber, Recipes chef-hat/rose, Credentials & Notes key-round/sky (Q-13) | FR-01 | Happy path | P1 | API | |
| S-SEED-08 | A seeded category that exists under another letter case ("gift cards") is not seeded again on restart; the backend starts and no second "Gift Cards" is added (prepared directly in the database, because the API rejects the duplicate name with 409) | FR-01, REQ-DATA-01 | Negative | P1 | API | |

### ADDITEM — Add Item (FR-02a, FR-02b, FR-02c, REQ-ITEM-01)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-ADDITEM-01 | Add item with a valid image file via the file picker; card appears on dashboard with image thumbnail | FR-02a | Happy path | P1 | UI | |
| S-ADDITEM-02 | Add item with a valid PDF file via the file picker; card shows PDF badge | FR-02a | Happy path | P1 | UI | |
| S-ADDITEM-03 | Notes can be combined with an uploaded file in the same item | FR-02a | Happy path | P1 | UI | |
| S-ADDITEM-04 | Add item with notes only (no file); card shows category icon thumbnail | FR-02b | Happy path | P1 | UI | |
| S-ADDITEM-05 | Add item with title only (no file, no notes); form accepts and closes | FR-02b | Happy path | P1 | UI | |
| S-ADDITEM-06 | Switching category in the form updates dynamic fields to match the new category's schema | FR-02c | Happy path | P1 | UI | |
| S-ADDITEM-07 | All dynamic fields are optional — submitting with all fields empty succeeds | FR-02c | Happy path | P1 | UI | |
| S-ADDITEM-08 | Number field accepts a decimal value (e.g., 49.99) | FR-02c | Boundary | P1 | UI | |
| S-ADDITEM-09 | Number field accepts a negative value (e.g., -10) | FR-02c | Boundary | P1 | UI | |
| S-ADDITEM-10 | Date field rejects a past date; form stays open and flags the date field invalid (no exact message text, Q-20) | FR-02c | Negative | P1 | UI | |
| S-ADDITEM-11 | Date value saved to custom_data as YYYY-MM-DD string | FR-02c | Happy path | P1 | API | |
| S-ADDITEM-12 | Cancel button closes the add-item form without creating an item | FR-02a, FR-02b | Negative | P1 | UI | |
| S-ADDITEM-13 | File added by dragging and dropping onto the "Drop a file here or click to choose" zone | REQ-ITEM-01 | Happy path | P2 | UI | |

### DASH — Dashboard (FR-03)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-DASH-01 | Items appear in card grid newest first (created_at descending) | FR-03 | Happy path | P1 | UI | |
| S-DASH-02 | Card for an image item shows the image as thumbnail | FR-03 | Happy path | P1 | UI | |
| S-DASH-03 | Card for a PDF item shows the "PDF" badge | FR-03 | Happy path | P1 | UI | |
| S-DASH-04 | Card for a text-only item shows the category icon as thumbnail | FR-03 | Happy path | P1 | UI | |
| S-DASH-05 | Card shows category badge and item title | FR-03 | Happy path | P1 | UI | |
| S-DASH-06 | Card shows dynamic field values in schema order (up to the first fields with values) | FR-03 | Happy path | P1 | UI | |
| S-DASH-07 | Category tab with no items shows "Nothing here yet" / "Items you save in this category will show up here." | FR-03 | Boundary | P1 | UI | |

### SEARCH — Filter and Keyword Search (FR-04a, FR-04b)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-SEARCH-01 | "All" tab is selected by default and shows all items | FR-04a | Happy path | P1 | UI | |
| S-SEARCH-02 | Clicking a category tab shows only items in that category | FR-04a | Happy path | P1 | UI | |
| S-SEARCH-03 | Category tab with no items shows empty state | FR-04a | Boundary | P1 | UI | |
| S-SEARCH-04 | Keyword search matches item title (case-insensitive substring) | FR-04b | Happy path | P1 | UI | |
| S-SEARCH-05 | Keyword search matches notes (case-insensitive substring) | FR-04b | Happy path | P1 | UI | |
| S-SEARCH-06 | Keyword search matches custom_data values (not keys) | FR-04b | Happy path | P1 | UI | |
| S-SEARCH-07 | Search results update with every keystroke (no submit required) | FR-04b | Happy path | P1 | UI | |
| S-SEARCH-08 | Active category tab AND keyword combine (AND); result is intersection | FR-04b | Happy path | P1 | UI | |
| S-SEARCH-09 | No matching item: the result is empty, no item cards shown (Q-23) | FR-04b | Negative | P1 | UI | |
| S-SEARCH-10 | Keyword that matches a custom_data key (not a value) returns no results for that key | FR-04b | Negative | P1 | UI | |

### NEWCAT — New Category (FR-05, REQ-CAT-01, REQ-DATA-01, REQ-DATA-02)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-NEWCAT-01 | Create a custom category with name, icon, color and one field; it appears in category tabs and in the add-item form | FR-05, REQ-CAT-01 | Happy path | P2 | UI | |
| S-NEWCAT-02 | New category and its fields are available for adding items immediately (no restart) | REQ-CAT-01 | Happy path | P2 | UI | |
| S-NEWCAT-03 | Add multiple fields of all three types (Text, Number, Date); all render correctly in the add-item form | FR-05 | Data-driven | P2 | UI | |
| S-NEWCAT-04 | Duplicate category name (case-insensitive match) rejected; form stays open with validation message [TO CONFIRM: exact text — Q-07] | FR-05, REQ-DATA-01 | Negative | P2 | UI | |
| S-NEWCAT-05 | Empty name rejected; form stays open with validation message [TO CONFIRM: exact text — Q-07] | FR-05, REQ-DATA-01 | Negative | P2 | UI | |
| S-NEWCAT-06 | Name exactly 100 characters accepted | FR-05, REQ-DATA-01 | Boundary | P2 | UI | |
| S-NEWCAT-07 | Name 101 characters rejected with validation message [TO CONFIRM: exact text — Q-07] | FR-05, REQ-DATA-01 | Boundary | P2 | UI | |
| S-NEWCAT-08 | Two fields with the same label (duplicate key) rejected | FR-05 | Negative | P2 | UI | |
| S-NEWCAT-09 | Field key auto-generated from label in snake_case (e.g., "Store Name" → store_name) | FR-05 | Happy path | P2 | API | |
| S-NEWCAT-10 | Cancel closes the new-category form without creating a category | FR-05 | Negative | P2 | UI | |
| S-NEWCAT-11 | Close (×) button closes the new-category form without creating a category | FR-05 | Negative | P2 | UI | |

### ALERT — Expiration Alerts (FR-06)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-ALERT-01 | Card shows "Expires in N days" badge for a date 2–30 days from today (uses local date) [TO CONFIRM: exact text — Q-02] | FR-06 | Happy path | P2 | UI | |
| S-ALERT-02 | Card shows "Expires in 1 day" badge for a date exactly 1 day from today [TO CONFIRM: exact text — Q-02] | FR-06 | Boundary | P2 | UI | |
| S-ALERT-03 | Card shows "Expires today" badge when the date is today [TO CONFIRM: exact text — Q-02] | FR-06 | Boundary | P2 | UI | |
| S-ALERT-04 | No badge shown for a date 31+ days from today | FR-06 | Boundary | P2 | UI | |
| S-ALERT-05 | Card and detail show "Expired N days ago" badge for a date that has passed | FR-06 | Happy path | P2 | UI | |
| S-ALERT-06 | When an item has multiple date fields the nearest upcoming date drives the badge | FR-06 | Happy path | P2 | UI | |
| S-ALERT-07 | Day count is based on the local date (not UTC) | FR-06 | Boundary | P2 | UI | |
| S-ALERT-08 | Text-type or Number-type fields do not trigger an alert badge | FR-06 | Negative | P2 | UI | |

### DETAIL — Item Detail View (FR-07)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-DETAIL-01 | Clicking a card opens the detail modal showing the item title as the dialog name | FR-07 | Happy path | P2 | UI | |
| S-DETAIL-02 | Detail shows all dynamic fields in schema order, notes, and "Added / Updated" timestamp | FR-07 | Happy path | P2 | UI | |
| S-DETAIL-03 | Empty dynamic field (no value) shows "—" with no Copy button | FR-07 | Boundary | P2 | UI | |
| S-DETAIL-04 | Text-type dynamic field with a value shows "Copy [field name]" button | FR-07 | Happy path | P2 | UI | |
| S-DETAIL-05 | Clicking "Copy [field name]" copies the exact value; button changes to "Copied" for ~1 second then back to "Copy [field name]" | FR-07 | Happy path | P2 | UI | |
| S-DETAIL-06 | Number-type and Date-type dynamic fields with values do not show a Copy button | FR-07 | Boundary | P2 | UI | |
| S-DETAIL-07 | Notes with content show a "Copy notes" button; clicking it copies the notes text and button changes to "Copied" | FR-07 | Happy path | P2 | UI | |
| S-DETAIL-08 | Detail of an image item shows an image preview with "Open full size" and "Open file in a new tab" links | FR-07 | Happy path | P2 | UI | |
| S-DETAIL-09 | Detail of a PDF item shows an embedded viewer and an "Open file in a new tab" link | FR-07 | Happy path | P2 | UI | |

### EDIT — Edit Item (FR-08a, REQ-DATA-05)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-EDIT-01 | Edit title; card and detail show new title without page reload | FR-08a | Happy path | P3 | UI | |
| S-EDIT-02 | Edit notes; detail shows updated notes | FR-08a | Happy path | P3 | UI | |
| S-EDIT-03 | Edit dynamic field values; detail shows new values | FR-08a | Happy path | P3 | UI | |
| S-EDIT-04 | Change category; item appears under new category tab | FR-08a | Happy path | P3 | UI | |
| S-EDIT-05 | Replace file; card shows new thumbnail; old file deleted from disk | FR-08a | Happy path | P3 | UI+API | |
| S-EDIT-06 | Remove file via "Remove current file"; card shows category icon thumbnail | FR-08a | Happy path | P3 | UI | |
| S-EDIT-07 | Empty title rejected on save; form stays open with validation message [TO CONFIRM: exact text] | FR-08a, REQ-DATA-03 | Negative | P3 | UI | |
| S-EDIT-08 | Cancel closes the edit form without saving | FR-08a | Negative | P3 | UI | |
| S-EDIT-09 | PUT /api/items/{id} returns 200 with the full updated item body | FR-08a | Happy path | P3 | API | |
| S-EDIT-10 | updated_at is refreshed after every successful edit | FR-08a, REQ-DATA-05 | Happy path | P3 | API | |
| S-EDIT-11 | created_at is not changed by an edit | FR-08a, REQ-DATA-05 | Boundary | P3 | API | |

### DELETE — Delete Item (FR-08b / REQ-NFR-02)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-DELETE-01 | Clicking "Delete" opens a confirmation dialog [TO CONFIRM: dialog text — Q-12] | FR-08b | Happy path | P3 | UI | |
| S-DELETE-02 | Confirming deletion removes the item from the dashboard | FR-08b | Happy path | P3 | UI | |
| S-DELETE-03 | Cancelling the confirmation dialog keeps the item | FR-08b | Negative | P3 | UI | |
| S-DELETE-04 | Deleted item's file is removed from disk | FR-08b, REQ-NFR-02 | Happy path | P3 | API | |
| S-DELETE-05 | Delete succeeds (204) even when the item's file is already missing from disk | FR-08b | Failure mode | P3 | API | |
| S-DELETE-06 | Delete blocked and error shown when file exists but cannot be deleted; DB record kept [TO CONFIRM: error text — Q-12] | FR-08b | Failure mode | P3 | UI+API | |
| S-DELETE-07 | Delete a text-only item (no file) succeeds; item removed from dashboard | FR-08b | Boundary | P3 | UI | |

### API — API Contract Tests (REQ-API-01 through REQ-API-05)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-API-01 | GET /api/categories returns 200 with an array of Category objects including field definitions | REQ-API-01 | Happy path | P1 | API | |
| S-API-02 | POST /api/categories with valid body (name, icon, color, dynamic_fields) returns 201 | REQ-API-02 | Happy path | P2 | API | |
| S-API-03 | POST /api/categories with duplicate name returns 409 | REQ-API-02, REQ-DATA-01 | Negative | P2 | API | |
| S-API-04 | POST /api/categories with invalid body returns 422 with standard detail body | REQ-API-02 | Negative | P2 | API | |
| S-API-05 | GET /api/items returns 200 with an array of all Item objects | REQ-API-03 | Happy path | P1 | API | |
| S-API-06 | GET /api/items?category_id=N returns only items in that category | REQ-API-03 | Happy path | P1 | API | |
| S-API-07 | GET /api/items?search=x case-insensitive substring matches title, notes, custom_data values | REQ-API-03 | Happy path | P1 | API | |
| S-API-08 | GET /api/items with both category_id and search combines as AND | REQ-API-03 | Happy path | P1 | API | |
| S-API-09 | POST /api/items with full valid multipart body returns 201 Created | REQ-API-04 | Happy path | P1 | API | |
| S-API-10 | POST /api/items with missing title returns 422 | REQ-API-04, REQ-DATA-03 | Negative | P1 | API | |
| S-API-11 | POST /api/items with empty string title returns 422 | REQ-API-04, REQ-DATA-03 | Negative | P1 | API | |
| S-API-12 | POST /api/items with invalid JSON in custom_data returns 422 | REQ-API-04 | Negative | P1 | API | |
| S-API-13 | POST /api/items with wrong value type in custom_data (e.g., string in a Number field) returns 422 | REQ-API-04 | Negative | P1 | API | |
| S-API-14 | POST /api/items with past date in custom_data returns 422 | REQ-API-04 | Negative | P1 | API | |
| S-API-15 | POST /api/items with unknown category_id returns 404 | REQ-API-04, REQ-DATA-04 | Negative | P1 | API | |
| S-API-16 | POST /api/items with an unknown key in custom_data: key is silently ignored, item created (201) | REQ-API-04 | Boundary | P1 | API | |
| S-API-17 | POST /api/items without custom_data: item created (201), custom_data stored as {} | REQ-API-04, REQ-DATA-06 | Boundary | P3 | API | |
| S-API-18 | DELETE /api/items/{id} returns 204 and removes DB record and file from /uploads | REQ-API-05 | Happy path | P3 | API | |
| S-API-19 | DELETE /api/items/{id} returns 204 for item with no file | REQ-API-05 | Boundary | P3 | API | |
| S-API-20 | DELETE /api/items/{id} returns 204 when file is already missing from disk | REQ-API-05 | Failure mode | P3 | API | |
| S-API-21 | DELETE /api/items/{id} returns 404 for unknown id | REQ-API-05 | Negative | P3 | API | |
| S-API-22 | DELETE /api/items/{id} keeps DB record and returns an error when file exists but cannot be deleted [TO CONFIRM: status code — Q-12] | REQ-API-05 | Failure mode | P3 | API | |

### PERF — Performance (REQ-NFR-01)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-PERF-01 | GET /api/items responds in under 150 ms at the 95th percentile with 500 items on a warm local server | REQ-NFR-01 | Performance | P2 | API | |
| S-PERF-02 | Each image thumbnail (file up to 15 MB) is served in under 150 ms on a warm local server | REQ-NFR-01 | Performance | P2 | UI | |

### FILE — File Validation and Storage (REQ-NFR-03, REQ-NFR-04, REQ-NFR-05)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-FILE-01 | File exactly 15,728,640 bytes (15 × 1,048,576) accepted in both UI and API | REQ-NFR-03 | Boundary | P1 | UI+API | |
| S-FILE-02 | File 15,728,641 bytes rejected in UI [TO CONFIRM: error message — Q-05] | REQ-NFR-03 | Boundary | P1 | UI | |
| S-FILE-03 | File over max size rejected by API with 413 | REQ-NFR-03 | Negative | P1 | API | |
| S-FILE-04 | Empty (0-byte) file rejected in UI [TO CONFIRM: error message — Q-05] | REQ-NFR-03 | Negative | P1 | UI | |
| S-FILE-05 | Empty (0-byte) file rejected by API with 422 | REQ-NFR-03 | Negative | P1 | API | |
| S-FILE-06 | Each accepted format (.png, .jpg, .jpeg, .webp, .pdf) passes in UI and API | REQ-NFR-04 | Data-driven | P1 | UI+API | |
| S-FILE-07 | Unsupported format (e.g., .gif) rejected in UI [TO CONFIRM: error message — Q-05] | REQ-NFR-04 | Negative | P1 | UI | |
| S-FILE-08 | Unsupported format rejected by API with 415 | REQ-NFR-04 | Negative | P1 | API | |
| S-FILE-09 | Uppercase extension (e.g., .PNG) accepted in UI and API | REQ-NFR-04 | Boundary | P1 | UI+API | |
| S-FILE-10 | Stored filename follows {uuid4}_{original_name} pattern | REQ-NFR-05 | Happy path | P1 | API | |
| S-FILE-11 | Path separator in original filename is stripped before storage | REQ-NFR-05 | Security | P1 | API | |
| S-FILE-12 | ".." sequences in original filename are stripped before storage | REQ-NFR-05 | Security | P1 | API | |
| S-FILE-13 | Unicode / non-ASCII characters in original filename are preserved | REQ-NFR-05 | Boundary | P1 | API | |
| S-FILE-14 | Filename truncated so the full stored path fits in 500 characters | REQ-NFR-05 | Boundary | P1 | API | |

### DATA — Data Model Rules (REQ-DATA-01 through REQ-DATA-07)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-DATA-01 | POST /api/categories with empty name returns 422 | REQ-DATA-01 | Negative | P2 | API | |
| S-DATA-02 | Category name is trimmed — a name with leading/trailing spaces is treated as its trimmed form | REQ-DATA-01 | Boundary | P2 | API | |
| S-DATA-03 | Category name exactly 100 characters accepted (201) | REQ-DATA-01 | Boundary | P2 | API | |
| S-DATA-04 | Category name 101 characters rejected with 422 | REQ-DATA-01 | Boundary | P2 | API | |
| S-DATA-05 | Duplicate category name (case-insensitive) rejected with 409 | REQ-DATA-01 | Negative | P2 | API | |
| S-DATA-06 | POST /api/categories with an icon value outside the fixed list rejected | REQ-DATA-02 | Negative | P2 | API | |
| S-DATA-07 | POST /api/categories with a color value outside the fixed list rejected | REQ-DATA-02 | Negative | P2 | API | |
| S-DATA-08 | POST /api/categories with empty dynamic_fields rejected | REQ-DATA-02 | Negative | P2 | API | |
| S-DATA-09 | POST /api/items with missing title returns 422 | REQ-DATA-03 | Negative | P1 | API | |
| S-DATA-10 | POST /api/items with empty string title returns 422 | REQ-DATA-03 | Negative | P1 | API | |
| S-DATA-11 | POST /api/items with title exactly 255 chars returns 201 | REQ-DATA-03 | Boundary | P1 | API | |
| S-DATA-12 | POST /api/items with title 256 chars returns 422 | REQ-DATA-03 | Boundary | P1 | API | |
| S-DATA-13 | POST /api/items with unknown category_id returns 404 | REQ-DATA-04 | Negative | P1 | API | |
| S-DATA-14 | created_at is set on item creation and is not changed by a subsequent edit | REQ-DATA-05 | Happy path | P3 | API | |
| S-DATA-15 | updated_at is set on creation and refreshed on every successful edit | REQ-DATA-05 | Happy path | P3 | API | |
| S-DATA-16 | POST /api/items without custom_data field: item created with custom_data = {} | REQ-DATA-06 | Boundary | P3 | API | |
| S-DATA-17 | Item with a file: file_path under /uploads and correct MIME type stored in DB record | REQ-DATA-07 | Happy path | P2 | API | |
| S-DATA-18 | Text-only item (no file): file_path and MIME type are empty in DB record | REQ-DATA-07 | Happy path | P2 | API | |
| S-DATA-19 | After removing the file via edit: file_path and MIME type are empty in updated record | REQ-DATA-07 | Happy path | P2 | API | |

### ARCH — Architecture Constraints (REQ-ARCH-01, REQ-ARCH-02)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-ARCH-01 | App loads and all features work fully with the network disconnected (no external requests) | REQ-ARCH-01 | Happy path | P2 | UI | |
| S-ARCH-02 | File attached to an item is accessible at its /uploads/{filename} URL from the detail view | REQ-ARCH-02 | Happy path | P2 | UI | |
| S-ARCH-03 | GET /uploads (directory root) returns 404 — no directory listing | REQ-ARCH-02 | Security | P2 | API | |
| S-ARCH-04 | Request to a path outside /uploads (e.g., /uploads/../secrets) returns 404 | REQ-ARCH-02 | Security | P2 | API | |

### UI — Responsive Layout (REQ-UI-01)

| ID | Description | Requirement(s) | Type | Priority | Level | Review |
|---|---|---|---|---|---|---|
| S-UI-01 | At 1280 px desktop: no horizontal page scroll; "Add item", search and category tabs all reachable | REQ-UI-01 | Happy path | P3 | UI | |
| S-UI-02 | At 768 px tablet: no horizontal page scroll; all actions reachable | REQ-UI-01 | Happy path | P3 | UI | |
| S-UI-03 | At 375 px mobile: no horizontal page scroll; all actions reachable | REQ-UI-01 | Happy path | P3 | UI | |

---

## Scenario summary

| Area | Scenarios | P1 | P2 | P3 |
|---|---|---|---|---|
| SEED | 9 | 9 | — | — |
| ADDITEM | 13 | 12 | 1 | — |
| DASH | 7 | 7 | — | — |
| SEARCH | 10 | 10 | — | — |
| NEWCAT | 11 | — | 11 | — |
| ALERT | 8 | — | 8 | — |
| DETAIL | 9 | — | 9 | — |
| EDIT | 11 | — | — | 11 |
| DELETE | 7 | — | — | 7 |
| API | 22 | 13 | 3 | 6 (S-API-17..22) |
| PERF | 2 | — | 2 | — |
| FILE | 14 | 14 | — | — |
| DATA | 19 | 5 | 11 | 3 (S-DATA-14..16) |
| ARCH | 4 | — | 4 | — |
| UI | 3 | — | — | 3 |
| **Total** | **149** | **70** | **49** | **30** |

---

## Remaining open items

The following UI text and behaviors are still unknown — no screen context captured them. Test cases that depend on them must mark expected results `[TO CONFIRM]`.

| # | What is unknown | Requirement(s) | Clarification |
|---|---|---|---|
| OI-01 | UI error message when file is too large (> 15 MB) | REQ-NFR-03, FR-02a | Q-05 |
| OI-02 | UI error message when file is empty (0 bytes) | REQ-NFR-03 | Q-05 |
| OI-03 | UI error message when file format is unsupported | REQ-NFR-04, FR-02a | Q-05 |
| OI-04 | ~~UI validation message when a Date field contains a past date~~ Resolved by Q-20: no exact text asserted; the field is flagged invalid | FR-02c | Q-02, Q-20 |
| OI-05 | Exact badge text for upcoming expiration: "Expires in N days", "Expires in 1 day", "Expires today" | FR-06 | Q-02 |
| OI-06 | ~~Empty-state text when keyword search returns no results~~ Resolved by Q-23: the result is empty, no message text required | FR-04b | Q-09, Q-23 |
| OI-07 | Delete confirmation dialog text | FR-08b | Q-12 |
| OI-08 | Error message shown when a file cannot be deleted | FR-08b, REQ-API-05 | Q-12 |
| OI-09 | HTTP status code returned by DELETE /api/items/{id} when the file cannot be deleted | REQ-API-05 | Q-12 |
| OI-10 | UI validation messages for category name (empty, duplicate, too long) | FR-05, REQ-DATA-01 | Q-07 |
| OI-11 | UI validation message when a category's title field is empty on edit/add | FR-08a, REQ-DATA-03 | — |
| OI-12 | ~~Icon and color assigned to each seeded category~~ Resolved by Q-13: gift/emerald, receipt/amber, chef-hat/rose, key-round/sky (S-SEED-09) | FR-01 | Q-13 |

---

## Traceability — Requirement → Scenario(s)

| Requirement | Priority | Scenario(s) |
|---|---|---|
| FR-01 | P1 | S-SEED-01, S-SEED-02, S-SEED-03, S-SEED-04, S-SEED-05, S-SEED-06, S-SEED-07, S-SEED-08, S-SEED-09 |
| FR-02a | P1 | S-ADDITEM-01, S-ADDITEM-02, S-ADDITEM-03, S-ADDITEM-12 |
| FR-02b | P1 | S-ADDITEM-04, S-ADDITEM-05, S-ADDITEM-12 |
| FR-02c | P1 | S-ADDITEM-06, S-ADDITEM-07, S-ADDITEM-08, S-ADDITEM-09, S-ADDITEM-10, S-ADDITEM-11 |
| REQ-ITEM-01 | P2 | S-ADDITEM-13 |
| FR-03 | P1 | S-DASH-01, S-DASH-02, S-DASH-03, S-DASH-04, S-DASH-05, S-DASH-06, S-DASH-07 |
| FR-04a | P1 | S-SEARCH-01, S-SEARCH-02, S-SEARCH-03 |
| FR-04b | P1 | S-SEARCH-04, S-SEARCH-05, S-SEARCH-06, S-SEARCH-07, S-SEARCH-08, S-SEARCH-09, S-SEARCH-10 |
| FR-05 | P2 | S-NEWCAT-01, S-NEWCAT-02, S-NEWCAT-03, S-NEWCAT-04, S-NEWCAT-05, S-NEWCAT-06, S-NEWCAT-07, S-NEWCAT-08, S-NEWCAT-09, S-NEWCAT-10, S-NEWCAT-11 |
| REQ-CAT-01 | P2 | S-NEWCAT-01, S-NEWCAT-02 |
| FR-06 | P2 | S-ALERT-01, S-ALERT-02, S-ALERT-03, S-ALERT-04, S-ALERT-05, S-ALERT-06, S-ALERT-07, S-ALERT-08 |
| FR-07 | P2 | S-DETAIL-01, S-DETAIL-02, S-DETAIL-03, S-DETAIL-04, S-DETAIL-05, S-DETAIL-06, S-DETAIL-07, S-DETAIL-08, S-DETAIL-09 |
| FR-08a | P3 | S-EDIT-01, S-EDIT-02, S-EDIT-03, S-EDIT-04, S-EDIT-05, S-EDIT-06, S-EDIT-07, S-EDIT-08, S-EDIT-09, S-EDIT-10, S-EDIT-11 |
| FR-08b / REQ-NFR-02 | P3 | S-DELETE-01, S-DELETE-02, S-DELETE-03, S-DELETE-04, S-DELETE-05, S-DELETE-06, S-DELETE-07 |
| REQ-API-01 | P1 | S-API-01 |
| REQ-API-02 | P2 | S-API-02, S-API-03, S-API-04 |
| REQ-API-03 | P1 | S-API-05, S-API-06, S-API-07, S-API-08 |
| REQ-API-04 | P1 | S-API-09, S-API-10, S-API-11, S-API-12, S-API-13, S-API-14, S-API-15, S-API-16, S-API-17 |
| REQ-API-05 | P3 | S-API-18, S-API-19, S-API-20, S-API-21, S-API-22 |
| REQ-NFR-01 | P2 | S-PERF-01, S-PERF-02 |
| REQ-NFR-02 | P3 | S-DELETE-04 (merged into FR-08b) |
| REQ-NFR-03 | P1 | S-FILE-01, S-FILE-02, S-FILE-03, S-FILE-04, S-FILE-05 |
| REQ-NFR-04 | P1 | S-FILE-06, S-FILE-07, S-FILE-08, S-FILE-09 |
| REQ-NFR-05 | P1 | S-FILE-10, S-FILE-11, S-FILE-12, S-FILE-13, S-FILE-14 |
| REQ-DATA-01 | P2 | S-NEWCAT-04, S-NEWCAT-05, S-NEWCAT-06, S-NEWCAT-07, S-DATA-01, S-DATA-02, S-DATA-03, S-DATA-04, S-DATA-05 |
| REQ-DATA-02 | P2 | S-NEWCAT-03, S-DATA-06, S-DATA-07, S-DATA-08 |
| REQ-DATA-03 | P1 | S-EDIT-07, S-API-10, S-API-11, S-DATA-09, S-DATA-10, S-DATA-11, S-DATA-12 |
| REQ-DATA-04 | P1 | S-API-15, S-DATA-13 |
| REQ-DATA-05 | P3 | S-EDIT-10, S-EDIT-11, S-DATA-14, S-DATA-15 |
| REQ-DATA-06 | P3 | S-API-17, S-DATA-16 |
| REQ-DATA-07 | P2 | S-DATA-17, S-DATA-18, S-DATA-19 |
| REQ-ARCH-01 | P2 | S-ARCH-01 |
| REQ-ARCH-02 | P2 | S-ARCH-02, S-ARCH-03, S-ARCH-04 |
| REQ-UI-01 | P3 | S-UI-01, S-UI-02, S-UI-03 |
