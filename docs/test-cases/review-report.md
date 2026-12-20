# Test Case Review Reports

Latest review first. Each feature keeps its own section.

---

## Test Case Review Report — All features (Add Item, Category Seeding, Search)

**Files reviewed:** `docs/test-cases/addItem.md`, `docs/test-cases/categorySeeding.md`, `docs/test-cases/search.md`  
**Against:** `docs/test-cases/strategy-matrix.md` (ADDITEM, SEED, SEARCH rows), `docs/specs/requirements.md` (FR-01, FR-02a/b/c, REQ-ITEM-01, FR-04a/b), `docs/specs/clarifications.md`, context files in `context/web/`; PRD sections 5 and 6 read to settle the field-key and endpoint questions  
**Round 1:** 2026-12-20 — 13 findings (2 high, 2 medium, 9 low); 9 fixed  
**Round 2:** 2026-12-20 — full re-review: 0 new findings; 4 open (1 medium, 3 low), all need a user or product decision  
**Follow-up:** 2026-12-20 — the user asked Claude to decide the open items: all 4 closed, TC-SEED-09 added, 5 Add Item tests updated. Run: 19 passed, 2 failed on the known product bugs (TC-ADDITEM-10, TC-SEED-08)

---

### Findings

| Case | Check | Finding | Severity | Suggested fix | Status |
|---|---|---|---|---|---|
| TC-ADDITEM-02, -03, -04, -05, -13 | Repeatability / stale data | The cases pick the "Attachments" category, and the shared preconditions list five seeded categories. Since Q-21 the seed is four categories and Attachments is not one of them, so on a freshly seeded database (as TC-SEED-01 now asserts) these five cases cannot run. They pass today only because the shared database still holds an old Attachments category | High | Use seeded categories: -02 Invoices & Warranties, -03 Recipes, -04 and -05 Credentials & Notes, -13 Recipes; shared preconditions list the four seeded categories | Fixed in round 1 (test code still uses Attachments, noted in `automation-status.md`) |
| TC-SEARCH-10 | Tests the wrong thing | The field label "Fieldkey QZWMRK" is stored under the `custom_data` key "fieldkey_qzwmrk" (keys are snake_case of the label, FR-05). The keyword "fieldkey qzwmrk" (space) does not occur in that key, so the case would pass even if search wrongly matched keys | High | One-word label "FieldkeyQZWMRK", so the key is "fieldkeyqzwmrk" and the keyword "fieldkeyqzwmrk" matches both label and key | Fixed in round 1 |
| TC-ADDITEM-10, TC-ADDITEM-12 | Repeatability | Precondition "There is no item titled … on the dashboard" did not say how that is ensured. TC-ADDITEM-10 is blocked by a product bug that saves the item, so every run leaves a "Past Date Test" item that breaks the next run | Medium | Setup deletes any leftover item with that title with `DELETE /api/items/{id}` (PRD section 6) | Fixed in round 1 |
| TC-ADDITEM-12 | Missing step | When the form has data, "Cancel" opens a confirmation "Discard this item? What you entered will be lost." (found while automating, see `automation-status.md`). The case goes straight from "Cancel" to "dialog closes". The text is not in any context file: it is a native browser dialog, which the screen extraction does not capture | Medium | Add step 5 "Confirm the "Discard this item? What you entered will be lost." dialog". It needs the user's OK because the text comes from a test run, not from the context | Fixed after decision: step 5 added |
| TC-ADDITEM-11 | Repeatability (clock) | `<future date>` was fixed at 2027-06-15 "(update when past)", and step 2 and the expected result hard-coded that date | Low | `<future date>` = today + 180 days, used in step 2 and in the expected result (matches the automated test) | Fixed in round 1 |
| TC-ADDITEM-07 | Clarity | Step 4 "Leave … all empty" was not a user action | Low | Move "left empty" fields to Test data; remove the step | Fixed in round 1 |
| addItem.md | Format / config | Shared preconditions hard-coded `http://localhost:5173` instead of the configured base URL | Low | "the app is opened at its configured base URL" | Fixed in round 1 |
| TC-SEARCH-03, TC-SEARCH-10 | Test data | `<empty category>` and `<keyed category>` said "icon and color from the allowed lists" — no concrete value | Low | Icon "folder", color "slate" (both in `new_category.yaml`) | Fixed in round 1 |
| TC-SEED-06 | Format | Obsolete case still said `Automation: Automate (needs: API access)` | Low | `Manual (Obsolete — not run)` | Fixed in round 1 |
| — | Stale statement | Matrix header said "22 questions — 21 resolved"; S-ADDITEM-10 pointed to Q-02 for the message text, the case to Q-20 | Low | 23 questions — 22 resolved, 1 open (Q-20); S-ADDITEM-10 → Q-20 | Fixed in round 1 |
| TC-ADDITEM-04, TC-ADDITEM-05 | Clarity | "The card shows the … category icon as its thumbnail" is visual only. `all_items.yaml` shows no image element on text-only cards, so the icon is not observable in the accessibility tree (carried over from the previous review) | Low | Add a screenshot comparison, or also assert "no image thumbnail and no "PDF" badge" | Fixed after decision: the icon is tied to the `icon` from `GET /api/categories` (the test matches the rendered icon), plus no image and no "PDF" badge |
| TC-ADDITEM-10 | Leftover | `[TO CONFIRM: exact text — Q-20]` for the past-date validation message. The app currently accepts past dates (BUG-ADDITEM-past-date-accepted), so the text cannot be captured | Low | Question already asked: Q-20 | Resolved: Q-20 decided, no exact text asserted; the field must be flagged invalid |
| FR-01 (Category Seeding) | Coverage | Icons and colors of the seeded categories are not checked; not visible in the context (carried over) | Low | Question already asked: Q-13 / OI-12 | Resolved: Q-13 decided (gift/emerald, receipt/amber, chef-hat/rose, key-round/sky); TC-SEED-09 added |

---

### Coverage

| Metric | Add Item | Category Seeding | Search |
|---|---|---|---|
| Scenarios in matrix (active) | 13 | 7 (+ S-SEED-06 `change:`) | 10 |
| Scenarios with a test case | 13 / 13 ✓ | 7 / 7 ✓ | 10 / 10 ✓ |
| Requirements covered | FR-02a, FR-02b, FR-02c, REQ-ITEM-01 — 4 / 4 ✓ | FR-01 — 1 / 1 ✓ | FR-04a, FR-04b — 2 / 2 ✓ |
| P1 requirements with a Negative case | FR-02a, FR-02b → TC-ADDITEM-12; FR-02c → TC-ADDITEM-10 ✓ | FR-01 → TC-SEED-08 ✓ | FR-04b → TC-SEARCH-09, -10 ✓; FR-04a: choice from fixed tabs, no invalid input (Boundary TC-SEARCH-03) |
| Open `[TO CONFIRM]` | 1 (Q-20) | 0 | 0 |
| UI and endpoints checked against context | ✓ | ✓ | ✓ (all labels from `all_items.yaml`, `attachments.yaml`, `new_category.yaml`; endpoints from PRD section 6) |

---

### Cases reviewed

31 active cases reviewed (13 Add Item, 8 Category Seeding including 1 Obsolete, 10 Search).  
Clean, no change: TC-ADDITEM-01, -06, -08, -09; TC-SEED-01, -02, -03, -04, -05, -07, -08; TC-SEARCH-01, -02, -04, -05, -06, -07, -08, -09.  
Fixed and clean in round 2: TC-ADDITEM-02, -03, -07, -11, -13; TC-SEED-06; TC-SEARCH-03, -10.  
Open findings: TC-ADDITEM-04, -05 (low), TC-ADDITEM-10 (low), TC-ADDITEM-12 (medium; its leftover finding is fixed).

---

### Verdict

**Pass.** Every scenario and requirement of the three features is covered, no `[TO CONFIRM]` is left and no finding is open. The automated tests match the cases; the only failures are the two known product bugs.

---

### Open items needing user decision

None. Decisions made on 2026-12-20 (recorded in `clarifications.md`): TC-ADDITEM-12 confirm step added; TC-ADDITEM-04/-05 icon tied to the API value plus no image / no "PDF" badge; Q-20 no exact text asserted; Q-13 seeded icons and colors (TC-SEED-09). `tests/test_add_item.py` updated to the new categories.

---

## Test Case Review Report — Category Seeding

**Files reviewed:** `docs/test-cases/categorySeeding.md`  
**Against:** `docs/test-cases/strategy-matrix.md` (SEED rows), `docs/specs/requirements.md` (FR-01), `context/PRDSmartPocket.md` (FR-01, 4.1, 6), context files in `context/web/`  
**Round 1:** 2026-12-17 — 9 findings (0 high, 4 medium, 5 low); 6 fixed  
**Round 2:** 2026-12-17 — full re-review: 0 new findings; 3 open (1 medium, 2 low), all need a user or product decision  
**Follow-up:** 2026-12-17 — user decisions applied: S-SEED-08 / TC-SEED-08 (Negative) added, Q-21 and Q-22 answered; 1 open (low, Q-13)  
**Follow-up 2:** 2026-12-17 — Q-21 and Q-22 re-answered (go by the original requirement): four seeded categories, Recipes Prep Time (min) and Servings are number. S-SEED-06 / TC-SEED-06 marked Obsolete; 7 active cases

---

### Findings

| Case | Check | Finding | Severity | Suggested fix | Status |
|---|---|---|---|---|---|
| TC-SEED-01 | Clarity | Step 2 "Look at the "Categories" tab list" was an observation, not a user action | Medium | Keep only "Open the app" as the step; move the tab list into the expected result | Fixed in round 1 |
| TC-SEED-07 | Repeatability | Expected "exactly 5 categories" only holds on a database with no custom category. Categories cannot be deleted (Q-17), so the case fails after any NEWCAT test has run on the same database | Medium | Compare the count with the count before the restart (no category added) and check each seeded name appears once; drop the shared precondition "No custom category has been created" | Fixed in round 1 |
| TC-SEED-04 | Invented data | Expected result 3 asserts the Recipes field types (Cuisine text, Prep Time (min) number, Servings number). The PRD defines only the Gift Cards schema, and the only recipe in the context has all three fields empty, so no Copy button or formatted value shows the type. (The other categories' types are backed by the context: "Copy …" buttons on text fields only, formatted dates and numbers in the detail views.) | Medium | Mark `[TO CONFIRM]` and ask the product team | Fixed: Q-22 answered (all `text`); expected result updated, mark removed |
| FR-01 (feature) | Coverage | FR-01 is P1 and can fail (wrong or duplicate seeding), but the feature has no `Negative` case. TC-SEED-07 is a `Boundary` case, which does not count | Medium | Add a matrix scenario, e.g. a category named "gift cards" (other letter case) exists before a restart, and seeding must not add a second "Gift Cards" (names are unique case-insensitively, REQ-DATA-01). Or re-type S-SEED-07 as `Failure mode` / `Negative` in the matrix | Fixed after user decision: S-SEED-08 and TC-SEED-08 added |
| TC-SEED-01 | Format | Precondition "The app is opened at its base URL" repeated step 1 | Low | Replace with "The frontend is running" | Fixed in round 1 |
| TC-SEED-07 | Missing step / preconditions | API-level case used the UI shared preconditions (dashboard visible) and did not state the backend state it needs | Low | Own preconditions: backend running on a database where seeding has already run | Fixed in round 1 |
| — | Stale statement | `clarifications.md` said "Screen context files: none"; the matrix header said 26 context files (there are 25) and "all 19 questions resolved" | Low | Update both headers and the question counts | Fixed in round 1 |
| TC-SEED-01, -02, -06, -07 | Leftover | They follow the app (5 categories; Gift Cards has "Store Name"; Attachments has no fields), not FR-01's text (4 categories, 3 Gift Cards fields) | Low | Question already asked: Q-21 | Resolved: Q-21 answered "yes", FR-01 and REQ-DATA-02 updated |
| FR-01 (feature) | Coverage | The icon and color of each seeded category are part of the seed (PRD 4.1), but no case checks them; they are not visible in the context | Low | Question already asked: Q-13 / OI-12 | **Open** — waiting on the product team |

---

### Coverage

| Metric | Result |
|---|---|
| Scenarios in matrix (SEED) | 8 |
| Scenarios with a test case | 8 / 8 ✓ |
| Requirements covered | FR-01 — 1 / 1 ✓ (icons / colors not covered, see Q-13) |
| P1 requirements with a Negative case | 1 / 1 — FR-01 → TC-SEED-08 ✓ |
| Open `[TO CONFIRM]` marks | 0 ✓ |
| UI and endpoints checked against context | All tab names, dialog title, buttons and field labels found in `all_items.yaml`, `add_item.yaml`, `add_item_2.yaml`, `edit_item*.yaml`; `GET /api/categories` is in PRD section 6 ✓ |

---

### Cases reviewed (after follow-up)

8 cases reviewed.  
TC-SEED-02, TC-SEED-03, TC-SEED-05, TC-SEED-06 — no issues.  
TC-SEED-01, TC-SEED-04, TC-SEED-07 — issues fixed; clean.  
TC-SEED-08 — new Negative case, reviewed: format complete, endpoint and names from the PRD and context; clean.

---

### Verdict

Ready to automate: all 8 cases. TC-SEED-01, -07 and -08 need backend control (fresh database, restart, direct database access for -08).

---

### Open items needing user decision

1. **Q-13 / OI-12** (product team): icons and colors of the seeded categories — no case until the values are known.

---

## Test Case Review Report — Add Item

**Files reviewed:** `docs/test-cases/addItem.md`  
**Against:** `docs/test-cases/strategy-matrix.md`, `docs/specs/requirements.md`, context files in `context/web/`  
**Round 1:** 2026-12-17 — 4 findings (1 high, 2 medium, 1 low)  
**Round 2:** 2026-12-17 — 1 open (1 low); 3 findings fixed

---

### Findings

| Case | Check | Finding | Severity | Suggested fix | Status |
|---|---|---|---|---|---|
| TC-ADDITEM-02 | Invented UI | Expected result said "PDF icon"; `all_items.yaml` shows the indicator is a `span` with the text `"PDF"` — a text badge, not an icon | High | Change to `"PDF"` badge | Fixed in round 1 |
| TC-ADDITEM-06 | Clarity | Step 2 was "Verify the Category fieldset shows…" — an observation, not a user action; convention requires steps to be actions only | Medium | Move the default-state observation into expected result 1; keep only user actions in steps | Fixed in round 1 |
| TC-ADDITEM-11 | Missing step | "`<gift-cards-id>` is known from `GET /api/categories`" was listed as a precondition (state) but requires an active API call | Medium | Make `GET /api/categories` step 1; derive `<gift-cards-id>` there | Fixed in round 1 |
| TC-ADDITEM-04, TC-ADDITEM-05 | Clarity | Expected result "shows the Attachments category icon as its thumbnail" is a visual-only assertion not verifiable from the a11y tree; a machine can only observe the absence of an `<img>` and the absence of a `"PDF"` badge | Low | Add "and no `'PDF'` badge is visible" as a machine-testable complement, or note in Automation that visual icon check requires a screenshot assertion | **Open** — user decision needed |

---

### Coverage

| Metric | Result |
|---|---|
| Scenarios in matrix (ADDITEM) | 13 |
| Scenarios with a test case | 13 / 13 ✓ |
| Requirements covered | FR-02a, FR-02b, FR-02c, REQ-ITEM-01 — all 4 ✓ |
| P1 requirements with a Negative case | FR-02c → TC-ADDITEM-10; FR-02a/FR-02b → TC-ADDITEM-12 ✓ |
| Known coverage gap (from Open Items) | REQ-DATA-03 (title required, P1) has no Negative UI case in this feature; the matrix places it at API level only (S-API-10, S-API-11) |

---

### Cases reviewed and found clean (round 2)

TC-ADDITEM-01, TC-ADDITEM-03, TC-ADDITEM-07, TC-ADDITEM-08, TC-ADDITEM-09, TC-ADDITEM-10, TC-ADDITEM-12, TC-ADDITEM-13 — no issues.  
TC-ADDITEM-02, TC-ADDITEM-06, TC-ADDITEM-11 — issues fixed; clean in round 2.  
TC-ADDITEM-04, TC-ADDITEM-05 — one low finding open.

---

### Verdict

**Pass with one open item.** All 13 scenarios are covered, all UI text is sourced from context files, all steps are user actions, and the one `[TO CONFIRM]` (Q-20, past-date validation message) has a question in `clarifications.md`. The one remaining low finding (category icon assertion on text-only cards) needs a decision on automation strategy before the cases are automated.

---

### Open items needing user decision

1. **F-04 (Low) — TC-ADDITEM-04, TC-ADDITEM-05:** The expected result "shows the Attachments category icon" is visually observable but not in the a11y tree.  
   **Options:**  
   a. Add `"and no 'PDF' badge is visible"` as the machine-testable complement (the icon itself remains a visual/screenshot check).  
   b. Note in the `Automation` field that this result needs a screenshot/visual regression assertion.  
   c. Accept as-is for now and revisit during automation.

2. **Coverage gap — REQ-DATA-03:** No Negative UI case for submitting with an empty Title in the add-item form. If you want UI coverage, add a scenario to the strategy matrix and a new test case here.
