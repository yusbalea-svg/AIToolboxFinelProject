# Category Seeding — Test Cases

**Feature:** Category Seeding  
**Scenarios covered:** S-SEED-01 · S-SEED-02 · S-SEED-03 · S-SEED-04 · S-SEED-05 · S-SEED-06 · S-SEED-07 · S-SEED-08 · S-SEED-09  
**Requirements covered:** FR-01 (S-SEED-08 also touches REQ-DATA-01)  
**Case count:** P1 — 8 · P2 — 0 · P3 — 0 (plus TC-SEED-06, Obsolete)

---

## Shared preconditions

- The Smart Pocket frontend and backend are running locally; the app is opened at its configured base URL and the "All items" dashboard is visible.

## Test data definitions

| Placeholder | Concrete value |
|---|---|
| `<fresh database>` | No SQLite database file exists when the backend starts, so the backend creates the database and runs seeding for the first time |
| `<seeded categories>` | Gift Cards, Invoices & Warranties, Recipes, Credentials & Notes |
| `<seeded appearance>` | Icon and color per seeded category (Q-13): Gift Cards — `gift`, `emerald`; Invoices & Warranties — `receipt`, `amber`; Recipes — `chef-hat`, `rose`; Credentials & Notes — `key-round`, `sky`. Data file: `data/seeded_categories.json` (`seeded_appearance`) |

No credentials are needed: the app has no sign-in (REQ-ARCH-01).

---

## Skipped scenarios

| Scenario | Reason |
|---|---|
| S-SEED-06 | `change:` obsolete after Q-21 — Attachments is not a seeded category. Its case TC-SEED-06 is kept below, marked Obsolete (IDs are never reused). |

---

## Test Cases

### TC-SEED-01 — Seeded categories appear as category tabs on first launch

- **Requirement:** FR-01
- **Scenario:** S-SEED-01
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: backend started on a fresh database)
- **Test file:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_01_seeded_categories_appear_as_tabs_on_first_launch`
- **Preconditions:**
  - The backend was started on `<fresh database>`
  - The frontend is running
- **Test data:**
  - `<seeded categories>`
- **Steps:**
  1. Open the app at its configured base URL
- **Expected result:**
  1. The "All items" dashboard opens, and the "Categories" tab list in the header shows exactly five tabs: "All", "Gift Cards", "Invoices & Warranties", "Recipes", "Credentials & Notes"
  2. Each seeded category name appears exactly once in the tab list

---

### TC-SEED-02 — Gift Cards form shows its seeded fields in schema order

- **Requirement:** FR-01
- **Scenario:** S-SEED-02
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API access)
- **Test file:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_02_gift_cards_form_shows_seeded_fields_in_schema_order`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Category: Gift Cards
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Gift Cards" button in the Category fieldset
- **Expected result:**
  1. Between the Title field and the File field, the dialog shows exactly four fields, in this order: "Store Name", "Voucher Code", "Amount (ILS)", "Expiration Date"
  2. Each of the four fields is labeled "(optional)"
  3. `GET /api/categories` returns the "Gift Cards" category with `dynamic_fields` in the same order and types: Store Name (`text`), Voucher Code (`text`), Amount (ILS) (`number`), Expiration Date (`date`)

---

### TC-SEED-03 — Invoices & Warranties form shows its seeded fields in schema order

- **Requirement:** FR-01
- **Scenario:** S-SEED-03
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API access)
- **Test file:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_03_invoices_and_warranties_form_shows_seeded_fields_in_schema_order`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Category: Invoices & Warranties
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Invoices & Warranties" button in the Category fieldset
- **Expected result:**
  1. Between the Title field and the File field, the dialog shows exactly four fields, in this order: "Store Name", "Purchase Date", "Price (ILS)", "Warranty Expiration"
  2. Each of the four fields is labeled "(optional)"
  3. `GET /api/categories` returns the "Invoices & Warranties" category with `dynamic_fields` in the same order and types: Store Name (`text`), Purchase Date (`date`), Price (ILS) (`number`), Warranty Expiration (`date`)

---

### TC-SEED-04 — Recipes form shows its seeded fields in schema order

- **Requirement:** FR-01
- **Scenario:** S-SEED-04
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API access)
- **Test file:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_04_recipes_form_shows_seeded_fields_in_schema_order`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Category: Recipes
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Recipes" button in the Category fieldset
- **Expected result:**
  1. Between the Title field and the File field, the dialog shows exactly three fields, in this order: "Cuisine", "Prep Time (min)", "Servings"
  2. Each of the three fields is labeled "(optional)"
  3. `GET /api/categories` returns the "Recipes" category with `dynamic_fields` in the same order and types: Cuisine (`text`), Prep Time (min) (`number`), Servings (`number`)

---

### TC-SEED-05 — Credentials & Notes form shows its seeded fields in schema order

- **Requirement:** FR-01
- **Scenario:** S-SEED-05
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: API access)
- **Test file:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_05_credentials_and_notes_form_shows_seeded_fields_in_schema_order`
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Category: Credentials & Notes
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Credentials & Notes" button in the Category fieldset
- **Expected result:**
  1. Between the Title field and the File field, the dialog shows exactly three fields, in this order: "Website / Service", "Username", "Code / PIN"
  2. Each of the three fields is labeled "(optional)"
  3. `GET /api/categories` returns the "Credentials & Notes" category with `dynamic_fields` in the same order and types: Website / Service (`text`), Username (`text`), Code / PIN (`text`)

---

### TC-SEED-06 — Attachments form has no dynamic fields (Obsolete)

- **Status:** Obsolete since Q-21 (2026-12-17): "Attachments" is not a seeded category. Not automated; kept so the ID is not reused.

- **Requirement:** FR-01
- **Scenario:** S-SEED-06
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Manual (Obsolete — not run)
- **Test file:**
- **Preconditions:**
  - Shared preconditions apply
- **Test data:**
  - Category: Attachments
- **Steps:**
  1. Click the "Add item" button in the header
  2. In the "Add item" dialog, click the "Attachments" button in the Category fieldset
- **Expected result:**
  1. The form shows only the Title field ("Title" with "(required)"), the File field with the "Drop a file here or click to choose" zone, and the Notes field — no field appears between Title and File
  2. The "Cancel" and "Save item" buttons are shown
  3. `GET /api/categories` returns the "Attachments" category with an empty `dynamic_fields` list

---

### TC-SEED-07 — Restarting the backend creates no duplicate seeded categories

- **Requirement:** FR-01
- **Scenario:** S-SEED-07
- **Priority:** P1
- **Type:** Boundary
- **Automation:** Automate (needs: control to stop and start the backend)
- **Test file:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_07_restarting_backend_creates_no_duplicate_seeded_categories`
- **Preconditions:**
  - The backend is running locally on a database where seeding has already run at least once
  - The database may also hold custom categories; the case does not depend on them
- **Test data:**
  - `<seeded categories>`
- **Steps:**
  1. Send `GET /api/categories` and record the `id` and `name` of every category
  2. Stop the backend server
  3. Start the backend server again on the same database
  4. Send `GET /api/categories`
- **Expected result:**
  1. The second `GET /api/categories` returns 200 OK
  2. The response holds the same number of categories as the first `GET /api/categories` (no category was added)
  3. Each of the `<seeded categories>` names appears exactly once
  4. Every category keeps the same `id` it had before the restart

---

### TC-SEED-08 — A seeded category stored under another letter case is not seeded again on restart

- **Requirement:** FR-01, REQ-DATA-01
- **Scenario:** S-SEED-08
- **Priority:** P1
- **Type:** Negative
- **Automation:** Automate (needs: direct database access and control to stop and start the backend; the setup renames the category back after the test)
- **Test file:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_08_seeded_category_in_other_letter_case_is_not_seeded_again`
- **Preconditions:**
  - The backend is running locally on a database where seeding has already run at least once
  - The state cannot be prepared through the app: `POST /api/categories` rejects "gift cards" with 409 because "Gift Cards" exists (REQ-DATA-01). The test setup renames the seeded "Gift Cards" category to "gift cards" directly in the database, keeping its `id`
- **Test data:**
  - Category name in the database: "gift cards"
- **Steps:**
  1. Send `GET /api/categories` and record the `id` and `name` of every category
  2. Stop the backend server
  3. Start the backend server again on the same database
  4. Send `GET /api/categories`
- **Expected result:**
  1. The backend starts, and the second `GET /api/categories` returns 200 OK
  2. Exactly one category has a name equal to "Gift Cards" ignoring letter case: "gift cards", with the same `id` as before the restart
  3. The response holds the same number of categories as the first `GET /api/categories` (no "Gift Cards" category was added)

---

### TC-SEED-09 — Seeded categories have their seeded icon and color

- **Requirement:** FR-01
- **Scenario:** S-SEED-09
- **Priority:** P1
- **Type:** Happy path
- **Automation:** Automate (needs: backend started on a fresh database)
- **Test file:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_09_seeded_categories_have_their_icon_and_color`
- **Preconditions:**
  - The backend was started on `<fresh database>`
- **Test data:**
  - `<seeded appearance>`
- **Steps:**
  1. Send `GET /api/categories`
- **Expected result:**
  1. Each of the `<seeded categories>` has the `icon` and `color` listed in `<seeded appearance>`: Gift Cards `gift` / `emerald`, Invoices & Warranties `receipt` / `amber`, Recipes `chef-hat` / `rose`, Credentials & Notes `key-round` / `sky`

---

## Open items

None.

Resolved: Q-21 (the seed is the four PRD categories; Attachments is not seeded), Q-22 (Recipes: Cuisine text, Prep Time (min) and Servings number) and Q-13 (icons and colors, checked by TC-SEED-09).

---

## Traceability

| Requirement | Priority | Scenario(s) | Test case(s) |
|---|---|---|---|
| FR-01 | P1 | S-SEED-01, S-SEED-02, S-SEED-03, S-SEED-04, S-SEED-05, S-SEED-06, S-SEED-07, S-SEED-08, S-SEED-09 | TC-SEED-01, TC-SEED-02, TC-SEED-03, TC-SEED-04, TC-SEED-05, TC-SEED-07, TC-SEED-08, TC-SEED-09 (TC-SEED-06 Obsolete) |
| REQ-DATA-01 (partly; main coverage in the NEWCAT feature) | P2 | S-SEED-08 | TC-SEED-08 |

Requirements of this feature without a test case: none.
