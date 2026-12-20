# Smart Pocket - Clarification Questions

Source: `context/PRDSmartPocket.md`

## Summary
- **Requirements extracted:** 33 rows (35 SRS / assigned IDs; 1 merged row) - 24 `Draft`, 9 `[TO CONFIRM]` (only UI texts / lists still unknown), 0 `Not testable`
- **Questions:** 24 - open: 1 (Q-24), resolved: 23 (Q-01, Q-02, Q-03, Q-21, Q-22, Q-23 answered by the user; Q-04 to Q-19 resolved by accepting the suggested defaults; Q-20 and the Q-13 icon/color follow-up decided by Claude on the user's behalf)
  - By type: Gap 13, Ambiguity 8, Risk 2, Contradiction 1 (Q-21; earlier contradictions are folded into Q-02, Q-03 and Q-06), Untestable 0
  - By importance: Blocking 8, Important 12, Minor 4
- **Screen context files:** 25 files in `context/web/` (extracted 2026-12-03). UI labels and messages they do not show stay `[TO CONFIRM]` in test cases.

Q-01 to Q-23 are resolved and applied in `requirements.md` (`Decided in Q-nn` in the Notes column). Q-20 (add-item) and Q-23 (search) were raised while writing test cases; Q-24 (add-item) was raised by the DeepEval evaluation of 2026-12-20 (`docs/eval/test-cases-report.md`).

---

## Q-01 - Editing an item is not specified
- **Requirements:** FR-08a, REQ-DATA-05
- **Type:** Gap
- **Importance:** Blocking
- **Question:** FR-08 requires editing an item, but section 6 has no edit endpoint (no `PUT`/`PATCH /api/items/{id}`) and no edit screen is described. Which fields can be edited (title, notes, custom_data, file replacement/removal, category), through which endpoint, and what does "reflects instantly" mean (card updates without page reload)? Is `updated_at` refreshed on edit?
- **Why it matters for testing:** No test case for FR-08a can be written without the editable fields, the endpoint and the expected refresh behavior.
- **Suggested default:** `PUT /api/items/{id}` (multipart, same fields as POST) returning 200 with the updated item; title, notes and custom_data are editable, the file can be replaced (old file deleted from disk), category cannot change; the card and detail view show the new values without a page reload; `updated_at` is refreshed.
- **Answer:** All item fields can be edited: title, notes, custom_data, category and file (replace or remove; a replaced or removed file is deleted from disk). (User answer.) The parts not answered take the suggested default: `PUT /api/items/{id}` (multipart, same fields as POST) returns 200 with the updated item; the card and detail view show the new values without a page reload; `updated_at` is refreshed.
- **Status:** resolved

## Q-02 - Expiration alert rules and badge text
- **Requirements:** FR-06
- **Type:** Ambiguity
- **Importance:** Blocking
- **Question:** (a) Which date fields trigger the alert: any field of type `date`, or only a field like `expiration_date`? (b) Is the range inclusive: 0 days (today) and exactly 30 days show the badge, 31 does not? (c) What is shown for dates already in the past (an "Expired" badge, or nothing)? (d) If an item has several date fields, which one drives the badge? (e) Is the day count based on local date or UTC (records use `utcnow`)? (f) What is the exact badge text, including singular and today ("Expires in 1 day", "Expires today")? The Goals example "Gift card expiring in 7 days" differs from the FR-06 example "Expires in 5 days".
- **Why it matters for testing:** Boundary tests (0, 1, 30, 31 days, past date) and every expected badge text depend on these answers.
- **Suggested default:** Only fields with `type: "date"` count; the nearest upcoming date drives the badge; shown for 0-30 days inclusive based on the local date; text "Expires in N days", "Expires in 1 day", "Expires today"; past dates show "Expired".
- **Answer:** The day count uses the user's local date (the time zone of the user's machine). Past dates cannot be entered in date fields (the form and the API reject them). (User answer.) The parts not answered take the suggested default: only fields with `type: "date"` count; the nearest upcoming date drives the badge; the badge shows for 0-30 days inclusive; text "Expires in N days", "Expires in 1 day", "Expires today"; a date that has passed since it was saved shows "Expired".
- **Status:** resolved

## Q-03 - Which fields get a "Copy" button, and where
- **Requirements:** FR-07
- **Type:** Ambiguity
- **Importance:** Blocking
- **Question:** How does the app decide that a field is a "code/voucher field" - by key (`code`), by label, by type `text`, or by a flag in the field definition (there is no such flag in the schema)? Is the button only in the detail view (FR-07) or also on the cards (Goals: "quick-copy action buttons")? What feedback confirms the copy (e.g., a "Copied" toast)?
- **Why it matters for testing:** Positive and negative cases (fields that must / must not have the button) and the expected feedback cannot be defined.
- **Suggested default:** Every `text`-type dynamic field with a non-empty value has a "Copy" button in the detail view only; clicking it copies the exact value and shows a short "Copied" confirmation.
- **Answer:** Every dynamic field with a value has its own "Copy" button in the detail view. Clicking it copies the exact value, and the button text changes to "Copied" for about 1 second, then back to "Copy". (User answer; the location, detail view only, takes the suggested default.)
- **Status:** resolved

## Q-04 - Item content rules: file, text, both or neither
- **Requirements:** FR-02a, FR-02b, REQ-ITEM-01, REQ-API-04
- **Type:** Gap
- **Importance:** Blocking
- **Question:** Must an item have a file or text? Can it have both a file and notes? Can it have neither (title and metadata only)? Is the "text" in FR-02 the `notes` field? Is drag-and-drop required in addition to the file picker (Goals say "Drag-and-drop or file upload")? Can an item have more than one file?
- **Why it matters for testing:** Defines the valid and invalid combinations for add-item tests and whether drag-and-drop needs its own cases.
- **Suggested default:** Title is required; file and notes are each optional and may be combined; an item with neither is allowed; "text" means `notes`; one file per item; both drag-and-drop and the file picker must work.
- **Answer:** Accepted the suggested default: Title is required; file and notes are each optional and may be combined; an item with neither is allowed; "text" means `notes`; one file per item; both drag-and-drop and the file picker must work.
- **Status:** resolved

## Q-05 - File size and format validation
- **Requirements:** FR-02a, REQ-NFR-03, REQ-NFR-04, REQ-API-04
- **Type:** Ambiguity
- **Importance:** Blocking
- **Question:** (a) Is 15 MB inclusive (exactly 15 MB accepted)? Is 1 MB = 1,000,000 or 1,048,576 bytes? (b) Is the format checked by file extension, by declared MIME type, or by file content? Are `.jpeg` and upper-case extensions (`.PNG`) accepted? (c) Where is it enforced - in the UI, in the API, or both? (d) What error message does the UI show, and what status code does the API return (e.g., 413 / 415 / 422)? (e) Is an empty (0-byte) file accepted?
- **Why it matters for testing:** All boundary and negative upload tests (14.99 / 15 / 15.01 MB, GIF, renamed .exe, empty file) need these values.
- **Suggested default:** Limit is 15 × 1,048,576 bytes inclusive; accepted: `.png`, `.jpg`, `.jpeg`, `.webp`, `.pdf` in any case, checked by extension and MIME type; enforced in both UI and API; API returns 413 for size and 415 for format; empty files rejected with 422.
- **Answer:** Accepted the suggested default: Limit is 15 × 1,048,576 bytes inclusive; accepted: `.png`, `.jpg`, `.jpeg`, `.webp`, `.pdf` in any case, checked by extension and MIME type; enforced in both UI and API; API returns 413 for size and 415 for format; empty files rejected with 422.
- **Status:** resolved

## Q-06 - API error handling and status codes
- **Requirements:** REQ-API-02, REQ-API-04, REQ-API-05, REQ-DATA-03, REQ-DATA-04, REQ-DATA-06
- **Type:** Gap
- **Importance:** Blocking
- **Question:** Section 6 gives only success responses. What should the API return for: missing or empty `title`; title over 255 chars; non-existent `category_id`; `custom_data` that is not valid JSON; missing `custom_data` (section 6 lists it without "optional", but the data model defaults it to `{}`); duplicate category name; `DELETE` of a non-existent id? What is the error body format?
- **Why it matters for testing:** Every negative API test needs an expected status code and body.
- **Suggested default:** FastAPI defaults: 422 with the standard `detail` body for validation errors (missing/empty/too long fields, invalid JSON); 404 for unknown `category_id` and unknown item id; 409 for a duplicate category name; `custom_data` is optional and defaults to `{}`.
- **Answer:** Accepted the suggested default: FastAPI defaults: 422 with the standard `detail` body for validation errors (missing/empty/too long fields, invalid JSON); 404 for unknown `category_id` and unknown item id; 409 for a duplicate category name; `custom_data` is optional and defaults to `{}`.
- **Status:** resolved

## Q-07 - Custom category builder validation and allowed icons/colors
- **Requirements:** FR-05, REQ-API-02, REQ-DATA-01, REQ-DATA-02
- **Type:** Gap
- **Importance:** Blocking
- **Question:** (a) What happens in the modal when the name is empty, duplicates an existing name (case-sensitive?), or exceeds 100 chars - and what message is shown? (b) Must a category have at least one field? Is there a maximum number of fields? (c) How is a field `key` produced - typed by the user or generated from the label? What if two fields have the same key or label? (d) Which icons and colors can be picked - a fixed list (the data model shows "emerald, amber, sky", the API example uses "blue") or any string? (e) Are the field types limited to Text, Number, Date?
- **Why it matters for testing:** Negative and boundary cases of FR-05 and the API cannot be written without these rules.
- **Suggested default:** Name required, trimmed, unique case-insensitively, max 100 chars; at least one field, no maximum; key generated from the label (snake_case), duplicate keys rejected; icon and color chosen from fixed lists in the modal; only Text, Number, Date types.
- **Answer:** Accepted the suggested default: Name required, trimmed, unique case-insensitively, max 100 chars; at least one field, no maximum; key generated from the label (snake_case), duplicate keys rejected; icon and color chosen from fixed lists in the modal; only Text, Number, Date types.
- **Status:** resolved

## Q-08 - Dynamic field value validation
- **Requirements:** FR-02c, REQ-API-04
- **Type:** Gap
- **Importance:** Blocking
- **Question:** Are dynamic fields required or optional when adding an item? What values are valid for `number` (negative, decimals, empty) and `date` (format sent to the API, e.g., `YYYY-MM-DD`)? Does the API validate `custom_data` against the category schema - reject unknown keys or wrong types (text in a number field) - or store anything?
- **Why it matters for testing:** Defines the negative cases for the add-item form and the API, and whether invalid custom data is a bug.
- **Suggested default:** All dynamic fields optional; numbers accept decimals and negatives; dates stored as `YYYY-MM-DD`; the API rejects wrong types with 422 and ignores unknown keys.
- **Answer:** Accepted the suggested default: all dynamic fields optional; numbers accept decimals and negatives; dates stored as `YYYY-MM-DD`; the API rejects wrong types with 422 and ignores unknown keys. In addition, past dates are rejected (decided in Q-02).
- **Status:** resolved

## Q-09 - Search and filter behavior
- **Requirements:** FR-04a, FR-04b, REQ-API-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** Is keyword search case-insensitive and a partial (substring) match? In `custom_data`, does it match values only or also keys/labels? Is there an "All" tab, and is it the default? Do the category tab and keyword combine with AND? Does search run while typing or on Enter? What is shown when nothing matches?
- **Why it matters for testing:** Expected result sets of search tests and the empty-result case.
- **Suggested default:** Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Answer:** Accepted the suggested default: Case-insensitive substring match on title, notes and custom_data values only; an "All" tab selected by default; tab and keyword combine with AND; search updates while typing; an empty-state message is shown when nothing matches.
- **Status:** resolved

## Q-10 - Card grid content, thumbnails and order
- **Requirements:** FR-03
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** How many "top metadata fields" does a card show, and in which order? What thumbnail does a PDF item and a text-only item show? What is the default sort order of the grid? What is shown when there are no items?
- **Why it matters for testing:** Exact card contents and order are the expected results of every dashboard test.
- **Suggested default:** First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Answer:** Accepted the suggested default: First 2 dynamic fields with values, in schema order; images show the image, PDFs a PDF icon, text items the category icon; newest first (`created_at` descending); an empty-state message when there are no items.
- **Status:** resolved

## Q-11 - Item detail view
- **Requirements:** FR-07, REQ-ARCH-02
- **Type:** Gap
- **Importance:** Important
- **Question:** FR-07 refers to a "detail view", but no requirement describes it. How is it opened (click on a card?), is it a modal or a page, what does it show (all fields, notes, full image / PDF preview, download link), and how is the stored file opened? There is also no `GET /api/items/{id}` endpoint - is one expected?
- **Why it matters for testing:** Every FR-07 test starts from the detail view; file viewing tests need to know how the file is reached.
- **Suggested default:** Clicking a card opens a modal with title, category, all dynamic fields, notes, and the file (image preview or PDF link opened from the static `/uploads` URL); the list endpoint data is enough, no single-item endpoint.
- **Answer:** Accepted the suggested default: Clicking a card opens a modal with title, category, all dynamic fields, notes, and the file (image preview or PDF link opened from the static `/uploads` URL); the list endpoint data is enough, no single-item endpoint.
- **Status:** resolved

## Q-12 - Delete confirmation and failure handling
- **Requirements:** FR-08b / REQ-NFR-02, REQ-API-05
- **Type:** Gap
- **Importance:** Important
- **Question:** Does deleting in the UI ask for confirmation, and can it be cancelled? If the file is already missing from disk, does the delete still succeed? If the file cannot be deleted (locked), is the DB record kept or removed? Deleting an item without a file - same 204?
- **Why it matters for testing:** Data-integrity failure-mode tests and the UI delete flow.
- **Suggested default:** A confirmation dialog with Cancel; a missing file does not block deletion (204); if the file cannot be deleted the DB record is kept and an error is returned; items without a file return 204.
- **Answer:** Accepted the suggested default: A confirmation dialog with Cancel; a missing file does not block deletion (204); if the file cannot be deleted the DB record is kept and an error is returned; items without a file return 204.
- **Status:** resolved

## Q-13 - Seeded default categories: fields, icons, colors, re-seeding
- **Requirements:** FR-01
- **Type:** Gap
- **Importance:** Important
- **Question:** What icon, color and `dynamic_fields` does each of the four default categories have (only one generic example is given)? Is seeding idempotent - no duplicates after a restart, and are default categories recreated if the database already exists?
- **Why it matters for testing:** Add-item, alert and copy tests on default categories need the exact fields; restart tests need the seeding rule.
- **Suggested default:** Gift Cards uses the example schema (Expiration Date, Voucher Code, Amount (ILS)); the other three are defined by the product team; seeding runs only when a category with that name does not exist.
- **Answer:** Accepted the suggested default: Gift Cards uses the example schema (Expiration Date, Voucher Code, Amount (ILS)); the other three are defined by the product team; seeding runs only when a category with that name does not exist.
- **Follow-up answer (icons and colors):** Decided by Claude on the user's behalf, 2026-12-20 (the user asked Claude to decide the open questions): Gift Cards `gift` / `emerald`, Invoices & Warranties `receipt` / `amber`, Recipes `chef-hat` / `rose`, Credentials & Notes `key-round` / `sky`. Basis: the PRD's own examples (icon "gift, receipt", color "emerald, amber, sky"), the first four entries of the icon and color pickers in `new_category.yaml`, in the same order, and what the running app returns. Checked by TC-SEED-09.
- **Status:** resolved

## Q-14 - File name sanitization and static file exposure
- **Requirements:** REQ-NFR-05, REQ-ARCH-02
- **Type:** Risk
- **Importance:** Important
- **Question:** The stored name is `{uuid4}_{original_filename}`. Is the original file name sanitized (path separators, `../`, very long names, non-ASCII / Hebrew names, spaces)? Since `/uploads` is served as static files, should only the stored files be reachable (no directory listing, no access outside the folder)?
- **Why it matters for testing:** Security tests for path traversal and name handling, and the expected stored name of non-ASCII files.
- **Suggested default:** Only the base name is kept, path separators and `..` removed, name truncated so the full path fits in 500 chars, Unicode kept; no directory listing; requests outside `/uploads` return 404.
- **Answer:** Accepted the suggested default: Only the base name is kept, path separators and `..` removed, name truncated so the full path fits in 500 chars, Unicode kept; no directory listing; requests outside `/uploads` return 404.
- **Status:** resolved

## Q-15 - Credentials stored and displayed in plain text
- **Requirements:** FR-01, FR-03, FR-07
- **Type:** Risk
- **Importance:** Important
- **Question:** "Credentials & Notes" is a default category, and encryption is a non-goal. Is plain-text storage accepted for v1.0? Should password-like values be masked on cards and in the detail view (with a reveal toggle), or shown in clear?
- **Why it matters for testing:** Decides whether showing a password on a card is expected behavior or a privacy bug.
- **Suggested default:** Plain-text storage accepted for v1.0; values are shown in clear (no masking); this is recorded as an accepted risk.
- **Answer:** Accepted the suggested default: Plain-text storage accepted for v1.0; values are shown in clear (no masking); this is recorded as an accepted risk.
- **Status:** resolved

## Q-16 - Performance target measurement
- **Requirements:** REQ-NFR-01
- **Type:** Ambiguity
- **Importance:** Important
- **Question:** What exactly must be under 150 ms - the `GET /api/items` response time, the time until thumbnails are displayed, or both? With how many items and which image sizes? Average, 95th percentile, or every request? Cold or warm start?
- **Why it matters for testing:** Without data volume and measurement point, the NFR has no pass/fail criterion.
- **Suggested default:** `GET /api/items` server response under 150 ms at the 95th percentile with 500 items, and each thumbnail (image up to 15 MB) served under 150 ms, measured locally on a warm server.
- **Answer:** Accepted the suggested default: `GET /api/items` server response under 150 ms at the 95th percentile with 500 items, and each thumbnail (image up to 15 MB) served under 150 ms, measured locally on a warm server.
- **Status:** resolved

## Q-17 - Category edit/delete and "cascading operations"
- **Requirements:** FR-08b / REQ-NFR-02, FR-05
- **Type:** Gap
- **Importance:** Minor
- **Question:** The PRD has no edit or delete for categories (custom or default), yet the NFR speaks of "cascading operations". Are category edit/delete out of scope for v1.0?
- **Why it matters for testing:** Decides whether category deletion (and the cascade to items and files) needs test cases.
- **Suggested default:** Category edit and delete are out of scope for v1.0; "cascading" refers only to item -> file deletion.
- **Answer:** Accepted the suggested default: Category edit and delete are out of scope for v1.0; "cascading" refers only to item -> file deletion.
- **Status:** resolved

## Q-18 - Responsive viewport sizes
- **Requirements:** REQ-UI-01
- **Type:** Ambiguity
- **Importance:** Minor
- **Question:** Which viewport widths must the UI support, and what does "responsive" require (e.g., no horizontal scroll, grid column count per width)?
- **Why it matters for testing:** Defines the viewports and pass criteria for layout tests.
- **Suggested default:** Desktop 1280 px, tablet 768 px, mobile 375 px; no horizontal page scroll and all actions reachable at each width.
- **Answer:** Accepted the suggested default: Desktop 1280 px, tablet 768 px, mobile 375 px; no horizontal page scroll and all actions reachable at each width.
- **Status:** resolved

## Q-19 - Local-first verification and missing architecture diagram
- **Requirements:** REQ-ARCH-01
- **Type:** Ambiguity
- **Importance:** Minor
- **Question:** "Runs entirely on localhost": must the app work with no internet connection (no CDN fonts/icons, no external calls)? Section 3 contains only a "hubDiagram" placeholder - can the diagram be provided?
- **Why it matters for testing:** Decides whether an offline test is needed and what it must check.
- **Suggested default:** The app must load and work fully with the network disconnected, making no requests outside localhost; the diagram is informative only.
- **Answer:** Accepted the suggested default: The app must load and work fully with the network disconnected, making no requests outside localhost; the diagram is informative only.
- **Status:** resolved

## Q-20 - Add-item form: validation message for a past date in a date field
- **Requirements:** FR-02c
- **Type:** Gap
- **Importance:** Important
- **Question:** What is the exact text of the validation message shown near a date-type dynamic field (e.g., Expiration Date) in the add-item form when the user enters a past date and clicks "Save item"?
- **Why it matters for testing:** TC-ADDITEM-10's expected result cannot be completed without this text.
- **Suggested default:** None — the message text must come from the product team or a screen capture of the validation state.
- **Answer:** Decided by Claude on the user's behalf, 2026-12-20 (the user asked Claude to decide the open questions): no exact message text is required or asserted. TC-ADDITEM-10 checks that the Expiration Date field is flagged invalid, the dialog stays open and no item is created. The text can't be captured anyway while BUG-ADDITEM-past-date-accepted is open.
- **Status:** resolved

## Q-21 - Seeded categories in the app differ from FR-01
- **Requirements:** FR-01, REQ-DATA-02
- **Type:** Contradiction
- **Importance:** Important
- **Question:** FR-01 lists four seeded categories (Gift Cards, Invoices & Warranties, Recipes, Credentials & Notes) and gives Gift Cards three fields (Expiration Date, Voucher Code, Amount (ILS)). The running app (screen context `all_items.yaml`, `add_item.yaml`, `add_item_2.yaml`) seeds a fifth category, "Attachments", with no dynamic fields, and gives Gift Cards a fourth field, "Store Name", shown first (order: Store Name, Voucher Code, Amount (ILS), Expiration Date). An Attachments category with no fields also conflicts with REQ-DATA-02 ("at least one field"). Are the fifth category, its empty field list and the Gift Cards schema in the app intended?
- **Why it matters for testing:** TC-SEED-01, TC-SEED-02, TC-SEED-06 and TC-SEED-07 assert the seeded set and schemas; they currently follow the app (strategy matrix discrepancy D-01).
- **Suggested default:** The app is correct: FR-01 is updated to five seeded categories with the schemas shown in the app, and REQ-DATA-02's minimum of one field applies only to user-created categories.
- **Answer:** Go by the original requirement (answered by the user, 2026-12-17; this replaces an earlier "yes" given the same day). The seed is the four categories of PRD FR-01: Gift Cards, Invoices & Warranties, Recipes, Credentials & Notes. "Attachments" is not a seeded category, and REQ-DATA-02 (at least one field) is unchanged. The Gift Cards fields stay as the screens show them (Store Name, Voucher Code, Amount (ILS), Expiration Date).
- **Status:** resolved

## Q-22 - Field types of the seeded Recipes category
- **Requirements:** FR-01
- **Type:** Gap
- **Importance:** Important
- **Question:** What are the types of the seeded "Recipes" fields: Cuisine, Prep Time (min) and Servings? The PRD gives a schema only for Gift Cards, and the only recipe in the screen context (`מתכון_לכדורי_שוקולד.yaml`) has all three fields empty, so neither a Copy button nor a formatted value shows the type.
- **Why it matters for testing:** TC-SEED-04 checks the types returned by `GET /api/categories`; number fields also matter for FR-02c and date fields for FR-06.
- **Suggested default:** Cuisine = text, Prep Time (min) = number, Servings = number (as planned in the strategy matrix, S-SEED-04).
- **Answer:** Go by the original plan (answered by the user, 2026-12-17; this replaces an earlier "strings" answer given the same day): Cuisine = text, Prep Time (min) = number, Servings = number, as in strategy-matrix scenario S-SEED-04.
- **Status:** resolved

## Q-23 - Search: empty-state text when no item matches the keyword
- **Requirements:** FR-04b
- **Type:** Gap
- **Importance:** Important
- **Question:** What exact text does the dashboard show when a keyword typed in the "Search items" field matches no item? Is it the category empty state ("Nothing here yet" / "Items you save in this category will show up here."), or a separate no-results message? Q-09 decided that an empty-state message is shown but not its text, and no screen context shows a search with no results.
- **Why it matters for testing:** The expected results of TC-SEARCH-09 and TC-SEARCH-10 cannot be completed without this text.
- **Suggested default:** None. The text must come from the product team or from a screen capture of a search with no results.
- **Answer:** The result is empty (answered by the user, 2026-12-20): no item cards are shown. No specific no-results message text is required, so tests assert the empty grid only. This narrows the "empty-state message" in Q-09.
- **Status:** resolved

## Q-24 - Add-item form: cancelling is not specified
- **Requirements:** FR-02a, FR-02b
- **Type:** Gap
- **Importance:** Minor
- **Question:** FR-02a and FR-02b describe adding an item but not cancelling the add-item form. The app shows a "Cancel" button; on a filled form it opens the browser confirmation "Discard this item? What you entered will be lost." and, once confirmed, closes the form without saving. Is this the intended behavior (including the confirmation and its text), and should it be added as a requirement?
- **Why it matters for testing:** TC-ADDITEM-12 checks this behavior, but no requirement states it, so the case's expected results rest on the app's current behavior instead of a requirement.
- **Suggested default:** Accept the current behavior as the requirement: Cancel on a filled form asks for confirmation with the text above; confirming closes the form and creates no item.
- **Answer:**
- **Status:** open
