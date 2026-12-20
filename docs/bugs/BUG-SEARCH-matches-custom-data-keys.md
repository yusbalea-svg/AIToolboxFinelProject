# BUG-SEARCH: Keyword search matches dynamic field keys, not only their values

**Status:** Filed in Jira
**Jira:** [SP-2](https://yusbalea.atlassian.net/browse/SP-2)
**Related:** TC-SEARCH-10, requirement FR-04b (also REQ-API-03), clarification Q-09 (`docs/specs/clarifications.md`)

## Title
Search: a keyword that matches only a dynamic field's key / label (not its value) still returns the item

## Environment
- **Application:** Smart Pocket web app, local instance; backend started by the test on a temporary SQLite database. Build / version: to confirm.
- **Browser:** Chromium (Playwright), headed, viewport 1920x1080
- **OS:** Windows 11 Pro (10.0.26200)
- **Date observed:** 2026-12-20

## Preconditions
- A category "Keyed <token>" with one Text field: label "Fieldkey<token>", key "fieldkey<token>" (for example `FieldkeyQZWMRK` / `fieldkeyqzwmrk`).
- One item in that category: title "Key Holder Item", no notes, field value "plainvalue".
- No other item contains the keyword.

## Steps to reproduce
1. Open the All items dashboard.
2. Fill in the "Search items" field in the header with "fieldkey<token>" (for example "fieldkeyqzwmrk").

## Expected result
1. The card "Key Holder Item" is not shown. The keyword occurs only in the field key / label, and keyword search matches title, notes and `custom_data` **values**, not keys (FR-04b, decided in Q-09).
2. The card grid is empty (Q-23).

## Actual result
1. The card "Key Holder Item" stays visible.

## Analysis / scope
- **API:** `GET /api/items?search=` compares the keyword with the whole `custom_data` JSON text (`cast(Item.custom_data, String)` in the items router). That text holds the keys as well as the values, so any keyword that matches a key returns the item.
- **Wider effect:** searching for any key fragment returns every item that has a value in that field. For example, "expiration" or "code" returns every Gift Card with an Expiration Date or Voucher Code. JSON punctuation can match too, such as `":"`.
- **Reproducibility:** always.

## Evidence
- **Failing test:** `tests/test_search.py::TestSearch::test_tc_search_10_keyword_matching_only_a_field_name_returns_empty_result` (TC-SEARCH-10). It fails on purpose with a "DEFECT (FR-04b)" message (no xfail).
- **Screenshots / trace:** none attached (to add if needed).

## Severity suggestion
**Minor / Medium:** search returns extra results; nothing is lost or corrupted. The matching rule decided for search (Q-09) is not met, and common words that match field keys make search noisy.

## Notes for the fix
- Match only the values of `custom_data`: for example, iterate the JSON values (SQLite `json_each`) or keep a separate searchable text column with the values only.
