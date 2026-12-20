# Smart Pocket - Testable Requirements

Source: `context/PRDSmartPocket.md` (never edited). Screen context files: none in `context/` yet.

**Priority mapping:** the PRD uses P0-P2. Mapped as P0 -> P1, P1 -> P2, P2 -> P3. Rows without a PRD priority (API, NFR, data model, goals) take the priority of the feature they serve, or are judged by the impact of a failure.

**ID mapping:** the PRD gives IDs only to the user stories (FR-01 ... FR-08). Other testable statements got `REQ-<AREA>-<NN>` IDs:
- `REQ-API-nn` - Section 6, REST API Specifications
- `REQ-NFR-nn` - Section 7, Non-Functional Requirements (in PRD order: Performance = 01, Data Integrity = 02, File Size = 03, Supported formats = 04, Local Storage Safety = 05)
- `REQ-DATA-nn` - Section 4, Data Models & Database Schema
- `REQ-ARCH-nn`, `REQ-UI-nn`, `REQ-ITEM-nn`, `REQ-CAT-nn` - Sections 2 (Goals / Non-Goals) and 3 (Architecture)

**Status legend:**
- `Draft` - clear enough to plan tests
- `[TO CONFIRM] Q-nn` - the question is resolved, but an exact UI text or list (message, label, icon/color list, seeded schema) is still unknown; it comes from the screen context files
- `Not testable` - no observable result can be defined (a question is raised)

## Requirements

| ID | Area | Requirement | Type | Priority | Risk | SRS section | Status | Notes |
|---|---|---|---|---|---|---|---|---|
| FR-01 | Categories | The system initializes with four pre-seeded default categories, with these fields in this order: Gift Cards - Store Name (text), Voucher Code (text), Amount (ILS) (number), Expiration Date (date); Invoices & Warranties - Store Name (text), Purchase Date (date), Price (ILS) (number), Warranty Expiration (date); Recipes - Cuisine (text), Prep Time (min) (number), Servings (number); Credentials & Notes - Website / Service (text), Username (text), Code / PIN (text). "Attachments" is not a seeded category. Icons and colors: Gift Cards gift / emerald, Invoices & Warranties receipt / amber, Recipes chef-hat / rose, Credentials & Notes key-round / sky. Seeding only creates categories that do not exist, so a restart creates no duplicates. | Functional | P1 | | 5 (FR-01), 4.1 | Draft | Decided in Q-13, Q-21, Q-22 (the original PRD list of four categories). Icons and colors decided 2026-12-20 (Q-13 follow-up) |
| FR-02a | Items | The user can add an item with one file (PNG, JPG/JPEG, WEBP or PDF) through the file picker; notes can be added to the same item. | Functional | P1 | | 5 (FR-02) | [TO CONFIRM] Q-05 | Decided in Q-04, Q-05. UI error message texts for rejected files come from screen context |
| FR-02b | Items | The user can add an item with notes text and no file. An item with only a title (no file, no notes) is also valid. | Functional | P1 | | 5 (FR-02) | Draft | Decided in Q-04 |
| FR-02c | Items | The add-item form shows one input per field of the selected category's `dynamic_fields` (Text, Number or Date). All dynamic fields are optional; Number accepts decimals and negatives; Date values are stored as `YYYY-MM-DD` and past dates are rejected. | Functional | P1 | | 5 (FR-02), 2, 4.1 | Draft | Decided in Q-02, Q-08, Q-20 (a rejected past date flags the field invalid; no exact message text is required) |
| REQ-ITEM-01 | Items | A file can be added by drag-and-drop as well as through the file picker. | Functional | P2 | | 2 (Goals - Fast Ingestion) | Draft | Decided in Q-04 |
| FR-03 | Dashboard | Items are shown in a card grid, newest first (`created_at` descending). Each card shows a thumbnail (the image itself for images, a PDF icon for PDFs, the category icon for text-only items), the title, a category badge, and the first 2 dynamic fields that have values, in schema order. Values, including credentials, are shown in clear. An empty-state message is shown when there are no items. | Functional | P1 | | 5 (FR-03) | [TO CONFIRM] Q-10 | Decided in Q-10, Q-15 (plain-text credentials are an accepted risk). Empty-state text comes from screen context |
| FR-04a | Search | The user can filter items by category tab; an "All" tab is selected by default. | Functional | P1 | | 5 (FR-04) | Draft | Decided in Q-09 |
| FR-04b | Search | Keyword search is a case-insensitive substring match on title, notes and `custom_data` values (not keys). Results update while typing and combine with the selected category tab (AND). When nothing matches, the result is empty: no item cards are shown (no specific message text is required). | Functional | P1 | | 5 (FR-04) | Draft | Decided in Q-09, Q-23 |
| FR-05 | Categories | A modal allows creating a custom category: a name (required, trimmed, unique case-insensitively, max 100 chars), an icon and a color picked from fixed lists, and at least one custom field (no maximum) of type Text, Number or Date. Each field key is generated from its label (snake_case); duplicate keys are rejected. | Functional | P2 | | 5 (FR-05), 2 | [TO CONFIRM] Q-07 | Decided in Q-07. Validation messages and the icon/color lists come from screen context. Category edit/delete out of scope (Q-17) |
| REQ-CAT-01 | Categories | A newly created category and its custom fields can be used for new items immediately, without a database migration or restart. | Constraint | P2 | | 2 (Goals - Dynamic Custom Schemas) | Draft | |
| FR-06 | Alerts | Only fields with `type: "date"` count. The nearest upcoming date drives the badge, counted in days on the user's local date. The badge shows for 0-30 days inclusive with the text "Expires in N days", "Expires in 1 day" or "Expires today"; no badge at 31 days or more. A date that has passed since it was saved shows "Expired". | Functional | P2 | | 5 (FR-06), 2 | Draft | Decided in Q-02 |
| FR-07 | Item detail | The detail view (opened by clicking a card, as a modal) shows a "Copy" button for every dynamic field that has a value. Clicking it copies the exact value to the clipboard, and the button text changes to "Copied" for about 1 second, then back to "Copy". | Functional | P2 | | 5 (FR-07), 2 | Draft | Decided in Q-03, Q-11, Q-15 |
| FR-08a | Items | The user can edit every item field: title, notes, custom data, category and file (replace or remove). A replaced or removed file is deleted from disk. The card and detail view show the new values without a page reload. API: `PUT /api/items/{id}` (multipart, same fields as POST) returns 200 with the updated item. | Functional | P3 | | 5 (FR-08) | Draft | Decided in Q-01 |
| FR-08b / REQ-NFR-02 | Items | Deleting an item asks for confirmation; Cancel keeps the item. On confirm, the item and its stored file are deleted from disk. A file already missing from disk does not block the deletion; if the file cannot be deleted, the item is kept and an error is shown. | Functional | P3 | Risk | 5 (FR-08), 7 (Data Integrity) | [TO CONFIRM] Q-12 | Decided in Q-12, Q-17 (cascade = item -> file only). Dialog and error texts come from screen context |
| REQ-API-01 | API | `GET /api/categories` returns 200 OK with an array of Category objects including their field definitions. | Functional | P1 | | 6 | Draft | |
| REQ-API-02 | API | `POST /api/categories` with body `{ "name", "icon", "color", "dynamic_fields" }` creates the category and returns 201 Created; a duplicate name returns 409; an invalid body returns 422 with the standard `detail` body. | Functional | P2 | | 6 | Draft | Decided in Q-06, Q-07 |
| REQ-API-03 | API | `GET /api/items` returns 200 OK with an array of Item objects; optional `category_id` and `search` filter the result and combine with AND; `search` is a case-insensitive substring match on title, notes and `custom_data` values. | Functional | P1 | | 6 | Draft | Decided in Q-09 |
| REQ-API-04 | API | `POST /api/items` accepts multipart/form-data (`category_id` int, `title` str, `notes` str optional, `custom_data` JSON string optional, `file` binary optional) and returns 201 Created. Invalid JSON, wrong value types or past dates in `custom_data` return 422; unknown keys are ignored; an unknown `category_id` returns 404. | Functional | P1 | | 6 | Draft | Decided in Q-02, Q-04, Q-06, Q-08 |
| REQ-API-05 | API | `DELETE /api/items/{id}` returns 204 No Content and removes the DB record and the file from `/uploads`; also 204 when the item has no file or its file is already missing; an unknown id returns 404; if the file cannot be deleted, the record is kept and an error is returned. | Functional | P3 | Risk | 6 | [TO CONFIRM] Q-12 | Decided in Q-06, Q-12. Status code for an undeletable file not specified |
| REQ-NFR-01 | Performance | `GET /api/items` responds in under 150 ms at the 95th percentile with 500 items, and each thumbnail (image up to 15 MB) is served in under 150 ms, measured locally on a warm server. | Non-functional | P2 | | 7 (Performance) | Draft | Decided in Q-16 |
| REQ-NFR-03 | Files | The maximum file size per upload is 15 × 1,048,576 bytes, inclusive, enforced in the UI and the API. A larger file is rejected (API 413); an empty (0-byte) file is rejected (API 422). | Constraint | P1 | Risk | 7 (File Size Constraints) | [TO CONFIRM] Q-05 | Decided in Q-05. UI message text comes from screen context |
| REQ-NFR-04 | Files | Accepted upload extensions are `.png`, `.jpg`, `.jpeg`, `.webp`, `.pdf` in any letter case, checked by extension and MIME type, in the UI and the API; any other format is rejected (API 415). | Constraint | P1 | Risk | 7 (File Size Constraints) | [TO CONFIRM] Q-05 | Decided in Q-05. UI message text comes from screen context |
| REQ-NFR-05 | Files | Stored files are renamed `{uuid4}_{original_filename}`; only the base name is kept, path separators and `..` are removed, the name is truncated so the full path fits in 500 chars, and Unicode characters are kept. | Non-functional | P1 | Risk | 7 (Local Storage Safety) | Draft | Decided in Q-14 |
| REQ-DATA-01 | Categories | A category name is required, trimmed, unique (case-insensitive) and at most 100 characters; the API returns 409 for a duplicate and 422 for an empty or too long name. | Business rule | P2 | | 4.1 | [TO CONFIRM] Q-07 | Decided in Q-06, Q-07. UI messages come from screen context |
| REQ-DATA-02 | Categories | A category requires an icon and a color chosen from fixed lists, and `dynamic_fields` with at least one field. | Business rule | P2 | | 4.1 | [TO CONFIRM] Q-07 | Decided in Q-07. The icon and color lists come from screen context |
| REQ-DATA-03 | Items | An item title is required and at most 255 characters; notes are optional. A missing, empty or too long title returns 422. | Business rule | P1 | | 4.2 | Draft | Decided in Q-06 |
| REQ-DATA-04 | Items | An item must reference an existing category; an unknown `category_id` returns 404. | Business rule | P1 | | 4.2 | Draft | Decided in Q-06 |
| REQ-DATA-05 | Items | `created_at` is set when a category or item is created; an item's `updated_at` is set on create and refreshed on every edit. | Business rule | P3 | | 4.1, 4.2 | Draft | Decided in Q-01 |
| REQ-DATA-06 | Items | `custom_data` is optional and defaults to `{}` when not provided. | Business rule | P3 | | 4.2 | Draft | Decided in Q-06 |
| REQ-DATA-07 | Items | For an item with a file, the stored record holds the file path in `/uploads` and the MIME type (e.g., image/png, application/pdf); for an item without a file, or after its file is removed by an edit, both are empty. | Business rule | P2 | | 4.2 | Draft | Decided in Q-01 |
| REQ-ARCH-01 | Architecture | The app runs entirely on localhost with no account or sign-in, storing data in local SQLite and files in `./backend/uploads/`. It loads and works fully with the network disconnected, making no requests outside localhost. | Constraint | P2 | | 2, 3 | Draft | Decided in Q-19 |
| REQ-ARCH-02 | Architecture | The uploads directory is mounted as static files: a stored file opens by its `/uploads` URL (from the detail view). There is no directory listing, and requests outside `/uploads` return 404. | Functional | P2 | Risk | 3 | Draft | Decided in Q-11, Q-14 |
| REQ-UI-01 | UI | The UI works at 1280 px (desktop), 768 px (tablet) and 375 px (mobile) widths with no horizontal page scroll and all actions reachable. | Non-functional | P3 | | 2 (Non-Goals) | Draft | Decided in Q-18 |

## Merged requirements

- **FR-08b / REQ-NFR-02** - FR-08 ("deleting an item purges the file from local disk") and the Data Integrity NFR ("deleting an item deletes its stored binary file from disk") require the same behavior with the same result; one UI delete test verifies both. REQ-API-05 is kept separate because it is the API contract (204 status code) and a different area.

## Not extracted

| Statement | Section | Reason |
|---|---|---|
| Section 1 - Executive Summary & Problem Statement | 1 | Background, no testable behavior. |
| Goals - "Actionable Metadata: Visual expiration alerts ... and quick-copy action buttons" | 2 | Covered by FR-06 and FR-07. Its badge text example ("Gift card expiring in 7 days") differs from FR-06; raised in Q-02. Location of copy buttons raised in Q-03. |
| Non-Goals - Multi-user authentication, roles, cloud sync | 2 | Out of scope for v1.0. The absence of sign-in is covered by REQ-ARCH-01. |
| Non-Goals - End-to-end banking-grade cryptographic hashing | 2 | Out of scope for v1.0. Its impact on stored credentials is raised in Q-15. |
| Non-Goals - Native mobile apps | 2 | Out of scope; responsive web is REQ-UI-01. |
| Section 3 - "hubDiagram" | 3 | Diagram is missing from the file (placeholder only); raised in Q-19. |
| Component details - React (Vite), Tailwind CSS, Lucide Icons, FastAPI, Python 3.10+, Uvicorn, Pydantic, SQLAlchemy | 3 | Implementation choices, not black-box testable behavior. |
| Column types and `id` PK auto-increment of `categories` / `items` | 4.1, 4.2 | Storage implementation detail; observable limits are extracted as REQ-DATA rows. |
| Section 8 - Development Implementation Roadmap (Phases 1-4) | 8 | Roadmap / planning items, not requirements. |
