# BUG-ADDITEM: Add item form and API accept a past Expiration Date (Gift Cards) and save the item

**Status:** Filed in Jira
**Jira:** [SP-1](https://yusbalea.atlassian.net/browse/SP-1)
**Related:** TC-ADDITEM-10, requirement FR-02c, clarification Q-02 (`docs/specs/clarifications.md`)

## Title
Add item: a past Expiration Date (2020-01-01) is accepted and the Gift Cards item is saved, but past dates should be rejected

## Environment
- **Application:** Smart Pocket web app, local instance at `<BASE_URL>` (from the project `.env`). Build / version: to confirm.
- **Browser:** Chromium (Playwright), headed, viewport 1920x1080
- **OS:** Windows 11 Pro (10.0.26200)
- **Date observed:** 2026-12-17

## Preconditions
- The app is running at `<BASE_URL>` and the All items dashboard is open.
- User role / login: to confirm (the test runs from the dashboard in an existing browser session).
- No special data needed. The "Gift Cards" category exists and has an Expiration Date field (type date).

## Steps to reproduce
1. On the All items dashboard, click the "Add item" button in the header.
2. In the "Add item" dialog, click the "Gift Cards" category button.
3. Fill in the form: Title = "Past Date Test", Expiration Date = 2020-01-01.
4. Click "Save item".

## Expected result
1. The "Add item" dialog stays open.
2. A validation message appears near the Expiration Date field. The exact text is to confirm (open question Q-20).
3. No item is created: GET /api/items does not return an item titled "Past Date Test".

Basis: Q-02 answer: "Past dates cannot be entered in date fields (the form and the API reject them)."

## Actual result
1. The dialog closes and the item is saved.
2. GET /api/items returns the item "Past Date Test" with `custom_data` `{"expiration_date": "2020-01-01"}`.
3. The Expiration Date input (`#field-expiration_date`, `type="date"`) has no `min` constraint and is not marked invalid.

## Analysis / scope
- **Front end:** the date input has no past-date validation (no `min`, no custom check before submit).
- **API:** the UI save goes through the API and the API stored the past date, so the API does not reject past dates either. A direct POST /api/items with a past date was not tested on its own (to confirm separately).
- **Other date fields:** only the Gift Cards Expiration Date was checked. Other categories' date fields probably behave the same way (to confirm).
- **Reproducibility:** always. It happened in the automated run and earlier in a manual check with the same date.

## Evidence
- **Failing test:** `tests/test_add_item.py::TestAddItem::test_tc_additem_10_expiration_date_rejects_past_date` (TC-ADDITEM-10)
- **Test marker:** `xfail(strict=True)`. Reason: "Product bug: the Add item form accepts a past Expiration Date (2020-01-01), closes the dialog and saves the item; Q-02 says past dates must be rejected by the form and the API." The marker makes the run fail (XPASS) once this is fixed.
- **API response:** the item returned by GET /api/items contains `custom_data` `{"expiration_date": "2020-01-01"}`.
- **Screenshots / trace:** none attached (to add if needed).

## Severity suggestion
**Major / Medium:** a decided validation rule (Q-02) is missing in both the form and the API, so invalid data is stored and the expiration badge logic (FR-06) gets dates it should never see. The core add-item flow still works, so this does not block release.

## Notes for the fix
- Add a client-side check (for example `min` = today's local date) and a server-side check on POST /api/items (and update, if it exists) for every field with `type: "date"`.
- Use the user's local date for "today" (Q-02).
- The validation message text is still open (Q-20). The product team needs to answer it so TC-ADDITEM-10 can check the exact text.
