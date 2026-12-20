# Search — Test Cases

**Feature:** Search and filter items (category tabs and keyword search)  
**Scenarios covered:** S-SEARCH-01 · S-SEARCH-02 · S-SEARCH-03 · S-SEARCH-04 · S-SEARCH-05 · S-SEARCH-06 · S-SEARCH-07 · S-SEARCH-08 · S-SEARCH-09 · S-SEARCH-10  
**Requirements covered:** FR-04a, FR-04b  
**Case count:** P1 — 10 · P2 — 0 · P3 — 0

---

## Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.
- The "Search items" field in the header is empty.
- The categories returned by `GET /api/categories` include the seeded categories Gift Cards and Recipes.
- The items a case lists under **Preconditions** are created before the case starts with `POST /api/items` (category, title, notes, custom_data), and the dashboard is then reloaded. Every item carries `<run token>`, so data from other tests or earlier runs cannot match the search terms.

## Test data definitions

| Placeholder | Concrete value |
|---|---|
| `<run token>` | A string of 6 random upper-case letters, generated once per test run (example: `QZWMRK`). In search terms it is typed in lower case (example: `qzwmrk`) to check case-insensitive matching. Below, values are written with the example `QZWMRK`. |
| `<Gift Cards id>` | The `id` of the "Gift Cards" category returned by `GET /api/categories` |
| `<empty category>` | A category created with `POST /api/categories` before the case: name "Empty QZWMRK", icon "folder", color "slate", one Text field "Label". No items are added to it. |
| `<keyed category>` | A category created with `POST /api/categories` before the case: name "Keyed QZWMRK", icon "folder", color "slate", one Text field named "FieldkeyQZWMRK". The label is one word, so the stored `custom_data` key (snake_case of the label, FR-05) is "fieldkeyqzwmrk" and one keyword matches both the label and the key |

Note: `<empty category>` and `<keyed category>` add a new category tab on every run, because no endpoint deletes categories (Q-17). Run them against a test database that can be reset.

---

## Skipped scenarios

None. All 10 SEARCH scenarios are written as test cases below.

---

## Test Cases

### TC-SEARCH-01 — "All" tab is selected by default and shows items from every category

- **Requirement:** FR-04a
- **Scenario:** S-SEARCH-01
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_01_all_tab_is_selected_by_default_and_shows_every_category`
- **Preconditions:**
  - Shared preconditions apply
  - Item in Gift Cards: title "Default Gift QZWMRK"
  - Item in Recipes: title "Default Recipe QZWMRK"
- **Test data:**
  - N = the number of items returned by `GET /api/items` with no query parameters
- **Steps:**
  1. Open the app at its base URL
- **Expected result:**
  1. The heading above the card grid reads "All items"
  2. The count next to the heading reads "N items"
  3. The cards "Default Gift QZWMRK" (badge "Gift Cards") and "Default Recipe QZWMRK" (badge "Recipes") are both shown in the grid

---

### TC-SEARCH-02 — Clicking a category tab shows only that category's items

- **Requirement:** FR-04a
- **Scenario:** S-SEARCH-02
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_02_category_tab_shows_only_its_items`
- **Preconditions:**
  - Shared preconditions apply
  - Item in Gift Cards: title "Tab Gift One QZWMRK"
  - Item in Gift Cards: title "Tab Gift Two QZWMRK"
  - Item in Recipes: title "Tab Recipe QZWMRK"
- **Test data:**
  - Tab: Gift Cards
  - N = the number of items returned by `GET /api/items?category_id=<Gift Cards id>`
- **Steps:**
  1. In the "Categories" tab list, click the "Gift Cards" tab
- **Expected result:**
  1. The heading above the card grid reads "Gift Cards"
  2. The count next to the heading reads "N items"
  3. The cards "Tab Gift One QZWMRK" and "Tab Gift Two QZWMRK" are shown
  4. The card "Tab Recipe QZWMRK" is not shown
  5. Every card in the grid shows the "Gift Cards" category badge

---

### TC-SEARCH-03 — A category tab with no items shows the empty state

- **Requirement:** FR-04a
- **Scenario:** S-SEARCH-03
- **Priority:** P1
- **Type:** Boundary
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_03_empty_category_tab_shows_empty_state`
- **Preconditions:**
  - Shared preconditions apply
  - `<empty category>` exists and holds no items
- **Test data:**
  - Tab: "Empty QZWMRK"
- **Steps:**
  1. In the "Categories" tab list, click the "Empty QZWMRK" tab
- **Expected result:**
  1. The heading above the grid reads "Empty QZWMRK"
  2. The count next to the heading reads "0 items"
  3. No item cards are shown
  4. The heading "Nothing here yet" and the text "Items you save in this category will show up here." are shown

---

### TC-SEARCH-04 — Keyword matches part of an item title regardless of case

- **Requirement:** FR-04b
- **Scenario:** S-SEARCH-04
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_04_keyword_matches_part_of_title_regardless_of_case`
- **Preconditions:**
  - Shared preconditions apply
  - Item in Gift Cards: title "Voucher QZWMRK Title", no notes, no custom_data values
  - Item in Gift Cards: title "Control QZWMRK Other", no notes, no custom_data values
- **Test data:**
  - Keyword: "qzwmrk tit" (lower case, part of the title only)
- **Steps:**
  1. Fill in the "Search items" field with "qzwmrk tit"
- **Expected result:**
  1. The card "Voucher QZWMRK Title" is shown
  2. The card "Control QZWMRK Other" is not shown

---

### TC-SEARCH-05 — Keyword matches part of an item's notes regardless of case

- **Requirement:** FR-04b
- **Scenario:** S-SEARCH-05
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_05_keyword_matches_part_of_notes_regardless_of_case`
- **Preconditions:**
  - Shared preconditions apply
  - Item in Gift Cards: title "Notes Carrier QZWMRK", notes "Hidden phrase QZWMRKNOTE inside the notes"
  - Item in Gift Cards: title "Notes Control QZWMRK", notes "Nothing relevant here"
- **Test data:**
  - Keyword: "qzwmrknote" (lower case; appears in the notes of the first item only, in no title)
- **Steps:**
  1. Fill in the "Search items" field with "qzwmrknote"
- **Expected result:**
  1. The card "Notes Carrier QZWMRK" is shown
  2. The card "Notes Control QZWMRK" is not shown

---

### TC-SEARCH-06 — Keyword matches part of a dynamic field value

- **Requirement:** FR-04b
- **Scenario:** S-SEARCH-06
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_06_keyword_matches_part_of_dynamic_field_value`
- **Preconditions:**
  - Shared preconditions apply
  - Item in Gift Cards: title "Value Carrier QZWMRK", no notes, Voucher Code = "VC-QZWMRK-77"
  - Item in Gift Cards: title "Value Control QZWMRK", no notes, Voucher Code = "OTHER-1234"
- **Test data:**
  - Keyword: "vc-qzwmrk" (lower case; appears in the Voucher Code value of the first item only)
- **Steps:**
  1. Fill in the "Search items" field with "vc-qzwmrk"
- **Expected result:**
  1. The card "Value Carrier QZWMRK" is shown, with "Voucher Code" "VC-QZWMRK-77"
  2. The card "Value Control QZWMRK" is not shown

---

### TC-SEARCH-07 — Results update with each keystroke, without pressing Enter

- **Requirement:** FR-04b
- **Scenario:** S-SEARCH-07
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_07_results_update_with_each_keystroke`
- **Preconditions:**
  - Shared preconditions apply
  - Item in Gift Cards: title "Keystroke QZWMRK Apple"
  - Item in Gift Cards: title "Keystroke QZWMRK Apricot"
- **Test data:**
  - First keyword part: "qzwmrk ap"
  - Next character: "r"
- **Steps:**
  1. Type "qzwmrk ap" into the "Search items" field, one character at a time, without pressing Enter
  2. Type the character "r" into the "Search items" field, without pressing Enter
- **Expected result:**
  1. After step 1, the cards "Keystroke QZWMRK Apple" and "Keystroke QZWMRK Apricot" are both shown
  2. After step 2, the card "Keystroke QZWMRK Apricot" is shown and the card "Keystroke QZWMRK Apple" is not shown, with no Enter key and no button pressed

---

### TC-SEARCH-08 — Selected category tab and keyword combine (AND)

- **Requirement:** FR-04b
- **Scenario:** S-SEARCH-08
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_08_category_tab_and_keyword_combine`
- **Preconditions:**
  - Shared preconditions apply
  - Item in Gift Cards: title "Combo QZWMRK Gift" (matches both tab and keyword)
  - Item in Recipes: title "Combo QZWMRK Recipe" (matches the keyword only)
  - Item in Gift Cards: title "Plain QZWMRK Gift" (matches the tab only)
- **Test data:**
  - Tab: Gift Cards
  - Keyword: "combo qzwmrk"
- **Steps:**
  1. In the "Categories" tab list, click the "Gift Cards" tab
  2. Fill in the "Search items" field with "combo qzwmrk"
- **Expected result:**
  1. The card "Combo QZWMRK Gift" is shown
  2. The cards "Combo QZWMRK Recipe" and "Plain QZWMRK Gift" are not shown

---

### TC-SEARCH-09 — A keyword that matches no item returns an empty result

- **Requirement:** FR-04b
- **Scenario:** S-SEARCH-09
- **Priority:** P1
- **Type:** Negative
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_09_keyword_without_match_returns_empty_result`
- **Preconditions:**
  - Shared preconditions apply
  - Item in Gift Cards: title "Existing QZWMRK Item" (so the grid is not empty before the search)
- **Test data:**
  - Keyword: "qzwmrknomatch" (matches no title, notes or field value)
- **Steps:**
  1. Fill in the "Search items" field with "qzwmrknomatch"
- **Expected result:**
  1. The card "Existing QZWMRK Item" is not shown
  2. The card grid is empty: no item cards are shown (Q-23)

---

### TC-SEARCH-10 — A keyword that matches only a dynamic field name returns no results

- **Requirement:** FR-04b
- **Scenario:** S-SEARCH-10
- **Priority:** P1
- **Type:** Negative
- **Automation:** Automate (needs: API data setup)
- **Test file:** `tests/test_search.py::TestSearch::test_tc_search_10_keyword_matching_only_a_field_name_returns_empty_result`
- **Preconditions:**
  - Shared preconditions apply
  - `<keyed category>` exists
  - Item in "Keyed QZWMRK": title "Key Holder Item", no notes, "FieldkeyQZWMRK" = "plainvalue"
- **Test data:**
  - Keyword: "fieldkeyqzwmrk" (matches the field label and the stored `custom_data` key only, not the title, notes or field value)
- **Steps:**
  1. Fill in the "Search items" field with "fieldkeyqzwmrk"
- **Expected result:**
  1. The card "Key Holder Item" is not shown
  2. The card grid is empty: no item cards are shown (Q-23)

---

## Open items

None. Q-23 (what a search with no results shows) was answered on 2026-12-20: the result is empty, no item cards are shown. TC-SEARCH-09 and TC-SEARCH-10 assert that.

---

## Traceability

| Requirement | Scenario | Test case(s) |
|---|---|---|
| FR-04a | S-SEARCH-01 | TC-SEARCH-01 |
| FR-04a | S-SEARCH-02 | TC-SEARCH-02 |
| FR-04a | S-SEARCH-03 | TC-SEARCH-03 |
| FR-04b | S-SEARCH-04 | TC-SEARCH-04 |
| FR-04b | S-SEARCH-05 | TC-SEARCH-05 |
| FR-04b | S-SEARCH-06 | TC-SEARCH-06 |
| FR-04b | S-SEARCH-07 | TC-SEARCH-07 |
| FR-04b | S-SEARCH-08 | TC-SEARCH-08 |
| FR-04b | S-SEARCH-09 | TC-SEARCH-09 |
| FR-04b | S-SEARCH-10 | TC-SEARCH-10 |

Every requirement of the feature has at least one case. FR-04b has two Negative cases (TC-SEARCH-09, TC-SEARCH-10). FR-04a has no Negative case: the user can only pick one of the tabs shown, so there is no invalid input to enter. Its edge case is covered by the Boundary case TC-SEARCH-03. The API side of search (REQ-API-03: S-API-07, S-API-08) belongs to the API feature file.
