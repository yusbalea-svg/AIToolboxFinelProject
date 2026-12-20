# BUG-SEED: Seeding compares category names case-sensitively and creates a duplicate "Gift Cards"

**Status:** Filed in Jira
**Jira:** [SP-3](https://yusbalea.atlassian.net/browse/SP-3)
**Related:** TC-SEED-08, requirements FR-01 and REQ-DATA-01

## Title
Category seeding: when "Gift Cards" is stored as "gift cards", a backend restart adds a second "Gift Cards" category, breaking case-insensitive name uniqueness

## Environment
- **Application:** Smart Pocket web app, local instance at `<BASE_URL>` (from the project `.env`). Backend: FastAPI (source folder outside the test repository). Build / version: to confirm.
- **Browser:** Chromium (Playwright); the check itself is API-level.
- **OS:** Windows 11 Pro (10.0.26200)
- **Date observed:** 2026-12-17

## Preconditions
- The backend runs on a database where seeding has already run at least once.
- Direct write access to the database file.
- The seeded "Gift Cards" category (id 1) is renamed to "gift cards" directly in the database, keeping its id. This state cannot be prepared through the app: `POST /api/categories` rejects "gift cards" with 409 because "Gift Cards" exists.
- User role / login: none needed (the app has no sign-in, REQ-ARCH-01).

## Steps to reproduce
1. Send `GET /api/categories` and note the `id` and `name` of every category.
2. Stop the backend.
3. Start the backend again on the same database.
4. Send `GET /api/categories`.

## Expected result
1. The backend starts and `GET /api/categories` returns 200 OK.
2. Exactly one category matches "Gift Cards" ignoring letter case: "gift cards", id 1.
3. The number of categories is the same as before the restart (seeding treats "gift cards" as the existing "Gift Cards" and adds nothing).

Basis: REQ-DATA-01 (category names are unique, case-insensitive) and FR-01 (seeding does not duplicate existing categories).

## Actual result
1. `GET /api/categories` lists both "gift cards" (id 1) and a new "Gift Cards" (id 5).
2. The category count grew by one.

## Analysis / scope
- **Root cause (from code reading):** the backend seed code looks up existing categories with an exact dictionary lookup, `existing.get(data["name"])`, so "gift cards" is not found when seeding "Gift Cards" and a new row is inserted. The API's create path does check case-insensitively (409), so the two paths are inconsistent.
- **Likelihood:** low in normal use, since the app does not let a user create or rename a seeded category to another letter case through `POST /api/categories`. It can happen after a manual database edit, an import, or a rename path that is not covered (whether an update / rename endpoint exists is to confirm).
- **Database constraint:** the database itself does not enforce case-insensitive uniqueness, since the insert succeeded (to confirm in the schema).
- **Test database:** reproduced on a test database that held 4 categories before the restart (the new row got id 5). Whether this was the same private temporary database as in BUG-SEED-attachments-not-seeded: to confirm.
- **Reproducibility:** always, with the precondition above.

## Evidence
- **Failing test:** `tests/test_category_seeding.py::TestCategorySeeding::test_tc_seed_08_seeded_category_in_other_letter_case_is_not_seeded_again` (TC-SEED-08)
- **Test marker:** none. The test has no `xfail` marker; it fails on purpose with the strict expected value until the bug is fixed.
- **API response after restart:** categories include "gift cards" (id 1) and "Gift Cards" (id 5).
- **Code:** backend `app/seed.py`, name lookup `existing.get(data["name"])`.
- **Screenshots / trace:** none attached (to add if needed).

## Severity suggestion
**Minor / Low:** it breaks a data rule (REQ-DATA-01) and leaves two look-alike tabs for the user, but it needs a state the app does not normally allow.

## Notes for the fix
- Build the lookup with a normalized key (for example trimmed and `casefold()`ed names) and compare the normalized seed name.
- Consider a case-insensitive unique index on the category name (for example `COLLATE NOCASE` in SQLite) so the database enforces REQ-DATA-01 for every path.
