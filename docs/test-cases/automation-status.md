# Automation Status

Updated after every test case. One section per feature.

## Category Seeding

Source: `docs/test-cases/categorySeeding.md`.

| TC ID | Priority | Test file | Status | Notes |
|---|---|---|---|---|
| TC-SEED-01 | P1 | `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_01_seeded_categories_appear_as_tabs_on_first_launch` | passed | Runs on a private backend started by the test on a temporary database (SMARTPOCKET_BACKEND_DIR in .env); the app's real database is not touched. The browser's /api calls are routed to it. Re-run 2026-12-17 after Q-21 (four seeded categories): passes. |
| TC-SEED-02 | P1 | `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_02_gift_cards_form_shows_seeded_fields_in_schema_order` | passed |  |
| TC-SEED-03 | P1 | `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_03_invoices_and_warranties_form_shows_seeded_fields_in_schema_order` | passed |  |
| TC-SEED-04 | P1 | `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_04_recipes_form_shows_seeded_fields_in_schema_order` | passed | Re-run after Q-22 (Prep Time (min) and Servings are number): passes. |
| TC-SEED-05 | P1 | `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_05_credentials_and_notes_form_shows_seeded_fields_in_schema_order` | passed |  |
| TC-SEED-07 | P1 | `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_07_restarting_backend_creates_no_duplicate_seeded_categories` | passed | Runs on a private backend started by the test on a temporary database (SMARTPOCKET_BACKEND_DIR in .env); the app's real database is not touched. Re-run after Q-21: passes (no category added, ids kept, each of the four seeded names once). |
| TC-SEED-08 | P1 | `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_08_seeded_category_in_other_letter_case_is_not_seeded_again` | blocked | Runs on a private backend started by the test on a temporary database (SMARTPOCKET_BACKEND_DIR in .env); the app's real database is not touched. Setup renames Gift Cards to "gift cards" in the temporary database (temporary, so no rename-back). Product bug. Expected: only "gift cards" (id 1) matches Gift Cards ignoring case. Actual: seeding added a second "Gift Cards" (id 5): the seed compares names case-sensitively. Bug draft: "Category seeding: when "Gift Cards" is stored as "gift cards", a backend restart adds a second "Gift Cards" category, breaking case-insensitive name uniqueness" (docs/bugs/BUG-SEED-case-insensitive-duplicate.md). Jira: SP-3. |
| TC-SEED-09 | P1 | `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_09_seeded_categories_have_their_icon_and_color` | passed | New case (Q-13 decision, 2026-12-20). Runs on a private backend on a temporary database. |

TC-SEED-06 is Obsolete (Q-21: Attachments is not a seeded category); its test was removed.

## Add Item

Source: `docs/test-cases/addItem.md`.

| TC ID | Priority | Test file | Status | Notes |
|---|---|---|---|---|
| TC-ADDITEM-01 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_01_add_item_with_image_via_file_picker_shows_image_thumbnail` | passed | Thumbnail src matches the item's thumbnail_url from GET /api/items |
| TC-ADDITEM-02 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_02_add_item_with_pdf_via_file_picker_shows_pdf_badge` | passed | Review 2026-12-20: category changed to Invoices & Warranties (Attachments is not seeded, Q-21); test updated and re-run 2026-12-20: passes. |
| TC-ADDITEM-03 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_03_add_item_with_file_and_notes_shows_image_thumbnail` | passed | Review 2026-12-20: category changed to Recipes (Attachments is not seeded, Q-21); test updated and re-run 2026-12-20: passes. DeepEval evaluation 2026-12-20: added the check that the notes are stored; re-run 2026-12-20: passes. |
| TC-ADDITEM-04 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_04_add_item_with_notes_only_shows_category_icon_thumbnail` | passed | Existing test renamed to carry the TC ID Review 2026-12-20: category changed to Credentials & Notes (Attachments is not seeded, Q-21); test updated and re-run 2026-12-20: passes. |
| TC-ADDITEM-05 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_05_add_item_with_title_only_shows_category_icon_thumbnail` | passed | Review 2026-12-20: category changed to Credentials & Notes (Attachments is not seeded, Q-21); test updated and re-run 2026-12-20: passes. |
| TC-ADDITEM-06 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_06_switching_category_replaces_dynamic_fields` | passed | Invoices & Warranties field ids taken from context/web/edit_item.yaml (same form) |
| TC-ADDITEM-07 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_07_add_item_with_all_dynamic_fields_empty_succeeds` | passed |  |
| TC-ADDITEM-08 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_08_amount_field_accepts_decimal_value` | passed |  |
| TC-ADDITEM-09 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_09_amount_field_accepts_negative_value` | passed |  |
| TC-ADDITEM-10 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_10_expiration_date_rejects_past_date` | blocked | Product bug. Expected: the dialog stays open, the Expiration Date field shows a validation message, no item is created (Q-02). Actual: the dialog closes and the item is saved with expiration_date 2020-01-01. The test fails on purpose (no xfail) with a "DEFECT (FR-02c / Q-02)" message that shows the saved custom_data. Q-20 decided 2026-12-20: no exact message text is asserted. Bug draft: "Add item: a past Expiration Date (2020-01-01) is accepted and the Gift Cards item is saved, but past dates should be rejected" (docs/bugs/BUG-ADDITEM-past-date-accepted.md). Jira: SP-1. |
| TC-ADDITEM-11 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_11_date_field_is_stored_as_iso_date_string` | passed | API-level test (POST then GET /api/items). <future date> is computed as today + 180 days instead of the fixed 2027-06-15 so it never goes stale |
| TC-ADDITEM-12 | P1 | `tests/test_add_item.py::TestAddItem::test_tc_additem_12_cancel_closes_dialog_without_creating_item` | passed | First run failed (test bug): Cancel on a filled form opens a native confirm 'Discard this item? What you entered will be lost.' that Playwright dismisses by default. Fixed with AddItemPage.cancel_and_discard(). The confirm step was added to the test case in the review of 2026-12-20. |
| TC-ADDITEM-13 | P2 | `tests/test_add_item.py::TestAddItem::test_tc_additem_13_add_item_with_image_via_drag_and_drop_shows_image_thumbnail` | passed | Drop simulated with a DataTransfer drop event on the drop zone Review 2026-12-20: category changed to Recipes (Attachments is not seeded, Q-21); test updated and re-run 2026-12-20: passes. |

## Search

Source: `docs/test-cases/search.md`.

| TC ID | Priority | Test file | Status | Notes |
|---|---|---|---|---|
| TC-SEARCH-01 | P1 | `tests/test_search.py::TestSearch::test_tc_search_01_all_tab_is_selected_by_default_and_shows_every_category` | passed |  |
| TC-SEARCH-02 | P1 | `tests/test_search.py::TestSearch::test_tc_search_02_category_tab_shows_only_its_items` | passed |  |
| TC-SEARCH-03 | P1 | `tests/test_search.py::TestSearch::test_tc_search_03_empty_category_tab_shows_empty_state` | passed | Runs on a private backend on a temporary database (SMARTPOCKET_BACKEND_DIR in .env), so the app's real database gets no new category tab. |
| TC-SEARCH-04 | P1 | `tests/test_search.py::TestSearch::test_tc_search_04_keyword_matches_part_of_title_regardless_of_case` | passed | First run failed (test bug): the live search field is a searchbox, not a textbox as in all_items.yaml; now located by its label "Search items". |
| TC-SEARCH-05 | P1 | `tests/test_search.py::TestSearch::test_tc_search_05_keyword_matches_part_of_notes_regardless_of_case` | passed |  |
| TC-SEARCH-06 | P1 | `tests/test_search.py::TestSearch::test_tc_search_06_keyword_matches_part_of_dynamic_field_value` | passed |  |
| TC-SEARCH-07 | P1 | `tests/test_search.py::TestSearch::test_tc_search_07_results_update_with_each_keystroke` | passed |  |
| TC-SEARCH-08 | P1 | `tests/test_search.py::TestSearch::test_tc_search_08_category_tab_and_keyword_combine` | passed |  |
| TC-SEARCH-09 | P1 | `tests/test_search.py::TestSearch::test_tc_search_09_keyword_without_match_returns_empty_result` | passed |  |
| TC-SEARCH-10 | P1 | `tests/test_search.py::TestSearch::test_tc_search_10_keyword_matching_only_a_field_name_returns_empty_result` | blocked | Product bug. Expected: searching for the field key/label "fieldkey<token>" shows no card (FR-04b: values, not keys). Actual: the card "Key Holder Item" stays visible; GET /api/items?search matches the whole custom_data JSON text, keys included. The test fails on purpose (no xfail) with a DEFECT message. Bug draft: "Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item" (docs/bugs/BUG-SEARCH-matches-custom-data-keys.md). Runs on a private backend on a temporary database. Jira: SP-2. |
